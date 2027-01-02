shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
#include "kawasan.gdshaderinc"
#include "hujan.gdshaderinc"
// Percik butir hujan di tanah sekitar pemain (radius 13 m): mahkota kecil yang mekar lalu hilang dalam seperlima detik, setiap kali di tempat baru.
uniform vec3 pusat = vec3(0.0); uniform vec2 miring = vec2(0.0);      // bidang tanah di sekitar pemain (hujan.gd)
varying float v_a; varying flat vec3 v_c; varying flat float v_u; varying flat float v_benih;

void vertex() {
	vec4 b = INSTANCE_CUSTOM; const float W = 26.0; vec3 mt = INV_VIEW_MATRIX[3].xyz; vec2 m = vec2(atan(mt.y, mt.x) * R_ST, mt.z + 4000.0);
	float t = TIME * (4.2 + 1.6 * b.w) + b.w * 31.0; float n = floor(t); float u = fract(t); vec2 rn = fract(b.xy + vec2(0.754878, 0.569840) * n);
	vec2 P = m + mod(rn * W - m + W * 0.5, W) - W * 0.5; vec2 dP = vec2(bungkus(P.x - pusat.x), P.y - pusat.y); float h = pusat.z + dot(dP, miring) + 0.015;
	float a = P.x / R_ST; vec3 up = vec3(-cos(a), -sin(a), 0.0); vec3 o = vec3((R_ST - h) * cos(a), (R_ST - h) * sin(a), P.y - 4000.0); vec3 e = mt - o; float d = length(e); vec3 sd = normalize(cross(up, e));
	float al = hujan_di(P) * 0.75 * (1.0 - u) * smoothstep(0.6, 1.5, d) * (1.0 - smoothstep(8.0, 13.0, length(P - m))); if (al > 0.002 && bawah_atap(P, h)) al = 0.0;
	v_a = al; if (al < 0.002) o = vec3(0.0); v_u = u; v_benih = b.w * 57.0 + mod(n, 97.0); v_c = min(terang_air(P, h, d), vec3(1.4)); float uk = 0.075 + 0.05 * b.z;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o + up * VERTEX.y * uk + sd * VERTEX.x * uk * 1.7, 1.0);
}

void fragment() {
	vec2 q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y); float tg = sin(v_u * 3.1416) * 0.8 + 0.10; float l = 0.30 + 0.60 * v_u; float x = q.x / l; float kol = floor((x + 1.0) * 4.5); float acak = fract(sin(kol * 12.9 + v_benih) * 43758.5);
	float tinggi = tg * (0.35 + 0.65 * acak) * (0.55 + 0.45 * x * x); float lancip = 1.0 - abs(fract((x + 1.0) * 4.5) * 2.0 - 1.0) * smoothstep(0.1, 1.0, q.y / max(tinggi, 0.01));      // mahkota: lidah air runcing yang tingginya berbeda
	float a = step(abs(x), 1.0) * (1.0 - smoothstep(tinggi * 0.6, tinggi, q.y)) * lancip * 0.8; a = max(a, 1.0 - smoothstep(0.03, 0.07, length(vec2((q.x - (acak - 0.5) * 0.02) * 1.7, q.y - tg * 1.1))));
	ALBEDO = v_c; ALPHA = v_a * a * 0.8;
}
