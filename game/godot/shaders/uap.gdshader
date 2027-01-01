shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
#include "stasiun.gdshaderinc"
#include "kawasan.gdshaderinc"
// Uap dari kisi jalan di kawasan cyberpunk: tiga lembar tegak per kepulan yang selalu menghadap kamera, digerus derau yang naik (scripts/kawasan.gd).
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia; varying float v_a; varying float v_jr;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 up = atas_di(o); vec3 k = normalize(CAMERA_POSITION_WORLD - o); vec3 kn = normalize(cross(up, k)); float hs = fract(sin(dot(floor(o.xz), vec2(12.9898, 78.233))) * 43758.5);
	float h = UV.y; float lebar = mix(0.35, 1.9, pow(h, 0.7)); vec3 goyang = kn * (sin(TIME * 0.5 + hs * 9.0 + h * 2.0) * 0.5 * h);
	v_dunia = o + kn * (UV.x - 0.5) * lebar * 1.5 + up * h * 3.8 + goyang; v_a = hs; v_jr = length(v_dunia - CAMERA_POSITION_WORLD);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(v_dunia, 1.0)).xyz;
}
void fragment() {
	float d = texture(derau, vec2(UV.x * 0.32 + v_a, UV.y * 0.55 - TIME * 0.11)).g * 0.6 + texture(derau, vec2(UV.x * 0.8 - v_a, UV.y * 1.3 - TIME * 0.23)).b * 0.4;
	float x = abs(UV.x - 0.5) * 2.0; float a = smoothstep(0.30, 0.85, d) * pow(max(1.0 - x * x, 0.0), 2.2) * smoothstep(0.0, 0.22, UV.y) * pow(clamp(1.0 - UV.y, 0.0, 1.0), 1.3);
	vec3 c = (st_ambien * 0.9 + st_garis * 0.18) * 0.8 + neon_kw3(v_dunia) * 0.40 + vec3(0.012);
	ALBEDO = c; ALPHA = a * 0.50 * smoothstep(0.8, 3.0, v_jr) * (1.0 - smoothstep(55.0, 75.0, v_jr)); FOG = vec4(0.0);
}
