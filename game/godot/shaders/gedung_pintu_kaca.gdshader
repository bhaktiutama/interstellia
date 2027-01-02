shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never;
#include "gedung_isi.gdshaderinc"
void vertex() { v_lampu = CUSTOM0.rgb * CUSTOM0.rgb * 4.0; v_g = VERTEX; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 n = normalize(cross(dFdx(v_g), dFdy(v_g))); vec3 V = normalize(transpose(mat3(MODEL_MATRIX)) * (CAMERA_POSITION_WORLD - v_dunia));
	float F = 0.06 + 0.94 * pow(1.0 - clamp(abs(dot(n, V)), 0.0, 1.0), 5.0); ALBEDO = st_kabut * 0.9 + st_ambien * 0.25; ALPHA = clamp(F * 0.9, 0.0, 0.8);
}
