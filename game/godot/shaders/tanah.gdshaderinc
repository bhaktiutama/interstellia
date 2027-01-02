#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
#include "tumpah_toko.gdshaderinc"
// Permukaan silinder: titik diangkat dari peta tinggi 1.568 x 2.001 (4 m), warna dari peta lahan versi web (3,07 m per piksel),
// tepi jalan dari peta jalan (kontur 0,5), baris tanam dari peta ladang. petak = (s awal, za awal, lebar s, panjang za).
instance uniform vec4 petak;
uniform sampler2D tinggi : filter_nearest, repeat_enable;
uniform sampler2D lahan : source_color, filter_linear, repeat_enable;
global uniform float st_basah;
global uniform sampler2D st_isian : filter_nearest;
#include "halaman.gdshaderinc"
uniform sampler2D jalan : filter_linear, repeat_enable;
uniform sampler2D teduh : filter_linear_mipmap, repeat_enable, hint_default_black;     // ekspor/teduh.py: R kaki dinding, G jalan sempit
global uniform sampler2D st_rindang : filter_linear_mipmap, repeat_enable;      // bayangan tajuk pohon seluruh stasiun (pohon_nyata.gd), dipakai di luar jangkauan bayangan sungguhan
global uniform float st_siklus;            // siklus tanam 96 jam, 0..1
uniform sampler2D ladang : filter_nearest, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
#include "pantulan_jalan.gdshaderinc"
#include "basah.gdshaderinc"
uniform vec4 lahan_r[4]; uniform vec4 lahan_d[4]; uniform int jumlah_lahan = 0;      // lahan sewa pemain, sama dengan tanaman.gdshaderinc
uniform vec4 relung = vec4(-10.0, -9.0, 0.0, 0.0);   // lahan pemain (s0, s1, za0, za1): tanah olahan tanpa serasah
// permukaan (tekstur_jalan.py): 0 kerikil, 1 tanah padat, 2 aspal, 3 beton, 4 tanah olahan, 5 tanah berserasah daun jagung
uniform sampler2DArray jalan_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray jalan_rinci : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 v_dunia; varying vec3 v_sz;

float tinggi_di(ivec2 q) { return texelFetch(tinggi, ivec2(((q.x % 1568) + 1568) % 1568, clamp(q.y, 0, 2000)), 0).r; }

void vertex() {
	vec2 P = petak.xy + UV * petak.zw;
	ivec2 q = ivec2(round(vec2(P.x / KEL * 1568.0, P.y / 4.0)));
	float h = tinggi_di(q) - VERTEX.y;                    // VERTEX.y = rok penutup celah antar tingkat detail
	float th = P.x / R_ST; float c = cos(th); float s = sin(th);
	VERTEX = vec3((R_ST - h) * c, (R_ST - h) * s, P.y - 4000.0);
	float gs = (tinggi_di(q + ivec2(1, 0)) - tinggi_di(q - ivec2(1, 0))) / 8.014;
	float gz = (tinggi_di(q + ivec2(0, 1)) - tinggi_di(q - ivec2(0, 1))) / 8.0;
	NORMAL = normalize(vec3(-c, -s, 0.0) - gs * vec3(-s, c, 0.0) - gz * vec3(0.0, 0.0, 1.0));
	v_dunia = VERTEX; v_sz = vec3(P, h);
}

#ifdef TANPA_KAWASAN
#define NEON_TANAH vec3(0.0)
#else
#define NEON_TANAH neon_kw(v_sz.xy, 0.0)
#endif
float hash2(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float garis(float x, float w, float fw) { return 1.0 - smoothstep(w - fw, w + fw, abs(x)); }

float lonceng(float x) { return exp(-x * x); }
float acak2(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }

// Satu bahan jalan tanpa pola ulang yang kentara: dua cuplikan (yang kedua diputar 37 derajat, 0,71 kali) dicampur menurut derau lebar.
void bahan(float lapis, float ukuran, vec2 P, float camp, out vec4 dasar, out vec2 nr, out vec2 kr) {
	vec2 u = vec2(P.x, -P.y) / ukuran;
	const mat2 m = mat2(vec2(0.7986, 0.6018), vec2(-0.6018, 0.7986));
	float w = smoothstep(0.42, 0.58, camp);
	vec4 a = texture(jalan_dasar, vec3(u, lapis)); vec4 b = texture(jalan_dasar, vec3(m * u * 0.71 + 0.37, lapis));
	vec4 c = texture(jalan_rinci, vec3(u, lapis)); vec4 d = texture(jalan_rinci, vec3(m * u * 0.71 + 0.37, lapis));
	dasar = mix(a, b, w); nr = mix(c.rg * 2.0 - 1.0, (d.rg * 2.0 - 1.0) * m, w); kr = mix(c.ba, d.ba, w);
}

bool air_awal(vec3 c) { return c.b > c.r * 1.6 && c.b > c.g * 1.12; }
void fragment() {
	vec2 basahi = basah_di(v_sz.xy);
	vec2 P = v_sz.xy;
	if (abs(bungkus(P.x) ) > KEL * 0.5 - 15.0) discard;    // jendela Skyway
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec2 uv = vec2(P.x / KEL, 1.0 - P.y / 8000.0);
	vec3 lah = texture(lahan, uv).rgb; vec2 rm = texture(jalan, uv).rg;
	// halaman kota dari masker web: warna lahan diganti sebelum penggolongan, jadi beton dan aspalnya ikut bahan yang sama dengan pelataran dan jalan
	float parkir = 0.0; float kanstin = 0.0;
	if (di_halaman(P)) {
		vec2 ym = texture(st_halaman, uv_halaman(P)).rg;
		if (max(ym.r, ym.g) > 0.02) {
			float w = clamp((fwidth(P.x) + fwidth(P.y)) * 0.25, 0.02, 0.5); float bebas = 1.0 - smoothstep(0.3, 0.7, rm.r + rm.g); bebas *= 1.0 - smoothstep(0.0, 0.06, lah.b - max(lah.r, lah.g) * 1.1);
			float cC = smoothstep(0.5 - w, 0.5 + w, ym.r) * bebas; parkir = smoothstep(0.5 - w, 0.5 + w, ym.g) * bebas;
			lah = mix(lah, vec3(0.485, 0.456, 0.392), cC); lah = mix(lah, vec3(0.0685, 0.0742, 0.0844), parkir);
			kanstin = smoothstep(0.34 - w, 0.34 + w, ym.g) * (1.0 - smoothstep(0.50 - w, 0.50 + w, ym.g)) * bebas * (1.0 - cC);      // bibir beton 15 cm di tepi parkiran
			lah = mix(lah, vec3(0.50, 0.49, 0.46), kanstin);
		}
	}
	// trotoar kota di sepanjang jalan arteri dan kanstin granitnya (dihitung, bukan dilukis di peta warna)
	float swd = air_awal(lah) ? -1.0 : trotoar_d(P); float trot = 0.0; float kans = 0.0;
	float rambat = 0.0;
	if (swd > 4.6) {                                                          // rumput merambat ke tepi trotoar dan meninggalkan garis tanah: tepinya tidak pernah lurus sempurna
		float rb = 0.02 + 0.13 * smoothstep(0.42, 0.72, texture(derau, P / 1.9).g) + 0.05 * texture(derau, P / 0.37).b;
		if (swd > 5.0 - rb) swd = -1.0; rambat = smoothstep(0.16, 0.0, 5.0 - rb - swd) * step(0.0, swd);
	}
	if (swd >= 0.0) {
		float w = clamp((fwidth(P.x) + fwidth(P.y)) * 0.5, 0.01, 0.6); trot = 1.0; kans = 1.0 - smoothstep(0.17 - w, 0.17 + w, swd);
		lah = mix(vec3(0.360, 0.348, 0.315), vec3(0.40, 0.39, 0.37), kans); rm = vec2(0.0);
	}
	float jld = jalur_d(P);
	vec3 col = lah;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 T = vec3(-sin(P.x / R_ST), cos(P.x / R_ST), 0.0);
	float d0 = texture(derau, P / 97.0).r; float d1 = texture(derau, P / 11.0).g; float d2 = texture(derau, P / 1.7).b;
	float dekat = 1.0 - smoothstep(60.0, 400.0, jarak);
	float mx = max(col.r, max(col.g, col.b)); float mn = min(col.r, min(col.g, col.b));
	float jenuh = (mx - mn) / max(mx, 1e-3);
	float hijau = smoothstep(0.12, 0.3, jenuh);
	float kasar = 0.95;
#ifdef TANPA_LADANG
	const bool air = false;
#else
	bool air = v_sz.z < -3.2 || (col.b > col.r * 1.6 && col.b > col.g * 1.12);
#endif
	float fw = clamp(fwidth(P.x) + fwidth(P.y), 0.02, 3.0) / 3.07;
	float aspal = smoothstep(0.5 - 0.5 * fw, 0.5 + 0.5 * fw, max(rm.r, rm.g)); aspal = max(aspal, parkir);
#ifndef TANPA_LADANG
	if (air) {
		col = mix(vec3(0.030, 0.085, 0.085), vec3(0.012, 0.045, 0.07), smoothstep(-0.5, 1.0, d0));
		vec2 w1 = texture(derau, P / 23.0 + vec2(TIME * 0.012, 0.0)).rg - texture(derau, P / 23.0 + vec2(TIME * 0.012 + 0.01, 0.0)).rg;
		vec2 w2 = texture(derau, P / 5.3 - vec2(TIME * 0.05, TIME * 0.02)).gb - texture(derau, P / 5.3 - vec2(TIME * 0.05 + 0.02, TIME * 0.02)).gb;
		n = normalize(n + (T * (w1.x + w2.x * 0.4 * dekat) + vec3(0.0, 0.0, 1.0) * (w1.y + w2.y * 0.4 * dekat)) * 0.6 * mix(1.0, 0.18, smoothstep(25.0, 350.0, jarak)));
		vec2 rk = vec2(0.0);                                                  // riak: hujan (cincin acak) dan pemain yang berenang
		if (basahi.y > 0.05 && jarak < 40.0) for (int i = 0; i < 2; i++) { vec2 g = P * (1.6 + float(i) * 0.7) + float(i) * 3.3; vec2 c = floor(g); float t = TIME * 1.3 + hash2(c) * 7.0; float u = fract(t); vec2 q = fract(g) - 0.5 - (vec2(hash2(c + floor(t)), hash2(c + floor(t) + 5.5)) - 0.5) * 0.5; float l = length(q); rk += q / max(l, 0.01) * sin((l - u * 0.42) * 60.0) * exp(-abs(l - u * 0.42) * 26.0) * (1.0 - u) * 0.55 * basahi.x * (1.0 - smoothstep(15.0, 40.0, jarak)); }
		vec2 dp = vec2(bungkus(P.x - st_pemain.x), P.y - st_pemain.y); float lp = length(dp); if (lp < 9.0) rk += dp / max(lp, 0.1) * sin(lp * 5.5 - TIME * 5.0) * exp(-lp * 0.42) * 0.22 * smoothstep(0.2, 0.8, lp);
		n = normalize(n + T * rk.x + vec3(0.0, 0.0, 1.0) * rk.y);
		vec3 tp = texture(lahan, uv, 3.0).rgb; float tepi_ = 1.0 - smoothstep(0.0, 0.10, tp.b - max(tp.r, tp.g) * 0.95); float bh = texture(derau, P / 2.3 + vec2(TIME * 0.03, 0.0)).g * 0.6 + texture(derau, P / 0.7 - vec2(0.0, TIME * 0.05)).b * 0.4;
		col = mix(col, vec3(0.62, 0.66, 0.64), smoothstep(0.62, 0.74, bh + tepi_ * 0.14) * tepi_ * dekat * 0.7);      // buih di tepi
		kasar = 0.08; SPECULAR = 0.5;
	} else
#endif
	{
		// ladang: arah dan jenis baris dari peta ladang
		vec3 tani = vec3(0.0);
#ifndef TANPA_LADANG
		if (P.y > 3200.0 && P.y < 7850.0 && aspal < 0.5) {
			vec2 gs = (vec2(texture(derau, P / 6.1).g, texture(derau, P.yx / 5.3).g) - 0.5) * 0.9 * dekat;   // batas ladang tidak setajam penggaris
			tani = texture(ladang, vec2(uv.x + gs.x / KEL, 1.0 - (P.y + gs.y - 3200.0) / 4650.0)).rgb;
			bool sewa = false;
			for (int i = 0; i < jumlah_lahan; i++) {
				vec4 q = lahan_r[i]; if (P.x < q.x || P.x > q.y || P.y < q.z || P.y > q.w) continue;
				vec4 d = lahan_d[i]; float u = (P.y - q.z) / (q.w - q.z); bool ada = u >= d.z && u < d.w; sewa = true;
				tani = vec3(0.5, ada ? d.y * 0.80 - st_siklus : 0.0, ada ? d.x : 0.784);
				col = mix(vec3(0.150, 0.100, 0.062) * (0.75 + 0.6 * d1), col, ada ? smoothstep(0.15, 0.85, d.y) : 0.0);
			}
			if (tani.b > 0.4) {
				float a = tani.r * 3.14159; float x = dot(P, vec2(sin(a), cos(a)));
				float jr = tani.b < 0.56 ? 1.2 : 0.76; float lj = fwidth(x);
				float brs = 0.5 + 0.5 * cos(x / jr * 6.28318);
				float pd = 1.0 - smoothstep(jr * 0.25, jr * 0.6, lj);
				vec3 tnh = vec3(0.115, 0.075, 0.045) * (0.75 + 0.6 * d1);
				vec3 punggung = tani.b < 0.56 ? mix(col * 0.85, vec3(0.205, 0.140, 0.088) * (0.7 + 0.6 * d2), 0.75) : col * 1.15;      // punggung bajakan: tanah yang sudah mengering
				col = mix(col, mix(tnh, punggung, smoothstep(0.25, 0.75, brs + (d1 - 0.5) * 0.5)), pd * 0.85);
				// dari dekat: tanah gembur di sela tanaman
				float dkt = (1.0 - smoothstep(25.0, 90.0, jarak)) * smoothstep(0.45, 0.6, tani.b);
				if (abs(tani.b - 0.627) < 0.03) {                 // gandum: warna ladang ikut siklus tanam (palawija.gdshader)
					float ph = fract(st_siklus + tani.g); float l = dot(col, vec3(0.3, 0.6, 0.1)) * 3.4;
					vec3 wg = ph >= 0.82 ? vec3(0.40, 0.31, 0.17) : mix(mix(vec3(0.17, 0.17, 0.06), vec3(0.12, 0.24, 0.05), clamp(ph / 0.45, 0.0, 1.0)), vec3(0.58, 0.40, 0.14), smoothstep(0.45, 0.72, ph));
					col = mix(col, wg * clamp(l, 0.5, 1.4), 0.8);
				}
				if (dkt > 0.0) {
					bool milik = P.x > relung.x && P.x < relung.y && P.y > relung.z && P.y < relung.w || sewa; bool jg = abs(tani.b - 0.784) < 0.05 && !milik;
					vec4 b; vec2 bn; vec2 kr; bahan(jg ? 5.0 : 4.0, 2.0, P, texture(derau, P / 4.3).g, b, bn, kr);
					col = mix(col, b.rgb * (0.78 + 0.44 * d0) * (jg ? 0.72 : 0.95) * kr.y, dkt);
					n = normalize(n + (T * (bn.x + 0.16 * sin(x / jr * 6.28318) * sin(a)) + vec3(0.0, 0.0, 1.0) * (bn.y + 0.16 * sin(x / jr * 6.28318) * cos(a))) * dkt);
				}
				col *= mix(1.0 + 0.09 * (smoothstep(0.45, 0.55, fract(x / 24.0)) - 0.5) * (1.0 - smoothstep(500.0, 1500.0, jarak)) * 2.0, 1.0, dkt);  // jejak lajur mesin
			}
		}
#endif
		col *= mix(1.0, 0.72 + 0.56 * d0, 0.55 + 0.25 * hijau);
		col *= mix(1.0, 0.6 + 0.8 * d1, (0.25 + 0.10 * hijau) * dekat);
		col *= mix(1.0, 0.55 + 0.9 * d2, (0.2 + 0.4 * hijau) * (1.0 - smoothstep(8.0, 45.0, jarak)));
		// rumput dari dekat: lebih gelap dan lebih hijau dari warna peta, dengan rumpun dan helai
		if (hijau > 0.3 && (tani.b < 0.4 || jarak > 60.0)) { float r3 = texture(derau, P / 0.45).b; float rp = 1.0 - smoothstep(4.0, 30.0, jarak); col = mix(col, col * vec3(0.52, 0.66, 0.36) * (0.86 + 0.28 * d1) * mix(1.0, 0.45 + 1.1 * r3, rp), hijau * (1.0 - 0.75 * smoothstep(100.0, 900.0, jarak))); }
		if (hijau > 0.3 && tani.b < 0.2 && v_sz.z > -0.4 && jarak < 60.0) {   // tanah dan rumput kering di pangkal helai
			vec4 b; vec2 bn; vec2 kr; bahan(4.0, 1.3, P, d0, b, bn, kr);
			float dr = 1.0 - smoothstep(14.0, 55.0, jarak); col = mix(col, mix(b.rgb * vec3(0.52, 0.66, 0.28) * kr.y, col * 0.60, 0.48), dr * 0.85); n = normalize(n + (T * bn.x + vec3(0.0, 0.0, 1.0) * bn.y) * dr * 0.6);
			if (jarak < 22.0) {                                                 // helai pendek dan rebah di sela rumpun: tiga arah goresan halus, bukan alas polos
				float dh = 1.0 - smoothstep(9.0, 22.0, jarak); vec2 pa = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * P; vec2 pb = mat2(vec2(0.42, -0.91), vec2(0.91, 0.42)) * P;
				float h1 = texture(derau, vec2(P.x * 7.1, P.y * 1.3)).b; float h2 = texture(derau, vec2(pa.x * 8.3, pa.y * 1.5) + 0.37).g; float h3 = texture(derau, vec2(pb.x * 7.7, pb.y * 1.4) + 0.71).b;
				float hl = smoothstep(0.50, 0.78, max(h1, max(h2, h3))); col = mix(col, mix(col * 0.72, vec3(0.120, 0.185, 0.042) * (0.7 + 0.6 * d1), hl), dh * 0.80);
			}
		}
		if (hijau > 0.3 && tani.b < 0.2 && v_sz.z > -0.4) col *= mix(mix(1.0, 0.76, smoothstep(24.0, 70.0, jarak)), 1.0, smoothstep(150.0, 700.0, jarak)) * mix(vec3(1.0), vec3(1.04, 0.97, 0.92), smoothstep(24.0, 70.0, jarak));   // tanah di sela helai rumput (tumbuhan.gd)
		if (hijau > 0.3 && tani.b < 0.4) col = mix(col, col * vec3(1.12, 0.97, 0.7), smoothstep(0.45, 0.8, d0) * 0.6);
#ifndef TANPA_LADANG
		float hut = smoothstep(-4.0, 10.0, 234.0 - abs(bungkus(P.x - 2658.2))) * smoothstep(-4.0, 10.0, 340.0 - abs(P.y - 4600.0));   // lantai hutan: serasah daun, humus, dan lumut
		if (hut > 0.0 && hijau > 0.3 && jarak < 160.0) {
			vec4 b; vec2 bn; vec2 kr; bahan(5.0, 0.85, P, d1, b, bn, kr); vec3 lh = texture(lahan, uv).rgb; float setapak = smoothstep(0.98, 1.18, lh.r / max(lh.g, 1e-3) + (d2 - 0.5) * 0.10); float lm = smoothstep(0.58, 0.74, texture(derau, P / 9.0).b); float lb2 = texture(derau, P / 0.31).g;
			vec3 ser = mix(vec3(0.20, 0.125, 0.062), vec3(0.30, 0.20, 0.095), lb2) * (0.70 + 0.55 * d1) * (0.55 + 0.9 * dot(b.rgb, vec3(0.33)) / 0.12) * kr.y; ser = mix(ser, vec3(0.085, 0.13, 0.035) * (0.7 + 0.7 * lb2), lm * 0.75);
			ser = mix(ser, vec3(0.27, 0.205, 0.135) * (0.80 + 0.35 * d2), setapak * 0.85);      // jalan setapak: tanah padat yang terinjak, serasahnya tersapu ke tepi
			float kh = hut * (1.0 - smoothstep(90.0, 160.0, jarak)); col = mix(col, clamp(ser, 0.02, 0.4), kh * 0.9); n = normalize(n + (T * bn.x + vec3(0.0, 0.0, 1.0) * bn.y) * kh * 0.5);
		}
#endif
		// alas isian lahan kosong (isian_kota.gd): 1 ubin, 2 aspal, 3 lapangan, 4 tanah
		float alas = texelFetch(st_isian, ivec2(P), 0).r * 255.0;
		if (alas > 0.5) {
			vec3 ca = alas < 1.5 ? vec3(0.27, 0.255, 0.23) : alas < 2.5 ? vec3(0.085, 0.087, 0.09) : alas < 3.5 ? vec3(0.10, 0.17, 0.13) : vec3(0.13, 0.092, 0.06);
			col = ca * (0.75 + 0.3 * d0 + 0.3 * d2 * dekat); kasar = 0.9;
		}
		// jalan: aspal, garis tengah putus-putus, garis tepi
		vec3 asp = vec3(0.075, 0.078, 0.083) * (0.75 + 0.35 * d0 + 0.3 * d2 * dekat);
		if (aspal > 0.0) {
			float k = round(P.x / ART); float ds = P.x - k * ART; float kz = round(P.y / 250.0); float dz = P.y - kz * 250.0;
			float bl = mod(k, 26.0) == 0.0 ? 20.0 : 12.0;
			float simpang = max(step(abs(ds), bl + 2.0) * step(abs(dz), 14.0), 0.0);
			float fx = max(fwidth(P.x), 0.015); float fz = max(fwidth(P.y), 0.015);
			float mk = 0.0;
			if (rm.r > 0.5) {
				if (abs(ds) < bl) { mk = bl < 15.0 ? garis(ds, 0.08, fx) * step(0.5, fract(P.y / 12.0)) : 0.0; mk = max(mk, garis(abs(ds) - bl + 0.7, 0.07, fx)); }
				else if (kz <= 10.0) { mk = garis(dz, 0.08, fz) * step(0.5, fract(P.x / 12.0)); mk = max(mk, garis(abs(dz) - 11.3, 0.07, fz)); }
			}
			mk *= (1.0 - simpang) * (1.0 - smoothstep(150.0, 600.0, jarak)) * (0.6 + 0.4 * d1);
			float dk = 1.0 - smoothstep(50.0, 160.0, jarak);
			if (dk > 0.0) {
				// aspal terpakai: butir batu, jalur ban, tetes oli, tambalan, retak
				vec4 b; vec2 bn; vec2 kr; bahan(2.0, 1.5, P, d0, b, bn, kr);
				float dl = abs(ds) < bl ? abs(ds) : abs(dz);
				float trk = lonceng((abs(dl - 2.75) - 0.8) / 0.3) + lonceng((abs(dl - 8.25) - 0.8) / 0.3);
				float oli = (lonceng((dl - 2.75) / 0.35) + lonceng((dl - 8.25) / 0.35)) * smoothstep(0.45, 0.7, texture(derau, P / 19.0).g);
				{ float la = dot(b.rgb, vec3(0.333)); b.rgb *= (la > 0.078 ? 0.078 + (la - 0.078) * 0.12 : la) / max(la, 1e-3); }      // batu terang diredam: butirnya tetap ada, bukan taburan garam
				float usang = smoothstep(0.42, 0.66, texture(derau, P / 53.0).r); b.rgb = mix(vec3(0.078, 0.077, 0.075), b.rgb, 0.40 + 0.60 * usang); bn *= 0.45 + 0.55 * usang;      // retak bahan hanya kuat di ruas yang tua
				float lembut = smoothstep(2.0, 9.0, jarak); b.rgb = max(b.rgb, vec3(mix(0.040, 0.071, lembut))); kr.y = max(kr.y, mix(0.35, 0.96, lembut)); bn *= 1.0 - 0.92 * lembut;      // retak yang lebih tipis dari piksel tidak lagi jadi garis putus hitam
				vec3 a2 = b.rgb * (0.82 + 0.4 * d0) * (1.0 - 0.14 * trk) * (1.0 - 0.3 * oli);
				vec2 sl = floor(P / 7.0); float tamb = 0.0; float las = 0.0;
				if (acak2(sl + 41.0) < 0.10) {
					vec2 q = abs(P - (sl + 0.3 + 0.4 * vec2(acak2(sl + 5.0), acak2(sl + 9.0))) * 7.0) - 0.6 - 1.8 * vec2(acak2(sl + 13.0), acak2(sl + 17.0));
					float sd = max(q.x, q.y); tamb = 1.0 - smoothstep(-fx, fx, sd); las = 1.0 - smoothstep(0.02, 0.045 + fx, abs(sd + 0.02 * (d2 - 0.5)));
				}
				a2 *= mix(1.0, 0.72, tamb) * (1.0 - 0.45 * las);
				float cn = abs(d1 - 0.5) + 0.25 * abs(texture(derau, P / 4.1).g - 0.5);
				float rtk = (1.0 - smoothstep(0.0, 0.006 + fwidth(cn), cn)) * (0.006 / (0.006 + 1.5 * fwidth(cn))) * smoothstep(0.5, 0.62, texture(derau, P / 71.0).g) * (1.0 - smoothstep(6.0, 22.0, jarak)) * (1.0 - tamb);
				a2 *= 1.0 - 0.6 * rtk;
				a2 *= mix(1.0, kr.y, (0.30 + 0.50 * usang) * (1.0 - smoothstep(6.0, 40.0, jarak)));
				asp = mix(asp, a2, dk); mk *= mix(1.0, 0.45 + 0.65 * smoothstep(0.35, 0.75, b.a + d1 - 0.35), dk);
				n = normalize(n + (T * bn.x + vec3(0.0, 0.0, 1.0) * bn.y) * dk * aspal * 0.8 * (1.0 - 0.7 * las));
				kasar = mix(kasar, mix(0.80, kr.x - 0.16 * min(trk, 1.0) - 0.2 * oli, dk), aspal);
			} else kasar = mix(kasar, 0.80, aspal);
			asp = mix(asp, vec3(0.62, 0.62, 0.58), mk * 0.85);
			col = mix(col, asp, aspal);
		}
		// jalan melingkar dan pelataran terang: beton cor per petak 3 m, sambungan, noda, retak rambut
		vec3 ls = pow(lah, vec3(0.4545)); float lum = dot(ls, vec3(0.299, 0.587, 0.114));
		float sr = (max(ls.r, max(ls.g, ls.b)) - min(ls.r, min(ls.g, ls.b))) / max(max(ls.r, max(ls.g, ls.b)), 1e-3);
		float bet = (1.0 - smoothstep(0.145, 0.165, sr)) * smoothstep(0.38, 0.46, lum) * (1.0 - aspal) * (1.0 - smoothstep(70.0, 260.0, jarak));
		if (bet > 0.0) {
			vec4 b; vec2 bn; vec2 kr; bahan(3.0, 3.0, P, d0, b, bn, kr);
			vec2 pt = floor(P / 3.0); vec2 q = abs(fract(P / 3.0 + 0.5) - 0.5) * 3.0; vec2 fq = max(fwidth(P), 0.002);
			float nat = max(1.0 - smoothstep(0.012, 0.016 + fq.x, q.x), 1.0 - smoothstep(0.012, 0.016 + fq.y, q.y)) * (1.0 - smoothstep(0.25, 0.9, max(fq.x, fq.y)));
			float bibir = max(1.0 - smoothstep(0.02, 0.16, q.x), 1.0 - smoothstep(0.02, 0.16, q.y)) * (1.0 - smoothstep(20.0, 60.0, jarak));
			vec3 c2 = lah * b.rgb / vec3(0.392, 0.371, 0.328) * vec3(1.0, 0.975, 0.93) * 0.86;
			c2 *= (0.90 + 0.18 * acak2(pt + 101.0)) * (0.84 + 0.3 * d0) * (1.0 - 0.16 * smoothstep(0.5, 0.75, d1));
			c2 *= (1.0 - 0.62 * nat) * (1.0 - 0.13 * bibir * (0.4 + d1));
			float an = acak2(pt + 25.0) * 3.1416; vec2 fr = fract(P / 3.0) - 0.5 - 0.4 * (vec2(acak2(pt + 21.0), acak2(pt + 23.0)) - 0.5);
			float gr = abs(dot(fr, vec2(-sin(an), cos(an))) * 3.0 + 0.35 * (d1 - 0.5) + 0.08 * (d2 - 0.5));
			c2 *= 1.0 - 0.5 * step(acak2(pt + 3.0), 0.16) * (1.0 - smoothstep(0.003, 0.007 + fq.x, gr)) * (1.0 - smoothstep(10.0, 35.0, jarak));
			c2 *= mix(1.0, kr.y, 0.6 * (1.0 - smoothstep(6.0, 40.0, jarak)));
			col = mix(col, c2, bet); kasar = mix(kasar, kr.x, bet);
			n = normalize(n + (T * bn.x + vec3(0.0, 0.0, 1.0) * bn.y) * bet * 0.7);
		}
#ifndef TANPA_LADANG
		// cincin struktur tiap 1 km (web 3270): dek pelat baja 4 x 2,67 m berbordes, paku keling, dan strip kuning hitam di kedua tepi
		float krg = floor(P.y / 1000.0 + 0.5); float drz = P.y - krg * 1000.0; float drg = abs(drz);
		if (krg >= 1.0 && krg <= 7.0 && drg < 10.6) {
			vec2 pl = vec2(P.x / 4.0, (drz + 8.0) / 2.6667); vec2 id = floor(pl); vec2 q = (abs(fract(pl + 0.5) - 0.5)) * vec2(4.0, 2.6667); vec2 fq = max(fwidth(P), 0.002); float halus = 1.0 - smoothstep(0.02, 0.09, max(fq.x, fq.y));
			vec3 dek = vec3(0.225, 0.236, 0.250) * (0.86 + 0.28 * acak2(id + 7.0)) * (0.80 + 0.40 * d1) * (0.92 + 0.16 * d2);
			float sam = max(1.0 - smoothstep(0.012, 0.016 + fq.x, q.x), 1.0 - smoothstep(0.012, 0.016 + fq.y, q.y)) * (1.0 - smoothstep(0.3, 1.0, max(fq.x, fq.y)));
			vec2 bd = P * 9.0; vec2 bi = floor(bd); vec2 bf = fract(bd) - 0.5; float sg = mod(bi.x + bi.y, 2.0) < 0.5 ? 1.0 : -1.0; vec2 bq = vec2(bf.x + sg * bf.y, bf.x - sg * bf.y) * 0.7071; float bord = smoothstep(1.0, 0.55, length(bq / vec2(0.46, 0.13))) * halus;      // bordes
			vec2 kl = vec2(abs(fract(P.x / 0.5 + 0.5) - 0.5) * 0.5, q.y - 0.10); float paku = smoothstep(0.024, 0.012, length(kl)) * halus;
			float aus = smoothstep(0.45, 0.8, d1 * 0.6 + texture(derau, P / 37.0).g * 0.5) * (1.0 - smoothstep(3.0, 7.0, drg)); float karat = smoothstep(0.62, 0.86, texture(derau, P / 5.7).b * 0.8 + 0.25 * texture(derau, P / 23.0).r + 0.30 * sam + 0.10 * (d2 - 0.5)) * 0.60;
			dek = mix(dek, vec3(0.30, 0.31, 0.32), 0.55 * bord * (0.4 + aus) + 0.5 * paku); dek = mix(dek, vec3(0.16, 0.075, 0.035) * (0.7 + 0.6 * d2), karat * (1.0 - 0.6 * bord)); dek *= 1.0 - 0.7 * sam;
			float tepi_r = smoothstep(8.0, 8.05 + fq.y, drg); float hz = smoothstep(0.5 - fq.x, 0.5 + fq.x, abs(fract((P.x + drg) / 1.2) - 0.5) * 2.0); float cat = hz * step(8.35, drg) * (1.0 - step(9.75, drg)) * (1.0 - 0.75 * smoothstep(0.55, 0.75, d2 * 0.5 + d1 * 0.5));
			vec3 ec = mix(vec3(0.028, 0.029, 0.032) * (0.8 + 0.5 * d1), vec3(0.62, 0.40, 0.035) * (0.75 + 0.4 * d1), cat); dek = mix(dek, ec, tepi_r);
			float ms = 1.0 - smoothstep(10.2, 10.6, drg + (d2 - 0.5) * 0.3 * dekat); col = mix(col, dek, ms); kasar = mix(kasar, mix(0.62 - 0.18 * aus + 0.25 * karat, 0.7, tepi_r), ms); METALLIC = ms * (1.0 - tepi_r) * 0.35 * (1.0 - karat);
			n = normalize(mix(n, atas_di(v_dunia), ms * 0.8)); vec2 bn2 = bq * bord * (1.0 - bord) * 4.0; n = normalize(n + (T * (bn2.x + bn2.y * sg) + vec3(0.0, 0.0, 1.0) * (bn2.x * sg - bn2.y)) * 0.8 * ms * (1.0 - tepi_r));
		}
		// jalan tanah ladang (setiap arteri genap): dua alur roda padat, punggung tengah dan tepi berkerikil
		float kt = round(P.x / ART); float dx = P.x - kt * ART; float dt = abs(dx);
		if (P.y > 3200.0 && P.y < 7850.0 && !(P.y > 6400.0 && P.y < 6900.0) && mod(kt, 2.0) < 0.5 && mod(kt, 26.0) > 0.5 && dt < 4.0 && jarak < 400.0) {
			float g1 = texture(derau, P / 6.5).g; float g2 = texture(derau, P / 2.3).g;
			float jt = (1.0 - smoothstep(-0.16, 0.16, dt - 2.75 - (g1 - 0.5) * 1.3 - (g2 - 0.5) * 0.5)) * (1.0 - smoothstep(120.0, 400.0, jarak));
			float geser = (texture(derau, vec2(0.31, P.y / 61.0)).g - 0.5) * 0.5; float ar = abs(dx + geser) - 1.0; ar = abs(ar);
			float alur = 1.0 - smoothstep(0.16, 0.46, ar + (g2 - 0.5) * 0.25);
			vec4 b0; vec2 n0; vec2 k0; bahan(0.0, 1.5, P, d0, b0, n0, k0);
			vec4 b1; vec2 n1; vec2 k1; bahan(1.0, 2.0, P, d1, b1, n1, k1);
			float isi = smoothstep(0.35, 0.75, g1) * 0.55 + 0.45 * smoothstep(1.2, 2.4, dt) + 0.15;  // banyaknya kerikil
			float w = smoothstep(-0.12, 0.12, b0.a - b1.a + (isi - 0.62) - alur * 0.75);
			vec3 c3 = mix(b1.rgb, b0.rgb, w); vec2 n3 = mix(n1, n0, w); vec2 k3 = mix(k1, k0, w);
			c3 *= (0.78 + 0.44 * d0) * (1.0 - 0.20 * alur) * mix(vec3(1.0), vec3(0.80, 0.84, 0.72), (1.0 - smoothstep(0.1, 0.5, dt)) * 0.7);
			c3 *= mix(1.0, k3.y, 0.85 * (1.0 - smoothstep(8.0, 60.0, jarak)));
			float sisi = sign(dx + geser) * sign(abs(dx + geser) - 1.0) * smoothstep(0.05, 0.26, ar) * (1.0 - smoothstep(0.26, 0.55, ar));  // dinding alur
			n3.x -= sisi * 0.22;
			col = mix(col, c3, jt); kasar = mix(kasar, k3.x, jt);
			n = normalize(n + (T * n3.x + vec3(0.0, 0.0, 1.0) * n3.y) * jt * (1.0 - smoothstep(60.0, 200.0, jarak)));
		}
#endif
		// kanstin: garis beton 15 cm bersambungan 3 m; di arteri menempel di trotoar, di jalan lokal di tepi peta jalan
		{
			float lw = clamp((fwidth(P.x) + fwidth(P.y)) * 0.5, 0.01, 0.6); float red = max(rm.r, rm.g); float tj = (0.5 - red) * 3.07;      // jarak dari tepi aspal ke luar (m)
			float tepi = trot > 0.5 ? kans : smoothstep(-lw, lw, tj) * (1.0 - smoothstep(0.16 - lw, 0.16 + lw, tj)) * step(P.y, 2700.0) * step(0.02, red);
			vec3 kb = vec3(0.385, 0.380, 0.360) * (0.78 + 0.34 * d1 + 0.16 * d2);
			float naik = trot > 0.5 ? swd : tj; kb *= mix(1.0, 0.42, (1.0 - smoothstep(0.0, 0.05, naik)) * (1.0 - smoothstep(6.0, 40.0, jarak)));      // muka kanstin yang jatuh ke aspal
			tepi *= 1.0 - smoothstep(250.0, 700.0, jarak); col = mix(col, kb, tepi); kasar = mix(kasar, 0.82, tepi);
			// talang: aspal kotor 40 cm di kaki kanstin
			col *= 1.0 - 0.34 * aspal * smoothstep(-0.55, -0.05, tj) * (0.6 + 0.6 * d1) * (1.0 - smoothstep(60.0, 200.0, jarak));
		}
		// jalur taman: kerikil padat, tepi bergelombang, tanah aus dan rumput tipis di pinggirnya
		if (jld < 1.4 && P.y < 3298.0) {
			float g1 = texture(derau, P / 2.9).g; float g2 = texture(derau, P / 0.8).b; float pdn = jld + (g1 - 0.5) * 0.7 + (g2 - 0.5) * 0.22; float w = clamp(fwidth(jld) * 0.5, 0.04, 0.6);
			float pm = 1.0 - smoothstep(-w, w + 0.08, pdn); float rim = (1.0 - smoothstep(0.1, 1.1, pdn)) * (1.0 - pm);
			vec4 b; vec2 bn; vec2 kr; bahan(0.0, 1.4, P, d0, b, bn, kr); vec3 kk = b.rgb / max(dot(b.rgb, vec3(0.33)), 0.02) * 0.26 * vec3(1.05, 0.98, 0.84) * (0.55 + 0.45 * dot(b.rgb, vec3(0.33)) / 0.16) * (0.84 + 0.32 * d0); kk = clamp(kk, 0.03, 0.55) * mix(1.0, kr.y, 0.7 * (1.0 - smoothstep(8.0, 60.0, jarak)));
			col = mix(col, vec3(0.20, 0.155, 0.10) * (0.7 + 0.6 * d2), rim * 0.70); col = mix(col, kk, pm); kasar = mix(kasar, 0.92, pm);
			n = normalize(n + (T * bn.x + vec3(0.0, 0.0, 1.0) * bn.y) * pm * (1.0 - smoothstep(30.0, 90.0, jarak)) * 0.9);
		}
		// tebing sungai
		
		col = mix(col, vec3(0.20, 0.185, 0.16) * (0.6 + 0.8 * d1), smoothstep(0.2, 1.2, -v_sz.z));
	}
	if (!air) { float jh = smoothstep(200.0, 1500.0, jarak); col = mix(col, mix(vec3(dot(col, vec3(0.30, 0.59, 0.11))) * vec3(1.02, 1.0, 0.90), col, 0.62), jh); }   // warna memudar oleh udara dan butir tanah
#ifdef TANPA_KAWASAN
	const float kwc = 0.0; float bsh = basahi.x;
#else
	float kwc = air || P.y > 600.0 || jarak > 900.0 ? 0.0 : kadar_kw(0, P); float bsh = max(basahi.x, kwc * 0.80);      // jalan cyberpunk: aspal dan trotoar lebih gelap, kotor, dan selalu menyimpan genangan
	if (kwc > 0.0) { float kt = smoothstep(0.40, 0.75, texture(derau, P / 5.3).g * 0.7 + texture(derau, P / 1.3).b * 0.3); col *= mix(vec3(1.0), mix(vec3(0.50, 0.49, 0.50), vec3(1.10, 1.08, 1.07), 1.0 - st_malam) * mix(1.0, mix(0.72, 0.55, st_malam), kt), kwc * (1.0 - 0.45 * aspal)); }
	float kwm = air || P.y > 600.0 || jarak > 900.0 || kwc > 0.0 ? 0.0 : kadar_kw(1, P); if (kwm > 0.0) { float la = dot(col, vec3(0.3, 0.5, 0.2)); col = mix(col, mix(vec3(la), col, 0.35) * vec3(1.06, 1.03, 0.97) * mix(1.22, 1.55, aspal), kwm * (1.0 - 0.0)); }      // jalan modern future: lebih bersih dan lebih terang
#endif
	bool lembap = bsh > 0.02 && !air; float ge = 0.0;
	if (lembap) {                                             // tanah basah dan genangan sesudah hujan (hujan.gd)
		vec3 atas = atas_di(v_dunia); ge = max(genangan(v_sz.xy, basahi.x), kwc > 0.0 ? 0.92 * smoothstep(0.1, 0.6, kwc) * genang_kw(derau, v_sz.xy) : 0.0) * step(0.55, kasar) * smoothstep(0.80, 0.95, dot(n, atas)); ge = mix(smoothstep(0.55, 1.0, ge) * 0.30, ge, clamp(aspal, 0.0, 1.0));      // trotoar miring ke selokan: airnya tipis, bukan genangan
		
		col *= 1.0 - bsh * mix(0.25, 0.45, smoothstep(0.55, 0.8, kasar)); kasar = mix(kasar, min(kasar, 0.38), max(basahi.x, bsh * 0.55) * 0.7 * (1.0 - 0.6 * smoothstep(25.0, 90.0, jarak))); kasar = mix(kasar, 0.04, ge); col *= 1.0 - 0.35 * ge; vec2 rk = basahi.y > 0.02 && ge > 0.0 && jarak < 32.0 ? cincin_hujan(v_sz.xy, jarak, basahi.y) * 0.05 * ge : vec2(0.0);
		n = normalize(mix(n, atas, ge) + T * rk.x + vec3(0.0, 0.0, 1.0) * rk.y);
	}
	col = mix(col, vec3(0.070, 0.058, 0.040), rambat * 0.6);
	ALBEDO = col; ROUGHNESS = kasar;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec3 up = atas_di(v_dunia);
	vec2 tdh = texture(teduh, uv).rg; float buka_t = clamp(1.0 - 0.75 * tdh.r - 0.45 * tdh.g, 0.30, 1.0); ALBEDO *= mix(1.0, buka_t, 0.35);      // kaki gedung dan jalan sempit menerima lebih sedikit cahaya pantul
	if (!air) { float rd = texture(st_rindang, vec2(v_sz.x / KEL, v_sz.y / 8000.0)).r * smoothstep(34.0, 50.0, jarak); ALBEDO *= 1.0 - 0.72 * rd; }
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * buka_t + (air ? vec3(0.0) : tumpah_toko(v_sz.xy) + NEON_TANAH), 1.0);
	vec3 Rr = reflect(normalize(v_dunia - CAMERA_POSITION_WORLD), n);
	float gl = max(dot(normalize(vec3(Rr.xy, 0.0) + 1e-5), up), 0.0);
#ifndef TANPA_LADANG
	if (air) {                                                                // ombak yang lebih kecil dari satu piksel: pantulannya memanjang ke atas, bukan bercak; enam arah dirata-rata
		float jx = smoothstep(30.0, 260.0, jarak); vec3 arah = normalize(v_dunia - CAMERA_POSITION_WORLD); vec3 rb = reflect(arah, normalize(mix(n, up, 0.92 * jx)));
		float dasar = max(0.012 - dot(rb, up), 0.0); float sg = mix(0.05, 0.42, smoothstep(8.0, 420.0, jarak)); vec3 jml = vec3(0.0);
		for (int i = 0; i < 6; i++) { float k = (float(i) + 0.5) / 6.0; vec3 ra = normalize(rb + up * (dasar + sg * k * k)); jml += pantulan(v_dunia, ra, 0.08 + 0.34 * smoothstep(20.0, 600.0, jarak)) * (1.25 - 0.5 * k); }
		RADIANCE = vec4(jml / 6.0 * mix(0.92, 0.62, jx), 1.0);
	}
	else
#endif
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) + (air ? st_garis * (6.0 * pow(gl, 900.0) + 0.25 * pow(gl, 40.0)) : vec3(0.0)), 1.0);
	float jp = basahi.x > 0.02 ? 160.0 - 40.0 * float(st_hemat) : 75.0; if (lembap && jarak < jp && kasar < 0.6 && (basahi.x > 0.02 || ge > 0.10)) RADIANCE.rgb = mix(RADIANCE.rgb, mix(0.55, 1.0, smoothstep(0.0, 0.3, basahi.x)) * pantulan_basah(v_dunia, normalize(CAMERA_POSITION_WORLD - v_dunia), normalize(mix(n, up, mix(0.80, 1.0, smoothstep(5.0, 30.0, jarak)))), kasar + 0.10 * smoothstep(20.0, 90.0, jarak)), max(basahi.x, smoothstep(0.10, 0.75, ge) * ge) * (1.0 - smoothstep(jp * 0.68, jp, jarak)));
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
