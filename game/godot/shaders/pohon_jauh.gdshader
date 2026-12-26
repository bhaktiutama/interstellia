shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "daun.gdshaderinc"
// Pohon jauh di seluruh stasiun: satu petak menghadap kamera, gambarnya dipilih dari 8 x 8 arah pandang setengah bola tiap jenis.
// INSTANCE_CUSTOM = (model, skala tegak, skala tajuk, mekar). COLOR = warna musim.
uniform sampler2DArray gambar : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray gambar_n : filter_linear_mipmap, repeat_disable;
uniform float riil[32];            // 1 = warna menurut sifat pantulan daun asli
uniform vec3 ukuran[32];           // tinggi model, setengah sisi gambar, lapis
uniform vec2 batas = vec2(70.0, 78.0);
uniform vec3 mata;
varying vec3 v_dunia; varying flat vec4 v_musim; varying vec2 v_a; varying vec2 v_b; varying vec2 v_c; varying flat vec3 v_w; varying flat vec4 v_fa; varying flat vec4 v_fb; varying flat mat3 v_m; varying flat vec2 v_ac; varying float v_jr; varying flat vec3 v_rl; varying float v_h; varying float v_umur;

vec3 arah(vec2 f) { vec2 u = f / 7.0 * 2.0 - 1.0; float x = (u.x + u.y) * 0.5; float z = (u.x - u.y) * 0.5; return normalize(vec3(x, 1.0 - abs(x) - abs(z), z)); }
vec2 di_gambar(vec3 P, vec3 d) { vec3 k = abs(d.y) < 0.999 ? normalize(cross(vec3(0.0, 1.0, 0.0), d)) : vec3(1.0, 0.0, 0.0); return vec2(dot(P, k), dot(P, cross(d, k))) * 0.5 + 0.5; }

void vertex() {
	vec3 u = ukuran[int(INSTANCE_CUSTOM.x + 0.5)]; float st = INSTANCE_CUSTOM.y; float sr = INSTANCE_CUSTOM.z;
	mat3 A = mat3(normalize(MODEL_MATRIX[0].xyz), normalize(MODEL_MATRIX[1].xyz), normalize(MODEL_MATRIX[2].xyz));
	vec3 akar = MODEL_MATRIX[3].xyz; vec3 tg = akar + A[1] * u.x * 0.5 * st; v_jr = distance(akar, mata);
	vec3 d = normalize((mata - tg) * A); d.y = max(d.y, 0.0); d = normalize(d + vec3(1e-5, 0.0, 0.0));
	vec2 p = d.xz / (abs(d.x) + abs(d.y) + abs(d.z)); vec2 g = (vec2(p.x + p.y, p.x - p.y) * 0.5 + 0.5) * 7.0; vec2 f0 = min(floor(g), vec2(6.0)); vec2 r = g - f0;
	vec2 fa = r.x + r.y < 1.0 ? f0 : f0 + 1.0; vec2 fb = f0 + vec2(1.0, 0.0); vec2 fc = f0 + vec2(0.0, 1.0);
	v_w = r.x + r.y < 1.0 ? vec3(1.0 - r.x - r.y, r.x, r.y) : vec3(r.x + r.y - 1.0, 1.0 - r.y, 1.0 - r.x);
	v_rl = vec3(riil[int(INSTANCE_CUSTOM.x + 0.5)], fract(sin(dot(akar.xz, vec2(12.9898, 78.233))) * 43758.5453), 0.0);
	vec3 kn = d.y < 0.999 ? normalize(cross(vec3(0.0, 1.0, 0.0), d)) : vec3(1.0, 0.0, 0.0);
	v_w = v_w * v_w * v_w * v_w; v_w /= v_w.x + v_w.y + v_w.z;      // hampir selalu satu arah pandang: garis luar dan celah langitnya tetap tajam, tidak rata-rata tiga siluet
	vec3 P = kn * VERTEX.x + cross(d, kn) * VERTEX.y;
	v_h = clamp(0.5 + P.y * u.y / u.x, 0.0, 1.0);
	v_a = di_gambar(P, arah(fa)); v_b = di_gambar(P, arah(fb)); v_c = di_gambar(P, arah(fc));
	v_fa = vec4(fa, fb); v_fb = vec4(fc, u.z, INSTANCE_CUSTOM.w);
	vec3 w = tg + A * (P * u.y * vec3(sr, st, sr)) ;
	if (v_jr < batas.x) w = akar;
	v_dunia = w; v_m = A; v_musim = COLOR; v_ac = vec2(fract(akar.x * 0.37 + akar.z * 0.61), fract(akar.z * 0.29));
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

void fragment() {
	float ig = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	float ld = log2(max(max(length(dFdx(v_a)), length(dFdy(v_a))) * 128.0, 1e-3));
	float msk = smoothstep(batas.x, batas.y, v_jr); if (msk <= 1.0 - ig) discard;
	float l = clamp(ld, 0.0, 4.0); float tp = 0.5 * exp2(l) / 128.0; vec4 c = vec4(0.0); vec4 m = vec4(0.0);
	for (int i = 0; i < 3; i++) {                                   // tiga arah pandang terdekat dicampur rata, tanpa pola titik
		vec2 uv = i == 0 ? v_a : (i == 1 ? v_b : v_c); vec2 f = i == 0 ? v_fa.xy : (i == 1 ? v_fa.zw : v_fb.xy); float w = v_w[i];
		if (w < 0.02 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) continue;
		vec3 q = vec3((f + clamp(vec2(uv.x, 1.0 - uv.y), vec2(tp), vec2(1.0 - tp))) / 8.0, v_fb.z); vec4 ci = textureLod(gambar, q, l); w *= ci.a; c += vec4(ci.rgb, 1.0) * w; m += textureLod(gambar_n, q, l) * w;
	}
	// celah acak menempel di tajuk, bukan di layar; tajuk yang renggang tetap renggang: cakupan daun menentukan peluang titik, bukan ambang yang mengisi semua celah
	float cak = smoothstep(0.10, 0.72, c.a); vec2 pb = floor(v_a * 128.0 / exp2(floor(l + 0.3))); float hb = fract(sin(dot(pb + v_ac * 61.0, vec2(12.9898, 78.233))) * 43758.5453); float amb = mix(0.42, 0.22 + 0.52 * hb, clamp(ld, 0.0, 1.0)); 
	vec2 hl = vec2(0.5);
	if (v_rl.x > 0.5) {                                             // titik seukuran helai, dua kali lebih halus dari gambar panggang: tepi dan lubang tajuk tidak lagi membulat
		vec2 kt = floor(v_a * 256.0 / exp2(floor(max(ld + 1.0, 0.0)))) + floor(v_ac * 61.0); hl = fract(sin(vec2(dot(kt, vec2(12.9898, 78.233)), dot(kt, vec2(39.346, 11.135)))) * vec2(43758.5453, 24634.6345));
		float dn = smoothstep(0.98, 1.10, c.g / max(c.r, 0.002)); float hs = dn * (1.0 - 0.6 * clamp(ld * 0.6, 0.0, 1.0));      // hanya daun; batang utuh, dan makin jauh makin rapat karena satu titik sudah berisi banyak helai
		cak = c.a * (1.0 - 0.32 * hs * smoothstep(0.45, 1.0, hl.y)); amb = mix(0.40, 0.16 + 0.56 * hl.x, hs);
	}
	if (cak < amb || c.a < 0.04) discard; c.rgb /= c.a; m /= c.a;
	vec3 n = normalize(v_m * (m.rgb * 2.0 - 1.0)); vec3 up = atas_di(v_dunia);
	if (dot(n, up) < 0.0) n = normalize(n - up * dot(n, up) * 0.85);
	vec3 col = c.rgb; float hijau = smoothstep(0.98, 1.10, c.g / max(c.r, 0.002));
	if (v_fb.w > 0.5) col *= mix(vec3(1.0), v_musim.rgb * 1.25, 0.45 * step(0.01, v_musim.r));
	else if (v_rl.x > 0.5) {
		float il = fract(sin(dot(floor(v_a * 160.0 / exp2(floor(l + 0.3))) + v_ac * 37.0, vec2(39.346, 11.135))) * 24634.6345); il = hl.y; n = normalize(n + (vec3(hl, fract(hl.x * 7.7 + hl.y)) - 0.5) * 0.9);
		float dh = 0.5 + 0.28 * sin(v_a.x * 17.0 + v_h * 8.0 + v_ac.x * 40.0) + 0.22 * sin(v_a.y * 23.0 - v_a.x * 6.0 + v_ac.y * 40.0);
		v_umur = umur_daun(v_musim.a, v_h, dh, m.a, il, v_rl.y); float lm = clamp(dot(c.rgb, vec3(0.3, 0.6, 0.1)) / 0.105, 0.45, 1.75);
		vec3 w = pantul_daun(v_umur) * mix(1.0, lm, 0.75) * (0.74 + 0.40 * hl.x) * mix(0.58, 0.95, m.a); col = mix(c.rgb, w, hijau);
	}
	else { float il = fract(sin(dot(floor(v_a * 160.0 / exp2(floor(l + 0.3))) + v_ac * 37.0, vec2(39.346, 11.135))) * 24634.6345); col = musim_helai(col, v_musim, mix(il, 0.5, 0.45 * clamp(ld * 0.5, 0.0, 1.0)), mix(v_ac, vec2(0.5), 0.3), hijau); }
	if (v_rl.x < 0.5) { col = kalem(col); col *= mix(mix(vec3(0.92, 0.98, 0.95), vec3(1.08, 1.02, 0.86), v_ac.x), vec3(1.0), step(0.5, v_fb.w)) * mix(0.90, 1.08, v_ac.y); }
	float jh = smoothstep(150.0, 1300.0, v_jr); col = mix(col, mix(vec3(dot(col, vec3(0.30, 0.59, 0.11))), col, 0.58) * 0.86, jh);
	ALBEDO = col; ROUGHNESS = 0.75; SPECULAR = 0.2; float ao = min(mix(m.a, m.a * m.a, 0.65) * 1.05, 1.0);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * mix(0.30, 0.85, ao), 1.0); RADIANCE = vec4(st_seberang * 0.2 * ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD))); AO = 1.0; BACKLIGHT = vec3(ao);
}

void light() {
	float bk = BACKLIGHT.g;
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); float d = dot(NORMAL, L);
		DIFFUSE_LIGHT += st_garis * (0.10 + 0.90 * max(d, 0.0)) * (0.10 + 0.90 * bk) * 0.52 * mix(ATTENUATION, 1.0, 0.45);
	} else DIFFUSE_LIGHT += (0.25 + 0.75 * max(dot(NORMAL, LIGHT), 0.0)) * ATTENUATION * LIGHT_COLOR / 3.14159;
}
