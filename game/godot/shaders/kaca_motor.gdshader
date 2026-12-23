shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, unshaded, shadows_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Tameng angin dan kaca jam: bening sedikit berasap, pantulan mengikuti stasiun.
uniform vec3 pusat = vec3(0.0);
varying vec3 v_dunia; varying float v_y;
void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_y = VERTEX.y + pusat.y; }
void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float c = clamp(dot(n, V), 0.0, 1.0); float F = 0.04 + 0.96 * pow(1.0 - c, 5.0);
	vec3 e = min(pantulan(v_dunia, reflect(-V, n), 0.02), vec3(1.3)) * F * 0.75; float a = clamp(F + (1.0 - F) * 0.035, 0.0, 1.0); ALBEDO = (e + vec3(0.005, 0.0055, 0.0055) * (st_garis + st_ambien)) / max(a, 0.02) * 1.0; ALPHA = a; FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)));
}
