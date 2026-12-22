shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
varying vec4 v_w;
varying vec3 v_dunia;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_w = COLOR;
}

void fragment() {
	ALBEDO = v_w.rgb * (1.0 - v_w.a);
	EMISSION = v_w.rgb * v_w.a;
	ROUGHNESS = UV.x; METALLIC = UV.y;
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
