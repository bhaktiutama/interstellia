shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
// Udara stasiun, dihitung sekali di layar dari kedalaman: kabut pagi setebal 30 m yang menempel di tanah, berkas cahaya garis sumbu di sela awan,
// berkas Matahari lewat end cap, dan pendar lampu jalan di udara lembap (rumus versi web, copper5.md 2.7 sampai 2.9). Ditambah berkas cahaya di sela tajuk
// hutan. Pendar lampu dihitung tepat dari letak lampu terdekat, tanpa langkah, jadi tidak berbintik dan murah di semua mutu.
uniform sampler2D kedalaman : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
global uniform sampler2D st_awan : filter_linear_mipmap, repeat_enable;
uniform float pagi = 0.0;          // kabut tanah
uniform float berkas = 0.0;        // 0 = tanpa berkas cahaya
uniform float lampu = 0.0;         // kelembapan yang memperlihatkan pendar lampu
uniform int banyak_lampu = 0; uniform vec4 letak_lampu[16];      // kepala lampu jalan terdekat (dunia), w = kuat menurut jarak (waktu_cahaya.gd)
uniform int langkah = 24;          // langkah berkas garis sumbu: 24 Ultra dan Tinggi, 12 Sedang
uniform float hutan = 0.0;         // berkas di sela tajuk Hutan Lebat
uniform float halus = 0.0;         // 1 = tanpa TAA (headset): awan di sepanjang berkas diambil tiga kali per langkah supaya tidak bergaris
uniform float hujan = 0.0;         // kuat hujan: tirai hujan di bawah awan yang jauh
global uniform sampler2D st_basah_peta : filter_linear, repeat_enable;
uniform vec3 sinar = vec3(0.0);    // warna sinar Matahari x terang

// Letak di peta awan; batasnya membuat hitungan yang tak hingga (langit di headset) tidak pernah sampai ke pembacaan tekstur.
vec2 di_awan(vec3 q) { return clamp(vec2(atan(q.y, q.x) * R_ST / KEL, 0.5 - q.z / 8000.0), vec2(-1.0), vec2(2.0)); }

void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }

void fragment() {
	float z = texture(kedalaman, SCREEN_UV).r;
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); vec4 pd = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 0.5, 1.0);      // arah dari titik dekat: langit bisa berjarak tak hingga
	vec3 a = CAMERA_POSITION_WORLD; vec3 d = normalize((INV_VIEW_MATRIX * vec4(pd.xyz / pd.w, 0.0)).xyz); float D = min(length(p.xyz) / max(abs(p.w), 1e-7), 1e5);
	float ig = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	vec3 tambah = vec3(0.0); float tutup = 0.0;
	if (berkas > 0.0) {
		float L = min(D, 8500.0); float lod = langkah < 20 ? 2.0 : 1.0; float gelap = 0.0; float hz = 0.0; float br = 0.0;
		for (int i = 0; i < langkah; i++) {
			float x = (float(i) + mix(0.25 + 0.5 * ig, ig, halus)) / float(langkah); float t = L * x * x; float dt = 2.0 * L * x / float(langkah); vec3 q = a + d * t; float r = length(q.xy);
			if (r > R_ST || abs(q.z) > 4000.0) break;                 // tabungnya cembung: sekali keluar tidak masuk lagi
			float aw = textureLod(st_awan, di_awan(q), lod).r;
			if (halus > 0.5) { vec3 g = d * dt * 0.33; aw = (aw + textureLod(st_awan, di_awan(q - g), 1.0).r + textureLod(st_awan, di_awan(q + g), 1.0).r) / 3.0; }
			float lit = 1.0 - clamp(aw * 1.6, 0.0, 1.0) * smoothstep(560.0, 760.0, r);
			float ft = st_kabut_k * t; gelap += 2.0 * st_kabut_k * ft * exp(-ft * ft) * dt * (1.0 - lit);
			float c2 = dot(q.xy / max(r, 1.0), -d.xy); hz += max(lit - 0.45, 0.0) * (0.5 + 0.375 / pow(1.25 - min(c2, 1.0), 1.5)) * dt * (1.0 - smoothstep(4000.0, 8000.0, t)) * smoothstep(20.0, 200.0, r);
			float tt = (4000.0 - q.z) / max(st_surya.z, 0.05); br += (1.0 - smoothstep(900.0, 1000.0, length(q.xy + st_surya.xy / max(length(st_surya), 1e-3) * tt))) * dt;
		}
		float ct = dot(d, normalize(st_surya)); float ph = 0.08 + 0.64 / (12.566 * pow(1.36 - 1.2 * ct, 1.5));
		tambah += st_garis * hz * 3.2e-5 * berkas + sinar * br * 6.0e-6 * ph * berkas; tutup = clamp(gelap * 0.8 * berkas, 0.0, 0.6);
	}
	if (hutan > 0.01) {                                       // cahaya jatuh tegak dari sumbu lewat sela daun: kolom terang yang diam di tempatnya
		float L = min(D, 42.0); vec3 up = atas_di(a); vec2 P0 = vec2(atan(a.y, a.x) * R_ST, a.z); vec2 dp = vec2(dot(d.xy, vec2(up.y, -up.x)), d.z); float h0 = R_ST - length(a.xy); float dh = dot(d, up); float e = 0.0;
		for (int i = 0; i < 14; i++) {
			float x = (float(i) + 0.42 + 0.16 * ig) / 14.0; float t = L * x * x; float dt = 2.0 * L * x / 14.0; vec2 q = P0 + dp * t; float h = h0 + dh * t; float lod = log2(max(dt * length(dp), 0.1) * 5.5);
			float c = textureLod(derau, q / vec2(37.0, 95.0), lod).g * 0.72 + textureLod(derau, q / vec2(41.0, 90.0) + 0.31, lod).b * 0.28 + 0.012 * sin(TIME * 0.35 + q.y * 0.8);      // garis cahaya memanjang searah sumbu, jadi kolomnya juga
			e += smoothstep(0.57, 0.65, c) * smoothstep(-0.5, 3.0, h) * (1.0 - smoothstep(15.0, 24.0, h)) * dt * exp(-t * 0.016);
		}
		tambah += st_garis * vec3(1.0, 0.95, 0.76) * e * 0.0125 * hutan;
	}
	if (lampu > 0.0 && st_malam > 0.05) {                      // hamburan satu lampu di sepanjang sinar pandang: (atan b - atan a) / jarak terdekat
		vec3 e = vec3(0.0);
		for (int i = 0; i < banyak_lampu; i++) {
			vec3 l = letak_lampu[i].xyz - a; float t0 = dot(l, d); float j2 = max(dot(l, l) - t0 * t0, 0.02); float j = sqrt(j2); float g = (atan((D - t0) / j) + atan(t0 / j)) / j;
			vec3 q = a + d * clamp(t0, 0.0, D); float turun = dot(letak_lampu[i].xyz - q, atas_di(letak_lampu[i].xyz)) / (j + 0.25);              // tudung lampu: terang ke bawah, redup ke atas
			e += min(max(g - 0.035, 0.0), 6.0) * (0.30 + 0.70 * smoothstep(-0.35, 0.75, turun)) * letak_lampu[i].w;
		}
		tambah += vec3(1.0, 0.72, 0.42) * st_malam * e * lampu;
	}
	if (hujan > 0.02) {                                       // tirai hujan: kelabu, bergaris tegak, dari dasar awan sampai tanah; hanya di daerah yang sedang hujan
		float L = min(D, 3000.0); float tau = 0.0;
		for (int i = 0; i < 16; i++) {
			float x = (float(i) + mix(ig, 0.5, halus)) / 16.0; float t = L * x * x; float dt = 2.0 * L * x / 16.0; vec3 q = a + d * t; float h = R_ST - length(q.xy); if (h > 300.0 || h < -5.0 || abs(q.z) > 4000.0) continue;
			vec2 P = vec2(atan(q.y, q.x) * R_ST, q.z); float m = textureLod(st_basah_peta, vec2(P.x / KEL, 0.5 - P.y / 8000.0), 0.0).g;
			if (m > 0.01) tau += m * (1.0 - smoothstep(190.0, 290.0, h)) * smoothstep(15.0, 70.0, t) * (0.55 + 0.9 * textureLod(derau, vec2(P.x + P.y * 0.6, h * 0.06 + TIME * 0.35) / 130.0, 1.0).g) * dt;
		}
		float k = 1.0 - exp(-tau * 0.0012); vec3 c = st_kabut * 0.84 + st_ambien * 0.08; tambah = mix(tambah, c, k); tutup = 1.0 - (1.0 - tutup) * (1.0 - k);
	}
	if (pagi > 0.02) {
		float L = min(min(D, 6000.0), max((4000.0 - a.z * sign(d.z)) / max(abs(d.z), 1e-4), 1.0)); float tau = 0.0; float x0 = 0.0; float h0 = R_ST - length(a.xy);
		for (int i = 0; i < 20; i++) {                               // langkah tumbuh berlipat dari mata dan dari ujung sinar: rapat di dekat mata dan di dekat permukaan
			float u = (float(i) + 1.0) / 20.0; float g = (exp(12.0 * min(u, 1.0 - u)) - 1.0) * 0.5 / 402.43; float x1 = u > 0.5 ? 1.0 - g : g;
			float h1 = R_ST - length(a.xy + d.xy * L * x1);
			if (min(h0, h1) < 220.0 && max(h0, h1) > -40.0) {                               // pekat rata-rata sepanjang langkah dihitung tepat dari tinggi kedua ujungnya, jadi tidak berbintik tanpa TAA
				float p0 = max(h0, 0.0) / 30.0; float p1 = max(h1, 0.0) / 30.0; float rt = abs(p1 - p0) < 0.01 ? exp(-0.5 * (p0 + p1)) : (exp(-p0) - exp(-p1)) / (p1 - p0);
				vec3 q = a + d * L * mix(x0, x1, mix(0.25 + 0.5 * ig, 0.5, halus));
				vec2 P = vec2(atan(q.y, q.x) * R_ST, q.z); float gm = textureLod(derau, P / 620.0 + TIME * vec2(0.0006, 0.0003), 0.0).r * 0.65 + textureLod(derau, P / 170.0 - TIME * vec2(0.0012, 0.0), 0.0).g * 0.35;
				tau += rt * (x1 - x0) * smoothstep(0.18, 0.72, gm) * 1.7;
			}
			x0 = x1; h0 = h1;
		}
		float k = 1.0 - exp(-tau * L * 0.0038 * pagi); vec3 c = mix(st_kabut, st_garis * 0.62 + st_ambien, 0.45) * 1.05;
		tambah = mix(tambah, c, k); tutup = 1.0 - (1.0 - tutup) * (1.0 - k);
	}
	ALBEDO = tambah; ALPHA = tutup;
}
