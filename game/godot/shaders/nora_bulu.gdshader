shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never;
#include "stasiun.gdshaderinc"
#include "cahaya_nora.gdshaderinc"
// Bulu mata: pita di jaring lima kali lebih lebar dari helainya. Lebar helai yang sebenarnya dihitung di sini dan dihaluskan sepanjang satu piksel, jadi
// helai yang lebih tipis dari piksel memudar, bukan menjadi titik hitam.
void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float x = abs(UV.x - 0.5); float w = 0.15; float p = max(fwidth(UV.x), 1e-4); ALPHA = clamp((w - x) / p + 0.5, 0.0, 1.0) * min(1.0, 2.6 * w / p + 0.20) * (1.0 - 0.5 * smoothstep(0.6, 1.0, UV.y)); ALBEDO = vec3(0.010, 0.007, 0.006); ROUGHNESS = 0.55; SPECULAR = 0.25;
	v_tembus = 0.0; v_lapis = 0.0; v_ng = NORMAL; IRRADIANCE = vec4(rata_nora(v_dunia, atas_di(v_dunia)) * 0.7, 1.0); RADIANCE = vec4(0.0); FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)));
}
