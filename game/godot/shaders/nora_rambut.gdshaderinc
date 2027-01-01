#include "stasiun.gdshaderinc"
#include "cahaya_nora.gdshaderinc"
// Rambut Nora: kartu berisi puluhan helai. COLOR.r = 0 akar..1 ujung, COLOR.g = nomor acak gumpal. Kilap dua lapis searah helai (Marschner sederhana).
uniform sampler2D helai : filter_linear_mipmap_anisotropic, repeat_disable;      // R terang helai, G kedalaman, A tembus
uniform vec3 warna = vec3(0.062, 0.0325, 0.019);
uniform vec3 ujung = vec3(0.150, 0.080, 0.045);
varying vec3 v_tg; varying float v_geser; varying float v_ao;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec4 h = texture(helai, UV, 0.5); h.a *= smoothstep(0.0, 0.060, COLOR.r - 0.035 * fract(h.r * 7.3 + COLOR.g * 5.1));      // pangkal helai menipis tidak rata, tidak terpotong lurus
	 vec3 n = normalize((INV_VIEW_MATRIX * vec4(FRONT_FACING ? NORMAL : -NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float jarak = length(CAMERA_POSITION_WORLD - v_dunia); if (dot(n, V) < 0.0) n = normalize(n - 1.4 * dot(n, V) * V);
	v_tg = normalize(BINORMAL); v_geser = (h.r - 0.5) * 0.30 + (COLOR.g - 0.5) * 0.10;
	float t = COLOR.r; float ao = mix(0.58, 1.0, h.g) * mix(0.50, 1.0, smoothstep(0.0, 0.22, t)) * (0.90 + 0.16 * COLOR.g); vec3 c = mix(warna, ujung, smoothstep(0.35, 1.0, t) * 0.60 + 0.18 * smoothstep(0.70, 1.0, COLOR.g)) * (0.35 + 1.30 * h.r) * (0.92 + 0.16 * COLOR.g);
	v_ao = ao; ALBEDO = c * ao; ROUGHNESS = 0.6; SPECULAR = 0.2; 
#ifdef LEMBUT
	ALPHA = clamp(h.a * 1.25, 0.0, 1.0) * smoothstep(0.0, 0.015, t);
#else
	ALPHA = h.a; ALPHA_SCISSOR_THRESHOLD = 0.74 - 0.52 * smoothstep(1.0, 8.0, jarak);      // dari dekat hanya inti helai yang padat; tepinya digambar lembut oleh lapis kedua
#endif
	 vec3 up = atas_di(v_dunia);
	NORMAL = normalize((VIEW_MATRIX * vec4(n + (h.r - 0.5) * 0.30 * up, 0.0)).xyz); v_tembus = 0.0; v_lapis = 0.0; v_ng = NORMAL; IRRADIANCE = vec4(rata_nora(v_dunia, normalize(n + up * 0.4)) * (0.35 + 0.65 * ao), 1.0); RADIANCE = vec4(rata_nora(v_dunia, reflect(-V, n)) * 0.80 * ao, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

float kilap(vec3 T, vec3 H, float e) { float th = dot(T, H); return smoothstep(-1.0, 0.0, th) * pow(max(1.0 - th * th, 0.0), e); }
void light() {
	vec3 L = LIGHT; vec3 cw = LIGHT_COLOR / 3.14159; float at = min(ATTENUATION, 0.8); float kk = 0.30;      // kk: bohlam dekat jangan membuat rambut menyala
	if (LIGHT_IS_DIRECTIONAL) { kk = 1.0; at = mix(0.72, 1.0, ATTENUATION);      // bayangan helai ke helai sudah ada di v_ao; peta bayangan sebutir 1-2 cm membuat petak di ubun-ubun
		 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); cw = st_garis * luar_ruang * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r) * 0.62; }
	float d = dot(NORMAL, L); DIFFUSE_LIGHT += cw * (0.20 + 0.80 * clamp((d + 0.35) / 1.35, 0.0, 1.0)) * (kk > 0.5 ? mix(0.30, 1.0, at) : at * 0.8);
	vec3 H = normalize(L + VIEW); vec3 T = dot(v_tg, VIEW_MATRIX[1].xyz) > 0.0 ? -v_tg : v_tg; float m = smoothstep(-0.10, 0.5, d) * at * v_ao;
	SPECULAR_LIGHT += cw * kk * m * (0.16 * kilap(normalize(T + NORMAL * (0.10 + v_geser)), H, 130.0) + (ujung * 1.9 + 0.012) * kilap(normalize(T + NORMAL * (-0.14 + v_geser)), H, 24.0));
}
