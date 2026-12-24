shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
#include "stasiun.gdshaderinc"
#include "orang.gdshaderinc"
// Kartu rambut: helai dari T_Rambut (terang, alfa), kilap memanjang searah helai.
uniform sampler2D helai : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 warna = vec3(0.03, 0.02, 0.015);

void vertex() { v_c = COLOR; vec4 c = INSTANCE_CUSTOM; v_benih = floor(c.x / 16.0); v_kulit = gerakkan(c, CUSTOM0, CUSTOM1, VERTEX, NORMAL); v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec4 h = texture(helai, vec2(UV.x, 1.0 - UV.y)); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); if (dot(n, V) < 0.0) n = normalize(n - 1.6 * dot(n, V) * V);
	float jarak = length(CAMERA_POSITION_WORLD - v_dunia); float ao = mix(v_c.r, 1.0, 0.65 * smoothstep(0.03, 0.35, warna.g)); vec3 col = warna * (0.42 + 1.00 * h.r) * ao * (0.9 + 0.2 * fract(v_benih * 0.37));
	ALBEDO = col; ROUGHNESS = 0.48; SPECULAR = 0.55; ALPHA = h.a; ALPHA_SCISSOR_THRESHOLD = 0.42 - 0.22 * smoothstep(2.0, 14.0, jarak); ALPHA_ANTIALIASING_EDGE = 0.30; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(helai, 0)); NORMAL = normalize((VIEW_MATRIX * vec4(n + (h.r - 0.5) * 0.35 * atas_di(v_dunia), 0.0)).xyz);
	IRRADIANCE = vec4((cahaya_rata(v_dunia, n) + cahaya_aula(v_dunia, n)) * (0.5 + 0.5 * ao), 1.0); RADIANCE = vec4(cahaya_rata(v_dunia, reflect(-V, n)) * 0.6 * ao, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_garis.gdshaderinc"
