shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
#include "kawasan.gdshaderinc"
#include "hujan.gdshaderinc"
// Hujan di sekitar kamera, dua lapis: garis tunggal yang rapat dalam kotak 24 x 24 x 16 m, dan berkas berisi belasan garis halus sampai 60 m.
// Garis tidak pernah lebih tipis dari satu titik layar: di skala gambar rendah garis 1 cm dulu hilang sama sekali. INSTANCE_CUSTOM = benih acak.
uniform float angin = 2.0;
varying float v_a; varying flat vec3 v_c; varying flat float v_berkas; varying flat float v_benih;

void vertex() {
	vec4 b = INSTANCE_CUSTOM; bool jauh = fract(b.x * 91.7 + b.z * 37.3) > 0.78; float W = jauh ? 124.0 : 24.0; float T = jauh ? 46.0 : 16.0; vec3 mt = INV_VIEW_MATRIX[3].xyz;
	float vt = 7.0 * (0.85 + 0.3 * b.w); vec2 v2 = vec2(-0.99, angin * 0.4);                      // Coriolis melawan putaran, angin sepanjang sumbu
	vec2 m = vec2(atan(mt.y, mt.x) * R_ST, mt.z + 4000.0); float hm = R_ST - length(mt.xy);
	vec2 P = m + mod(b.xy * W + v2 * TIME - m + W * 0.5, W) - W * 0.5; float h = max(hm - (jauh ? 12.0 : 5.0), 0.0) + mod(b.z * T - vt * TIME, T) + 0.02;
	float a = P.x / R_ST; vec3 up = vec3(-cos(a), -sin(a), 0.0); vec3 ts = vec3(-sin(a), cos(a), 0.0); vec3 o = vec3((R_ST - h) * cos(a), (R_ST - h) * sin(a), P.y - 4000.0);
	vec3 vel = ts * v2.x + vec3(0.0, 0.0, v2.y) - up * vt; vec3 ax = normalize(vel); vec3 e = mt - o; vec3 sd = normalize(cross(ax, e) + 1e-6); float d = length(e); float r = length(P - m);
	float titik = 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float lebar = 0.007; float pjg = vt * 0.075; float al = hujan_di(P);
	if (jauh) { lebar = 2.6; pjg = 6.5; al *= 0.62 * smoothstep(12.0, 20.0, d) * (1.0 - smoothstep(40.0, 61.0, r)); }
	else { float px = max(lebar, titik * 1.35); al *= 0.72 * mix(1.0, lebar / px, 0.45) * smoothstep(0.7, 2.2, d) * (1.0 - smoothstep(8.0, 12.0, r)); lebar = px; }
	if (al > 0.002 && bawah_atap(P, h)) al = 0.0;
	v_a = al; if (al < 0.002) o = vec3(0.0); v_berkas = jauh ? 1.0 : 0.0; v_benih = b.w * 97.0; v_c = min(terang_air(P, h, d), vec3(1.4));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o - ax * (VERTEX.y * pjg) + sd * VERTEX.x * lebar, 1.0);
}

void fragment() {
	float a = 1.0 - abs(UV.x * 2.0 - 1.0);
	if (v_berkas > 0.5) {                                     // belasan garis per berkas; tiap garis punya letak, panjang, dan awalnya sendiri
		float n = 15.0; float x = UV.x * n; float i = floor(x); float h1 = fract(sin(i * 12.99 + v_benih) * 43758.5); float h2 = fract(h1 * 57.31); float pw = max(fwidth(x), 0.05);
		float g = 1.0 - smoothstep(0.0, max(pw * 0.8, 0.07), abs(fract(x) - 0.25 - 0.5 * h1)); float y = fract(UV.y * 2.0 + h2); float pj = 0.20 + 0.16 * h1;
		a = g * min(1.0, 0.07 / pw + 0.35) * smoothstep(0.0, 0.05, y) * (1.0 - smoothstep(pj - 0.05, pj, y)) * smoothstep(0.0, 0.1, UV.y) * (1.0 - smoothstep(0.9, 1.0, UV.y));
	} else a *= smoothstep(0.0, 0.25, UV.y) * (1.0 - smoothstep(0.75, 1.0, UV.y));
	ALBEDO = v_c; ALPHA = v_a * a;
}
