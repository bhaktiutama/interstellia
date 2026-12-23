shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Trem, bus, kereta Skyway, dan kapsul dari Blender (game/blender/scripts/kota/angkutan.py). COLOR = (akar warna linear, bahan x 16 / 255); UV = (AO, keterbukaan).
// Bahan: 0 cat, 1 cat berwarna jalur, 2 hitam kilap, 3 plastik, 4 karet, 5 lantai, 6 panel dalam, 7 kain kursi, 8 pegangan kuning, 9 baja, 10 logam cat, 11 lampu kabin, 12 lampu ujung, 13 lampu rem, 14 layar, 15 ban.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform vec3 warna = vec3(0.6);          // warna jalur bus, linear
uniform float arah = 1.0;                 // ujung mana yang di depan: +1 = +z
uniform float rem = 0.0;
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl; varying vec3 v_w; varying float v_buka; varying flat int v_k;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_lok = VERTEX; v_nl = NORMAL; v_w = COLOR.rgb * COLOR.rgb; v_k = int(COLOR.a * 255.0 / 16.0 + 0.5); }

float tri(vec3 p, vec3 b, int c) { vec2 u = b.x > b.y && b.x > b.z ? p.zy : (b.y > b.z ? p.xz : p.xy); return texture(derau, u)[c]; }

vec3 sekitar(vec3 r, float kasar, vec3 up3) {              // stasiun dengan deret gedung samar di cakrawala
	float up = dot(r, up3); vec3 e = pantulan(v_dunia, r, kasar); vec3 cahaya = st_garis * 0.55 + st_ambien;
	float gd = texture(derau, vec2(atan(r.z, length(r.xy)) * 0.9 + v_dunia.z * 0.004, 0.31)).r; float l = 0.05 + kasar * 0.6;
	e = mix(e, vec3(0.24, 0.20, 0.17) * cahaya * (0.5 + 0.7 * gd), (1.0 - smoothstep(0.30 + 0.30 * gd, 0.30 + 0.30 * gd + l, up)) * smoothstep(-0.02, 0.03, up) * 0.75);
	return mix(e, vec3(0.10, 0.098, 0.092) * cahaya, 1.0 - smoothstep(-0.10, 0.02, up));
}

void fragment() {
	int k = v_k; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float jarak = length(CAMERA_POSITION_WORLD - v_dunia); vec3 up = atas_di(v_dunia);
	float ao = clamp(UV.x, 0.0, 1.0); float bk = clamp(UV.y, 0.0, 1.0); vec3 b = abs(v_nl); vec3 q = v_lok; float dkt = 1.0 - smoothstep(2.0, 8.0, jarak);
	float d1 = tri(q * 0.7, b, 0); float d2 = tri(q * 5.0, b, 1); float d3 = dkt > 0.0 ? tri(q * 37.0, b, 2) : 0.5; vec3 col = v_w; float kasar = 0.5; float logam = 0.0; float spek = 0.5; vec3 emi = vec3(0.0); float lapis = 0.0; vec3 lk = vec3(0.0); float dalam = 0.0;
	if (!FRONT_FACING) { col = vec3(0.012); kasar = 0.95; spek = 0.1; ao *= 0.4; k = 99; }
	else if (k <= 1) { col = k == 1 ? warna : v_w; col *= 0.93 + 0.10 * d1; float debu = smoothstep(0.35, 0.8, d1) * 0.05 + 0.30 * (1.0 - smoothstep(0.15, 0.75, q.y)) * (0.4 + 0.8 * d2); float lel = smoothstep(0.55, 0.8, texture(derau, vec2(q.z * 0.9, q.y * 0.06)).g) * 0.10;
		col = mix(col, vec3(0.17, 0.15, 0.125), (debu + lel) * 0.6); kasar = 0.34 + 0.25 * debu; lapis = 1.0 - 0.7 * debu; lk = (vec3(d2, d1, tri(q * 3.0, b, 2)) - 0.5) * 0.004; }
	else if (k == 2) { kasar = 0.07 + 0.05 * d2; lapis = 1.0; }
	else if (k == 3) { kasar = 0.58 + 0.14 * d2; spek = 0.4; col *= 0.85 + 0.3 * d1; lk = (vec3(d3, d2, d1) - 0.5) * 0.08 * dkt; }
	else if (k == 4) { kasar = 0.72; spek = 0.35; }
	else if (k == 5) { vec2 u = q.xz * 40.0; float bt = 1.0 - smoothstep(0.24, 0.30, length(fract(u) - 0.5)); bt *= 1.0 - smoothstep(3.0, 9.0, jarak); float sr = step(0.86, texture(derau, q.xz * 9.0).b); col *= (0.80 + 0.3 * d1) * (1.0 + 0.22 * bt) + sr * 0.18; kasar = 0.46 + 0.2 * d2; lapis = 0.25; dalam = 1.0; col = mix(col, vec3(0.10, 0.09, 0.08), 0.35 * smoothstep(0.45, 0.8, texture(derau, q.xz * 0.35).g)); }
	else if (k == 6) { kasar = 0.42 + 0.12 * d2; col *= 0.95 + 0.07 * d1; lapis = 0.25; dalam = 1.0; }
	else if (k == 7) { vec2 u = (b.y > 0.5 ? q.xz : q.xy); float s = sin(u.x * 1500.0) * sin(u.y * 1500.0) * dkt; float bin = step(0.80, texture(derau, u * 6.0).r); float bin2 = step(0.80, texture(derau, u * 6.0 + 0.4).g); col = mix(col, vec3(0.62, 0.36, 0.08), bin * 0.75); col = mix(col, vec3(0.25, 0.42, 0.62), bin2 * 0.6); col *= (0.86 + 0.2 * d1) * (1.0 + 0.10 * s); kasar = 0.94; spek = 0.2; lk = (vec3(d3, tri(q * 41.0, b, 0), d2) - 0.5) * 0.25 * dkt; dalam = 1.0; }
	else if (k == 8) { kasar = 0.30 + 0.12 * d2; lapis = 0.6; dalam = 1.0; }
	else if (k == 9) { logam = 0.75; kasar = 0.26 + 0.2 * d2; col *= 0.8 + 0.25 * d1; }
	else if (k == 10) { kasar = 0.52 + 0.2 * d2; col *= 0.80 + 0.28 * d1; col = mix(col, vec3(0.16, 0.14, 0.12), 0.30 * smoothstep(0.4, 0.8, d1)); }
	else if (k == 11) { emi = v_w * mix(0.95, 2.6, st_malam); col *= 0.3; dalam = 1.0; }
	else if (k == 12) { bool dpn = v_lok.z * arah > 0.0; emi = dpn ? vec3(1.2, 1.15, 1.0) * (1.0 + 4.5 * st_malam) : vec3(0.5 + 1.8 * st_malam, 0.03, 0.02); col = vec3(0.02); kasar = 0.1; }
	else if (k == 13) { emi = vec3(1.0, 0.03, 0.015) * (0.15 + 1.2 * st_malam + rem * 4.0); col = vec3(0.10, 0.006, 0.004); kasar = 0.15; lapis = 0.8; }
	else if (k == 14) { emi = v_w * mix(1.6, 1.0, st_malam); col = vec3(0.006); kasar = 0.12; lapis = 0.4; }
	else if (k == 15) { kasar = 0.84; spek = 0.3; col = vec3(0.021) * (0.8 + 0.5 * d2); col = mix(col, vec3(0.085, 0.078, 0.066), 0.3 * smoothstep(0.35, 0.8, d1)); }
	if (lk != vec3(0.0)) n = normalize(n + (MODEL_MATRIX * vec4(lk, 0.0)).xyz);
	float kabur = min(length(fwidth(n)) * 1.6, 0.6); vec3 r = reflect(-V, n); float buka = mix(0.12 + 0.88 * bk, 1.0, 0.15) * mix(0.25, 1.0, ao);
	vec3 env = k > 90 ? vec3(0.0) : min(sekitar(r, clamp(kasar + kabur, 0.0, 1.0), up), vec3(3.0)) * buka;
	if (lapis > 0.0) { float c = clamp(dot(V, n), 0.0, 1.0); emi += min(sekitar(r, 0.02 + kabur + (dalam > 0.5 ? 0.3 : 0.0), up), vec3(3.5)) * buka * (0.043 + 0.957 * pow(1.0 - c, 5.0)) * lapis; env *= 0.45; }
	ALBEDO = col; ROUGHNESS = clamp(kasar, 0.05, 1.0); METALLIC = logam; SPECULAR = spek; EMISSION = emi; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_buka = bk;
	// ruang penumpang: lampu kabin plus cahaya siang yang masuk lewat jendela
	bool ruang = dalam > 0.5 || (k == 3 || k == 4) && abs(v_lok.x) < 1.2 && v_lok.y > 0.36; vec3 kabin = (vec3(1.0, 0.90, 0.74) * mix(0.10, 0.62, st_malam) + (st_garis * 0.42 + st_ambien * 0.9) * (0.55 + 0.45 * clamp(1.0 - abs(v_lok.y - 1.7) * 0.5, 0.0, 1.0))) * (0.35 + 0.65 * ao);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao * (ruang ? 0.35 : 0.9) + (ruang ? kabin : vec3(0.0)), 1.0); RADIANCE = vec4(env, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_kota.gdshaderinc"
