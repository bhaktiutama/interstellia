shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
#include "stasiun.gdshaderinc"
// Semburan air mancur: tiap butir mengikuti lintasan di stasiun yang berputar (rumus versi web, copper6.md 2.13): di kerangka lantai, air jatuh bergeser ke +s.
// INSTANCE_CUSTOM = (nosel 0..8, fase, acak 1, acak 2). Mesh = lembar -0,5..0,5.
varying vec2 v_u; varying float v_a; varying vec3 v_d; varying float v_cepat;
const float G = 9.81; const float OM = 0.0990454;
void vertex() {
	int j = int(INSTANCE_CUSTOM.x + 0.5); float v0 = j == 0 ? 10.0 : 6.0; float ns = j == 0 ? 0.92 : 0.48; vec2 c = vec2(0.0); if (j > 0) { float a = float(j - 1) * 0.7853982; c = 2.6 * vec2(sin(a), cos(a)); }
	float Tj = (v0 + sqrt(v0 * v0 + 2.0 * G * (ns - 0.42))) / G; float u = fract(INSTANCE_CUSTOM.y + TIME / Tj); float t = u * Tj;
	float a1 = INSTANCE_CUSTOM.z * 6.28318; float r1 = sqrt(INSTANCE_CUSTOM.w); float sb = (0.010 + (j == 0 ? 0.25 : 0.14) * u * (0.4 + 0.6 * u)) * r1;
	vec3 p = vec3(c.x + OM * (v0 * t * t - G * t * t * t / 3.0) + cos(a1) * sb, ns + v0 * t - 0.5 * G * t * t, c.y + sin(a1) * sb); vec3 v = vec3(OM * (2.0 * v0 * t - G * t * t), v0 - G * t, 0.0);
	float uk = mix(0.022, 0.062, fract(INSTANCE_CUSTOM.w * 7.3)) * (j == 0 ? 1.25 : 0.9) * (0.75 + 0.5 * u); float pj = uk + 0.030 * length(v) * (1.0 - 0.45 * u);
	vec3 w = (MODEL_MATRIX * vec4(p, 1.0)).xyz; vec3 dv = normalize((MODEL_MATRIX * vec4(v, 0.0)).xyz + 1e-4); vec3 V = normalize(CAMERA_POSITION_WORLD - w); vec3 s = normalize(cross(dv, V));
	w += s * VERTEX.x * uk + dv * VERTEX.y * pj; v_u = VERTEX.xy * 2.0; v_d = w; v_a = (j == 0 ? 0.50 : 0.55) * smoothstep(0.0, 0.03, u) * (1.0 - 0.35 * u) * (1.0 - smoothstep(60.0, 220.0, length(CAMERA_POSITION_WORLD - w))) * smoothstep(0.4, 1.8, length(CAMERA_POSITION_WORLD - w)); v_cepat = INSTANCE_CUSTOM.z;
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(w, 1.0)); VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
}
void fragment() {
	float r = dot(v_u, v_u); float b = exp(-r * 2.6) - 0.07; if (b < 0.01) discard; float kilap = exp(-pow(length(v_u - vec2(-0.25, 0.3)) / 0.28, 2.0));
	vec3 up = atas_di(v_d); vec3 cahaya = st_garis * 0.75 + st_ambien * 1.2 + vec3(1.0, 0.80, 0.52) * st_malam * 0.35;
	ALBEDO = cahaya * (0.50 + 0.30 * v_cepat) * vec3(0.93, 0.98, 1.0) + st_garis * kilap * 1.1; ALPHA = clamp(b * v_a * 1.35, 0.0, 1.0); FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_d)));
}
