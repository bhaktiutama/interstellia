shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "cahaya_nora.gdshaderinc"
// Kain dan perlengkapan Nora. Alfa warna = jenis tenunan: 0,25 kanvas, 0,5 denim, 0,75 rajut, 1 krep lembut. keras = 1 memakai warna titik (sepatu, gesper).
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform float keras = 0.0;
uniform float mulut = 1.0;                   // seberapa terbuka mulutnya: saat terkatup giginya gelap dan tidak mengintip dari sudut bibir
varying float v_bulu;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	float jarak = length(CAMERA_POSITION_WORLD - v_dunia); vec3 n0 = normalize(FRONT_FACING ? NORMAL : -NORMAL); vec3 nv = n0; vec3 c; float r; float bl = 0.0;
	if (keras > 1.5) {                                                       // gigi, gusi, lidah: makin dalam di mulut makin gelap
		c = UV.x < 0.6 ? mix(vec3(0.66, 0.61, 0.53), vec3(0.52, 0.44, 0.33), smoothstep(0.45, 1.0, UV.y)) : UV.x < 0.85 ? vec3(0.36, 0.115, 0.10) : vec3(0.40, 0.14, 0.125); r = UV.x < 0.6 ? 0.16 : 0.24; c *= (UV.x < 0.6 ? 0.92 : 0.60) * mix(0.02, 1.0, mulut);
	} else if (keras > 0.5) { c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)); r = max(COLOR.a, 0.2); c *= 0.85 + 0.3 * texture(derau, v_dunia.xy * 7.0 + v_dunia.zz * 5.0).r; }
	else {
		vec4 w = texture(warna, UV); vec4 g = texture(rinci, UV); vec2 q = g.rg * 2.0 - 1.0; c = w.rgb; r = g.b; vec2 q2 = vec2(0.0); int j = int(w.a * 4.0 + 0.5); vec2 m = vec2(UV2.x, -UV2.y) * 1000.0; vec3 jp = fwidth(v_dunia) * 1000.0; float fw = length(jp) * 0.8;            // m = milimeter kain (koor_kain di busana_nora.py)
		if (j == 3) { vec2 s = m / vec2(5.2, 4.0); float k = fract(s.x) - 0.5; float a = s.y + abs(k) * 1.15; float f = fract(a) - 0.5; float d = 1.0 - smoothstep(0.16, 0.60, fw / 4.0); q2 += vec2(sign(k) * (0.55 - abs(abs(k) - 0.25) * 1.1), f * 0.9) * 0.62 * d; c *= mix(1.0, 0.58 + 0.62 * smoothstep(0.5, 0.18, abs(f)) * smoothstep(0.02, 0.14, abs(k)), d); c *= 0.94 + 0.12 * texture(derau, m / 90.0).g; bl = 1.0; r = 0.95; }
		else if (j == 2) { float a = (m.x + m.y) / 1.5; float d = 1.0 - smoothstep(0.35, 1.3, fw / 1.5); q2 += vec2(0.7, 0.7) * cos(a * 6.2832) * 0.20 * d; c *= 1.0 + 0.20 * sin(a * 6.2832) * d; c *= 0.88 + 0.24 * texture(derau, m / vec2(46.0, 6.0)).r; bl = 0.25; }
		else if (j == 1) { vec2 a = m / 1.35; float d = 1.0 - smoothstep(0.35, 1.2, fw / 1.35); float ck = step(0.5, fract((floor(a.x) + floor(a.y)) * 0.5)); q2 += (fract(a) - 0.5) * 0.45 * d * (ck > 0.5 ? vec2(1.0, 0.3) : vec2(0.3, 1.0)); c *= 1.0 + (ck - 0.5) * 0.10 * d; c *= 0.92 + 0.16 * texture(derau, m / 60.0).b; bl = 0.2; }
		else { q2 += (texture(derau, m / 26.0).rg - 0.5) * 0.22 * (1.0 - smoothstep(0.4, 2.5, fw / 6.0)); bl = 0.55; r = 0.62; }
		vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec3 t2 = dx * dFdy(m.y) - dy * dFdx(m.y); vec3 b2 = dy * dFdx(m.x) - dx * dFdy(m.x); float lt = max(length(t2), length(b2)); if (lt > 1e-9) { t2 /= lt; b2 /= lt; } else { t2 = TANGENT; b2 = BINORMAL; }
		nv = normalize(TANGENT * q.x + BINORMAL * q.y + t2 * q2.x + b2 * q2.y + n0 * sqrt(max(1.0 - dot(q, q), 0.1)));
	}
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(nv, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 up = atas_di(v_dunia); float fr = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 3.0); float bwh = 0.55 + 0.45 * smoothstep(0.0, 0.8, dot(n, up) * 0.5 + 0.5);
	ALBEDO = c; ROUGHNESS = clamp(r, 0.2, 1.0); SPECULAR = keras > 0.5 ? 0.4 : 0.16; NORMAL = nv; v_ng = n0; v_tembus = 0.0; v_lapis = 0.0; v_bulu = bl; IRRADIANCE = vec4(rata_nora(v_dunia, n) * bwh, 1.0); RADIANCE = vec4(rata_nora(v_dunia, reflect(-V, n)) * 0.45, 1.0);
	EMISSION = c * (st_garis * 0.12 * luar_ruang + st_ambien * 0.35 + cahaya_ruang * 0.3) * fr * bl; FOG = vec4(st_kabut, kabut_di(jarak));
}

void light() {
	vec3 L = LIGHT; vec3 cw = LIGHT_COLOR / 3.14159; float at = min(ATTENUATION, 0.9); float g;
	if (LIGHT_IS_DIRECTIONAL) { cw = st_garis * luar_ruang * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r); L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); float d = dot(NORMAL, L); g = max(garis_di(d, dot(NORMAL, (VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz)), 0.05); at = mix(max(ATTENUATION, 0.60), ATTENUATION, smoothstep(0.05, 0.4, d)); }
	else { float d = dot(NORMAL, L); g = clamp((d + 0.15 * v_bulu) / (1.0 + 0.15 * v_bulu), 0.0, 1.0); }
	DIFFUSE_LIGHT += cw * g * at; vec3 H = normalize(L + VIEW); SPECULAR_LIGHT += cw * min(dist_ggx(max(dot(NORMAL, H), 0.0), ROUGHNESS * ROUGHNESS) * 0.25, 12.0) * 0.04 * max(dot(NORMAL, L), 0.0) * at;
}
