// Letak tanaman kecil dihitung di shader: kisi mengikuti pemain, tinggi dan warna diambil dari peta stasiun.
global uniform sampler2D st_tinggi : filter_nearest, repeat_enable;
global uniform sampler2D st_ladang : filter_nearest, repeat_disable;
global uniform sampler2D st_jalan : filter_linear, repeat_enable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform vec4 kosong[24];           // persegi tanpa tanaman (s0, s1, za0, za1): rumah, lumbung, silo, petak
uniform int jumlah_kosong = 0;
uniform vec2 pusat;                // sel tempat pemain berdiri
uniform vec2 sel;                  // jarak sel (m)
uniform vec4 pudar;                // masuk0, masuk1, keluar0, keluar1
uniform vec2 mata;                 // s, za pemain
#ifndef TANPA_V_DUNIA
varying vec3 v_dunia;
#endif

float acak(vec2 p) { uvec2 q = uvec2(ivec2(floor(p)) + 32768); uint n = q.x * 1597334677u ^ q.y * 3812015801u; n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u; return float(n) / 4294967295.0; }
float ting(ivec2 q) { return texelFetch(st_tinggi, ivec2(((q.x % 1568) + 1568) % 1568, clamp(q.y, 0, 2000)), 0).r; }
float tinggi_halus(vec2 P) {
	vec2 g = vec2(P.x / KEL * 1568.0, P.y / 4.0); ivec2 i = ivec2(floor(g)); vec2 f = fract(g);
	return mix(mix(ting(i), ting(i + ivec2(1, 0)), f.x), mix(ting(i + ivec2(0, 1)), ting(i + ivec2(1, 1)), f.x), f.y);
}
// jarak ke persegi kosong terdekat (negatif = di dalam)
float jarak_kosong(vec2 P) {
	float d = 1e3;
	for (int i = 0; i < jumlah_kosong; i++) { vec4 k = kosong[i]; vec2 q = vec2(max(k.x - P.x, P.x - k.y), max(k.z - P.y, P.y - k.w)); d = min(d, max(q.x, q.y)); }
	return d;
}
vec3 titik_dunia(vec2 P, float h) { float a = P.x / R_ST; return vec3((R_ST - h) * cos(a), (R_ST - h) * sin(a), P.y - 4000.0); }
vec4 kode_peta(vec2 P) { return P.y > 3200.0 && P.y < 7850.0 ? textureLod(st_ladang, vec2(P.x / KEL, 1.0 - (P.y - 3200.0) / 4650.0), 0.0) : vec4(0.0); }
// Lahan sewa pemain (lahan.gd): persegi s0, s1, za0, za1; isi = kode tanaman, tumbuh 0..1, bagian panjang yang masih berisi tanaman (dari, sampai).
uniform vec4 lahan_r[4]; uniform vec4 lahan_d[4]; uniform int jumlah_lahan = 0;
int lahan_di(vec2 P) { for (int i = 0; i < jumlah_lahan; i++) { vec4 q = lahan_r[i]; if (P.x > q.x && P.x < q.y && P.y > q.z && P.y < q.w) return i; } return -1; }
// z = tumbuh (1 di luar lahan sewa), w = nomor lahan + 1
vec4 kode_ladang(vec2 P) {
	int i = lahan_di(P); if (i < 0) return vec4(kode_peta(P).rgb, 0.0) ;
	vec4 d = lahan_d[i]; float u = (P.y - lahan_r[i].z) / (lahan_r[i].w - lahan_r[i].z);
	return vec4(0.0, d.y, u >= d.z && u < d.w ? d.x : 0.502, float(i) + 1.0);
}
float tumbuh_lahan(vec4 kd) { return kd.a > 0.5 ? kd.g : 1.0; }
// Mobil yang dikemudikan: tanaman di bawah badan mobil dan 0,6 m di sekitarnya rebah (z = 0), sampai 1,6 m condong menjauh (xy).
global uniform vec4 st_mobil; global uniform vec3 st_mobil_b;
vec3 sibak(vec2 P) {
	if (st_mobil_b.z < 0.5) return vec3(0.0, 0.0, 1.0);
	vec2 q = P - st_mobil.xy; q.x -= KEL * floor(q.x / KEL + 0.5);
	float al = dot(q, st_mobil.zw); float lt = q.x * st_mobil.w - q.y * st_mobil.z;
	vec2 l = max(vec2(abs(al) - st_mobil_b.x, abs(lt) - st_mobil_b.y), vec2(0.0)); float d = length(l);
	if (d < 0.6) return vec3(0.0); if (d > 1.6) return vec3(0.0, 0.0, 1.0);
	vec2 k = vec2(sign(al) * l.x, sign(lt) * l.y) / d;
	return vec3((st_mobil.zw * k.x + vec2(st_mobil.w, -st_mobil.z) * k.y) * (1.6 - d) * 0.9, 1.0);
}
