shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Kaca besar bening berlapis: sedikit hijau, pantulan daratan seberang dan langit lewat Fresnel, sedikit bergelombang per panel. UV = letak di panel (0..1), UV2 = nomor panel.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
#include "pantulan_jalan.gdshaderinc"
uniform float ruang = 1.0;                  // terang ruang di baliknya, memudarkan pantulan
varying vec3 v_dunia; varying flat vec2 v_no;
void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_no = UV2; }
void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD + mat3(INV_VIEW_MATRIX) * EYE_OFFSET - v_dunia); if (dot(n, V) < 0.0) n = -n;
	vec2 g = fract(sin(vec2(dot(v_no, vec2(12.9, 78.2)), dot(v_no, vec2(39.3, 11.1)))) * 43758.5) - 0.5; vec3 up = atas_di(v_dunia); vec3 d = texture(derau, UV * 0.4 + v_no * 0.31).rgb - 0.5;
	vec3 nr = normalize(n + up * (g.x * 0.010 + d.x * 0.012) + cross(up, n) * (g.y * 0.010 + d.y * 0.012)); float c = clamp(dot(n, V), 0.0, 1.0); float F = 0.075 + 0.925 * pow(1.0 - c, 5.0);
	vec3 r = reflect(-V, nr); vec3 e = min(cermin_kaca(v_dunia, n, CAMERA_POSITION_WORLD, nr - n, pantulan_jalan(v_dunia, r, 0.02, 2.0)), vec3(2.0)); float debu = smoothstep(0.55, 0.9, texture(derau, UV * 1.7 + v_no * 0.11).g) * 0.010 + 0.05 * (1.0 - smoothstep(0.0, 0.03, UV.y)) * 0.3;
	float a = clamp(F + 0.035 + debu, 0.0, 1.0); vec3 tint = vec3(0.010, 0.020, 0.017) * (st_garis + st_ambien) + vec3(0.25) * debu * (st_garis + st_ambien);
	ALBEDO = (e * F + tint) / a; ALPHA = a; FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)) * a);
}
