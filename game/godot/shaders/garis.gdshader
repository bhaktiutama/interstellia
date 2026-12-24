shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Garis cat lapangan sekolah di atas rumput dan tanah: aus berbercak. Diangkat sedikit menurut jarak karena tanah jauh memakai jala yang lebih kasar.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float d = length(v_dunia - CAMERA_POSITION_WORLD); v_dunia += atas_di(v_dunia) * min(d * 0.0016, 0.30); VERTEX = (inverse(MODEL_MATRIX) * vec4(v_dunia, 1.0)).xyz; }

void fragment() {
	vec2 P = vec2(mod(atan(v_dunia.y, v_dunia.x) * R_ST, KEL), v_dunia.z); vec3 a = texture(derau, P / 1.3).rgb, b = texture(derau, P / 0.21).rgb; float jarak = length(v_dunia - CAMERA_POSITION_WORLD); float dkt = 1.0 - smoothstep(8.0, 40.0, jarak);
	if (dkt > 0.0 && a.r * 0.6 + b.g * 0.4 < 0.40 * dkt) discard;
	vec3 up = atas_di(v_dunia); ALBEDO = vec3(0.60, 0.60, 0.55) * (0.72 + 0.4 * a.g); ROUGHNESS = 0.9; NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, up), 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_garis.gdshaderinc"
