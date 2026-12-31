// Medan kawasan New York dan cahaya neonnya (scripts/kawasan.gd, docs/app/kawasan-new-york.md). Butuh stasiun.gdshaderinc.
#ifndef KAWASAN_INC
#define KAWASAN_INC
global uniform sampler2D st_neon : source_color, filter_linear, repeat_disable;      // cahaya papan di jalan (game/ekspor/kawasan_neon.py): paruh kiri cyberpunk, kanan modern future
const vec2 KW_PUSAT[2] = {vec2(-121.0, 375.0), vec2(362.0, 375.0)};
const float KW_PETA = 200.0;          // setengah sisi peta cahaya (m)

// Kadar kawasan j di P = (s, za): 1 di tengah, 0 di luar. Sama dengan Kawasan.kadar() di GDScript.
float kadar_kw(int j, vec2 P) {
	vec2 d = vec2(bungkus(P.x - KW_PUSAT[j].x), P.y - KW_PUSAT[j].y); if (abs(d.x) > 226.0 || abs(d.y) > 226.0) return 0.0;
	float s = d.x + KW_PUSAT[j].x; vec2 a = abs(d) / vec2(1.06, 1.0); float r = pow(a.x * a.x * a.x + a.y * a.y * a.y + 1e-3, 1.0 / 3.0);
	r += 11.0 * sin(s * 0.047 + 1.7 * float(j)) * sin(P.y * 0.041 + 0.6) + 6.0 * sin(s * 0.093 - P.y * 0.071 + 2.0 * float(j));
	return 1.0 - smoothstep(j == 0 ? 84.0 : 78.0, j == 0 ? 161.0 : 192.0, r);
}
// Genangan tetap di jalan cyberpunk (tetesan penyejuk udara dan uap): lebar, bertepi landai, mengikuti cekungan besar.
float genang_kw(sampler2D dr, vec2 P) { float c = textureLod(dr, P / 43.0 + 0.17, 3.0).g * 0.70 + textureLod(dr, P / 15.0, 3.5).r * 0.30; c = 0.5 + (c - 0.5) * 1.10; return smoothstep(0.575, 0.735, c); }
// Cahaya papan dan layar yang jatuh di titik P pada tinggi h; siang hanya sedikit terlihat di bawah bayangan gedung.
vec3 neon_kw(vec2 P, float h) {
	if (st_malam < 0.01 || h > 34.0 && st_malam < 0.2 || abs(P.y - 375.0) > KW_PETA) return vec3(0.0);      // siang: cahaya papan tidak terlihat, jadi tidak dihitung
	float a = bungkus(P.x - KW_PUSAT[0].x); float b = bungkus(P.x - KW_PUSAT[1].x); vec2 u;
	if (abs(a) < KW_PETA) u = vec2(0.25 + 0.25 * a / KW_PETA, 0.0); else if (abs(b) < KW_PETA) u = vec2(0.75 + 0.25 * b / KW_PETA, 0.0); else return vec3(0.0);
	u.y = 0.5 + 0.5 * (P.y - 375.0) / KW_PETA;
	vec3 c = textureLod(st_neon, u, 0.0).rgb; return c * 2.2 * mix(0.03, 1.0, st_malam) * mix(1.0, 0.10, smoothstep(9.0, 34.0, h));
}
#ifdef TANPA_KAWASAN
vec3 neon_kw3(vec3 p) { return vec3(0.0); }
#else
vec3 neon_kw3(vec3 p) { if (st_malam < 0.01 || abs(p.z + 3625.0) > KW_PETA) return vec3(0.0); return neon_kw(vec2(atan(p.y, p.x) * R_ST, p.z + 4000.0), R_ST - length(p.xy)); }
#endif
#endif
