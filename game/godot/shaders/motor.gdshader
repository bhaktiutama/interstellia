shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Motor dan pengendara (game/blender/scripts/motor). CUSTOM0 = (akar warna linear, bahan x 16 / 255); UV = (AO, keterbukaan); UV2 = koordinat rinci (jam, ban, jok, lensa).
// Bahan: 0 cat, 1 krom, 2 aluminium cor, 3 aluminium poles, 4 hitam, 5 karet, 6 kulit jok, 7 kaca, 8 muka jam, 9 lampu depan, 10 lampu belakang, 11 ban, 12 cakram, 13 kain, 14 sarung, 15 jaket.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray kota_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D jam_muka : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D gigi_atlas : filter_linear_mipmap, repeat_disable;
uniform vec3 pusat = vec3(0.0);           // titik nol mesh di kerangka motor
uniform float hidup = 0.0;                // 1 = mesin hidup
uniform float rem = 0.0;
uniform int gigi = 0;
uniform float lumpur = 0.35;              // debu ladang di bagian bawah
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_roda; varying vec3 v_nl; varying vec3 v_w; varying float v_buka; varying flat int v_k;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_roda = VERTEX; v_lok = VERTEX + pusat; v_nl = NORMAL; v_w = CUSTOM0.rgb * CUSTOM0.rgb; v_k = int(CUSTOM0.a * 255.0 / 16.0 + 0.5); }

float tri(vec3 p, vec3 b, int c) { vec3 r = texture(derau, p.zy).rgb * b.x + texture(derau, p.xz).rgb * b.y + texture(derau, p.xy).rgb * b.z; return r[c]; }

void fragment() {
	int k = v_k; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float jarak = length(CAMERA_POSITION_WORLD - v_dunia);
	float ao = clamp(UV.x, 0.0, 1.0); float bk = clamp(UV.y, 0.0, 1.0); vec3 b = abs(v_nl); b /= b.x + b.y + b.z; vec3 q = v_lok + pusat * 0.0;
	float d1 = tri(q * 2.3, b, 0); float d2 = tri(q * 11.0, b, 1); float d3 = tri(q * 47.0, b, 2); float dkt = 1.0 - smoothstep(1.5, 5.0, jarak);
	vec3 col = v_w; float kasar = 0.5; float logam = 0.0; float spek = 0.5; vec3 emi = vec3(0.0); float lapis = 0.0; vec3 lk = vec3(0.0);
	float alur = 1.0 - ao;                                          // kotoran mengumpul di sela
	if (k == 0) {                                                   // cat dengan lapisan bening, dua garis krem di tangki dan ekor
		float ax = abs(v_lok.x); float w = max(fwidth(v_lok.x), 1e-5);
		if (v_lok.y > 0.70 && v_lok.z < 0.42 && v_nl.y > 0.05) {
			float g = 1.0 - smoothstep(0.031 - w, 0.031 + w, ax); float t = smoothstep(0.0355 - w, 0.0355 + w, ax) * (1.0 - smoothstep(0.0380 - w, 0.0380 + w, ax));
			col = mix(col, vec3(0.62, 0.56, 0.43), g); col = mix(col, vec3(0.42, 0.27, 0.08), t);
		}
		col *= 0.93 + 0.12 * d1; kasar = 0.36; lapis = 1.0; float gores = smoothstep(0.80, 0.86, tri(vec3(q.x * 9.0, q.y * 9.0, q.z * 1.1), b, 1)) * dkt; col = mix(col, col * 1.25 + 0.01, gores * 0.12);
		lk = (vec3(d3, d2, d1) - 0.5) * 0.006;
	} else if (k == 1) { logam = 1.0; kasar = 0.07 + 0.10 * smoothstep(0.55, 0.8, d2); col *= 1.0 - 0.35 * alur; lk = (vec3(d2, d3, d1) - 0.5) * 0.008 * dkt; }
	else if (k == 2) { logam = 0.70; kasar = 0.46 + 0.16 * d2; col *= (0.80 + 0.30 * d1) * (1.0 - 0.55 * smoothstep(0.25, 0.9, alur)); col = mix(col, vec3(0.055, 0.045, 0.034), 0.45 * smoothstep(0.45, 0.95, alur) * (0.4 + d2)); lk = (vec3(d3, tri(q * 61.0, b, 0), d2) - 0.5) * 0.16 * dkt; }
	else if (k == 3) { logam = 1.0; kasar = 0.17 + 0.12 * d2; col *= 0.92 - 0.35 * alur; lk = (vec3(tri(vec3(q.x * 3.0, q.y * 90.0, q.z * 3.0), b, 0), d3, d2) - 0.5) * 0.028 * dkt; }
	else if (k == 4) { kasar = 0.34 + 0.16 * d2; col *= 0.85 + 0.3 * d1; lk = (vec3(d3, d2, d3) - 0.5) * 0.03 * dkt; }
	else if (k == 5) { kasar = 0.66 + 0.14 * d2; spek = 0.35; col *= 0.8 + 0.4 * d1; }
	else if (k == 6 || k == 14) {                                   // kulit: pori dan kerut halus, tepi lebih pudar
		float p1 = tri(q * 63.0, b, 0); float p2 = tri(q * 29.0, b, 2); col *= 0.72 + 0.35 * d1 + 0.25 * p1; col = mix(col, col * 1.7 + vec3(0.012, 0.008, 0.005), smoothstep(0.62, 0.85, d2) * 0.35 * ao); kasar = 0.40 + 0.24 * p1; lk = (vec3(p1, p2, tri(q * 57.0 + 3.0, b, 1)) - 0.5) * 0.42 * dkt;
		if (k == 6 && v_nl.y > 0.3) { float ax = abs(UV2.x); float jh = (1.0 - smoothstep(0.0006, 0.0016, abs(ax - 0.077))) * step(0.35, fract(UV2.y * 210.0)); col = mix(col, vec3(0.42, 0.33, 0.20), jh * dkt); }
	} else if (k == 8) {
		vec3 m = texture(jam_muka, UV2).rgb; vec2 g = (UV2 - vec2(0.5, 0.90)) / vec2(0.105, 0.105) + 0.5;
		if (g.x > 0.0 && g.x < 1.0 && g.y > 0.0 && g.y < 1.0) { float a = texture(gigi_atlas, vec2((float(gigi) + g.x) / 7.0, g.y)).r; m = mix(m, gigi == 0 ? vec3(0.12, 0.75, 0.25) : vec3(0.85, 0.82, 0.74), a * mix(0.25, 1.0, hidup)); }
		col = m * 0.92; kasar = 0.55; ao = 0.95; emi = m * vec3(1.0, 0.80, 0.52) * hidup * (0.02 + 0.30 * st_malam) * (1.0 - 0.5 * length(UV2 - 0.5));
	} else if (k == 9) {                                            // lensa: reflektor di balik kaca beralur
		float r = length(UV2) / 0.083; float al = 0.5 + 0.5 * sin(UV2.x * 900.0); col = vec3(0.30, 0.31, 0.32) * (0.55 + 0.45 * al) * (0.6 + 0.4 * (1.0 - r)); kasar = 0.10; lapis = 1.0; lk = vec3(0.05 * cos(UV2.x * 900.0), 0.0, 0.0);
		emi = vec3(1.0, 0.94, 0.82) * hidup * (1.6 + 9.0 * st_malam) * (0.35 + 1.4 * exp(-r * r * 3.0)) * (0.75 + 0.25 * al);
	} else if (k == 10) { kasar = 0.12; lapis = 1.0; bool l = v_w.r > 0.3 && v_w.g < 0.02 && v_lok.z < 0.0; float kot = 0.6 + 0.4 * sin(v_lok.x * 1100.0) * sin(v_lok.y * 1100.0); col *= kot; if (l) emi = vec3(1.0, 0.035, 0.015) * kot * (hidup * (0.25 + 1.0 * st_malam) + rem * 4.0); }
	else if (k == 11) {                                             // ban: kembangan di telapak, tulisan samar di dinding
		kasar = 0.82; spek = 0.3; col = vec3(0.020) * (0.8 + 0.5 * d2); float x = UV2.y; float u = UV2.x;
		if (abs(x) < 0.09) {
			float zz = abs(x - 0.0055 * (abs(fract(u / 0.052) - 0.5) * 4.0 - 1.0)); float a1 = 1.0 - smoothstep(0.0016, 0.0030, zz); float f2 = abs(fract((u - abs(x) * 0.85 + (x > 0.0 ? 0.026 : 0.0)) / 0.052) - 0.5) * 0.052; float a2 = (1.0 - smoothstep(0.0017, 0.0030, f2)) * smoothstep(0.012, 0.016, abs(x));
			float a = max(a1, a2) * (1.0 - smoothstep(6.0, 18.0, jarak)); col *= 1.0 - 0.75 * a; ao *= 1.0 - 0.65 * a; col = mix(col, vec3(0.115, 0.105, 0.090), (1.0 - a) * (0.35 + 0.35 * d1) * (1.0 - smoothstep(0.03, 0.055, abs(x))));
		} else { float r = length(v_roda.yz); col = mix(col, vec3(0.070, 0.062, 0.050), 0.45 * d1); lk.x = 0.12 * sin(r * 900.0) * dkt * step(0.27, r) * step(r, 0.285); }
	} else if (k == 12) {                                           // cakram berlubang
		float r = length(v_roda.yz); float a = atan(v_roda.y, v_roda.z); logam = 0.9; kasar = 0.30 + 0.10 * sin(r * 5200.0) * dkt; col = vec3(0.50, 0.50, 0.51) * (0.86 + 0.2 * d1); float lb = 0.0;
		for (int i = 0; i < 3; i++) { float rr = 0.7875 * 0.0 + (r > 0.1 ? floor(r / 0.0095) : 0.0); float br = r - (rr + 0.5) * 0.0095; float nn = 40.0; float s = (fract(a / 6.2831853 * nn + rr * 0.33) - 0.5) * 6.2831853 / nn * r; lb = max(lb, 1.0 - smoothstep(0.0024, 0.0030, length(vec2(br, s * 1.0)))); break; }
		col *= 1.0 - 0.95 * lb; ao *= 1.0 - 0.7 * lb;
	} else if (k == 13 || k == 15) {                                // kain jins dan jaket kanvas berlilin
		float tn = sin((q.x + q.y + q.z) * 2600.0) * sin((q.x - q.y + q.z * 0.6) * 2600.0); col *= 0.70 + 0.45 * d1 + 0.18 * d2 + 0.10 * tn * (1.0 - smoothstep(0.4, 1.2, jarak)); kasar = k == 13 ? 0.92 : 0.60 + 0.2 * d2; spek = k == 13 ? 0.2 : 0.4; lk = (vec3(tri(q * 19.0, b, 0), tri(q * 17.0, b, 1), d2) - 0.5) * 0.22; col *= 1.0 - 0.35 * alur;
	}
	if (lk != vec3(0.0)) n = normalize(n + (MODEL_MATRIX * vec4(lk, 0.0)).xyz);
	float kt = lumpur * (1.0 - smoothstep(0.05, 0.62, v_lok.y)) * smoothstep(0.30, 0.75, d1 * 0.6 + d2 * 0.5 + alur * 0.25); if (k != 8 && k != 9 && k != 10) { col = mix(col, vec3(0.20, 0.155, 0.105), kt * 0.55); kasar = mix(kasar, 0.9, kt * 0.7); logam *= 1.0 - kt * 0.6; lapis *= 1.0 - kt; }
	float lk2 = min(length(fwidth(n)) * 2.0, 0.65);                  // lengkung per piksel: pantulan di permukaan kecil dikaburkan supaya tidak berbintik
	vec3 r = reflect(-V, n); vec3 env = pantulan(v_dunia, r, max(kasar - 0.05, 0.0) + lk2); vec3 up = atas_di(v_dunia); float dr = dot(r, up);
	env = mix(env, vec3(0.085, 0.082, 0.075) * (st_garis * 0.8 + st_ambien), (1.0 - smoothstep(-0.35, 0.0, dr)) * 0.35); env = min(env, vec3(3.0)); env *= mix(0.25 + 0.75 * bk, 1.0, 0.35) * mix(0.30, 1.0, ao);
	if (lapis > 0.0) { float c = clamp(dot(V, n), 0.0, 1.0); vec3 e2 = min(pantulan(v_dunia, r, 0.02 + lk2), vec3(4.0)) * mix(0.30, 1.0, ao); emi += e2 * (0.045 + 0.955 * pow(1.0 - c, 5.0)) * lapis; env *= 0.35; }
	ALBEDO = col; ROUGHNESS = clamp(kasar, 0.05, 1.0); METALLIC = logam; SPECULAR = spek; EMISSION = emi; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_buka = bk;
	vec3 pantul = textureLod(st_lahan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 1.0 - (v_dunia.z + 4000.0) / 8000.0), 3.0).rgb * (st_garis * 0.55 + st_ambien * 0.4) * clamp(0.5 - 0.5 * dot(n, up), 0.0, 1.0);   // terang dari tanah di sekitarnya
	IRRADIANCE = vec4((cahaya_rata(v_dunia, n) * 0.9 + pantul * 0.7) * mix(ao, sqrt(max(ao, 0.0)), 0.4), 1.0); RADIANCE = vec4(env, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_kota.gdshaderinc"
