shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never;
// Sekat kaca dan cincin proyeksi di dalam gedung.
#include "gedung_isi.gdshaderinc"
void vertex() {
	v_lampu = CUSTOM0.rgb * CUSTOM0.rgb * 4.0; v_k = CUSTOM1;
	vec2 sl; vec3 gg; VERTEX = tata_letak(VERTEX, CUSTOM1, INSTANCE_CUSTOM, sl, gg); v_sel = sl; v_g = gg; v_sk = INSTANCE_CUSTOM.xy; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(v_dunia), dFdy(v_dunia))); float F = pow(1.0 - abs(dot(n, normalize(CAMERA_POSITION_WORLD - v_dunia))), 4.0);
	vec3 siang = (st_garis * 0.55 + st_ambien) * 0.6;
	if (v_k.g > 0.02) { ALBEDO = v_lampu; ALPHA = 0.55 + 0.15 * sin(TIME * 2.0 + v_g.y * 40.0); }
	else { ALBEDO = warna_lampu * 0.5 + siang * 0.3; ALPHA = 0.05 + 0.45 * F; }
}
