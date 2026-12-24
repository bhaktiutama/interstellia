shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Sarung tangan kerja (assets/vr/Sarung.glb): dipakai di headset dan di setang motor. orm = teduh, kasar.
uniform sampler2D dasar : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D lekuk : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : filter_linear_mipmap;
uniform vec3 rona = vec3(1.0);
uniform float kusam = 1.0;
varying vec3 v_dunia;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec4 o = texture(orm, UV); vec3 c = texture(dasar, UV).rgb; float ao = mix(1.0, o.r, 0.85);
	ALBEDO = mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, kusam) * rona; ROUGHNESS = clamp(o.g, 0.35, 1.0); SPECULAR = 0.35;
	NORMAL_MAP = texture(lekuk, UV).rgb; NORMAL_MAP_DEPTH = 1.0;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao, 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao, 1.0); AO_LIGHT_AFFECT = 0.6; AO = mix(ao, 1.0, 0.5);
	if (!FRONT_FACING) { ALBEDO = vec3(0.055, 0.052, 0.050); ROUGHNESS = 1.0; SPECULAR = 0.0; AO = 0.6; }           // bagian dalam manset
}

#include "cahaya_garis.gdshaderinc"
