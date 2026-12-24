shader_type spatial;
#include "stasiun.gdshaderinc"
// Bola bisbol: kulit putih agak kotor dan jahitan merah (COLOR.r = jahitan).
varying vec3 v_dunia;
varying vec3 v_l;
void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_l = VERTEX; }
void fragment() {
	float j = COLOR.r; vec3 p = v_l * 900.0; float d = fract(sin(dot(floor(p), vec3(12.9, 78.2, 37.7))) * 43758.5);
	ALBEDO = mix(vec3(0.72, 0.68, 0.60) * (0.9 + 0.12 * d) * mix(1.0, 0.72, smoothstep(0.2, 0.9, sin(v_l.x * 90.0) * sin(v_l.y * 70.0) + 0.3)), vec3(0.45, 0.03, 0.03), j); ROUGHNESS = 0.6; SPECULAR = 0.4;
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0); RADIANCE = vec4(st_seberang, 1.0); FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
#include "cahaya_garis.gdshaderinc"
