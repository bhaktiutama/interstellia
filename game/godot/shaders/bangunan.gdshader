shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Bahan bangunan berlapis untuk aset Blender distrik_cooper. UV = meter / ukuran ubin; UV2 = lembar topeng milik aset.
// COLOR.rgb = warna cat atau pewarna, COLOR.a = nomor bahan x 8 / 255 (urutan LAPIS di tekstur.py).
uniform sampler2DArray dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D topeng : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform float aus_umum = 1.0;
uniform vec3 rona = vec3(1.0);              // pengali warna cat, untuk ragam lumbung
uniform float isi_air = 1.0;            // tangki polietilen: tinggi air 0..1, terlihat samar menembus dinding

varying vec3 v_dunia; varying vec3 v_lokal; varying flat int v_k; varying float v_langit;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_lokal = VERTEX;
	v_k = int(COLOR.a * 255.0 / 8.0 + 0.5);
}

void fragment() {
	int k = v_k;
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec4 tp = texture(topeng, UV2);
	float langit = tp.r * tp.r;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	bool gelombang = k == 16; if (gelombang) k = 2; int khusus = k; if (k >= 17 && k <= 19) k = 15;             // baja gelombang: bahan seng dengan riak mendatar 12,5 cm
	if (k > 18) {                                              // lampu
		ALBEDO = vec3(0.6, 0.56, 0.5); EMISSION = COLOR.rgb * (0.05 + 7.0 * st_malam); ROUGHNESS = 0.4;
		IRRADIANCE = vec4(cahaya_rata(v_dunia, n), 1.0); RADIANCE = vec4(0.0); FOG = vec4(st_kabut, kabut_di(jarak)); v_langit = langit;
	} else {
		vec4 a = texture(dasar, vec3(UV, float(k))); vec4 r = texture(rinci, vec3(UV, float(k)));
		vec3 q3 = v_lokal * 0.31; vec3 bn = abs((vec4(n, 0.0) * MODEL_MATRIX).xyz);
		vec2 mu = bn.y > 0.6 ? q3.xz : (bn.x > bn.z ? q3.zy : q3.xy);
		vec3 dr = texture(derau, mu * 0.35).rgb;               // ragam besar, supaya ubin tidak terbaca berulang
		float dr2 = texture(derau, mu * 1.9).g;
		vec2 nt = r.rg * 2.0 - 1.0; float kasar = r.b; float rongga = r.a; float logam = 0.0;
		vec3 col; float kuat = 1.0;
		bool cat = k == 0 || k == 2 || k == 15;
		if (cat) {
			float aus = clamp(tp.a * (0.55 + 0.9 * dr2) - 0.018, 0.0, 1.0) * aus_umum;
			float lapis = smoothstep(aus - 0.03, aus + 0.03, a.a);     // 1 = cat masih utuh
			float tipis = smoothstep(aus + 0.16, aus, a.a) * lapis;
			vec3 w = COLOR.rgb * rona * (0.90 + 0.20 * dr.r);
			w = mix(w, w * (k == 0 ? vec3(0.93, 0.915, 0.86) : vec3(1.18, 1.12, 1.10)), smoothstep(0.35, 0.75, dr.g) * 0.8);
			w = mix(w, mix(w, a.rgb, 0.45), tipis * (k == 0 ? 0.8 : 0.45));
			w *= k == 0 ? 0.94 + 0.10 * dot(a.rgb, vec3(1.4)) * 0.6 : 1.0;
			col = mix(a.rgb, w, lapis);
			col *= 1.0 - 0.45 * smoothstep(0.0, 0.5, lapis) * (1.0 - smoothstep(0.5, 1.0, lapis));
			float kc = k == 0 ? 0.56 : (k == 2 ? 0.42 : 0.22);
			kasar = mix(kasar, kc + 0.16 * dr.g + 0.10 * tipis, lapis);
			kuat = mix(1.0, k == 0 ? 0.55 : 1.0, lapis);
		} else {
			col = a.rgb * COLOR.rgb;
			if (k == 5) { float aus = tp.a * (0.5 + dr2); float g = 1.0 - smoothstep(aus - 0.1, aus + 0.1, a.a); col = mix(col, col * vec3(1.35, 1.30, 1.22), g * 0.6); kasar = mix(kasar - 0.06, 0.72, g); }
			if (k == 9) { logam = 0.5; float kr = 1.0 - smoothstep(tp.a * 0.7 - 0.04, tp.a * 0.7 + 0.04, a.a); col = mix(col, vec3(0.20, 0.085, 0.035) * (0.6 + 0.8 * dr2), kr); logam *= 1.0 - kr; kasar = mix(kasar, 0.9, kr); }
			if (k == 10) logam = 0.3;
			col *= 0.86 + 0.28 * dr.r;
		}
		if (khusus == 17) { col = vec3(0.70, 0.71, 0.72); logam = 1.0; kasar = 0.10 + 0.16 * smoothstep(0.45, 0.8, dr.g) + 0.5 * step(a.a, tp.a * 0.10); kuat = 0.4; }
		if (khusus == 18) { col = COLOR.rgb * (0.75 + 0.25 * abs(sin(v_lokal.x * 160.0))); kasar = 0.08; kuat = 0.3; }
		if (khusus == 19) {                                         // polietilen alami: buram susu, garis air tampak dari luar
			float ya = mix(0.17, 1.58, clamp(isi_air, 0.0, 1.0)); float dl = v_lokal.y - ya; float muka = 1.0 - smoothstep(-0.012, 0.004, dl + 0.004 * dr2);
			col = COLOR.rgb * (0.90 + 0.14 * dr.r) * mix(vec3(1.0), vec3(0.60, 0.68, 0.66), muka) * mix(1.0, 0.86, exp(-abs(dl) * 160.0));
			kasar = 0.42 + 0.12 * dr.g; kuat = 0.35;
		}
		// kotoran: cipratan tanah, lelehan, debu di permukaan yang menghadap ke atas
		float up = dot(n, atas_di(v_dunia));
		float ktr = clamp(tp.g * (0.35 + 1.1 * dr.b * 0.6 + 0.5 * dr2), 0.0, 1.0);
		col = mix(col, vec3(0.105, 0.082, 0.056), ktr * 0.72);
		float debu = smoothstep(0.75, 0.98, up) * (0.10 + 0.25 * dr.g) * (1.0 - tp.b) * (k == 2 ? 0.35 : 1.0);
		col = mix(col, vec3(0.24, 0.205, 0.15), debu);
		kasar = mix(kasar, 0.93, max(ktr * 0.8, debu)); logam *= 1.0 - max(ktr, debu) * 0.8;
		// normal: kerangka singgung dari turunan UV
		vec3 dp1 = dFdx(v_dunia); vec3 dp2 = dFdy(v_dunia); vec2 d1 = dFdx(UV); vec2 d2 = dFdy(UV);
		vec3 e2 = cross(dp2, n); vec3 e1 = cross(n, dp1);
		vec3 T = e2 * d1.x + e1 * d2.x; vec3 B = e2 * d1.y + e1 * d2.y;
		float sk = max(dot(T, T), dot(B, B));
		if (sk > 1e-24) { float iv = inversesqrt(sk) * sign(dot(n, cross(dp1, dp2))); n = normalize(n + (T * nt.x - B * nt.y) * iv * kuat / max(sqrt(max(1.0 - dot(nt, nt), 0.0)), 0.3)); }
		if (gelombang) {
			float gy = v_lokal.y / 0.125; float pd = 1.0 - smoothstep(0.2, 0.6, fwidth(gy));
			vec3 atasnya = atas_di(v_dunia); n = normalize(n + atasnya * sin(gy * 6.28318) * 0.42 * pd);
			rongga *= mix(0.93, 0.86 + 0.14 * cos(gy * 6.28318), pd);
		}
		rongga = mix(1.0, rongga, 0.8);
		ALBEDO = col * rongga; ROUGHNESS = clamp(kasar, 0.05, 1.0); METALLIC = logam; SPECULAR = 0.5;
		NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
		float dd = dot(n, atas_di(v_dunia));
		vec3 rata = cahaya_rata(v_dunia, n) - st_ambien * (0.7 + 0.3 * dd);
		rata += st_garis * vec3(0.17, 0.165, 0.12) * (0.5 - 0.5 * dd) * min(langit * 7.0, 1.0) * (1.0 - tp.b);   // pantulan rumput terang di bawah garis cahaya
		vec3 dalam = mix(vec3(1.0), vec3(1.12, 1.0, 0.84), tp.b);     // pantulan kayu dan plester di dalam ruangan
		IRRADIANCE = vec4((st_ambien * langit * (0.92 + 0.16 * dd) * 1.12 + rata * min(langit * 2.0, 1.0) + st_garis * langit * tp.b * (0.5 - 0.5 * dd) * 0.45) * dalam, 1.0);
		RADIANCE = vec4(mix(pantulan(v_dunia, reflect(-V, n), ROUGHNESS), st_garis * vec3(0.55, 0.48, 0.36), tp.b) * min(langit * 1.6, 1.0) * rongga, 1.0);
		FOG = vec4(st_kabut, kabut_di(jarak));
		v_langit = langit;
	}
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz);
		float d = dot(NORMAL, L);
		// garis cahaya 8 km bukan titik: dinding tegak memakai keterbukaan langit terpanggang, bidang datar memakai bayangan
		float buka = clamp(v_langit / 0.56, 0.0, 1.0);
		float at = mix(buka, max(ATTENUATION, min(v_langit * 0.8, 1.0)), smoothstep(0.10, 0.55, d));
		DIFFUSE_LIGHT += st_garis * max(garis_di(d, dot(NORMAL, (VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz)), 0.05) * at;
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.004); float nh = max(dot(NORMAL, H), 0.0);
		float q = nh * nh * (a * a - 1.0) + 1.0; float D = a * a / (3.14159 * q * q);
		SPECULAR_LIGHT += st_garis * min(D * 0.25, 12.0) * mix(0.04, 0.6, METALLIC) * max(d, 0.0) * ATTENUATION;
	} else {
		float d = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
		DIFFUSE_LIGHT += d * ATTENUATION * LIGHT_COLOR / 3.14159;
		vec3 H = normalize(LIGHT + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.004); float nh = max(dot(NORMAL, H), 0.0);
		float q = nh * nh * (a * a - 1.0) + 1.0;
		SPECULAR_LIGHT += d * ATTENUATION * LIGHT_COLOR * min(a * a / (3.14159 * q * q) * 0.25, 8.0) * mix(0.04, 0.6, METALLIC) / 3.14159;
	}
}
