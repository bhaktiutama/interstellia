shader_type spatial;
render_mode unshaded, cull_back;
// Dinding dalam gedung yang disusun saat bermain: sisi tanpa kaca, dan dinding berjendela di lantai atas.
#include "gedung_isi.gdshaderinc"
void vertex() {
	v_lampu = CUSTOM0.rgb * CUSTOM0.rgb * 4.0; v_g = vec3(VERTEX.x, VERTEX.y, -VERTEX.z); float s = dot(v_g.xz - vec2(0.0, ukuran.y * 0.5), lengkung.xy); VERTEX.y += s * s * lengkung.z;
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(v_g), dFdy(v_g))); vec3 siang = (st_garis * 0.55 + st_ambien) * 0.6;
	float luar = step(v_g.z, -0.005) + step(ukuran.y + 0.005, v_g.z) + step(ukuran.x + 0.005, abs(v_g.x));
	vec3 c = texture(lembar, UV).rgb * v_lampu * (warna_lampu * mix(0.62, 0.92, st_malam) + siang_di(v_g, n, siang) * 0.9 + siang * 0.9 * min(luar, 1.0));
	c *= 1.0 + 1.1 / (1.0 + 45.0 * dot(c, vec3(0.3, 0.55, 0.15)));
	ALBEDO = c; FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
