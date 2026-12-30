shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
#include "stasiun.gdshaderinc"
#include "orang.gdshaderinc"
// Kartu rambut: helai dari T_Rambut (terang, alfa), kilap memanjang searah helai.
uniform sampler2D helai : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 warna = vec3(0.03, 0.02, 0.015);
varying vec3 v_tg; varying float v_geser;

void vertex() { v_c = COLOR; vec4 c = INSTANCE_CUSTOM; v_benih = floor(c.x / 16.0); v_kulit = gerakkan(c, CUSTOM0, CUSTOM1, VERTEX, NORMAL); v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec4 h = texture(helai, vec2(UV.x, 1.0 - UV.y)); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); if (dot(n, V) < 0.0) n = normalize(n - 1.6 * dot(n, V) * V);
	vec3 px = dFdx(VERTEX); vec3 py = dFdy(VERTEX); vec3 tg = px * dFdy(UV.x) - py * dFdx(UV.x); v_tg = normalize(tg + vec3(1e-7)); v_geser = (h.r - 0.5) * 0.35;      // arah helai di layar, untuk kilap memanjang
	float jarak = length(CAMERA_POSITION_WORLD - v_dunia); float ao = mix(v_c.r, 1.0, 0.65 * smoothstep(0.03, 0.35, warna.g)); vec3 col = max(warna, vec3(0.012, 0.010, 0.009)) * (0.50 + 0.95 * h.r) * ao * (0.9 + 0.2 * fract(v_benih * 0.37));
	ALBEDO = col; ROUGHNESS = 0.62; SPECULAR = 0.25; ALPHA = h.a; ALPHA_SCISSOR_THRESHOLD = 0.42 - 0.22 * smoothstep(2.0, 14.0, jarak); ALPHA_ANTIALIASING_EDGE = 0.30; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(helai, 0)); NORMAL = normalize((VIEW_MATRIX * vec4(n + (h.r - 0.5) * 0.35 * atas_di(v_dunia), 0.0)).xyz);
	IRRADIANCE = vec4((cahaya_rata(v_dunia, n) + cahaya_aula(v_dunia, n)) * (0.5 + 0.5 * ao), 1.0); RADIANCE = vec4(cahaya_rata(v_dunia, reflect(-V, n)) * 0.6 * ao, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

// Cahaya rambut: baur lembut, lalu dua kilap searah helai (Kajiya dan Kay): yang pertama putih, yang kedua bergeser ke ujung dan berwarna rambut.
global uniform sampler2D st_awan : filter_linear, repeat_enable;
float kilap(vec3 T, vec3 H, float e) { float th = dot(T, H); return smoothstep(-1.0, 0.0, th) * pow(max(1.0 - th * th, 0.0), e); }
void light() {
	vec3 L = LIGHT; vec3 cw = LIGHT_COLOR / 3.14159; float at = LIGHT_IS_DIRECTIONAL ? ATTENUATION : min(ATTENUATION, 0.8); float d = dot(NORMAL, LIGHT);      // kepala persis di bawah bohlam tidak menyala putih
	if (LIGHT_IS_DIRECTIONAL) { L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); d = dot(NORMAL, L); cw = st_garis * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r) * 0.62; }
	DIFFUSE_LIGHT += cw * (0.22 + 0.78 * clamp((d + 0.35) / 1.35, 0.0, 1.0)) * mix(0.35, 1.0, at);
	vec3 H = normalize(L + VIEW); vec3 T = dot(v_tg, VIEW_MATRIX[1].xyz) > 0.0 ? -v_tg : v_tg; float m = smoothstep(-0.15, 0.5, d) * at * min(v_c.r * 1.4, 1.0);
	SPECULAR_LIGHT += cw * m * (0.055 * kilap(normalize(T + NORMAL * (0.10 + v_geser)), H, 110.0) + (warna * 0.9 + 0.008) * kilap(normalize(T + NORMAL * (-0.12 + v_geser)), H, 26.0));
}
