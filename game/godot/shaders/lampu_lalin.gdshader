shader_type spatial;
render_mode unshaded, cull_back;
#include "stasiun.gdshaderinc"
// Muka lampu lalu lintas: merah, kuning, hijau bergantian menurut simpang (k, m) dan sumbu jalannya, rumus sama dengan lalu_lintas.gd.
global uniform float st_lampu;
varying float v_y; varying vec3 v_dunia; varying vec2 v_u; varying flat int v_n;
void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; int no = VERTEX.y > 5.35 ? 2 : (VERTEX.y > 5.05 ? 1 : 0); v_u = vec2(VERTEX.x, VERTEX.y - (4.9 + 0.3 * float(no))) / 0.1;
	float s = atan(MODEL_MATRIX[3].y, MODEL_MATRIX[3].x) * R_ST; float za = MODEL_MATRIX[3].z + 4000.0; float art = KEL / 26.0; s = s < 0.0 ? s + KEL : s; float k = floor(s / art + 0.5); float m = floor(za / 250.0 + 0.5);
	bool melingkar = (s - k * art) * (za - m * 250.0) < 0.0; float p = mod(st_lampu - m * 18.5 - k * 17.9, 60.0); if (melingkar) p = mod(p + 30.0, 60.0);
	int hidup = p < 26.0 ? 0 : (p < 29.0 ? 1 : 2); v_n = no; v_y = no == hidup ? 1.0 : 0.0;
}
void fragment() {
	float r = length(v_u); if (r > 1.0) discard; vec3 w = v_n == 2 ? vec3(1.0, 0.045, 0.03) : (v_n == 1 ? vec3(1.0, 0.52, 0.04) : vec3(0.05, 0.95, 0.42));
	vec2 g = fract(v_u * 4.5) - 0.5; float led = 1.0 - smoothstep(0.28, 0.46, length(g)); float dekat = 1.0 - smoothstep(8.0, 30.0, length(CAMERA_POSITION_WORLD - v_dunia)); led = mix(0.75, led, dekat);
	ALBEDO = w * mix(0.035, 1.8 + 2.6 * st_malam, v_y * (1.0 - 0.45 * r * r)) * mix(0.35, 1.2, led); FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)));
}
