shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Rumah pemain dan isinya (game/blender/scripts/rumah/pemain.py). COLOR = (akar warna linear, bahan x 16 / 255); UV = (AO, keterbukaan); UV2 = akar dari (lampu ruangan / 3, cahaya langit yang masuk).
// Bahan: 0 plester, 1 cat dalam, 2 lantai kayu, 3 keramik, 4 teraso, 5 genteng, 6 kayu, 7 kain, 8 logam cat, 9 baja, 10 mengilap, 11 batu, 12 daun, 13 lampu rumah, 14 kaca gelap, 15 lampu umum.
uniform sampler2DArray kota_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray kota_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform sampler2D gambar : source_color, filter_linear_mipmap_anisotropic;
uniform int mode = 0;                       // 1 = lukisan dan papan nomor, 2 = layar TV
uniform float lampu = 1.0;                  // lampu rumah menyala
uniform float layar = 0.0;
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl; varying vec3 v_w; varying float v_buka; varying flat int v_k;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_lok = VERTEX; v_nl = NORMAL; v_w = COLOR.rgb * COLOR.rgb; v_k = int(COLOR.a * 255.0 / 16.0 + 0.5);
}

float acak1(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
// Nat petak ukuran s: 1 di nat, dihaluskan menurut piksel.
float nat(vec2 p, vec2 s, float t) { vec2 q = abs(fract(p / s + 0.5) - 0.5) * s; vec2 f = max(fwidth(p), 1e-4); vec2 e = 1.0 - smoothstep(vec2(t), vec2(t) + f, q); return max(e.x, e.y) * min(1.0, t * 2.0 / max(max(f.x, f.y), 1e-4)); }

void fragment() {
	int k = v_k; float jarak = length(v_dunia - CAMERA_POSITION_WORLD); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	float ao = UV.x; float bk = UV.y; float la = UV2.x * UV2.x * 3.0; float si = UV2.y * UV2.y;
	if (mode == 1) { ao = 1.0; bk = si; }
	vec3 b = abs(v_nl); vec2 uv = b.y > 0.6 ? v_lok.xz : (b.x > b.z ? v_lok.zy : v_lok.xy); vec2 uw = uv; uv.y = -uv.y;
	vec3 d1 = texture(derau, uv * 0.33).rgb; vec3 d2 = texture(derau, uv * 2.1).rgb;
	vec3 col = v_w; float kasar = 0.6; float logam = 0.0; float spek = 0.5; vec3 emi = vec3(0.0); vec2 dn = vec2(0.0); float kilap = 0.0;
	if (mode == 1) { col = texture(gambar, UV).rgb; kasar = 0.7; }
	else if (mode == 2) { emi = texture(gambar, UV).rgb * layar; col = vec3(0.01); kasar = 0.12; kilap = 1.0; }
	else if (k == 0) { vec4 a = texture(kota_dasar, vec3(uv / 3.0, 2.0)); vec4 r = texture(kota_rinci, vec3(uv / 3.0, 2.0)); col *= mix(vec3(1.0), a.rgb * 1.99, 0.55) * (0.94 + 0.12 * d1.r); kasar = 0.85; dn = (r.rg * 2.0 - 1.0) * 0.7;
		float curah = b.y < 0.5 ? smoothstep(0.45, 0.8, texture(derau, vec2(uv.x * 0.45, uv.y * 0.022)).g) : 0.0; col = mix(col, col * vec3(0.72, 0.69, 0.63), curah * 0.35 * step(0.3, bk)); }
	else if (k == 1) { col *= 0.97 + 0.06 * d1.r; kasar = 0.78; dn = (texture(derau, uv * 9.0).rg - 0.5) * 0.10; }
	else if (k == 2) {                                                         // parket ek 12 x 150 cm, sambungan acak, serat, pernis
		float br = floor(uw.y / 0.12); float x = uw.x + 1.5 * acak1(vec2(br, 3.0)); float kp = floor(x / 1.5); float ac = acak1(vec2(br, kp));
		float s = texture(derau, vec2(x * 0.45 + ac * 7.0, uw.y * 8.0 + ac * 3.0)).g; float s2 = texture(derau, vec2(x * 1.7 + ac, uw.y * 43.0)).b;
		col *= (0.72 + 0.42 * ac) * (0.70 + 0.42 * s + 0.20 * s2); float nt = nat(vec2(x, uw.y + 0.06), vec2(1.5, 0.12), 0.0012); col *= 1.0 - 0.7 * nt; kasar = 0.30 + 0.16 * s2 + 0.2 * d1.g * 0.5; kilap = 0.55; dn = vec2(0.0, (s2 - 0.5) * 0.10); }
	else if (k == 3) { vec2 p = b.y > 0.6 ? uw : vec2(uw.x, uw.y); vec2 u = vec2(0.6, 0.3); float ac = acak1(floor(p / u)); float nt = nat(p + u * 0.5, u, 0.0015); col *= 0.94 + 0.10 * ac + 0.05 * d1.r; col = mix(col, vec3(0.33, 0.325, 0.31), nt); kasar = mix(0.13 + 0.06 * d2.g, 0.85, nt); kilap = 1.0 - nt; }
	else if (k == 4) { vec2 q = uw * 55.0; vec2 c = floor(q); vec2 f = fract(q); float h = acak1(c); float r = length(f - 0.5 - 0.25 * vec2(acak1(c + 3.0) - 0.5, acak1(c + 7.0) - 0.5)); float bt = (1.0 - smoothstep(0.15 + 0.28 * h, 0.22 + 0.28 * h, r)) * (1.0 - smoothstep(2.5, 9.0, jarak));
		vec3 bc = h < 0.35 ? vec3(0.18, 0.15, 0.12) : h < 0.6 ? vec3(0.42, 0.30, 0.20) : vec3(0.75, 0.73, 0.68); col = mix(col * (0.92 + 0.12 * d1.r), bc, bt * 0.65); float nt = nat(uw, vec2(1.2), 0.002); col *= 1.0 - 0.45 * nt; kasar = 0.16; kilap = 1.0 - nt; }
	else if (k == 5) { float ac = acak1(floor(vec2(uw.x / 0.22, uw.y / 0.3))); col *= (0.70 + 0.55 * ac) * (0.8 + 0.4 * d2.r); col = mix(col, vec3(0.12, 0.13, 0.08), smoothstep(0.55, 0.85, d1.g) * 0.5); kasar = 0.82; }
	else if (k == 6) { vec2 p = b.x > b.y && b.x > b.z ? v_lok.zy : (b.y > b.z ? v_lok.xz : v_lok.xy); float s = texture(derau, vec2(p.x * 7.0, p.y * 0.42)).g; float s2 = texture(derau, vec2(p.x * 38.0, p.y * 1.3)).b; col *= 0.72 + 0.42 * s + 0.22 * s2; kasar = 0.36 + 0.18 * s2; kilap = 0.35; dn = vec2(s2 - 0.5, 0.0) * 0.12; }
	else if (k == 7) { vec2 q = uv * 900.0; float dk = 1.0 - smoothstep(0.6, 2.2, max(fwidth(q.x), fwidth(q.y))); float an = sin(q.x) * sin(q.y); col *= (0.90 + 0.14 * d1.r) * (1.0 + 0.16 * an * dk); kasar = 0.95; spek = 0.2; dn = (d2.rg - 0.5) * 0.35; col += col * pow(1.0 - clamp(dot(V, n), 0.0, 1.0), 3.0) * 0.35; }
	else if (k == 8) { col *= 0.92 + 0.12 * d2.r; kasar = 0.42 + 0.12 * d1.g; kilap = 0.3; }
	else if (k == 9) { float s = texture(derau, vec2(uv.x * 0.6, uv.y * 60.0)).g; col *= 0.80 + 0.25 * s; kasar = 0.30; logam = 0.35; kilap = 2.2; }
	else if (k == 10) { kasar = 0.12 + 0.05 * d1.g; kilap = 1.0; }
	else if (k == 11) { vec4 a = texture(kota_dasar, vec3(uv / 1.5, 6.0)); vec4 r = texture(kota_rinci, vec3(uv / 1.5, 6.0)); col *= mix(vec3(1.0), a.rgb * 1.99, 0.6) * (0.9 + 0.2 * d1.r); kasar = 0.35 + 0.4 * r.b; dn = (r.rg * 2.0 - 1.0) * 0.4; kilap = 0.5 * (1.0 - smoothstep(0.2, 0.6, bk)); }
	else if (k == 12) { col *= 0.80 + 0.4 * d2.g; kasar = 0.45; spek = 0.45; }
	else if (k == 13 || k == 15) { emi = v_w * (k == 13 ? mix(0.12, 3.4, lampu) : 3.4); col *= 0.6; }
	else if (k == 14) { kasar = 0.05; kilap = 1.0; if (v_w.r > 0.8) { kilap = 20.0; col = vec3(0.02); } }
	float bagi = k == 15 ? 1.0 : lampu; vec3 cl = vec3(1.0, 0.80, 0.56) * la * bagi * mix(2.6, 1.7, st_malam);
	if (kilap > 0.0) {                                                           // pantulan: daratan stasiun lewat bukaan, selebihnya ruangan itu sendiri
		vec3 r = reflect(-V, n); float c = clamp(dot(V, n), 0.0, 1.0); float luar = clamp(max(bk, si * 1.6), 0.0, 1.0);
		vec3 ruang = (cl * 0.55 + (st_garis * 0.55 + st_ambien) * si * 0.9) * vec3(0.80, 0.77, 0.70) * (0.55 + 0.45 * dot(r, atas_di(v_dunia)) * 0.8); vec3 env = mix(ruang, pantulan(v_dunia, r, kasar * 0.6), luar * (k == 14 || k == 9 || k == 10 ? 0.9 : 0.6));
		float F = kilap > 10.0 ? 0.9 : (0.04 + 0.96 * pow(1.0 - c, 5.0) * (1.0 - kasar)) * min(kilap, 1.0); if (k == 9) F = 0.55; emi += env * F * mix(0.4, 1.0, ao);
		if (k == 14 && v_w.b > 0.009 && v_w.b < 0.013) { float ny = step(0.45, acak1(floor(vec2(uw.x / 3.0, v_lok.y / 3.1)) + 5.0)); emi += vec3(1.0, 0.66, 0.34) * st_malam * ny * 0.9 * (0.6 + 0.5 * d2.g); }
	}
	if (dn != vec2(0.0)) { vec3 t1 = normalize(cross(n, vec3(0.0, 0.0, 1.0) + n.yzx * 0.3)); vec3 t2 = cross(n, t1); n = normalize(n + (t1 * dn.x + t2 * dn.y) * (1.0 - smoothstep(5.0, 22.0, jarak))); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); }
	ALBEDO = col; ROUGHNESS = kasar; METALLIC = logam; SPECULAR = spek * 0.6; EMISSION = emi; v_buka = bk;
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * mix(0.25, 1.0, bk) * max(si * 1.5, ao * bk) * 0.9 + (st_garis * 0.5 + st_ambien) * (si + (mode == 1 ? 0.0 : 0.075 * mix(0.6, 1.0, ao))) * 1.7 * (1.0 - bk) + cl * 0.62 * mix(0.82, 1.0, ao), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao * bk, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_kota.gdshaderinc"
