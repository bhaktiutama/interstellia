shader_type spatial;
render_mode cull_disabled;
// Kulit luar stasiun: blok 120 x 80 m atau 60 x 40 m yang dibelah acak, tipe segmen 500 m, jendela, palka, kisi. Rumus tata letak
// sama dengan hullMatX versi web (copper2.md 2.6); permukaannya ditambah panel 16 m bernormal supaya tetap tajam dari dekat.
// ragam: 0 kulit, 1 muka kerah end cap, 2 sisi dalam kerah
#include "luar.gdshaderinc"
uniform int ragam = 0;
uniform float seg[16];
const float R_L = 1080.0;
varying vec3 v_p;

float vn3(vec3 x) {
	vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
vec3 sil(vec2 c) { float a = c.y / R_L - PI; return vec3(cos(a) * R_L, sin(a) * R_L, c.x - 4000.0); }
float makro(vec3 q) { return 0.6 * vn3(q / 1400.0) + 0.3 * vn3(q / 520.0 + 7.0) + 0.1 * vn3(q / 260.0 + 13.0); }

void vertex() { v_p = VERTEX; }

void fragment() {
	float th = atan(v_p.y, v_p.x) + PI; vec3 Rad = normalize(vec3(v_p.xy, 0.0)), Tan = vec3(-Rad.y, Rad.x, 0.0), Zd = vec3(0.0, 0.0, 1.0);
	vec3 dasar = Rad, A1 = Zd, A2 = Tan; vec2 p = vec2(v_p.z + 4000.0, th * R_L);
	if (ragam == 1) { p = vec2(length(v_p.xy), th * R_L); dasar = vec3(0.0, 0.0, sign(v_p.z)); A1 = Rad; }
	if (ragam == 2) dasar = -Rad;
	vec2 dx = dFdx(p), dy = dFdy(p); if (abs(dx.y) > 3000.0) dx.y = 0.0; if (abs(dy.y) > 3000.0) dy.y = 0.0;
	float px = max(max(abs(dx.x) + abs(dy.x), abs(dx.y) + abs(dy.y)), 1e-4);
	float si = clamp(floor(p.x / 500.0), 0.0, 15.0), tip = ragam > 0 ? 1.0 : seg[int(si)], ta = clamp(p.x / 8000.0, 0.0, 1.0);
	vec2 B = ragam > 0 ? vec2(26.0, 40.0) : (tip < 0.5 ? vec2(120.0, 80.0) : vec2(60.0, 40.0));
	vec2 c0 = floor(p / B) * B, c1 = c0 + B, cc = (c0 + c1) * 0.5; vec3 q = sil(cc); float kls = 0.0, ind = 0.0;
	if (ragam > 0) kls = h21(c0 * 0.031) < 0.62 ? 0.0 : (h21(c0 * 0.047 + 3.1) < 0.75 ? 1.0 : 2.0);
	else {
		float tepi = 90.0 * (vn3(q / 160.0) - 0.5) + 40.0 * (vn3(q / 50.0 + 3.0) - 0.5), zl = cc.x - si * 500.0;
		if (cc.x > 6400.0 + tepi && cc.x < 6900.0 - tepi) { ind = 1.0; kls = 2.0; }
		else if (tip > 1.5 && tip < 2.5 && zl > 190.0 && zl < 270.0) kls = 2.0;
		else if (tip > 2.5 && tip < 3.5 && h21(floor(cc / 120.0) * 0.71 + 5.3) < 0.22) kls = 2.0;
		else if (((cc.x > 6180.0 + tepi && cc.x < 6400.0 + tepi) || (cc.x > 6900.0 - tepi && cc.x < 7120.0 - tepi)) && makro(q) + 0.25 > 0.62 && h21(c0 * 0.019 + 1.7) < 0.6) kls = 2.0;
		else {
			float v;
			if (tip < 0.5) { vec2 cq = (floor(cc / vec2(240.0, 160.0)) + 0.5) * vec2(240.0, 160.0); v = makro(sil(cq)) - 0.18 + 0.05 * (1.0 - ta) * (1.0 - ta); }
			else v = makro(q) + 0.08 * (h21(c0 * 0.037) - 0.5) + 0.06 * (1.0 - ta) * (1.0 - ta) + (tip > 0.5 && tip < 1.5 ? 0.06 : 0.0);
			kls = v < 0.58 ? 0.0 : (v < 0.80 ? 1.0 : 2.0);
		}
	}
	float padat = (ind > 0.5 || tip > 0.5) ? 1.0 : 0.0; vec2 a = c0, b = c1;
	for (int i = 0; i < 3; i++) {
		vec2 s = b - a; float pr = i == 0 ? mix(0.28, 0.92, padat) : mix(0.0, 0.62, padat);
		if (h21(a * 0.013 + b * 0.0071 + float(i) * 7.1) < pr && max(s.x, s.y) > 12.0) {
			float f = 0.3 + 0.4 * h21(a * 0.021 + b * 0.017 + 3.3);
			if (s.x > s.y) { float m = a.x + s.x * f; if (p.x < m) b.x = m; else a.x = m; }
			else { float m = a.y + s.y * f; if (p.y < m) b.y = m; else a.y = m; }
		}
	}
	float id = h21(a * 0.0137 + b * 0.0071 + 0.5); if (ind > 0.5 && h21(a * 0.029 + 9.1) < 0.14) kls = 1.0;
	vec2 sz = b - a, cp = (a + b) * 0.5; vec3 alb = kls < 0.5 ? vec3(0.70, 0.71, 0.72) : (kls < 1.5 ? vec3(0.34, 0.36, 0.385) : vec3(0.085, 0.09, 0.10));
	float fs = clamp(1.0 - (px - min(sz.x, sz.y) / 8.0) / max(min(sz.x, sz.y) / 4.0, 1e-3), 0.0, 1.0); alb *= mix(0.97, 0.88 + 0.16 * id, fs);
	// panel 16 m bernormal; tiap blok bergeser sendiri supaya tidak tampak berulang
	vec2 uv = (p + floor(vec2(id * 61.0, id * 137.0))) / 16.0; vec4 m = textureGrad(panel_m, uv, dx / 16.0, dy / 16.0); vec2 nn = textureGrad(panel_n, uv, dx / 16.0, dy / 16.0).xy * 2.0 - 1.0;
	float dekat = clamp(1.6 - px / 0.7, 0.0, 1.0);
	alb *= mix(1.0, 0.82 + 0.36 * m.b, dekat) * mix(1.0, m.r, 0.55 * dekat) * mix(1.0, 0.80, dekat * smoothstep(0.55, 0.95, m.a));
	float noda = vn3(vec3(p / vec2(260.0, 34.0), 3.0)) * 0.6 + vn3(vec3(p / vec2(60.0, 9.0), 7.0)) * 0.4; alb *= 1.0 - 0.16 * smoothstep(0.45, 0.8, noda);       // debu dan gosong memanjang
	vec3 em = vec3(0.0); float hv = h21(a * 0.043 + 2.2), fD = clamp(1.4 - px / 0.45, 0.0, 1.0), ks = kls < 0.5 ? 0.62 : 0.66;
	if (kls > 1.5 && sz.y > 7.0 && sz.x > 10.0 && hv < 0.78) {          // deret jendela
		float brs = sz.y > 20.0 ? 2.0 : 1.0, dyy = abs(p.y - cp.y); if (brs > 1.5) dyy = abs(dyy - 6.0);
		float u = (p.x - a.x - 1.0) / 3.2, wz = fract(u), jd = step(0.22, wz) * step(wz, 0.66) * step(dyy, 0.8) * step(a.x + 1.5, p.x) * step(p.x, b.x - 1.5);
		float bk = step(0.17, wz) * step(wz, 0.71) * step(dyy, 0.98) * step(a.x + 1.4, p.x) * step(p.x, b.x - 1.4);
		float ny = step(h21(vec2(floor(u), floor(p.y / 6.0)) * 0.37 + id * 7.0), 0.7), wk = clamp(1.5 - px / 0.9, 0.0, 1.0);
		float gor = 0.55 + 0.45 * smoothstep(-0.8, 0.5, dyy) * h21(vec2(floor(u), id * 9.0)) ;
		em = vec3(1.0, 0.70, 0.36) * 1.1 * mix(0.44 * (1.6 / sz.y) * brs * 0.42, jd * ny * gor, wk); alb = mix(alb, alb * 1.9, (bk - jd) * wk); alb = mix(alb, vec3(0.012, 0.014, 0.018), jd * wk); ks = mix(ks, 0.08, jd * wk); nn *= 1.0 - bk * wk;
	} else if (kls < 1.5 && hv < 0.28 && sz.x > 8.0 && sz.y > 6.0) {    // kisi pembuang panas
		vec2 lo = mix(a, b, 0.25), hi = mix(a, b, 0.75); float di = step(lo.x, p.x) * step(p.x, hi.x) * step(lo.y, p.y) * step(p.y, hi.y), g = fract((p.y - lo.y) / 1.6);
		alb *= 1.0 - mix(0.18, 0.62 * step(g, 0.42), fD) * di; nn += vec2(0.0, (g < 0.42 ? 0.0 : 0.5) * di * fD); nn *= mix(1.0, 0.5, di);
	} else if (kls < 1.5 && hv < 0.42 && min(sz.x, sz.y) > 6.0) {       // palka akses
		vec2 d2 = abs(p - cp); float h = max(d2.x, d2.y); alb *= 1.0 - fD * 0.55 * step(1.3, h) * step(h, 1.6) - fD * 0.08 * step(h, 1.3);
		alb = mix(alb, vec3(0.75, 0.25, 0.03), fD * step(1.6, h) * step(h, 1.78) * step(0.5, fract((p.x + p.y) * 1.2)));
	}
	float dz = min(p.x - a.x, b.x - p.x), dk = min(p.y - a.y, b.y - p.y), dm = min(dz, dk);
	float alur = (1.0 - smoothstep(0.12, 0.3 + px, dm)) * clamp(1.0 - px / 0.9, 0.0, 1.0), miring = (1.0 - smoothstep(0.0, 0.9, dm)) * 0.7 * clamp(1.0 - px / 1.35, 0.0, 1.0);
	vec3 ar = dz < dk ? A1 * (p.x - a.x < b.x - p.x ? -1.0 : 1.0) : A2 * (p.y - a.y < b.y - p.y ? -1.0 : 1.0);
	vec3 n = normalize(dasar + miring * ar + (A1 * nn.x - A2 * nn.y) * 0.9 * dekat); alb *= 1.0 - 0.6 * alur;
	if (ragam == 0) {                                                   // lampu navigasi
		vec2 u2 = vec2(p.y, p.x) / vec2(40.0, 60.0), cl = floor(u2), f = fract(u2) * vec2(40.0, 60.0) - vec2(20.0, 30.0); float ny = step(0.997, h21(cl + 7.0)), rj = length(f);
		em += ny * vec3(1.0, 0.45, 0.2) * (9.0 * smoothstep(1.4 + px, 0.6, rj) + 0.35 * exp(-rj * rj / 60.0));
	}
	ALBEDO = alb; ROUGHNESS = clamp(ks + (m.g - 0.5) * 0.4 * dekat, 0.05, 1.0); METALLIC = 0.12; SPECULAR = 0.2; EMISSION = em; AO = mix(1.0, m.r, dekat); AO_LIGHT_AFFECT = 0.35;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); IRRADIANCE = vec4(ambien_luar(n), 1.0); vec3 V = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz; RADIANCE = vec4(pantul_luar(reflect(-V, n)), 1.0); FOG = vec4(0.0);
}
