shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
uniform sampler2D gambar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool tembus = false;
uniform bool satu_muka = false;              // papan yang hanya terbaca dari depan
varying vec4 v_w;
varying vec3 v_dunia;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_w = COLOR;
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	vec4 t = texture(gambar, UV);
	if (t.a < 0.4 || (satu_muka && !FRONT_FACING)) discard;
	ALBEDO = t.rgb * v_w.rgb * (1.0 - v_w.a);
	EMISSION = t.rgb * v_w.rgb * v_w.a;
	ROUGHNESS = 0.8;
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
