shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec4 v_w;
varying vec3 v_dunia;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_w = COLOR;
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	ALBEDO = v_w.rgb * (1.0 - v_w.a);
	EMISSION = v_w.rgb * v_w.a;
	ROUGHNESS = UV.x; METALLIC = UV.y;
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	// benda polos dari peta: butiran cat, kusam di tempat rendah, dan bintik kasar supaya tidak rata seperti plastik
	float dk = 1.0 - smoothstep(20.0, 90.0, jarak); if (dk > 0.0) {
		vec3 up = atas_di(v_dunia); vec3 T = vec3(up.y, -up.x, 0.0); vec3 q = vec3(atan(v_dunia.y, v_dunia.x) * R_ST, R_ST - length(v_dunia.xy), v_dunia.z); vec3 m = vec3(abs(dot(nd, T)), abs(dot(nd, up)), abs(nd.z));
		vec2 uv = m.y >= m.x && m.y >= m.z ? q.xz : m.x >= m.z ? q.zy : q.xy; vec3 a = texture(derau, uv / 3.1).rgb, b = texture(derau, uv / 0.63).rgb, c = texture(derau, uv / 0.11).rgb;
		float kt = 0.62 * a.r + 0.38 * b.g; ALBEDO *= mix(1.0, (0.78 + 0.44 * kt) * (0.93 + 0.14 * c.r), dk); ROUGHNESS = clamp(ROUGHNESS + dk * ((kt - 0.5) * 0.45 + (c.g - 0.5) * 0.12), 0.05, 1.0);
	}
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
