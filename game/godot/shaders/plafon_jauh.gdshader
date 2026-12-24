shader_type spatial;
render_mode cull_disabled, shadows_disabled;
#include "stasiun.gdshaderinc"
// Plafon bilah terminal dari jauh: bilah tiap 0,4 m setinggi 0,34 m diganti tutupan rata-ratanya menurut sudut pandang, supaya tidak berpola titik. UV = (x, z) meter dari pusat aula.
uniform vec3 langit2 = vec3(0.5);
varying vec3 v_dunia;
void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 up = atas_di(v_dunia); vec3 T = vec3(up.y, -up.x, 0.0); vec3 V = normalize(v_dunia - CAMERA_POSITION_WORLD); float tx = abs(dot(V, T)) / max(abs(dot(V, up)), 0.02);
	float fw = fwidth(UV.x); float f = abs(fract(UV.x / 0.4 + 0.5) - 0.5) * 0.4; float bilah = 1.0 - smoothstep(0.0275 - fw * 0.5, 0.0275 + fw * 0.5 + 1e-4, f); bilah = mix(bilah, 0.1375, smoothstep(0.12, 0.4, fw));
	float tutup = clamp(0.1375 + 0.85 * tx, 0.0, 1.0); vec3 kayu = vec3(0.42, 0.27, 0.15) * 1.05; vec3 c = mix(vec3(0.020), kayu * mix(0.55, 1.0, bilah), max(bilah, tutup));
	float lx = abs(fract((UV.x - 2.0) / 8.0 + 0.5) - 0.5) * 8.0; float w = 0.20 + fw * 0.5; float lampu = (1.0 - smoothstep(w - fw, w, lx)) * 0.20 / w; float bingkai = 1.0 - smoothstep(0.31, 0.31 + fw, lx);
	c = mix(c, vec3(0.035), bingkai); ALBEDO = c; ROUGHNESS = 0.7; SPECULAR = 0.2; EMISSION = vec3(1.9, 1.75, 1.56) * lampu; float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	IRRADIANCE = vec4(langit2 * 1.05 + cahaya_rata(v_dunia, -up) * 0.4, 1.0); RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
void light() { }
