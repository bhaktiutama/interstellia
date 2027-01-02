shader_type spatial;
render_mode unshaded, cull_back;
// Rangka dan daun pintu geser gedung: separuh kena cahaya jalan, separuh kena lampu lobi.
#include "gedung_isi.gdshaderinc"
void vertex() { v_lampu = CUSTOM0.rgb * CUSTOM0.rgb * 4.0; v_k = CUSTOM1; v_g = VERTEX; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 n = normalize(cross(dFdx(v_g), dFdy(v_g))); vec3 V = normalize(transpose(mat3(MODEL_MATRIX)) * (CAMERA_POSITION_WORLD - v_dunia)); if (dot(n, V) < 0.0) n = -n;
	vec3 luar = (st_garis * 0.75 + st_ambien) * (0.55 + 0.35 * n.y + 0.25 * n.z); vec3 dalam_ = warna_lampu * mix(0.55, 0.9, st_malam) * (0.6 - 0.35 * n.z);
	vec3 c = texture(lembar, UV).rgb * v_lampu * (v_k.g > 0.02 ? vec3(1.0) : mix(dalam_, luar, smoothstep(-0.25, 0.10, v_g.z + 0.15 * n.z)));
	float F = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 4.0); c += (st_kabut * 0.8 + 0.02) * F * 0.5 * step(v_k.g, 0.02);
	ALBEDO = c; FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
