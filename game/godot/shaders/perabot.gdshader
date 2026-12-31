shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
#include "kawasan.gdshaderinc"
// Perabot jalan dan mobil dari Blender (game/blender/scripts/kota/benda.py). CUSTOM0 titik = (akar warna linear, bahan x 16 / 255); UV = (AO, keterbukaan).
// Warna instans mewarnai cat mobil saja, atau semuanya bila rona = 1 (bangku, tenda). Bahan: 0 cat, 1 baja, 2 besi tuang, 3 kayu, 4 beton, 5 karet, 6 kaca, 7 nyala, 8 kain, 9 krom, 10 cat mobil, 11 granit, 12 kain berwarna instans, 13 hasil bumi, 14 semak rapat.
uniform sampler2DArray kota_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray kota_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform float rona = 1.0;
uniform float nyala_siang = 0.06;
uniform float daya_malam = 5.0;              // terang bahan nyala pada malam hari
uniform float aus_cat = 1.0;                 // 0 = cat dalam ruangan, tanpa karat
uniform vec3 langit2 = vec3(0.0);            // cahaya plafon untuk benda di dalam gedung besar; ambien luar ikut meredup
uniform bool nyala_tetap = false;            // lampu dalam ruangan sama terang siang dan malam
uniform float tenda = 0.0;                  // lapak: cahaya yang menembus kain tenda dan dipantulkan trotoar ke dagangan di bawahnya
uniform vec2 rentang = vec2(0.0, 1e6);      // jarak tempat tingkat detail ini tampil
uniform bool ikut = true;                    // true = diukur dari pemain, false = dari titik pemilihan terakhir (perabot_kota.gd)
uniform vec2 acu = vec2(0.0);
uniform vec4 jalan = vec4(0.0);              // mobil lalu lintas: setengah panjang, setengah lebar, tinggi bodi, 1 = bergerak
global uniform float st_lalu;
varying flat float v_rem;
uniform int layar_jenis = 0;                 // 0 tegak, 1 lebar, 2 pita teks
uniform float kedip = 0.0;                   // 1 = papan dan layar kawasan: sebagian neon berkedip, bahan 15 menayangkan iklan
uniform sampler2D iklan : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float papan_jalan = 0.0;             // 1 = tiang lampu lalu lintas: papan hijaunya bertuliskan nama jalan (AVE 1..26 memanjang, ST 1..10 melingkar)
uniform sampler2D huruf_pelat : filter_linear_mipmap_anisotropic, repeat_disable;
varying flat vec3 v_nama;                    // nomor AVE, nomor ST, papan sejajar sumbu x menamai ST (1) atau AVE (0)
uniform vec3 titik_pusat = vec3(0.0); uniform float titik = 0.0;                   // > 0: bohlam kecil dibesarkan menurut jarak supaya titik cahayanya tidak hilang di antara piksel
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl; varying vec3 v_w; varying float v_buka; varying flat int v_k; varying flat vec3 v_ins; varying flat float v_acak;

void vertex() {
	v_lok = VERTEX; v_rem = 0.0; if (jalan.w > 0.5) { VERTEX.z += INSTANCE_CUSTOM.x * st_lalu + INSTANCE_CUSTOM.w * st_lalu * st_lalu; v_rem = INSTANCE_CUSTOM.z; }
	if (titik > 0.0 && int(CUSTOM0.a * 255.0 / 16.0 + 0.5) == 7) VERTEX = titik_pusat + (VERTEX - titik_pusat) * clamp(length(MODEL_MATRIX[3].xyz - CAMERA_POSITION_WORLD) * titik, 1.0, 9.0);
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_nl = NORMAL; v_w = CUSTOM0.rgb * CUSTOM0.rgb; v_k = int(CUSTOM0.a * 255.0 / 16.0 + 0.5); v_ins = COLOR.rgb;
	vec2 pt = ikut ? st_pemain : acu; vec2 sz = vec2(bungkus(atan(MODEL_MATRIX[3].y, MODEL_MATRIX[3].x) * R_ST - pt.x), MODEL_MATRIX[3].z + 4000.0 - pt.y); float jr = length(sz); if (jr < rentang.x || jr >= rentang.y) VERTEX = vec3(0.0);
	if (papan_jalan > 0.5) {
		float ps = atan(MODEL_MATRIX[3].y, MODEL_MATRIX[3].x) * R_ST; float av = floor(ps / 241.661 + 0.5); av = mod(av, 26.0) + 1.0;
		v_nama = vec3(av, clamp(floor((MODEL_MATRIX[3].z + 4000.0) / 250.0 + 0.5), 1.0, 30.0), abs(MODEL_MATRIX[0].z) < 0.7 * length(MODEL_MATRIX[0].xyz) ? 1.0 : 0.0);
	}
	v_acak = fract(sin(dot(floor(MODEL_MATRIX[3].xyz * 3.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	int k = v_k; float jarak = length(v_dunia - CAMERA_POSITION_WORLD); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	float ao = UV.x; float bk = UV.y; vec3 b = abs(v_nl);
	vec2 uv = b.y > 0.6 ? v_lok.xz : (b.x > b.z ? v_lok.zy : v_lok.xy); uv += v_acak * 3.7;
	vec3 d1 = texture(derau, uv * 0.33).rgb; vec3 d2 = texture(derau, uv * 2.1).rgb;
	vec3 col = v_w * mix(vec3(1.0), v_ins, k == 10 || k == 12 ? 1.0 : (k == 7 ? 0.0 : rona)); float kasar = 0.5; float logam = 0.0; float spek = 0.5; vec3 emi = vec3(0.0); vec2 dn = vec2(0.0); float lap = 0.0;
	float kaki = 1.0 - smoothstep(0.02, 0.35, v_lok.y);
	if (k == 0 || k == 2) {
		vec4 a = texture(kota_dasar, vec3(uv, 3.0)); float aus = (k == 2 ? 0.10 : 0.035) + 0.05 * (1.0 - ao) + 0.05 * kaki; aus = mix(-1.0, aus, aus_cat); float kl = smoothstep(aus - 0.02, aus + 0.03, a.a);
		col = mix(vec3(0.115, 0.060, 0.032) * (0.6 + 0.8 * d2.g), col * (0.86 + 0.24 * d1.r), kl); kasar = mix(0.88, 0.40 + 0.18 * d1.g, kl);
		if (k == 2) { kasar += 0.10; dn = (texture(kota_rinci, vec3(uv * 1.4, 6.0)).rg * 2.0 - 1.0) * 0.6; }
	} else if (k == 1) { logam = 0.55; kasar = 0.42 + 0.2 * d2.g; col *= 0.85 + 0.25 * d1.r; }
	else if (k == 3) { float s = texture(derau, vec2(v_lok.x * 0.35 + v_acak, v_lok.z * 9.0 + v_lok.y * 9.0)).g; float s2 = texture(derau, vec2(v_lok.x * 1.1, v_lok.z * 41.0 + v_lok.y * 37.0)).b; col *= 0.62 + 0.55 * s + 0.22 * s2; col = mix(col, vec3(dot(col, vec3(0.4))) * vec3(1.06, 1.0, 0.92), 0.35 * d1.b); kasar = 0.62 + 0.2 * s2; }
	else if (k == 4) { vec4 a = texture(kota_dasar, vec3(uv * 0.7, 2.0)); col *= a.rgb * 1.99; kasar = 0.88; }
	else if (k == 5) { col *= 0.8 + 0.4 * d2.r; kasar = 0.72; spek = 0.35; }
	else if (k == 8 || k == 12) { float s = 0.5 + 0.5 * sin(uv.x * 900.0) * sin(uv.y * 900.0); col *= (0.86 + 0.18 * d1.r) * mix(1.0, 0.92 + 0.12 * s, 1.0 - smoothstep(2.0, 8.0, jarak)); kasar = 0.92; spek = 0.25; }
	else if (k == 13) { col *= 0.80 + 0.40 * d2.g; col += vec3(0.02, 0.015, 0.005) * d2.b; kasar = 0.38 + 0.25 * d2.r; spek = 0.45; }
	else if (k == 14) { float l1 = texture(derau, uv * 5.3).g; float l2 = texture(derau, uv * 15.7 + 0.37).b; float l3 = texture(derau, uv * 1.3).r; float g = smoothstep(0.34, 0.62, l1 * 0.55 + l2 * 0.45); col *= mix(0.22, 1.35, g) * (0.75 + 0.5 * l3); col = mix(col, col * vec3(1.35, 1.12, 0.6), smoothstep(0.55, 0.75, l3) * 0.5); dn = vec2(l1 - 0.5, l2 - 0.5) * 3.2; kasar = 0.62; spek = 0.35; }
	else if (k == 9) { logam = 0.9; kasar = 0.16 + 0.16 * d2.g; }
	else if (k == 11) { vec4 a = texture(kota_dasar, vec3(uv / 1.5, 6.0)); vec4 r = texture(kota_rinci, vec3(uv / 1.5, 6.0)); col *= a.rgb * 1.99 * (0.85 + 0.3 * d1.r); kasar = r.b * 0.85; dn = r.rg * 2.0 - 1.0; }
	if (papan_jalan > 0.5 && k == 0 && v_w.g > 0.06 && v_w.r < 0.03 && jarak < 60.0) {
		bool sb_x = b.z > 0.5; vec2 p = vec2(sb_x ? v_lok.x * sign(v_nl.z) : -v_lok.z * sign(v_nl.x), v_lok.y - (sb_x ? 3.60 : 3.95)); bool st = sb_x == (v_nama.z > 0.5);
		float no = st ? v_nama.y : v_nama.x; int kt = st ? 2 : 3; int dg = no > 9.5 ? 2 : 1; float lb = 0.098; float tk = p.x / lb + float(kt + 1 + dg) * 0.5; int ke = int(floor(tk)); float g = -1.0;
		if (ke >= 0 && ke < kt) g = st ? (ke == 0 ? 26.0 : 27.0) : (ke == 0 ? 10.0 : ke == 1 ? 29.0 : 14.0);
		else if (ke > kt && ke <= kt + dg) g = dg == 1 ? no : (ke == kt + 1 ? floor(no / 10.0) : mod(no, 10.0));
		float y = p.y / 0.165 + 0.5; vec2 dx = vec2(dFdx(p.x) / lb / 34.0, dFdx(p.y) / 0.165); vec2 dy = vec2(dFdy(p.x) / lb / 34.0, dFdy(p.y) / 0.165);
		float h = g >= 0.0 && y > 0.0 && y < 1.0 ? textureGrad(huruf_pelat, vec2((g + clamp(fract(tk), 0.03, 0.97)) / 34.0, 1.0 - y), dx, dy).r : 0.0;
		vec2 tp = abs(p) - vec2(0.655, 0.135); float bg = smoothstep(-0.016, -0.012, max(tp.x, tp.y)) * (1.0 - smoothstep(-0.010, -0.006, max(tp.x, tp.y)));
		col = mix(vec3(0.010, 0.085, 0.042), vec3(0.78, 0.80, 0.78), max(h, bg)); kasar = 0.42; dn = vec2(0.0);
	}
	vec3 pantul = vec3(0.0); float naik = R_ST - length(v_dunia.xy);
	if (k == 6 || k == 10 || k == 9) {                                       // pantulan stasiun, dengan deret gedung sebagai cakrawala gelap
		vec3 r = reflect(-V, n); float up = dot(r, atas_di(v_dunia)); float c = clamp(dot(V, n), 0.0, 1.0);
		vec3 env = pantulan(v_dunia, r, k == 10 ? 0.05 : 0.02); vec3 cahaya = st_garis * 0.55 + st_ambien;
		float gd = texture(derau, vec2(atan(r.x * 0.0 + dot(r, vec3(0.0, 0.0, 1.0)), length(r.xy)) * 0.9 + v_dunia.z * 0.004, 0.31)).r; float kota = (1.0 - smoothstep(0.35 + 0.35 * gd, 0.42 + 0.35 * gd, up)) * smoothstep(-0.02, 0.03, up);
		env = mix(env, vec3(0.24, 0.20, 0.17) * cahaya * (0.5 + 0.7 * gd), kota * 0.85); env = mix(env, vec3(0.10) * cahaya, 1.0 - smoothstep(-0.06, 0.0, up)); env *= mix(0.35, 1.0, ao);
		if (k == 6) { float F = 0.06 + 0.94 * pow(1.0 - c, 5.0); col *= 0.8; pantul = env * F; kasar = 0.05; col += vec3(0.010) * d1.r; }
		else if (k == 10) {                                                  // cat mobil: lapisan bening di atas cat
			float F = 0.045 + 0.955 * pow(1.0 - c, 5.0); pantul = env * F; kasar = 0.38; col *= 0.94 + 0.08 * d1.g;
			float debu = smoothstep(0.35, 0.8, d1.b) * 0.25 + 0.55 * (1.0 - smoothstep(0.25, 0.62, v_lok.y)) * (0.5 + 0.7 * d2.g); col = mix(col, vec3(0.20, 0.18, 0.15), debu * 0.55); pantul *= 1.0 - 0.75 * debu;
		} else { pantul = env * v_w * 0.75; col *= 0.25; logam = 0.0; }
	} else if (k == 7) { emi = v_w * (nyala_tetap ? nyala_siang : nyala_siang + daya_malam * st_malam); col *= 0.6; kasar = 0.35; }
	if (kedip > 0.5 && k == 7) {                                              // tiap pipa neon hidup dari trafonya sendiri: beberapa redup atau berkedip
		float gr = floor(v_lok.y * 1.3) + floor(v_acak * 97.0); float h = fract(sin(gr * 12.9898) * 43758.5453); float t = fract(sin(floor(TIME * 13.0) * 3.77 + gr) * 24634.63);
		emi *= h > 0.965 ? step(0.35, t) * step(0.3, fract(TIME * 0.13 + h * 31.0)) + 0.04 : h > 0.93 ? 0.10 : 1.0; emi *= mix(0.80, 0.26, st_malam); emi *= mix(vec3(1.0), v_w / max(max(v_w.r, max(v_w.g, v_w.b)), 0.01), 0.35); col = col * 0.5; kasar = 0.12;
	} else if (k == 15) {                                                     // layar LED: gambar berganti tiap 9 detik, titik dioda terlihat dari dekat
		float tw = TIME / 9.0 + v_acak * 40.0; int ix = int(floor(tw)); float ft = fract(tw); vec2 u; float ganti = smoothstep(0.93, 1.0, ft); float bar = floor(UV.y * 40.0);
		float gl = step(0.93, ft) * (fract(sin(bar * 7.7 + float(ix)) * 4375.5) - 0.5) * 0.25;      // pergantian gambar: baris bergeser sesaat
		if (layar_jenis == 0) { u = vec2((clamp(UV.x / 0.25 + gl, 0.0, 1.0) + float((ix + int(v_acak * 4.0)) & 3)) * 0.25, (1.0 - UV.y / 0.5) * 0.44444); }
		else if (layar_jenis == 1) { int q = (ix + int(v_acak * 4.0)) & 3; vec2 w = vec2(clamp(UV.x / 0.5 + gl, 0.0, 1.0), 1.0 - (UV.y - 0.5) / 0.25); u = vec2((w.x + float(q & 1)) * 0.5, 0.44444 + (w.y + float(q >> 1)) * 0.22222); }
		else { float r = v_acak < 0.5 ? 0.0 : 1.0; u = vec2(fract(UV.x * 0.47 + TIME * 0.035 + v_acak), 0.88889 + (1.0 - UV.y + r) * 0.05555); }
		vec3 g = texture(iklan, u).rgb; vec2 dt = v_lok.xy / 0.028; float ld = 1.0 - smoothstep(0.15, 0.55, fwidth(dt.y)); vec2 fd = fract(dt) - 0.5; float titik_ = mix(1.0, 1.9 * smoothstep(0.46, 0.22, length(fd)), ld);
		emi = g * titik_ * mix(0.70, 1.25, st_malam) * (1.0 - 0.5 * ganti); col = vec3(0.012); kasar = 0.22; spek = 0.5;

	}
	col = mix(col, vec3(0.13, 0.115, 0.095), kaki * 0.35 * aus_cat * (k == 7 || k == 6 ? 0.0 : 1.0) * d1.g);
	if (jalan.w > 0.5 && jalan.y > 0.0 && v_lok.y > jalan.z * 0.56 && v_lok.y < jalan.z * 0.86 && abs(v_lok.x) > jalan.y * 0.45) { if (v_lok.z > jalan.x - 0.35) emi += vec3(1.0, 0.95, 0.86) * (0.35 + 7.0 * st_malam); else if (v_lok.z < 0.30 - jalan.x) emi += vec3(1.0, 0.03, 0.015) * (0.10 + 1.3 * st_malam + 3.0 * v_rem); }
	if (dn != vec2(0.0)) { vec3 t1 = normalize(cross(n, vec3(0.0, 0.0, 1.0) + n.yzx * 0.3)); vec3 t2 = cross(n, t1); n = normalize(n + (t1 * dn.x + t2 * dn.y) * (1.0 - smoothstep(6.0, 25.0, jarak))); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); }
	ALBEDO = col; ROUGHNESS = kasar; METALLIC = logam; SPECULAR = spek; EMISSION = emi + pantul; v_buka = bk;
	float dlm = step(0.001, langit2.r); IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao * 0.85 * (1.0 - 0.6 * dlm) + neon_kw3(v_dunia) * (1.0 - dlm) * (0.4 + 0.6 * ao) + langit2 * (0.42 + 0.58 * dot(n, atas_di(v_dunia))) * ao + st_garis * vec3(1.0, 0.93, 0.80) * tenda * (0.62 + 0.38 * dot(n, atas_di(v_dunia))) * (0.35 + 0.65 * ao) * (1.0 - smoothstep(2.0, 2.3, v_lok.y)), 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao * (k == 6 || k == 10 || k == 9 ? 0.0 : 1.0), 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_kota.gdshaderinc"
