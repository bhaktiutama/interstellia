shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
#include "fasad.gdshaderinc"
// Modul fasad dekat (Modul.glb), ditata kota_dekat.gd. INSTANCE_CUSTOM: x = (lebar petak, tinggi lantai), y = (lebar muka, tinggi gedung), z = (u, y pangkal),
// masing-masing dua half-float; w = gaya + 16 x lembar + 512 x bi + 32768 x fi + 2097152 x p2 (8 tingkat). COLOR instans = warna dinding, a = benih / 1024.
// CUSTOM0 titik = (AO, keterbukaan, bagian x 16 / 255), dipindah dari warna titik glb oleh kota_dekat.gd.
uniform int jenis = 0;                       // 0 jendela, 1 muka toko, 2 lis atau pita sepanjang dinding, 3 balkon, 4 dinding polos
uniform vec2 acuan = vec2(3.0, 3.2);
uniform vec3 bukaan = vec3(0.5, 0.6, 2.5);
varying vec3 v_dunia; varying vec3 v_ref; varying vec3 v_n; varying vec2 v_q; varying float v_ao; varying float v_bk; varying float v_buka;
varying flat int v_k; varying flat ivec4 v_i; varying flat vec4 v_a; varying flat vec4 v_c; varying flat vec3 v_dd; varying flat float v_naik;
varying flat vec3 v_T; varying flat vec3 v_U; varying flat vec3 v_Z;

void vertex() {
	vec2 a = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.x)); vec2 b = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.y)); vec2 c = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.z));
	int w = int(INSTANCE_CUSTOM.w + 0.5); v_i = ivec4(w & 15, (w >> 4) & 31, (w >> 9) & 63, (w >> 15) & 63); float p2 = float(w >> 21) / 8.0;
	v_ref = VERTEX; v_n = NORMAL;
	v_k = int(CUSTOM0.z * 255.0 / 16.0 + 0.5); v_ao = CUSTOM0.x; v_bk = CUSTOM0.y;
	v_dd = COLOR.rgb; int sd = int(COLOR.a * 1024.0 + 0.5);
	v_a = vec4(a, b); v_c = vec4(c, float(sd), p2);
	vec3 p = VERTEX;
	if (jenis == 0) {
		float hw = 0.0; Tata t = tata(v_i.x, sd, b.x, b.y, 0.0, p2, true); vec4 jd = t.jd;
		if (v_i.x == 12) { float l = min((1.0 + 0.3 * p2) / a.x, 0.7) * 0.5; jd = vec4(0.5 - l, 0.5 + l, 0.2, 0.8); }
		p.xy = petakan(p.xy, bukaan, acuan, vec3((jd.y - jd.x) * 0.5 * a.x, jd.z * a.y, jd.w * a.y), a);
	} else if (jenis == 1) { p.x *= a.x / acuan.x; if (a.y < acuan.y) p.y *= a.y / acuan.y; else if (p.y > acuan.y - 0.01) p.y = a.y;
		if (VERTEX.z > 0.0 && VERTEX.x < -acuan.x * 0.5 + 0.004 && (v_i.w & 1) == 1) p.x -= VERTEX.z; if (VERTEX.z > 0.0 && VERTEX.x > acuan.x * 0.5 - 0.004 && (v_i.w & 2) == 2) p.x += VERTEX.z; }   // sudut gedung: sambungan serong
	else if (jenis == 2) {                                         // ujung lis dipotong 45 derajat di sudut gedung; v_i.z = 1 kiri, 2 kanan, 3 keduanya
		float x = p.x / acuan.x * a.x; if (p.x < -acuan.x * 0.499 && (v_i.z & 1) == 1) x -= p.z; if (p.x > acuan.x * 0.499 && (v_i.z & 2) == 2) x += p.z; p.x = x;
	} else if (jenis == 3) p.x *= a.x / acuan.x;
	else p.xy *= a;
	v_T = normalize(MODEL_MATRIX[0].xyz); v_U = normalize(MODEL_MATRIX[1].xyz); v_Z = normalize(MODEL_MATRIX[2].xyz);
	VERTEX = p; v_q = p.xy; v_dunia = (MODEL_MATRIX * vec4(p, 1.0)).xyz; v_naik = max(R_ST - length(MODEL_MATRIX[3].xy) - c.y, 0.0);
}

void fragment() {
	int g = v_i.x; int n = int(v_c.z + 0.5); float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	Fas f; f.g = g; f.n = n; f.dd = v_dd; f.W = v_a.z; f.H = v_a.w; f.bay = v_a.x; f.fh = v_a.y; f.bi = v_i.z; f.fi = v_i.w;
	f.T = v_T; f.up = v_U; f.N = v_Z;
	f.u = v_c.x + v_q.x; f.y = v_c.y + v_q.y; f.q = v_q; f.p = v_dunia; f.V = normalize(CAMERA_POSITION_WORLD - v_dunia); f.jarak = jarak; f.ketinggian = v_naik + f.y;
	f.fw = length(fwidth(v_dunia)) * 0.7; f.toko = jenis == 1; f.si = v_i.z; f.lt = v_a.x; f.xt = v_q.x; f.papan_uv = vec2(v_q.x, v_ref.y - 3.5);
	vec4 jd = tata(g, n, v_a.z, v_a.w, 0.0, v_c.w, true).jd; if (g == 12) { float l = min((1.0 + 0.3 * v_c.w) / v_a.x, 0.7) * 0.5; jd = vec4(0.5 - l, 0.5 + l, 0.2, 0.8); }
	f.bk = vec3((jd.y - jd.x) * 0.5 * v_a.x, jd.z * v_a.y, jd.w * v_a.y); if (jenis != 0) f.bk = vec3(0.4, -9.0, 9.0);
	int k = v_k; f.b = Bagian(k == 3 ? 1.0 : 0.0, k == 2 ? 1.0 : 0.0, k == 1 || k == 8 ? 1.0 : 0.0, k == 5 || k == 9 ? 1.0 : 0.0, k == 4 || k == 10 ? 1.0 : 0.0, k == 7 ? 1.0 : 0.0);
	float ao = v_ao; float bk = v_bk; vec3 nt = normalize(v_n);
	if (v_i.y < 16 && nt.z > 0.7 && jenis < 3) {                   // AO halus dari lembar modul untuk bidang yang menghadap ke luar
		vec4 r = texture(modul_rinci, vec3(v_ref.x / acuan.x + 0.5, 1.0 - v_ref.y / acuan.y, float(v_i.y))); float w = ss(0.7, 0.95, nt.z) * 0.85; ao = mix(ao, r.b, w); bk = mix(bk, r.a, w);
	}
	f.ao = ao; f.buka = bk; vec3 alb; vec3 emi; float kasar; float logam; float spek; vec3 n0 = nt;
	if (abs(nt.x) > 0.7) { f.u = v_c.x + v_ref.z; } else if (abs(nt.y) > 0.7) { f.y += v_ref.z; }
	fasad(f, nt, alb, emi, kasar, logam, spek);
	vec3 nd = normalize(f.T * nt.x + f.up * nt.y + f.N * nt.z); if (abs(n0.x) > 0.7 || abs(n0.y) > 0.7) nd = normalize(f.T * n0.x + f.up * n0.y + f.N * n0.z);
	ALBEDO = alb; ROUGHNESS = kasar; METALLIC = logam; SPECULAR = spek; EMISSION = emi; NORMAL = normalize((VIEW_MATRIX * vec4(nd, 0.0)).xyz); AO = 1.0;
	v_buka = bk * mix(0.80, 1.0, ss(0.0, 26.0, f.ketinggian)) * (1.0 - f.b.kaca);
	IRRADIANCE = vec4(rata_kota(v_dunia, nd, ao, bk, f.ketinggian), 1.0);
	RADIANCE = vec4(mix(pantulan(v_dunia, reflect(-f.V, nd), kasar), st_kabut, 0.2) * ao * (1.0 - f.b.kaca) * 0.7, 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_kota.gdshaderinc"
