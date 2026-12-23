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
vec4 kode_ladang(vec2 P) { return P.y > 3200.0 && P.y < 7850.0 ? textureLod(st_ladang, vec2(P.x / KEL, 1.0 - (P.y - 3200.0) / 4650.0), 0.0) : vec4(0.0); }
