shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled;
#include "stasiun.gdshaderinc"
// Hologram ngengat bulan di atas persimpangan kawasan cyberpunk (scripts/kawasan.gd): urat sayap dari garis cahaya, sayap mengepak pelan. UV = (0 pangkal .. 1 tepi, sepanjang tepi), UV2.x = sisi, UV2.y = 0 sayap atas, 1 bawah.
uniform vec3 warna_a : source_color = vec3(0.45, 1.0, 0.25);
uniform vec3 warna_b : source_color = vec3(0.55, 0.2, 1.0);
varying float v_jr; varying float v_y;
void vertex() {
	float w = sin(TIME * 1.15) * 0.5 + 0.5; float a = mix(-0.25, 0.75, w * w * (3.0 - 2.0 * w)) * (UV2.y > 0.5 ? 0.8 : 1.0); float l = abs(VERTEX.x); a *= 0.7 + 0.3 * UV.x;
	VERTEX = vec3(UV2.x * l * cos(a), VERTEX.y + 0.25 * sin(TIME * 1.15 + 1.2), l * sin(a) + 0.12 * sin(VERTEX.y * 1.3 - TIME * 2.3) * UV.x); v_y = VERTEX.y;
	v_jr = length((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - CAMERA_POSITION_WORLD);
}
void fragment() {
	float fw = max(fwidth(UV.x), 1e-4); float k = UV.x * 9.0; float g = abs(fract(k + 0.5) - 0.5) / 9.0; float lb = 0.0055; float ln = smoothstep(lb + fw, lb, g) * min(1.0, lb * 2.0 / fw + 0.25);
	float u = UV.y * 26.0; float fu = max(fwidth(UV.y) * 26.0, 1e-4); float ur = smoothstep(0.05 + fu, 0.05, abs(fract(u) - 0.5)) * min(1.0, 0.1 / fu) * 0.45 * step(0.12, UV.x); float mata = 0.0;
	vec3 c = mix(warna_b, warna_a, smoothstep(0.15, 1.0, UV.x)); float pindai = 0.72 + 0.28 * sin(v_y * 34.0 - TIME * 5.0); float glt = 1.0 - 0.6 * step(0.985, fract(sin(floor(TIME * 9.0)) * 4375.5));
	float isi = (ln * 1.5 + ur + 0.07) * mix(pindai, 0.8, smoothstep(30.0, 80.0, v_jr)) * glt; ALBEDO = c * isi * mix(0.30, 1.15, st_malam); ALPHA = clamp(0.16 + 0.55 * isi, 0.0, 0.8) * mix(0.9, 0.45, st_malam);      // membawa sedikit gelap di belakangnya: tampak di depan awan dan gedung, bukan tercampur
	 FOG = vec4(0.0);
}
