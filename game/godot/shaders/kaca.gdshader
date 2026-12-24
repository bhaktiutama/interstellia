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
	float fr = pow(clamp(1.0 - abs(dot(NORMAL, VIEW)), 0.0, 1.0), 4.0);
	ALPHA = mix(clamp(v_w.a + 0.5 * fr, 0.0, 0.9), 0.97, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
	if (UV.y > 0.9) {                                       // end cap: udara stasiun membuat kacanya kebiruan, tepi hangat oleh cincin lampu
		float jr = length(v_dunia.xy); float u = 1.0 - exp(-length(v_dunia - CAMERA_POSITION_WORLD) * st_kabut_k * 2.3); EMISSION = (st_garis + st_ambien) * vec3(0.055, 0.066, 0.105) * u + vec3(1.0, 0.62, 0.30) * st_cap * (0.55 * exp(-(1000.0 - jr) / 55.0) + 0.20 * exp(-abs(jr - 700.0) / 70.0)); ALBEDO = vec3(0.02); ALPHA = clamp(0.10 + 0.55 * u + 0.25 * fr, 0.0, 0.85);
	}
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
