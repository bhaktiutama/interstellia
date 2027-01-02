shader_type spatial;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
#include "tumpah_toko.gdshaderinc"
// Trotoar beton lempeng 5 kaki dan kanstin granit (game/blender/scripts/kota/alunalun.py). COLOR.r = 1 untuk kanstin; UV lempeng = (s, za - 600), kanstin = (panjang, y - d).
uniform sampler2DArray kota_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray kota_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform float alun = 0.0;            // 1 = pelataran alun-alun: papan granit
uniform vec2 pusat = vec2(0.0);      // pusat kolam di kerangka UV
#include "pantulan_jalan.gdshaderinc"
global uniform float st_basah;
#include "basah.gdshaderinc"
varying vec3 v_dunia; varying float v_buka; varying float v_y;

float acak2(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_y = VERTEX.y - VERTEX.x * VERTEX.x / 2000.0; }

void fragment() {
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	vec3 T = atas_di(v_dunia); T = vec3(T.y, -T.x, 0.0); vec3 Z = vec3(0.0, 0.0, 1.0); vec3 col; float kasar; vec2 dn; float rong; vec2 P = UV;
	vec3 e0 = texture(derau, P / 23.0).rgb; vec3 e1 = texture(derau, P / 5.7).rgb; vec3 e2 = texture(derau, P / 0.9).rgb; float dkt = 1.0 - smoothstep(15.0, 60.0, jarak);
	if (COLOR.r > 0.5) {
		float blk = floor(P.x / 1.83); float fx = abs(fract(P.x / 1.83) - 0.5) * 1.83; float nat = smoothstep(0.915 - 0.007 - fwidth(P.x), 0.915 - 0.004, fx) * (1.0 - smoothstep(20.0, 60.0, jarak));
		vec4 a = texture(kota_dasar, vec3(P / 1.5 + blk * 0.37, 6.0)); vec4 r = texture(kota_rinci, vec3(P / 1.5 + blk * 0.37, 6.0));
		col = vec3(0.335, 0.325, 0.315) * a.rgb * 1.99 * (0.82 + 0.30 * acak2(vec2(blk, 3.0))) * (1.0 - 0.6 * nat); kasar = r.b; dn = (r.rg * 2.0 - 1.0) * 0.7; rong = r.a;
		float muka = 1.0 - smoothstep(0.08, 0.145, v_y); col *= 1.0 - 0.45 * muka * (0.5 + 0.8 * e1.g); col = mix(col, vec3(0.045, 0.043, 0.040), (1.0 - smoothstep(0.0, 0.05, v_y)) * 0.6);
		float gores = smoothstep(0.62, 0.8, texture(derau, vec2(P.x * 0.7, P.y * 9.0)).g) * muka; col = mix(col, vec3(0.05), gores * 0.5);        // gesekan ban
		if (dkt > 0.0) n = normalize(n + (T * dn.x + Z * dn.y) * dkt);
	} else {
		vec2 dx = dFdx(P); vec2 dy = dFdy(P);
		if (alun > 0.5) {                                          // papan granit 1,10 x 0,55 m berselang, cincin gelap di sekitar kolam
			float r0 = length(P - pusat); vec2 q = P * vec2(1.0, 1.0); vec4 a = texture(kota_dasar, vec3(q / 2.2, 1.0)); vec4 g = texture(kota_dasar, vec3(q / 1.5, 6.0)); vec4 r = texture(kota_rinci, vec3(q / 1.5, 6.0)); vec4 r1 = texture(kota_rinci, vec3(q / 2.2, 1.0));
			vec2 sl = vec2(floor(q.y / 0.55), 0.0); sl.y = floor(q.x / 1.1 + 0.5 * mod(sl.x, 2.0)); float cc = smoothstep(5.55, 5.57, r0) * (1.0 - smoothstep(6.05, 6.07, r0)) + (1.0 - smoothstep(5.0, 5.02, r0)) * 0.0;
			col = mix(vec3(0.36, 0.352, 0.338), vec3(0.17, 0.165, 0.16), max(cc, step(acak2(sl + 7.0), 0.06) * 0.6)) * mix(vec3(1.0), g.rgb * 1.99, 0.7) * (0.92 + 0.15 * acak2(sl)); col *= 1.0 - 0.7 * a.a; kasar = r.b * 0.92; dn = (r.rg * 2.0 - 1.0) * 0.5 + (r1.rg * 2.0 - 1.0) * a.a; rong = r.a;
			float basah = (1.0 - smoothstep(5.0, 6.6 + e1.r * 1.6, r0)) * smoothstep(0.35, 0.62, e1.g + 0.25 * (1.0 - smoothstep(4.9, 5.6, r0))); col *= 1.0 - 0.45 * basah; kasar = mix(kasar, 0.18, basah * 0.8);       // percikan air
		} else {
			vec2 uv = P / 3.048; vec2 sl = floor(P / 1.524); vec4 a = texture(kota_dasar, vec3(uv, 5.0)); vec4 r = texture(kota_rinci, vec3(uv, 5.0));
			float baru = step(acak2(sl + 11.0), 0.10); float tua = acak2(sl + 3.0);
			col = mix(vec3(0.315, 0.302, 0.278), vec3(0.375, 0.362, 0.336), baru) * a.rgb * 1.99 * (0.84 + 0.26 * tua); kasar = r.b; dn = r.rg * 2.0 - 1.0; rong = r.a;
			vec2 fr = fract(P / 1.524) - 0.5; float an = acak2(sl + 25.0) * 6.28; float gr = abs(dot(fr, vec2(-sin(an), cos(an))) * 1.5 + 0.30 * (e1.g - 0.5) + 0.06 * (e2.b - 0.5));      // retak di sebagian lempeng
			float rt = step(tua, 0.14) * (1.0 - smoothstep(0.0015, 0.004 + length(fwidth(P)), gr)) * (1.0 - smoothstep(8.0, 30.0, jarak)); col *= 1.0 - 0.7 * rt;
		}
		col *= (0.90 + 0.20 * e0.r) * (1.0 - 0.10 * smoothstep(0.5, 0.8, e1.g)); col = mix(col, col * vec3(0.66, 0.63, 0.60), smoothstep(0.55, 0.78, e0.b) * 0.30);
		float tetes = smoothstep(0.70, 0.76, e2.r) * smoothstep(0.55, 0.7, e1.b); col *= 1.0 - 0.35 * tetes * dkt;
		n = normalize(n + (T * dn.x - Z * dn.y) * dkt * 0.9);
	}
	vec2 Pd = vec2(atan(v_dunia.y, v_dunia.x) * R_ST, v_dunia.z + 4000.0); vec2 basahi = basah_di(Pd); bool lembap = basahi.x > 0.02;
	if (lembap) {                                             // beton lembap dan genangan di lempeng yang cekung
		vec3 atas = atas_di(v_dunia); float ge = 0.30 * smoothstep(0.55, 1.0, genangan(Pd + 7.0, basahi.x)) * smoothstep(0.90, 0.985, dot(n, atas)) * step(COLOR.r, 0.5); col *= 1.0 - 0.42 * basahi.x; kasar = mix(kasar, min(kasar, 0.42), basahi.x * 0.75); kasar = mix(kasar, 0.04, ge);
		vec2 rk = ge > 0.0 && basahi.y > 0.02 && jarak < 32.0 ? cincin_hujan(Pd, jarak, basahi.y) * 0.05 * ge : vec2(0.0); n = normalize(mix(n, atas, ge * 0.97) + T * rk.x + Z * rk.y);
	}
	ALBEDO = col * mix(1.0, rong, 0.7); ROUGHNESS = clamp(kasar, 0.1, 1.0); SPECULAR = 0.4; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_buka = 1.0;
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * 0.85 + tumpah_toko(vec2(atan(v_dunia.y, v_dunia.x) * R_ST, v_dunia.z + 4000.0)), 1.0); RADIANCE = vec4(mix(pantulan(v_dunia, reflect(-V, n), kasar), st_kabut, 0.3) * 0.7, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
	if (lembap && jarak < 120.0) RADIANCE.rgb = mix(RADIANCE.rgb, pantulan_basah(v_dunia, V, normalize(mix(n, atas_di(v_dunia), mix(0.80, 1.0, smoothstep(5.0, 30.0, jarak)))), kasar + 0.10 * smoothstep(20.0, 90.0, jarak)), basahi.x * (1.0 - smoothstep(80.0, 120.0, jarak)));
}

#include "cahaya_kota.gdshaderinc"
