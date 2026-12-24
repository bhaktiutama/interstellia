shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Masjid, gereja, dan balai distrik (game/blender/scripts/monumen/monumen.py). COLOR = (akar warna linear, bahan x 16 / 255); UV = (AO, keterbukaan).
// Bahan: 0 batu gamping, 1 plester, 2 timbal, 3 genteng, 4 sabak, 5 bata, 6 kayu, 7 emas dan perunggu, 8 besi, 9 kaca, 10 keramik berpola, 11 granit, 12 papan, 13 nyala.
uniform sampler2DArray kota_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray kota_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rumah_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rumah_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl; varying vec3 v_w; varying float v_buka; varying flat int v_k; varying flat float v_no;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_lok = VERTEX; v_nl = NORMAL; v_w = COLOR.rgb * COLOR.rgb; v_k = int(COLOR.a * 255.0 / 16.0 + 0.5);
	v_no = fract(sin(dot(floor(MODEL_MATRIX[3].xyz), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}

// Ubin bintang delapan sudut 40 cm; memudar ke warna rata-ratanya di kejauhan.
vec3 ubin(vec2 p, vec3 w, out float nat) {
	vec2 q = p / 0.40; vec2 f = abs(fract(q) - 0.5); float fw = max(fwidth(q.x), fwidth(q.y)); float e = max(fw, 0.012);
	float a = max(f.x, f.y); float b = (f.x + f.y) * 0.70711; float bintang = min(a, b); vec2 g = abs(fract(q + 0.5) - 0.5); float kecil = min(max(g.x, g.y), (g.x + g.y) * 0.70711);
	vec3 krem = vec3(0.66, 0.60, 0.46); vec3 biru = vec3(0.035, 0.10, 0.20); vec3 oker = vec3(0.42, 0.22, 0.045);
	vec3 c = w; c = mix(c, krem, 1.0 - smoothstep(0.335, 0.335 + e, bintang)); c = mix(c, biru, 1.0 - smoothstep(0.255, 0.255 + e, bintang)); c = mix(c, oker, 1.0 - smoothstep(0.12, 0.12 + e, bintang)); c = mix(c, krem, 1.0 - smoothstep(0.11, 0.11 + e, kecil));
	nat = 0.0; for (int i = 0; i < 3; i++) { float r = i == 0 ? 0.335 : i == 1 ? 0.255 : 0.12; nat = max(nat, 1.0 - smoothstep(0.004, 0.004 + e, abs(bintang - r))); }
	float jauh = smoothstep(0.25, 0.7, fw); nat *= 1.0 - smoothstep(0.03, 0.2, fw); return mix(c, mix(w, krem, 0.30) * 0.85, jauh);
}

void fragment() {
	int k = v_k; float jarak = length(v_dunia - CAMERA_POSITION_WORLD); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	float ao = UV.x; vec3 nl = normalize(v_nl); vec3 b = abs(nl); vec2 uv = b.y > 0.75 ? v_lok.xz : (b.x > b.z ? v_lok.zy : v_lok.xy); uv.y = -uv.y; uv += v_no * 5.3;
	vec3 d0 = texture(derau, uv * 0.045).rgb; vec3 d1 = texture(derau, uv * 0.33).rgb; vec3 d2 = texture(derau, uv * 2.1).rgb;
	vec3 col = v_w; float kasar = 0.7; float logam = 0.0; float spek = 0.5; vec2 dn = vec2(0.0); vec3 emi = vec3(0.0); vec3 pantul = vec3(0.0); float ro = 1.0;
	float kaki = 1.0 - smoothstep(0.0, 1.6, v_lok.y); float curah = b.y < 0.5 ? smoothstep(0.42, 0.75, texture(derau, vec2(uv.x * 0.45, uv.y * 0.022)).g) : 0.0;
	if (k == 0) {                                                                // blok batu 2,2 m bersusun
		vec4 a = texture(kota_dasar, vec3(uv / 2.2, 1.0)); vec4 r = texture(kota_rinci, vec3(uv / 2.2, 1.0)); col *= mix(vec3(1.0), a.rgb * 1.99, 0.9) * (0.90 + 0.20 * d0.r); kasar = r.b; dn = r.rg * 2.0 - 1.0; ro = r.a;
		col = mix(col, col * vec3(0.60, 0.58, 0.54), curah * 0.26); col = mix(col, vec3(0.10, 0.105, 0.075), kaki * d1.g * 0.35);
	} else if (k == 1) {
		vec4 a = texture(kota_dasar, vec3(uv / 3.0, 2.0)); vec4 r = texture(kota_rinci, vec3(uv / 3.0, 2.0)); col *= mix(vec3(1.0), a.rgb * 1.99, 0.65) * (0.92 + 0.16 * d0.r); kasar = r.b; dn = (r.rg * 2.0 - 1.0) * 0.8; ro = r.a;
		col = mix(col, col * vec3(0.66, 0.63, 0.57), curah * 0.24); col = mix(col, vec3(0.16, 0.13, 0.09), kaki * d1.g * 0.35);
	} else if (k == 2) {                                                         // lembaran timbal: kusam, bercak oksida, lipatan mendatar 0,9 m
		float lp = abs(fract(v_lok.y / 0.9 + 0.5) - 0.5) * 0.9; float e = max(fwidth(v_lok.y), 0.01); float lipat = (1.0 - smoothstep(0.012, 0.012 + e, lp)) * min(1.0, 0.03 / e) * step(b.y, 0.93);
		col *= 0.72 + 0.42 * d1.r + 0.18 * d2.g; col = mix(col, vec3(0.40, 0.42, 0.42), smoothstep(0.55, 0.85, d0.g + 0.2 * d1.b) * 0.35); col *= 1.0 - 0.4 * lipat; kasar = 0.46 + 0.25 * d1.g; logam = 0.35; dn = (d2.rg - 0.5) * 0.10; dn.y += lipat * 0.3;
	} else if (k == 3 || k == 4 || k == 12) {                                    // genteng, sabak, papan: searah kemiringan
		float lay = k == 3 ? 6.0 : k == 4 ? 4.0 : 0.0; vec2 p = uv / 2.0;
		if (k != 12) { vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), nl) + vec3(1e-5, 0.0, 0.0)); vec3 bt = cross(nl, t); p = vec2(dot(v_lok, t), -dot(v_lok, bt)) / 2.0; }
		vec4 a = texture(rumah_dasar, vec3(p, lay)); vec4 r = texture(rumah_rinci, vec3(p, lay)); col *= a.rgb * (k == 12 ? 4.4 : 4.65) * (0.84 + 0.32 * d0.r); kasar = r.b * (k == 3 ? 0.62 : 1.0); dn = r.rg * 2.0 - 1.0; ro = r.a;
		if (k == 12) { float utuh = smoothstep(0.02, 0.06, a.a - 0.03 * d1.b); col = mix(vec3(0.20, 0.175, 0.145), col, utuh); col = mix(col, vec3(0.10, 0.11, 0.07), kaki * d1.g * 0.35); }
	} else if (k == 5) { vec4 a = texture(kota_dasar, vec3(uv / vec2(2.127, 2.032), 0.0)); vec4 r = texture(kota_rinci, vec3(uv / vec2(2.127, 2.032), 0.0)); col *= a.rgb * 2.6; kasar = r.b; dn = r.rg * 2.0 - 1.0; }
	else if (k == 6) { float s = texture(derau, vec2(uv.x * 7.0, uv.y * 0.30)).g; float s2 = texture(derau, vec2(uv.x * 34.0, uv.y * 0.9)).b; col *= 0.60 + 0.55 * s + 0.24 * s2; kasar = 0.50 + 0.25 * s2; dn = vec2(s2 - 0.5, 0.0) * 0.25; }
	else if (k == 8) { col *= 0.7 + 0.5 * d2.r; kasar = 0.55; logam = 0.3; }
	else if (k == 10) { float nat; col = ubin(b.y > 0.75 ? v_lok.xz : (b.x > b.z ? v_lok.zy : v_lok.xy), v_w, nat); col *= 0.85 + 0.3 * d2.r; col = mix(col, vec3(0.42, 0.39, 0.33), nat * 0.8); kasar = mix(0.16 + 0.10 * d1.r, 0.85, nat); }
	else if (k == 11) { vec4 a = texture(kota_dasar, vec3(uv / 1.5, 6.0)); vec4 r = texture(kota_rinci, vec3(uv / 1.5, 6.0)); col *= a.rgb * 1.99 * (0.85 + 0.3 * d1.r); kasar = r.b * 0.85; dn = r.rg * 2.0 - 1.0; }
	else if (k == 13) { emi = v_w * (0.06 + 5.0 * st_malam); }
	if (k == 7 || k == 9 || k == 10) {
		vec3 r = reflect(-V, n); float up = dot(r, atas_di(v_dunia)); float c = clamp(dot(V, n), 0.0, 1.0); vec3 env = pantulan(v_dunia, r, k == 7 ? 0.18 : 0.04); vec3 cahaya = st_garis * 0.55 + st_ambien;
		env = mix(env, vec3(0.16, 0.15, 0.11) * cahaya * (0.6 + 0.6 * d1.r), (1.0 - smoothstep(0.10, 0.28, up)) * smoothstep(-0.02, 0.03, up) * 0.8); env = mix(env, vec3(0.16) * cahaya, 1.0 - smoothstep(-0.06, 0.0, up)); env *= mix(0.4, 1.0, ao);
		if (k == 7) { pantul = env * v_w * (0.80 + 0.2 * d1.r); col *= 0.30; kasar = 0.3; }
		else { float F = 0.045 + 0.955 * pow(1.0 - c, 5.0); pantul = env * F; if (k == 9) { col *= 0.35; kasar = 0.06; float ny = 0.75 + 0.5 * texture(derau, vec2(v_no + floor(uv.x / 3.0) * 0.137, 0.31)).r; emi = vec3(1.0, 0.62, 0.28) * st_malam * 1.5 * ny * (0.55 + 0.6 * smoothstep(-2.0, 2.0, 1.5 - fract(v_lok.y / 4.0) * 2.0)); } }
	}
	if (dn != vec2(0.0)) { vec3 up = atas_di(v_dunia); vec3 t1 = abs(dot(n, up)) > 0.98 ? normalize(cross(n, vec3(0.0, 0.0, 1.0))) : normalize(cross(up, n)); vec3 t2 = cross(n, t1); n = normalize(n + (t1 * dn.x + t2 * dn.y) * 0.9 * (1.0 - smoothstep(25.0, 90.0, jarak))); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); }
	// lampu sorot dari kaki dinding waktu malam
	float sorot = st_malam * exp(-v_lok.y * 0.10) * (0.35 + 0.65 * smoothstep(0.2, 0.9, 0.5 + 0.5 * cos(uv.x * 1.05))) * (1.0 - b.y) * step(0.3, v_lok.y); emi += (k == 9 || k == 13) ? vec3(0.0) : col * vec3(1.0, 0.74, 0.46) * sorot * 0.55 * ao;
	ALBEDO = col; ROUGHNESS = clamp(kasar, 0.04, 1.0); METALLIC = logam; SPECULAR = spek; EMISSION = emi + pantul; v_buka = UV.y;
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao * mix(0.6, 1.0, ro) * 0.9, 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao * (k == 7 || k == 9 || k == 10 ? 0.0 : 1.0), 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_kota.gdshaderinc"
