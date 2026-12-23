shader_type spatial;
render_mode blend_mix, depth_draw_opaque;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Permukaan air kolam: riak dari sembilan titik jatuh air (sudah bergeser ke +s karena putaran stasiun) dan angin kecil.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia; varying vec2 v_p; varying float v_buka;
void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_p = VERTEX.xz; }
vec2 riak(vec2 p, vec2 c, float a) { vec2 d = p - c; float r = max(length(d), 0.03); float f = cos(r * 34.0 - TIME * 13.0) * 0.6 + cos(r * 21.0 - TIME * 9.0 + 1.3) * 0.5; return d / r * f * a * exp(-r * 1.15) * smoothstep(0.0, 0.15, r); }
void fragment() {
	vec2 g = riak(v_p, vec2(1.42, 0.0), 0.16); float buih = exp(-pow(length(v_p - vec2(1.42, 0.0)) / 0.42, 2.0));
	for (int i = 0; i < 8; i++) { float a = float(i) * 0.7853982; vec2 c = vec2(2.6 * sin(a) + 0.30, 2.6 * cos(a)); g += riak(v_p, c, 0.11); buih += 0.8 * exp(-pow(length(v_p - c) / 0.22, 2.0)); }
	vec2 w = texture(derau, v_p * 0.35 + TIME * vec2(0.021, 0.013)).rg + texture(derau, v_p * 0.9 - TIME * vec2(0.03, 0.02)).gb - 1.0; g += w * 0.16;
	vec3 up = atas_di(v_dunia); vec3 T = vec3(up.y, -up.x, 0.0); vec3 n = normalize(up + T * g.x + vec3(0.0, 0.0, 1.0) * g.y); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float jarak = length(CAMERA_POSITION_WORLD - v_dunia);
	float F = 0.02 + 0.98 * pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 5.0); vec3 cahaya = st_garis * 0.7 + st_ambien; vec3 r = reflect(-V, n);
	float bh = clamp(buih * (0.55 + 0.9 * texture(derau, v_p * 2.3 + TIME * 0.11).b) - 0.18, 0.0, 1.0);
	ALBEDO = mix(vec3(0.012, 0.035, 0.038), vec3(0.62, 0.66, 0.67), bh); ROUGHNESS = mix(0.06, 0.6, bh); SPECULAR = 0.5; EMISSION = pantulan(v_dunia, r, 0.03) * F * (1.0 - bh) + vec3(1.0, 0.85, 0.6) * st_malam * 0.10 * exp(-abs(length(v_p) - 2.3) * 1.6);
	ALPHA = mix(0.42 + 0.5 * F, 0.92, bh); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_buka = 1.0;
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n), 1.0); RADIANCE = vec4(0.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_kota.gdshaderinc"
