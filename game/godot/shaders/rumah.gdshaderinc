// Wajah rumah: bahan dinding, atap, pintu, dan pantulan jalan perumahan. Dipakai fasad.gdshaderinc (rumah jauh, bagian dekat, dan atap memakai rumus yang sama).
// Tekstur: game/blender/scripts/rumah/tekstur_rumah.py. Petak: 0 papan, 1 sirap, 2 papan tegak, 3 aspal, 4 sabak, 5 seng, 6 genteng, 7 pelat gudang.
uniform sampler2DArray rumah_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rumah_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rumah_modul_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rumah_modul_bagian : filter_linear_mipmap_anisotropic, repeat_enable;
const float UBR[8] = {2.0, 2.0, 2.4, 2.0, 2.0, 1.8, 2.0, 2.4};
const vec2 RM_UK[11] = {vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(3.4, 2.9), vec2(5.5, 3.0)};
const vec3 RM_BK[11] = {vec3(0.68, 0.928, 2.32), vec3(0.68, 0.928, 2.32), vec3(0.68, 0.928, 2.32), vec3(0.68, 0.928, 2.32), vec3(0.68, 0.928, 2.32), vec3(0.68, 0.928, 2.32),
	vec3(0.5, 0.0, 2.1), vec3(0.5, 0.0, 2.1), vec3(0.5, 0.0, 2.1), vec3(0.5, 0.0, 2.1), vec3(1.5, 0.0, 2.3)};

// 0 papan sempit, 1 papan lebar, 2 sirap, 3 papan tegak, 4 bata, 5 plester; sama dengan RumahDekat.dinding() di GDScript.
int dinding_jenis(int n) { float q = acak(n, 31); return q < 0.34 ? 0 : q < 0.50 ? 1 : q < 0.64 ? 2 : q < 0.74 ? 3 : q < 0.88 ? 4 : 5; }
int jendela_rumah(int n) { int d = dinding_jenis(n); float q = acak(n, 32); if (d == 4) return 4; if (d == 5) return q < 0.55 ? 4 : 5; return q < 0.32 ? 0 : q < 0.58 ? 1 : q < 0.72 ? 2 : q < 0.88 ? 3 : 5; }
int pintu_jenis(int n) { return 6 + int(acak(n, 33) * 4.0); }
vec3 pintu_rumah(int g, int n) {
	float q = acak(n, 34);
	if (g == 9) return q < 0.5 ? vec3(0.60, 0.59, 0.55) : q < 0.7 ? vec3(0.52, 0.47, 0.38) : q < 0.85 ? vec3(0.15, 0.072, 0.036) : vec3(0.19, 0.20, 0.21);
	return q < 0.25 ? vec3(0.13, 0.055, 0.025) : q < 0.45 ? vec3(0.026, 0.075, 0.046) : q < 0.62 ? vec3(0.030, 0.062, 0.135) : q < 0.78 ? vec3(0.21, 0.022, 0.016) : q < 0.90 ? vec3(0.60, 0.585, 0.55) : vec3(0.022, 0.022, 0.024);
}

void dinding_rumah(int n, vec3 dd, float u, float y, vec2 dux, vec2 duy, vec3 dr, float dr2, out vec4 r, out vec3 wd, out int l) {
	int d = dinding_jenis(n); vec2 uv = vec2(u, -y); float gs = fract(float(n) * 0.137);
	if (d < 4) {
		int k = d < 2 ? 0 : d - 1; float ub = UBR[k] * (d == 1 ? 1.6 : 1.0); vec3 q = vec3(uv / ub + vec2(gs, 0.0), float(k));
		vec4 a = textureGrad(rumah_dasar, q, dux / ub, duy / ub); r = textureGrad(rumah_rinci, q, dux / ub, duy / ub);
		bool polos = d == 2 && acak(n, 35) < 0.45;                                // sirap aras tanpa cat: kelabu perak sampai cokelat
		vec3 cat = polos ? mix(vec3(0.22, 0.195, 0.165), vec3(0.27, 0.155, 0.085), acak(n, 36)) * (0.8 + 0.5 * dr.g) : dd;
		float tua = acak(n, 37); float aus = clamp((0.02 + 0.08 * tua * tua) * (0.4 + 1.1 * dr.b) + 0.05 * (1.0 - smoothstep(0.2, 1.2, y)) * tua, 0.0, 0.3);
		float utuh = polos ? 1.0 : smoothstep(aus - 0.015, aus + 0.02, a.a);
		wd = mix(vec3(0.20, 0.175, 0.145) * (0.8 + 0.4 * dr2), cat, utuh) * mix(vec3(1.0), a.rgb * 4.6, 0.95); l = polos ? 11 : 10; r.b += (1.0 - utuh) * 0.2;
	} else {
		int k = d == 4 ? 0 : 2; vec2 ub = d == 4 ? vec2(2.127, 2.032) : vec2(3.0); vec4 a = textureGrad(kota_dasar, vec3(uv / ub, float(k)), dux / ub, duy / ub); r = textureGrad(kota_rinci, vec3(uv / ub, float(k)), dux / ub, duy / ub);
		if (d == 4) { float q = acak(n, 36); vec3 w = q < 0.4 ? vec3(0.27, 0.095, 0.060) : q < 0.6 ? vec3(0.33, 0.165, 0.105) : q < 0.8 ? vec3(0.20, 0.082, 0.060) : dd * 0.9; vec3 ag = mix(vec3(1.0), a.rgb * 1.99, 0.75); wd = mix(w * ag, vec3(0.38, 0.355, 0.31) * ag, a.a * 0.85); l = 0; }
		else { wd = dd * mix(vec3(1.0), a.rgb * 1.99, 0.8); l = 2; }
	}
}

// Atap miring. uv = meter (x sepanjang bubungan, y naik ke bubungan). Warna mengikuti empat rona versi web.
int atap_jenis(int g, int n) { if (g == 5) return 5; if (g == 7) return 4; float q = acak(n, 38); return q < 0.18 ? 6 : q < 0.46 ? 3 : q < 0.60 ? 4 : q < 0.84 ? 3 : 5; }
void atap_rumah(int g, int n, vec2 uv, vec3 dr, float dr2, out vec3 col, out float kasar, out vec2 nt, out float ro, out float logam) {
	int k = atap_jenis(g, n); float q = acak(n, 38); float ub = UBR[k]; vec2 p = vec2(uv.x, -uv.y) / ub + vec2(fract(float(n) * 0.317), 0.0);
	vec4 a = texture(rumah_dasar, vec3(p, float(k))); vec4 r = texture(rumah_rinci, vec3(p, float(k)));
	vec3 w = g == 5 ? vec3(0.33, 0.07, 0.05) : g == 7 ? vec3(0.135, 0.145, 0.165) : q < 0.18 ? vec3(0.34, 0.125, 0.065) : q < 0.46 ? vec3(0.105, 0.108, 0.120) : q < 0.60 ? vec3(0.150, 0.158, 0.175) : q < 0.84 ? vec3(0.185, 0.128, 0.092) : (acak(n, 39) < 0.35 ? vec3(0.085, 0.14, 0.12) : acak(n, 39) < 0.6 ? vec3(0.24, 0.06, 0.045) : vec3(0.21, 0.225, 0.235));
	col = w * a.rgb * 4.65 * (0.82 + 0.36 * dr.r); kasar = r.b; nt = r.rg * 2.0 - 1.0; ro = r.a; logam = k == 5 ? 0.25 : 0.0;
	float tua = acak(n, 37);
	if (k != 5) { float lumut = smoothstep(0.62, 0.86, dr.b + 0.25 * dr2 - 0.12) * tua; col = mix(col, vec3(0.055, 0.075, 0.030) * (0.7 + 0.7 * dr2), lumut * 0.65); }
	col *= 1.0 - 0.28 * smoothstep(0.5, 0.8, texture(derau, vec2(uv.x * 0.55, uv.y * 0.03) + float(n) * 0.07).g) * (0.4 + tua);
}

// Deret rumah di seberang jalan (21 m) dan pohonnya di kaca jendela rumah.
vec3 pantul_perumahan(vec3 jauh, vec3 rl, float u, float y, int n, float kasar) {
	if (rl.z < 0.02) return jauh;
	float t = 21.0 / rl.z; float hh = y + rl.y * t; float a = u + rl.x * t; vec3 cahaya = st_garis * 0.62 + st_ambien;
	if (hh < 0.0) return (abs(t * rl.z - 10.0) < 0.0 ? vec3(0.1) : vec3(0.075, 0.095, 0.045)) * cahaya;
	int b = int(floor(a / 12.0)) + n * 3; float lk = fract(a / 12.0); float h = acak(b, 54) < 0.5 ? 5.6 : 8.5; float puncak_ = h + 2.4 * (1.0 - abs(lk - 0.45) / 0.45); float tepi = 0.7 + kasar * 9.0;
	float rumah = (1.0 - smoothstep(puncak_ - tepi, puncak_ + tepi, hh)) * step(lk, 0.9); float poh = acak(b, 55) < 0.7 ? 1.0 - smoothstep(2.0, 2.0 + tepi * 1.5, length(vec2(a - (floor(a / 12.0) + 0.92) * 12.0, (hh - 5.0) * 0.8))) : 0.0;
	vec3 w = hh > h ? vec3(0.13, 0.12, 0.12) : vec3(0.50, 0.47, 0.41) * (0.7 + 0.5 * acak(b, 56)); vec2 f = abs(fract(vec2(a / 3.0, hh / 2.9)) - 0.5); if (hh < h) w = mix(w, vec3(0.10, 0.11, 0.12), 0.75 * (1.0 - smoothstep(0.10, 0.30, f.x)) * (1.0 - smoothstep(0.14, 0.36, f.y)));
	vec3 c = mix(jauh, w * cahaya * 0.8, rumah); return mix(c, vec3(0.045, 0.085, 0.022) * cahaya, poh);
}

// ---- bangunan industri (gaya 4, 10: gudang dan hanggar; 6: tangki dan silo) ----
bool industri(int g) { return g == 4 || g == 10 || g == 6; }
// 0 seng gelombang tegak, 1 seng gelombang mendatar, 2 panel sandwich rata, 3 panel beton pracetak
int gudang_jenis(int n, float H) { float q = acak(n, 31); return H > 21.0 ? (q < 0.5 ? 3 : 2) : q < 0.44 ? 0 : q < 0.62 ? 1 : q < 0.84 ? 2 : 3; }
void dinding_gudang(int g, int n, vec3 dd, float u, float y, float H, float tinggi, vec2 dux, vec2 duy, vec3 dr, float dr2, out vec4 r, out vec3 wd, out int l) {
	int d = gudang_jenis(n, H); vec2 uv = vec2(u, -y); r = vec4(0.5, 0.5, 0.5, 1.0); l = 10; float fw = length(dux) + length(duy);
	vec3 cat = mix(dd, vec3(dot(dd, vec3(0.33))), 0.25);
	if (g == 6) {                                                              // tangki: pelat baja berlas, cincin 2,2 m, las tegak berselang
		vec4 m = textureGrad(kota_dasar, vec3(uv / 1.7, 3.0), dux / 1.7, duy / 1.7); float b = floor(y / 2.2); float x = u / 5.9 + 0.5 * mod(b, 2.0) + acak(n + int(b), 71);
		float e = max(fw, 0.012); float las = max(1.0 - smoothstep(0.010, 0.010 + e, abs(fract(y / 2.2 + 0.5) - 0.5) * 2.2), 1.0 - smoothstep(0.009, 0.009 + e, abs(fract(x + 0.5) - 0.5) * 5.9)) * min(1.0, 0.03 / e);
		float pel = acak(n * 3 + int(floor(x)) + int(b) * 7, 72); float aus = 0.02 + 0.06 * acak(n, 37) * dr.b; float utuh = smoothstep(aus - 0.01, aus + 0.02, m.a);
		wd = mix(vec3(0.16, 0.075, 0.035) * (0.6 + 0.8 * dr2), cat * (0.94 + 0.10 * pel), utuh) * (1.0 - 0.22 * las); r.b = mix(0.85, 0.40, utuh); r.g += 0.10 * las;
	} else if (d < 2) {
		vec2 q = d == 0 ? uv : uv.yx; vec2 dx_ = d == 0 ? dux : dux.yx; vec2 dy_ = d == 0 ? duy : duy.yx; vec4 a = textureGrad(rumah_dasar, vec3(q / 2.4, 7.0), dx_ / 2.4, dy_ / 2.4); r = textureGrad(rumah_rinci, vec3(q / 2.4, 7.0), dx_ / 2.4, dy_ / 2.4);
		if (d == 1) r.rg = vec2(r.g, r.r);
		float tua = acak(n, 37); float aus = (0.01 + 0.07 * tua) * (0.3 + 1.2 * dr.b); float utuh = smoothstep(aus - 0.015, aus + 0.02, a.a); wd = mix(vec3(0.17, 0.085, 0.045) * (0.6 + 0.8 * dr2), cat, utuh) * a.rgb * 4.6; r.b += 0.3 * (1.0 - utuh);
	} else {
		vec2 pn = d == 2 ? vec2(1.0, 6.0) : vec2(3.0, 3.6); vec2 f = abs(fract(uv / pn + 0.5) - 0.5) * pn; float e = max(fw, 0.008); float nat = (1.0 - smoothstep(0.010, 0.010 + e, min(f.x, f.y))) * min(1.0, 0.025 / e);
		int no = int(floor(uv.x / pn.x)) * 13 + int(floor(uv.y / pn.y)) * 7 + n; float pel = acak(no, 73);
		if (d == 2) { vec4 m = textureGrad(kota_dasar, vec3(uv / 1.7, 3.0), dux / 1.7, duy / 1.7); wd = cat * (0.95 + 0.08 * pel) * mix(vec3(1.0), m.rgb * 1.99, 0.35); r.b = 0.42; }
		else { vec4 m = textureGrad(kota_dasar, vec3(uv / 2.6, 2.0), dux / 2.6, duy / 2.6); r = textureGrad(kota_rinci, vec3(uv / 2.6, 2.0), dux / 2.6, duy / 2.6); wd = mix(cat, vec3(0.34, 0.33, 0.305), 0.55) * m.rgb * 1.99 * (0.90 + 0.16 * pel); }
		wd *= 1.0 - 0.75 * nat; r.a = 1.0 - 0.5 * nat;
	}
	if (tinggi < 0.88 && g != 6 && H > 1.35) { vec4 m = textureGrad(kota_dasar, vec3(uv / 2.2, 2.0), dux / 2.2, duy / 2.2); r = textureGrad(kota_rinci, vec3(uv / 2.2, 2.0), dux / 2.2, duy / 2.2); wd = vec3(0.30, 0.292, 0.272) * m.rgb * 1.99; }
}
vec3 cat_pintu_gudang(int n) { float q = acak(n, 34); return q < 0.35 ? vec3(0.44, 0.45, 0.455) : q < 0.55 ? vec3(0.055, 0.11, 0.18) : q < 0.75 ? vec3(0.30, 0.085, 0.045) : q < 0.9 ? vec3(0.10, 0.145, 0.115) : vec3(0.52, 0.36, 0.06); }
