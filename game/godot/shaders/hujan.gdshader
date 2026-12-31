shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
#include "kawasan.gdshaderinc"
// Garis hujan di kotak 70 x 70 x 45 m di sekitar kamera; hanya di bawah awan tebal. INSTANCE_CUSTOM = benih acak.
global uniform sampler2D st_awan : filter_linear, repeat_enable;
uniform float kekuatan = 0.0; uniform float angin = 2.0;
varying float v_a; varying flat vec3 v_c;                                                   // v_c = cahaya papan neon yang menerangi butir hujan

void vertex() {
	const float W = 70.0; const float T = 45.0; vec4 b = INSTANCE_CUSTOM; vec3 mt = INV_VIEW_MATRIX[3].xyz;
	float vt = 7.0 * (0.85 + 0.3 * b.w); vec2 v2 = vec2(-0.99, angin * 0.4);                      // Coriolis melawan putaran, angin sepanjang sumbu
	vec2 m = vec2(atan(mt.y, mt.x) * R_ST, mt.z + 4000.0); float hm = R_ST - length(mt.xy);
	vec2 P = m + mod(b.xy * W + v2 * TIME - m + W * 0.5, W) - W * 0.5; float h = max(hm - 12.0, 0.0) + mod(b.z * T - vt * TIME, T) + 0.05;
	float a = P.x / R_ST; vec3 up = vec3(-cos(a), -sin(a), 0.0); vec3 ts = vec3(-sin(a), cos(a), 0.0); vec3 o = vec3((R_ST - h) * cos(a), (R_ST - h) * sin(a), P.y - 4000.0);
	vec3 vel = ts * v2.x + vec3(0.0, 0.0, v2.y) - up * vt; vec3 ax = normalize(vel); vec3 e = mt - o; vec3 sd = normalize(cross(ax, e) + 1e-6);
	float aw = smoothstep(0.02, 0.12, textureLod(st_awan, vec2(P.x / KEL, 1.0 - P.y / 8000.0), 0.0).r); float d = length(e);
	v_a = 0.34 * kekuatan * aw * smoothstep(1.2, 5.0, d) * (1.0 - smoothstep(20.0, 34.0, length(P - m))); if (v_a < 0.002) o = vec3(0.0);
	v_c = d < 40.0 ? neon_kw(P, h * 0.5) * 0.45 : vec3(0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o + ax * (VERTEX.y * vt * 0.045) + sd * VERTEX.x * 0.010, 1.0);
}

void fragment() { ALBEDO = min(st_kabut * 1.35 + 0.02 + v_c, vec3(1.0)); ALPHA = v_a * (1.0 - abs(UV.x * 2.0 - 1.0)); }
