shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Lapangan baseball: denah dari gambar versi web (0,14 m per piksel), tepinya ditajamkan, tanah liat berbutir dengan bekas garu dan jejak sepatu,
// rumput terpangkas berhelai. Helai rumput sungguhan di dekat pemain datang dari rumput.gdshader yang membaca denah yang sama.
uniform sampler2D gambar : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX); }

void fragment() {
	vec2 P = UV * vec2(150.0, 180.0); vec3 t = texture(gambar, UV).rgb; float jarak = length(v_dunia - CAMERA_POSITION_WORLD); float dkt = 1.0 - smoothstep(12.0, 70.0, jarak);
	vec3 a = texture(derau, P / 7.3).rgb, b = texture(derau, P / 1.9).rgb, c = texture(derau, P / 0.42).rgb, e = texture(derau, P / 0.13).rgb;
	float g_ = (b.r - 0.5) * 0.35 + (c.g - 0.5) * 0.30 * dkt; float w = mix(0.45, 0.10, dkt);
	float liat = smoothstep(1.05 - w, 1.05 + w, t.r / max(t.g, 0.01) + g_ * 0.8);
	float kapur = smoothstep(0.50 - w * 0.3, 0.50 + w * 0.3, min(t.r, min(t.g, t.b)) + (c.b - 0.5) * 0.20 * dkt);
	vec3 rmp = t.g > t.r ? t : vec3(0.075, 0.235, 0.036); rmp = mix(rmp, vec3(dot(rmp, vec3(0.3, 0.6, 0.1))) * vec3(0.95, 1.12, 0.42), 0.45);      // hijau web terlalu jenuh untuk rumput terpangkas rmp *= mix(vec3(1.0), vec3(0.45 + 1.10 * c.r) * (0.62 + 0.76 * e.g) * (0.85 + 0.3 * b.b), dkt) * vec3(0.92 + 0.25 * a.g, 1.0, 0.8);
	vec3 lt = mix(vec3(0.36, 0.175, 0.085), vec3(0.45, 0.245, 0.13), a.r) * (0.80 + 0.4 * b.g) * mix(1.0, 0.72 + 0.56 * e.r, dkt); float lum = dot(t, vec3(0.3, 0.6, 0.1)) / 0.26; lt *= clamp(mix(1.0, lum, liat), 0.6, 1.25);
	float gr = 1.0 - smoothstep(6.0, 22.0, jarak); float garu = sin((P.x + 0.6 * a.b) * 52.0) * gr; vec2 sl = floor(P / 0.62); vec2 fj = fract(P / 0.62) - 0.5 - (vec2(texture(derau, sl / 61.0).r, texture(derau, sl / 47.0).g) - 0.5) * 0.5;
	float jj = step(0.60, texture(derau, sl / 37.0).b) * smoothstep(0.24, 0.17, length(fj * vec2(1.0, 0.45) / 0.6)) * gr;         // jejak sepatu
	lt *= 1.0 + 0.07 * garu - 0.20 * jj; vec3 col = mix(rmp, lt, liat); col = mix(col, vec3(0.72, 0.70, 0.66) * (0.85 + 0.25 * c.r), kapur);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 up = atas_di(v_dunia); if (dot(n, up) < 0.0) n = -n; vec3 T = vec3(up.y, -up.x, 0.0);
	n = normalize(n + (T * (c.r - 0.5 + (e.b - 0.5) * 0.7 + 0.16 * cos((P.x + 0.6 * a.b) * 52.0) * gr * liat) + vec3(0.0, 0.0, 1.0) * (c.b - 0.5 + (e.r - 0.5) * 0.7)) * dkt * 0.55);
	ALBEDO = col; ROUGHNESS = 0.95; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n), 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
