shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never;
#include "stasiun.gdshaderinc"
varying vec4 v_w;
varying vec3 v_dunia;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_w = COLOR;
}

void fragment() {
	ALBEDO = v_w.rgb; ROUGHNESS = 0.05; SPECULAR = UV.y > 0.9 ? 0.0 : 0.5;
	float fr = pow(1.0 - abs(dot(NORMAL, VIEW)), 4.0);
	ALPHA = mix(clamp(v_w.a + 0.5 * fr, 0.0, 0.9), 0.97, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
