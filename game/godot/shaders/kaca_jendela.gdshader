shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never, unshaded;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Kaca jendela tua: sedikit bergelombang, memantulkan daratan stasiun, berdebu di tepi bawah. UV = letak di dalam kaca + nomor acak.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
#include "pantulan_jalan.gdshaderinc"
varying vec3 v_dunia; varying vec3 v_n;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }

void fragment() {
	vec2 st = fract(UV); vec2 id = floor(UV);
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 n = normalize(v_n); bool luar = dot(n, V) > 0.0;
	vec2 g = texture(derau, id * 0.137 + st * 0.05).rg - 0.5; vec2 g2 = texture(derau, id * 0.071 + st * vec2(0.02, 0.11)).gr - 0.5;
	n = normalize(n + (vec3(g.x, g.y, g2.x) * 0.020 + vec3(g2.y, g2.x, g.y) * 0.014) + (fract(sin(id.x * 12.9 + id.y * 78.2) * 437.5) - 0.5) * 0.010 * vec3(0.0, 0.0, 1.0));
	if (!luar) n = -n;
	float c = clamp(dot(n, V), 0.0, 1.0); float F = 0.075 + 0.925 * pow(1.0 - c, 5.0);
	vec3 r = pantulan_jalan(v_dunia, reflect(-V, n), 0.03, 1.5);
	float debu = (0.05 + 0.16 * smoothstep(0.35, 0.0, st.y) + 0.10 * smoothstep(0.12, 0.0, min(st.x, 1.0 - st.x))) * (0.5 + texture(derau, st * 0.4 + id * 0.3).g);
	vec3 w = vec3(0.30, 0.28, 0.24) * (st_garis * 0.55 + st_ambien) * debu;
	float al = clamp(F * (luar ? 1.0 : 0.5) + debu, 0.0, 1.0);
	ALBEDO = (r * F * (luar ? 1.0 : 0.35) + w) / max(al, 1e-3); ALPHA = al;
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
