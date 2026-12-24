shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Mobil dari Blender (game/blender/scripts/mobil), luar dan kabin; dipakai mobil parkir (MultiMesh, warna dari instans) dan mobil yang dikemudikan (warna dari uniform).
// CUSTOM0 = (akar warna linear, bahan x 16 / 255); UV = (AO, keterbukaan); UV2 = panel instrumen, layar, dan potongan gambar spion.
// Bahan: 0 cat, 1 krom, 2 velg, 3 kilap, 4 plastik, 5 ban, 6 segel karet, 7 kulit jok, 8 dasbor, 9 plafon kain, 10 karpet, 11 layar, 12 lampu, 13 lampu rem, 14 sein, 15 logam.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform sampler2D panel : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D spion : source_color, filter_linear, repeat_disable;
uniform vec3 warna = vec3(1.0);           // cat mobil yang dikemudikan
uniform vec4 atap = vec4(0.0);            // (tinggi terendah, z belakang, z depan, setengah lebar) bidang atap; 0 = tanpa ragam atap
uniform vec2 pelat = vec2(-9.0);          // tinggi tengah pelat nomor belakang dan depan (mobil_aset.gd)
uniform sampler2D huruf_pelat : filter_linear_mipmap_anisotropic, repeat_disable;      // 34 huruf dan angka berjajar
uniform float benih = -1.0;               // ragam mobil yang dikemudikan; di bawah 0 dihitung dari letak parkir
uniform float hidup = 0.0;                // 1 = mesin hidup
uniform float rem = 0.0;
uniform int gigi = 0;                     // 0 P, 1 R, 2.. = gigi 1..
uniform bool ada_spion = false;
uniform vec3 di_peta = vec3(0.0);         // s, za, arah untuk layar peta
uniform float kabin = 0.0;                 // 1 = mesh kabin mobil yang dikemudikan: cahaya jendela dipantulkan lapisan dalam
uniform bool jalan = false;               // mobil lalu lintas yang digeser shader (lalu_lintas.gd)
uniform vec4 roda_par = vec4(0.0);        // z poros belakang, z poros depan, jari-jari roda, x terdalam roda
global uniform float st_lalu;
varying flat float v_hid; varying flat float v_rem;
uniform float roda = 0.0;                 // 1 = mesh roda yang berputar (titik nol di porosnya)
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl; varying vec3 v_w; varying float v_buka; varying flat int v_k; varying flat vec3 v_ins; varying flat float v_acak;

float benih_letak(vec3 p) {
	ivec3 i = ivec3(floor(p * 3.0)); uint x = uint(i.x) * 374761393u + uint(i.y) * 668265263u + uint(i.z) * 1610612741u; x = (x ^ (x >> 13u)) * 1274126177u; x ^= x >> 16u; return float(x & 65535u) / 65535.0;
}

void vertex() {
	v_k = int(CUSTOM0.a * 255.0 / 16.0 + 0.5); v_hid = hidup; v_rem = rem; v_lok = VERTEX;
	if (jalan) {                                                    // mobil lalu lintas: INSTANCE_CUSTOM = laju, jarak gulir, rem, percepatan
		for (int i = 0; i < 2; i++) { vec2 d = VERTEX.yz - vec2(roda_par.z, i == 0 ? roda_par.x : roda_par.y); if ((v_k == 2 || v_k == 5 || v_k == 15) && abs(VERTEX.x) > roda_par.w && length(d) < roda_par.z + 0.012) { float a = -(INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x * st_lalu) / roda_par.z; float c = cos(a); float s = sin(a); VERTEX.yz = vec2(c * d.x - s * d.y, s * d.x + c * d.y) * vec2(1.0) + vec2(roda_par.z, i == 0 ? roda_par.x : roda_par.y); NORMAL.yz = vec2(c * NORMAL.y - s * NORMAL.z, s * NORMAL.y + c * NORMAL.z); } }
		VERTEX.z += INSTANCE_CUSTOM.x * st_lalu + INSTANCE_CUSTOM.w * st_lalu * st_lalu; v_hid = 1.0; v_rem = INSTANCE_CUSTOM.z;
	}
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_nl = NORMAL; v_w = CUSTOM0.rgb * CUSTOM0.rgb; v_ins = COLOR.rgb * warna;
	if (pelat.x > 0.0 && v_k == 4 && abs(CUSTOM0.r - 0.126) < 0.010 && abs(CUSTOM0.g - 0.1456) < 0.010 && abs(CUSTOM0.b - 0.2057) < 0.010) VERTEX = vec3(0.0);      // angka timbul yang sama di semua mobil diganti huruf_pelat
	v_acak = jalan ? fract(COLOR.r * 7.3 + COLOR.g * 3.1 + COLOR.b * 5.7) : benih_letak(MODEL_MATRIX[3].xyz);
	if (benih >= 0.0) v_acak = benih;
}

float tri(vec3 p, vec3 b, int c) { vec2 u = b.x > b.y && b.x > b.z ? p.zy : (b.y > b.z ? p.xz : p.xy); return texture(derau, u)[c]; }      // satu bidang saja: polanya acak, jadi sambungannya tidak terlihat

vec3 langit_kota(vec3 r, float kasar, vec3 up3) {            // pantulan stasiun dengan deret gedung samar di cakrawala
	float up = dot(r, up3); vec3 e = pantulan(v_dunia, r, kasar); vec3 cahaya = st_garis * 0.55 + st_ambien;
	float gd = texture(derau, vec2(atan(r.z, length(r.xy)) * 0.9 + v_dunia.z * 0.004, 0.31)).r; float lunak = 0.05 + kasar * 0.6;
	float kota = (1.0 - smoothstep(0.30 + 0.30 * gd, 0.30 + 0.30 * gd + lunak, up)) * smoothstep(-0.02, 0.03, up);
	e = mix(e, vec3(0.24, 0.20, 0.17) * cahaya * (0.5 + 0.7 * gd), kota * 0.75); return mix(e, vec3(0.10, 0.098, 0.092) * cahaya, 1.0 - smoothstep(-0.10, 0.02, up));
}

void fragment() {
	int k = v_k; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float jarak = length(CAMERA_POSITION_WORLD - v_dunia);
	float ao = clamp(UV.x, 0.0, 1.0); float bk = clamp(UV.y, 0.0, 1.0); vec3 b = abs(v_nl); b /= b.x + b.y + b.z; vec3 q = v_lok + v_acak * 3.0; vec3 up = atas_di(v_dunia);
	float dkt = 1.0 - smoothstep(1.5, 6.0, jarak); float d1 = tri(q * 1.7, b, 0); float d2 = tri(q * 9.0, b, 1); float d3 = dkt > 0.0 ? tri(q * 41.0, b, 2) : 0.5;
	vec3 col = v_w; float kasar = 0.5; float logam = 0.0; float spek = 0.5; vec3 emi = vec3(0.0); float lapis = 0.0; vec3 lk = vec3(0.0); float alur = 1.0 - ao; bool luar = false;
	if (!FRONT_FACING) { col = vec3(0.010); kasar = 0.95; spek = 0.1; ao = 0.35; bk = 0.0; k = 99; }      // sisi balik panel: hitam seperti peredam
	else if (k == 0) {                                              // cat dasar bermetalik halus di bawah lapisan bening
		luar = true; col = v_ins * v_w; bool gelap = false; float sr = 0.0;
		if (atap.x > 0.0 && !(v_ins.r > 0.45 && v_ins.g > 0.25 && v_ins.b < 0.12)) {      // taksi kuning tetap polos                                          // ragam atap (versi web 26f): 10% atap hitam, 10% seluruh kabin hitam, 15% sedan dan SUV beratap kaca
			float h1 = fract(v_acak * 41.37), h2 = fract(v_acak * 97.13); gelap = h1 < 0.10 ? v_nl.y > 0.75 && v_lok.y > atap.x - 0.02 : h1 < 0.20 ? v_lok.y > atap.x - 0.42 && !(v_nl.y > 0.6 && v_lok.y < atap.x - 0.05) : false;
			if (h2 < 0.15 && v_nl.y > 0.8 && v_lok.y > atap.x - 0.01) { vec2 a = abs(vec2(v_lok.x, v_lok.z - mix(atap.y, atap.z, 0.62))) - vec2(atap.w * 0.66, (atap.z - atap.y) * 0.27) + 0.07; float sd = length(max(a, 0.0)) + min(max(a.x, a.y), 0.0) - 0.07; float fw = max(fwidth(sd), 1e-4); sr = clamp(0.5 - sd / fw, 0.0, 1.0) * (1.0 - smoothstep(80.0, 140.0, jarak)); gelap = gelap || sd < 0.014; }
			if (gelap) col = vec3(0.012);
		}
		float c = clamp(dot(V, n), 0.0, 1.0); float serpih = smoothstep(0.72, 0.9, tri(q * 170.0, b, 0)) * dkt; col *= 0.62 + 0.36 * c + 0.05 * d1; col += col * serpih * 0.35;
		kasar = 0.38; logam = 0.22; lapis = 1.35; lk = (vec3(d2, d1, tri(q * 5.0, b, 2)) - 0.5) * 0.004;
		if (sr > 0.5) { col = vec3(0.004, 0.006, 0.007); logam = 0.0; kasar = 0.04; lk *= 0.2; lapis = 1.0; }
		float debu = smoothstep(0.35, 0.8, d1) * 0.10 + 0.50 * (1.0 - smoothstep(0.22, 0.58, v_lok.y)) * (0.4 + 0.8 * d2); col = mix(col, vec3(0.19, 0.17, 0.14), debu * (0.10 + 0.30 * v_acak)); lapis *= 1.0 - 0.6 * debu;
	} else if (k == 1) {
		if (UV2.x > 0.001) { if (ada_spion) { col = vec3(0.0); spek = 0.0; emi = texture(spion, UV2).rgb * 0.92; kasar = 1.0; k = 98; } else { logam = 1.0; kasar = 0.02; col = vec3(0.80); ao = max(ao, 0.7); } }
		else { logam = 1.0; kasar = 0.06 + 0.10 * smoothstep(0.55, 0.8, d2); col *= 1.0 - 0.35 * alur; }
	} else if (k == 2) { logam = 0.75; kasar = 0.30 + 0.10 * d2; col *= 0.92 - 0.45 * alur; col = mix(col, vec3(0.085, 0.072, 0.058), 0.35 * smoothstep(0.35, 0.85, d1 * 0.6 + alur * 0.6)); lapis = 0.5; }
	else if (k == 3) { kasar = 0.10 + 0.10 * d2; col *= 0.9 + 0.2 * d1; lapis = 0.35; }
	else if (k == 4 && pelat.x > 0.0 && abs(v_w.r - 0.672) < 0.03 && abs(v_w.b - 0.491) < 0.03) {      // pelat nomor: tiga huruf dan empat angka, lain di tiap mobil
		bool blk = v_lok.z < 0.0; vec2 p = vec2((blk ? -v_lok.x : v_lok.x) / 0.300 + 0.5, (v_lok.y - (blk ? pelat.x : pelat.y)) / 0.092 + 0.5); kasar = 0.45; col *= 0.92 + 0.10 * d1;
		float tk = p.x * 7.35; if (tk > 3.175) tk -= 0.35; else if (tk > 3.0) tk = -1.0; int ke = int(floor(tk));
		if (ke >= 0 && ke < 7 && p.y > 0.0 && p.y < 1.0) {
			float h = fract(sin((v_acak * 913.7 + float(ke) * 17.31) * 12.9898) * 43758.5453); float g = ke < 3 ? 10.0 + floor(h * 24.0) : floor(h * 10.0);
			vec2 u0 = vec2((g + clamp(fract(tk), 0.02, 0.98)) / 34.0, 1.0 - p.y); col = mix(col, vec3(0.022, 0.030, 0.075), textureGrad(huruf_pelat, u0, dFdx(v_lok.xy * vec2(0.72, 10.87)), dFdy(v_lok.xy * vec2(0.72, 10.87))).r);
		}
	}
	else if (k == 4) { kasar = 0.62 + 0.14 * d2; spek = 0.4; col *= 0.85 + 0.3 * d1; lk = (vec3(d3, tri(q * 43.0, b, 0), d2) - 0.5) * 0.10 * dkt; }
	else if (k == 5) { kasar = 0.84; spek = 0.3; col = vec3(0.021) * (0.8 + 0.5 * d2); col = mix(col, vec3(0.085, 0.078, 0.066), 0.30 * smoothstep(0.35, 0.8, d1)); if (roda > 0.5) { float r = length(v_lok.yz); lk.x = 0.10 * sin(r * 900.0) * dkt * step(0.24, r) * step(r, 0.29); } }
	else if (k == 6) { kasar = 0.70; spek = 0.35; col *= 0.85 + 0.3 * d1; }
	else if (k == 7) {                                              // kulit: pori dan kerut halus
		float p1 = tri(q * 58.0, b, 0); float p2 = tri(q * 27.0, b, 2); col *= 0.78 + 0.25 * d1 + 0.20 * p1; kasar = 0.46 + 0.20 * p1; spek = 0.45; lk = (vec3(p1, p2, tri(q * 53.0 + 3.0, b, 1)) - 0.5) * 0.30 * dkt;
	} else if (k == 8) { float p1 = tri(q * 66.0, b, 1); kasar = 0.66 + 0.12 * p1; spek = 0.35; col *= 0.86 + 0.16 * d1 + 0.12 * p1; lk = (vec3(p1, tri(q * 61.0, b, 0), d3) - 0.5) * 0.22 * dkt; }      // plastik lunak berbutir
	else if (k == 9) { kasar = 0.95; spek = 0.2; col *= 0.84 + 0.14 * d1 + 0.20 * d3; lk = (vec3(d3, tri(q * 51.0, b, 1), d2) - 0.5) * 0.18 * dkt; }
	else if (k == 10) { kasar = 1.0; spek = 0.1; float p1 = tri(q * 90.0, b, 0); col *= 0.55 + 0.9 * p1; lk = (vec3(p1, d3, tri(q * 77.0, b, 2)) - 0.5) * 0.5 * dkt; }
	else if (k == 11) {
		vec3 m;
		if (UV2.x < 0.5) {
			m = texture(panel, UV2).rgb; vec2 g = (UV2 - vec2(0.25 - 0.017, 0.25 - 0.045)) / vec2(0.034, 0.075);
			if (g.x > 0.0 && g.x < 1.0 && g.y > 0.0 && g.y < 1.0) m += vec3(0.80, 0.82, 0.78) * texture(panel, vec2((float(gigi) + 0.12 + g.x * 0.76) / 16.0, 0.5 + (0.405 + g.y * 0.19) * 0.5)).r;
			emi = m * v_hid * mix(0.85, 0.30, st_malam); col = m * 0.35 + 0.004;
		} else {                                                    // layar peta: denah lahan stasiun di sekitar mobil, haluan ke atas
			vec2 p = (UV2 - 0.5) * 2.0; vec4 bk2 = texture(panel, UV2); vec2 d = (p - vec2(0.5, 0.62)) * vec2(1.83, 1.0) * 420.0; float sa = sin(di_peta.z); float ca = cos(di_peta.z);
			vec2 w = di_peta.xy + vec2(sa, ca) * (-d.y) + vec2(-ca, sa) * d.x; m = textureLod(st_lahan, vec2(w.x / KEL, 1.0 - w.y / 8000.0), 1.0).rgb; float t = dot(m, vec3(0.3, 0.6, 0.1)); m = mix(vec3(t), m, 0.65) * 0.55 + vec3(0.004, 0.007, 0.011);
			vec2 a = (p - vec2(0.5, 0.62)) * vec2(1.83, 1.0); float pn = max(abs(a.x) * 2.1 + a.y * 0.9, -a.y * 1.0 - 0.02) ; float ps = step(abs(a.x) * 1.9, a.y + 0.045) * step(a.y, 0.028 - abs(0.0) - 0.022 * (1.0 - abs(a.x) / 0.04)); m = mix(m, vec3(0.05, 0.42, 0.95), clamp(ps, 0.0, 1.0));
			float lingkar = 1.0 - smoothstep(0.003, 0.006, abs(length(a) - 0.075)); m += vec3(0.05, 0.30, 0.65) * lingkar * 0.5;
			m = mix(m, vec3(0.010, 0.013, 0.017), smoothstep(0.05, 0.09, bk2.g)); m = mix(m, vec3(0.75, 0.78, 0.80), bk2.r);
			emi = m * v_hid * mix(1.3, 0.45, st_malam); col = vec3(0.006); 
		}
		kasar = 0.12; lapis = 0.35; ao = 0.9;
	} else if (k == 12) { kasar = 0.12; lapis = 0.8; luar = true; bool kecil = v_w.g > 0.80; col *= 0.75; emi = vec3(1.0, 0.95, 0.86) * v_hid * (kecil ? 1.6 + 2.0 * st_malam : 0.05 + 9.0 * st_malam); if (v_lok.z < 1.6 && v_lok.y > 0.5 && !(v_lok.z < -1.0) && !kecil) emi *= 0.0; }
	else if (k == 13) { kasar = 0.14; lapis = 0.8; luar = true; bool l = v_w.r > 0.5; col *= 0.9; if (l) emi = vec3(1.0, 0.035, 0.015) * (v_hid * (0.10 + 0.9 * st_malam) + v_rem * 4.5); }
	else if (k == 14) { kasar = 0.20; lapis = 0.6; luar = true; if (v_w.g < 0.03) { emi = vec3(1.0, 0.09, 0.03) * v_hid * (0.8 + 0.3 * st_malam); } }
	else if (k == 15) { logam = 0.75; kasar = 0.42 + 0.16 * d2; col *= (0.8 + 0.3 * d1) * (1.0 - 0.5 * alur); }
	float kb = k >= 7 && k <= 10 ? 1.0 : (k < 90 ? kabin : 0.0); ao = mix(ao, 0.42 + 0.58 * ao, kb); bk = mix(bk, 0.30 + 0.70 * bk, kb);
	if (lk != vec3(0.0)) n = normalize(n + (MODEL_MATRIX * vec4(lk, 0.0)).xyz);
	if (k < 7 && k != 5 && k > 0) { float kt = (1.0 - smoothstep(0.05, 0.45, v_lok.y)) * 0.35 * d1 * (1.0 - roda); col = mix(col, vec3(0.16, 0.14, 0.115), kt); kasar = mix(kasar, 0.9, kt); }
	float kabur = min(length(fwidth(n)) * 1.6, 0.6); vec3 r = reflect(-V, n); vec3 env; float buka = mix(0.12 + 0.88 * bk, 1.0, 0.15) * mix(0.25, 1.0, ao);
	if (k > 90) env = vec3(0.0); else { env = min(langit_kota(r, clamp(kasar - 0.05 + kabur, 0.0, 1.0), up), vec3(3.0)) * buka; }
	if (lapis > 0.0) { float c = clamp(dot(V, n), 0.0, 1.0); vec3 e2 = min(langit_kota(r, 0.015 + kabur, up), vec3(4.0)) * buka; emi += e2 * (0.043 + 0.957 * pow(1.0 - c, 5.0)) * lapis; env *= 0.45; }
	ALBEDO = col; ROUGHNESS = clamp(kasar, 0.05, 1.0); METALLIC = logam; SPECULAR = spek; EMISSION = emi; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_buka = bk;
	vec3 pantul = textureLod(st_lahan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 1.0 - (v_dunia.z + 4000.0) / 8000.0), 3.0).rgb * (st_garis * 0.55 + st_ambien * 0.4) * clamp(0.5 - 0.5 * dot(n, up), 0.0, 1.0);
	IRRADIANCE = vec4((cahaya_rata(v_dunia, n) * (0.9 + 1.1 * kb) + pantul * 0.6) * mix(ao, sqrt(max(ao, 0.0)), 0.25), 1.0); RADIANCE = vec4(env, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_kota.gdshaderinc"
