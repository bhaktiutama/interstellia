// Fasad kota bersama untuk gedung jauh (gedung.gdshader, satu kotak per bangunan) dan modul dekat (modul.gdshader, mesh dari Blender).
// Kedua shader memakai aturan tata letak, warna, kaca, dan tulisan yang sama, jadi pergantian tingkat detail tidak mengubah wajah gedung.
// Parameter per gaya dari versi web: docs/app/inventaris/copper2.md 2.9. Lembar gambar: game/blender/scripts/kota.
uniform sampler2DArray kota_dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // 0 bata, 1 gamping, 2 plester, 3 logam, 4 atap, 5 trotoar, 6 granit, 7 terakota, 8 beton cor, 9 panel, 10 keramik, 11 bilah kayu
uniform sampler2DArray kota_rinci : filter_linear_mipmap_anisotropic, repeat_enable;                 // RG normal, B kekasaran, A rongga
uniform sampler2DArray modul_rinci : filter_linear_mipmap_anisotropic, repeat_enable;                // RG normal, B AO, A keterbukaan ke garis cahaya
uniform sampler2DArray modul_bagian : filter_linear_mipmap_anisotropic, repeat_enable;               // R kaca, G kusen, B trim, A bagian lain
uniform sampler2DArray ruang : source_color, filter_linear_mipmap_anisotropic, repeat_disable;       // 24 isi ruangan
uniform sampler2D papan : filter_linear_mipmap_anisotropic, repeat_disable;                          // 32 kata papan nama
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
#include "kawasan.gdshaderinc"
#include "pantulan_jalan.gdshaderinc"

const vec2 UBIN[12] = {vec2(2.127, 2.032), vec2(2.2), vec2(3.0), vec2(1.0), vec2(2.0), vec2(3.048), vec2(1.5), vec2(2.4), vec2(3.6), vec2(3.6), vec2(3.6), vec2(1.2, 2.4)};
// ukuran acuan modul: lebar, tinggi, dan bukaan (x0, x1, y0, y1); urutan DAFTAR di modul.py
const vec2 MD_UK[30] = {vec2(2.95, 3.2), vec2(2.95, 3.2), vec2(2.95, 3.2), vec2(1.95, 3.6), vec2(1.95, 3.6), vec2(3.4, 3.25), vec2(3.0, 3.6), vec2(3.0, 3.6),
	vec2(1.8, 4.0), vec2(1.8, 4.0), vec2(4.2, 4.2), vec2(4.2, 4.2), vec2(4.2, 4.2), vec2(2.6, 4.6), vec2(0.6, 0.7), vec2(0.6, 0.7),
	vec2(3.6, 3.4), vec2(3.6, 3.4), vec2(3.6, 3.4), vec2(3.6, 3.4), vec2(3.6, 3.4), vec2(3.0, 4.0), vec2(0.6, 0.7),
	vec2(4.2, 3.6), vec2(4.2, 3.6), vec2(3.0, 4.0), vec2(3.6, 3.6), vec2(4.2, 3.6), vec2(4.2, 3.6), vec2(0.6, 0.7)};      // 16 ke atas: kawasan (modul_kawasan.py)
const vec3 MD_BK[30] = {vec3(0.575, 0.64, 2.56), vec3(0.575, 0.64, 2.56), vec3(0.575, 0.64, 2.56), vec3(0.624, 0.576, 3.024), vec3(0.624, 0.576, 3.024), vec3(1.02, 0.91, 2.795),
	vec3(0.9, 1.08, 2.952), vec3(1.46, 1.08, 2.952), vec3(0.87, 0.95, 3.86), vec3(0.87, 0.55, 3.80), vec3(0.0), vec3(0.0), vec3(0.0), vec3(0.0), vec3(0.0), vec3(0.0),
	vec3(1.05, 1.05, 2.45), vec3(0.92, 1.12, 2.52), vec3(1.45, 0.35, 3.05), vec3(0.95, 0.22, 2.38), vec3(1.12, 0.55, 2.85), vec3(1.42, 0.92, 3.72), vec3(0.0),
	vec3(1.52, 0.52, 2.92), vec3(1.95, 0.12, 3.05), vec3(1.46, 0.70, 3.86), vec3(0.72, 0.30, 3.20), vec3(1.90, 0.20, 3.35), vec3(2.06, 0.40, 3.46), vec3(0.0)};

// Bilangan acak dari bilangan bulat; sama persis dengan KotaDekat.acak() di GDScript.
float acak(int n, int k) {
	int x = (n * 1619 + k * 31337 + 1013) & 0x7fffffff; x = (x >> 13) ^ x;
	x = (x * (x * x * 60493 + 19990303) + 1376312589) & 0x7fffffff;
	return float(x >> 8) / 8388608.0;
}
float ss(float a, float b, float x) { return smoothstep(a, b, x); }
#include "rumah.gdshaderinc"

struct Tata { float fh; float bay; vec4 jd; float ds; int lapis; float nyala; };

// Dinding bangunan kawasan dan selingannya; sama dengan KotaDekat.lembar_kw() dan petak_kw().
int lembar_kw(int kw, int g, int n) {
	float u = acak(n, 80);
	if (kw == 1) return g == 1 ? 21 : g == 13 ? (u < 0.62 ? 20 : 17) : g == 12 ? (u < 0.40 ? 16 : u < 0.74 ? 19 : 17) : g == 2 ? (u < 0.6 ? 19 : 17) : g == 11 ? (u < 0.5 ? 20 : 16) : u < 0.55 ? 16 : 20;
	return g == 1 ? (u < 0.6 ? 25 : 28) : g == 13 ? (u < 0.5 ? 23 : 28) : g == 12 ? (u < 0.45 ? 24 : 23) : g == 2 ? 24 : g == 11 ? (u < 0.6 ? 23 : 26) : u < 0.40 ? 23 : u < 0.68 ? 26 : 28;
}
int petak_kw(int kw, int lb, int n, int bi, int fi) {
	if (kw == 2) {
		if (fi == 0) return lb == 25 || lb == 28 ? lb : 23; if (fi > 1 && acak(n * 17 + fi, 81) < 0.10) return 27; float hm = acak(n * 23 + (bi & 63) + (fi >> 1) * 41, 82);
		return lb == 23 && hm < 0.20 ? 24 : lb == 24 && hm < 0.24 ? 23 : lb == 26 && hm < 0.12 ? 27 : lb;
	}
	if (kw != 1) return lb; if (fi == 0) return lb >= 20 ? lb : 16; if (fi > 1 && acak(n * 17 + fi, 81) < 0.085) return 18; float h = acak(n * 23 + (bi & 63), 82);
	return lb == 16 ? (h < 0.22 ? 19 : h > 0.86 ? 17 : 16) : lb == 19 ? (h < 0.26 ? 16 : 19) : lb == 17 ? (h < 0.18 ? 16 : 17) : lb;
}
vec4 jd_lembar(int lb) { return vec4(0.5 - MD_BK[lb].x / MD_UK[lb].x, 0.5 + MD_BK[lb].x / MD_UK[lb].x, MD_BK[lb].y / MD_UK[lb].y, MD_BK[lb].z / MD_UK[lb].y); }
// Tata letak jendela per gaya. n = benih bangunan 0..1023, atas = bangunan berdiri di atas bangunan lain.
Tata tata(int g, int n, float W, float H, float p1, float p2, bool atas, int kw) {
	float k1 = acak(n, 1); float k2 = acak(n, 2); int pola = int(acak(n, 3) * 4.0); int q = int(k1 * 4.0);
	Tata t = Tata(3.2, 3.0, vec4(0.2, 0.8, 0.3, 0.82), 0.0, 6, 0.4);
	if (g == 1) {
		t.fh = 3.6 + 0.8 * k2; t.nyala = 0.35; t.ds = H > 12.0 && !atas ? 4.6 : 0.0;      // menara kaca yang berdiri di tanah: lobi setinggi 4,6 m yang bisa dimasuki
		if (pola == 0) { t.bay = q == 0 ? 1.2 : q == 1 ? 1.5 : q == 2 ? 1.8 : 2.4; t.lapis = 8; t.jd = vec4(0.0167, 0.9833, 0.2375, 0.965); }
		else if (pola == 1) { t.bay = q < 2 ? 3.0 : 2.4; t.lapis = 7; t.jd = vec4(0.013, 0.987, 0.22, 0.90); }
		else if (pola == 2) { t.bay = q < 2 ? 2.4 : 3.0; t.lapis = 6; t.jd = vec4(0.12, 0.88, 0.22, 0.88); }
		else { t.bay = q < 2 ? 1.5 : 1.8; t.lapis = 9; t.jd = vec4(0.0167, 0.9833, 0.1375, 0.95); }
	} else if (g == 0 || g == 8) {
		t.fh = g == 8 ? (H - 0.5) / max(1.0, round((H - 0.5) / 3.8)) : 3.2 + 0.8 * k2; t.bay = q == 0 ? 2.4 : q == 1 ? 3.0 : q == 2 ? 3.4 : 4.2; t.ds = g == 0 && H > 12.0 && !atas ? 4.4 : 0.0;
		if (pola == 2) t.jd = vec4(0.1, 0.9, 0.3, 0.82); else if (pola == 3) { t.lapis = 7; t.jd = vec4(0.013, 0.987, 0.3, 0.82); }
	} else if (g == 2) {
		t.fh = 3.0 + 0.5 * k2; t.bay = q == 0 ? 3.0 : q < 3 ? 3.4 : 4.2; t.ds = atas ? 0.0 : 3.6; t.nyala = 0.5; t.lapis = 5; t.jd = vec4(0.2, 0.8, 0.28, 0.86);
		if (pola == 3) { t.lapis = 7; t.jd = vec4(0.013, 0.987, 0.3, 0.86); }
	} else if (g == 11) {
		t.fh = 3.6 + 0.6 * k2; t.bay = q == 0 ? 2.8 : q < 3 ? 3.6 : 4.5; t.ds = atas ? 0.0 : 4.6; t.jd = vec4(0.1, 0.9, 0.2, 0.85);
		if (pola < 2) { t.lapis = 7; t.jd = vec4(0.013, 0.987, 0.2, 0.85); }
	} else if (g == 12) {
		t.bay = 2.5 + 0.9 * p1; t.ds = atas ? 0.0 : 4.2; t.nyala = 0.45; t.lapis = int(acak(n, 3) * 3.0);
	} else if (g == 3) { t.fh = 2.9; t.bay = 3.4; t.jd = vec4(0.3, 0.7, 0.32, 0.8); t.nyala = 0.45; t.lapis = jendela_rumah(n); }
	else if (g == 4 || g == 10) { t.fh = 3.0; t.bay = 6.0; t.jd = vec4(0.08, 0.92, 0.13333, 0.66667); t.nyala = 0.2; t.lapis = -1; }
	else if (g == 9) { t.fh = H; t.bay = W; t.jd = vec4(0.3, 0.7, 0.0, 0.77); t.lapis = 10; }
	else if (g == 13) {
		t.fh = 3.6; t.bay = 1.6 + 0.7 * p1; t.jd = vec4(0.18, 0.82, 0.16, 0.84); t.ds = atas ? 0.0 : 5.0; t.lapis = acak(n, 3) < 0.55 ? 3 : 4;
	}
	if (kw > 0) {
		t.lapis = lembar_kw(kw, g, n); t.nyala = 0.6;
		if (t.lapis == 21 || t.lapis == 25) { t.fh = 3.6 + 0.8 * k2; t.bay = q == 0 ? 2.6 : q < 3 ? 3.0 : 3.4; } else if (kw == 2) { if (g != 8) t.fh = 3.4 + 0.4 * k2; t.bay = q == 0 ? 3.4 : q == 1 ? 3.8 : q == 2 ? 4.2 : 4.4; } else { if (g != 8) t.fh = 3.2 + 0.5 * k2; t.bay = q == 0 ? 3.2 : q < 3 ? 3.6 : 4.0; }
		float sisa = H - (g == 12 || g == 13 ? 1.2 : 0.5) - t.ds; if (sisa > 2.3) t.fh = sisa / max(1.0, floor(sisa / t.fh + 0.5));      // lantai dibagi rata sampai atap
		t.jd = jd_lembar(t.lapis);
	}
	float nB = max(1.0, round(W / t.bay)); t.bay = W / nB;
	if (g == 12 && kw == 0) { float w = min((1.0 + 0.3 * p2) / t.bay, 0.7) * 0.5; t.jd = vec4(0.5 - w, 0.5 + w, 0.2, 0.8); }
	return t;
}
float puncak(int g) { return g == 12 || g == 13 ? 1.2 : 0.5; }        // dinding polos di bawah atap
int muka_toko(int g, int n, int si) {                                 // lembar muka toko: 10 sampai 12 toko, 13 lobi
	if (g != 12 && g != 2) return 13;
	return 10 + int(acak(n * 7 + si, 21) * 3.0);
}
float lebar_toko(int g, float W, float p1) {
	float w = g == 12 ? 3.2 + 1.8 * fract(7.31 * p1) : g == 2 ? 4.4 : 2.6;
	return W / max(1.0, round(W / w));
}

// Petakan jarak x dari ukuran A ke ukuran B: kaca dan dinding melar, tepi bukaan (kusen, ambang) tetap.
float rentang(float x, float hA, float cA, float hB, float cB, float rmaks) {
	const float m = 0.13; float r = min(rmaks, 0.8 * min(cA - hA, cB - hB));
	if (x < hA - m) return x * (hB - m) / (hA - m);
	if (x < hA + r) return x - hA + hB;
	return hB + r + (x - hA - r) * (cB - hB - r) / max(cA - hA - r, 1e-4);
}
vec2 petakan(vec2 p, vec3 bA, vec2 uA, vec3 bB, vec2 uB) {
	float x = sign(p.x) * rentang(abs(p.x), bA.x, uA.x * 0.5, bB.x, uB.x * 0.5, 0.2);
	float tA = (bA.y + bA.z) * 0.5; float tB = (bB.y + bB.z) * 0.5; float y;
	if (p.y < tA) y = tB - rentang(tA - p.y, tA - bA.y, tA, tB - bB.y, tB, 0.22);
	else y = tB + rentang(p.y - tA, bA.z - tA, uA.y - tA, bB.z - tB, uB.y - tB, 0.30);
	return vec2(x, y);
}

struct Bagian { float kaca; float kusen; float trim; float panel; float logam; float nama; };

vec3 warna_kusen(int g, int n) {
	float q = acak(n, 5);
	if (industri(g)) return q < 0.5 ? vec3(0.055, 0.057, 0.060) : q < 0.8 ? vec3(0.40, 0.41, 0.42) : vec3(0.50, 0.50, 0.48);
	if (g == 3 || g == 9) return q < 0.62 ? vec3(0.62, 0.61, 0.57) : q < 0.76 ? vec3(0.026, 0.026, 0.028) : q < 0.86 ? vec3(0.50, 0.45, 0.34) : q < 0.94 ? vec3(0.024, 0.052, 0.038) : vec3(0.13, 0.034, 0.024);
	if (g == 1 || g == 0 || g == 11 || g == 2) return q < 0.35 ? vec3(0.045, 0.047, 0.050) : q < 0.65 ? vec3(0.42, 0.43, 0.44) : q < 0.85 ? vec3(0.075, 0.050, 0.032) : vec3(0.60, 0.59, 0.57);
	return q < 0.42 ? vec3(0.60, 0.585, 0.54) : q < 0.62 ? vec3(0.022, 0.022, 0.024) : q < 0.76 ? vec3(0.020, 0.050, 0.034) : q < 0.90 ? vec3(0.070, 0.038, 0.022) : vec3(0.40, 0.355, 0.27);
}
vec3 warna_trim(int g, int n, vec3 dd) {
	float q = acak(n, 6);
	if (industri(g)) return q < 0.4 ? dd * 0.45 : q < 0.7 ? vec3(0.45, 0.455, 0.45) : q < 0.85 ? vec3(0.045, 0.085, 0.135) : vec3(0.20, 0.205, 0.21);
	if (g == 3 || g == 9) return q < 0.66 ? vec3(0.62, 0.61, 0.575) : q < 0.78 ? vec3(0.54, 0.49, 0.39) : q < 0.88 ? dd * 0.62 : vec3(0.10, 0.085, 0.07);
	if (g == 14) return dd; if (g == 13) return dd * 1.04;
	if (g == 12) return q < 0.5 ? vec3(0.47, 0.42, 0.34) : q < 0.72 ? vec3(0.165, 0.095, 0.068) : q < 0.88 ? vec3(0.40, 0.385, 0.35) : warna_kusen(g, n);
	return mix(dd, vec3(0.5, 0.48, 0.44), 0.5);
}
const vec3 NEON_CY[8] = {vec3(1.0, 0.10, 0.06), vec3(1.0, 0.42, 0.05), vec3(0.42, 1.0, 0.08), vec3(0.05, 0.70, 1.0), vec3(0.55, 0.16, 1.0), vec3(1.0, 0.10, 0.36), vec3(1.0, 0.72, 0.42), vec3(0.06, 0.95, 0.70)};
vec3 warna_led(int kw, int n) { if (kw == 1) return NEON_CY[int(acak(n, 84) * 7.99)]; return vec3(1.0, 0.86, 0.66); }
vec3 warna_toko(float q) { return q < 0.18 ? vec3(0.018, 0.062, 0.040) : q < 0.34 ? vec3(0.20, 0.026, 0.020) : q < 0.52 ? vec3(0.018, 0.040, 0.115) : q < 0.72 ? vec3(0.020, 0.020, 0.022) : q < 0.86 ? vec3(0.47, 0.40, 0.28) : vec3(0.42, 0.135, 0.03); }
int kata_toko(int n, int si) { return int(acak(n * 7 + si, 41) * 32.0); }
const int ISI_TOKO[32] = {14, 13, 12, 12, 13, 16, 15, 14, 12, 14, 12, 19, 20, 22, 21, 12, 12, 12, 12, 17, 18, 17, 22, 22, 20, 14, 12, 12, 12, 18, 22, 15};

// Pantulan di kaca gedung: keadaan jalan yang sebenarnya (peta gedung dan pohon), lalu daratan stasiun di atasnya.
vec3 pantul_kota(vec3 p, vec3 r, vec3 rl, float u, float y, int n, float kasar, bool rapat, int g) {
	return pantulan_jalan(p, r, kasar, 2.6);
}

// Isi ruangan: sinar dari titik kaca dipotongkan ke kotak ruangan. pr = letak di muka ruangan (-1..1), dl = arah pandang di kerangka ruangan yang sudah dibagi setengah ukuran.
vec3 isi_ruang(vec2 pr, vec3 dl, int lapis, float lod) {
	vec3 d = vec3(dl.xy, max(-dl.z, 1e-3));                                 // z = ke dalam, kedalaman 1
	vec2 k = (sign(d.xy) - pr) / (d.xy + sign(d.xy) * 1e-5 + vec2(1e-6)); float t = min(min(k.x, k.y), 1.0 / d.z); t = max(t, 0.0);
	vec3 h = vec3(pr + d.xy * t, clamp(d.z * t, 0.0, 1.0));
	float sisi = 0.0;                                                       // 1 = sinar mengenai sisi samping perabot, yang tidak ada di gambar: warnanya diburamkan dan diteduhkan, bukan ditarik memanjang
	if (lod < 3.0 - float(st_hemat)) {                                                       // alfa = kedalaman: sinar berhenti di perabot, bukan menembus sampai dinding
		float t0 = 0.0;
		for (int i = 1; i <= 13; i++) {
			float t1 = t * float(i) / 14.0; vec3 q = vec3(pr + d.xy * t1, d.z * t1); vec2 w = 0.5 + 0.5 * q.xy / (1.0 + q.z); w.y = 1.0 - w.y;
			float dl_ = q.z - textureLod(ruang, vec3(w, float(lapis)), lod).a;
			if (dl_ > 0.012 && dl_ < 0.20) {
				for (int j = 0; j < 4; j++) { float tm = (t0 + t1) * 0.5; q = vec3(pr + d.xy * tm, d.z * tm); w = 0.5 + 0.5 * q.xy / (1.0 + q.z); w.y = 1.0 - w.y; if (q.z > textureLod(ruang, vec3(w, float(lapis)), lod).a + 0.004) t1 = tm; else t0 = tm; }
				h = vec3(pr + d.xy * t1, d.z * t1); vec2 e = normalize(d.xy + vec2(1e-5)) * vec2(1.0, -1.0) * 0.016; float g0 = textureLod(ruang, vec3(w - e, float(lapis)), lod + 1.0).a; float g1 = textureLod(ruang, vec3(w + e, float(lapis)), lod + 1.0).a;
				sisi = smoothstep(0.03, 0.14, abs(g1 - g0)) * smoothstep(0.35, 1.3, length(d.xy) / d.z); break;
			}
			t0 = t1;
		}
	}
	vec2 uv = 0.5 + 0.5 * h.xy / (1.0 + h.z); uv.y = 1.0 - uv.y;
	return textureLod(ruang, vec3(clamp(uv, vec2(0.004), vec2(0.996)), float(lapis)), lod + 4.0 * sisi).rgb * (1.0 - 0.35 * sisi);
}

struct Fas {
	int g; int n; vec3 dd; float u; float y; float W; float H;             // bangunan dan letak di mukanya (m)
	float bay; float fh; int bi; int fi; vec2 q;                           // petak jendela; q = letak di petak (x dari tengah, y dari lantai)
	vec3 bk;                                                               // bukaan sebenarnya: setengah lebar, y bawah, y atas
	bool toko; int si; float lt; float xt;                                 // muka toko: nomor, lebar, x dari tengah toko
	Bagian b; float ao; float buka; float jarak; vec3 p; vec3 T; vec3 N; vec3 up; vec3 V; vec2 papan_uv; float fw; float ketinggian;
	int kw; int lb;                                                        // kawasan bangunan dan lembar petak ini
};

// Hasil: warna, normal (kerangka dinding: x = sepanjang dinding, y = atas, z = keluar), kekasaran, logam, cahaya kaca, bobot kaca.
void fasad(Fas f, inout vec3 nt, out vec3 alb, out vec3 emi, out float kasar, out float logam, out float spek) {
	int g = f.g; int n = f.n; Bagian b = f.b; vec2 uy = vec2(f.u, -f.y); vec2 dux = dFdx(uy); vec2 duy = dFdy(uy);
	float dkt = 1.0 - ss(45.0, 150.0, f.jarak);
	vec3 dr = texture(derau, uy * 0.055 + float(n) * 0.137).rgb; float lel = texture(derau, vec2(f.u * 0.62, f.y * 0.038) + float(n) * 0.071).g;
	float dr2 = texture(derau, uy * 0.43).b;
	// ---- dinding ----
	vec4 r; vec3 wd; int l = 0; float bayang_papan = 1.0;
	if (g == 3 || g == 9) dinding_rumah(n, f.dd, f.u, f.y, dux, duy, dr, dr2, r, wd, l);
	else if (industri(g)) dinding_gudang(g, n, f.dd, f.u, f.y, f.H, f.ketinggian, dux, duy, dr, dr2, r, wd, l);
	else {
	if (f.kw == 1) { int lw = lembar_kw(1, g, n); l = lw == 20 || lw == 19 ? 8 : 9; } else if (f.kw == 2) l = 10; else l = g == 12 || g == 8 ? 0 : g == 13 ? 1 : g == 1 ? 3 : g == 2 ? (acak(n, 9) < 0.55 ? 0 : 2) : acak(n, 9) < 0.5 ? 7 : 2;
	vec2 ub = UBIN[l]; vec4 a = textureGrad(kota_dasar, vec3(uy / ub, float(l)), dux / ub, duy / ub); r = textureGrad(kota_rinci, vec3(uy / ub, float(l)), dux / ub, duy / ub);
	vec3 ag = mix(vec3(1.0), a.rgb * 1.99, l == 0 ? 0.55 : l > 7 ? 1.0 : 0.8); wd = f.dd * ag; if (l == 0) wd = mix(wd, vec3(0.36, 0.335, 0.295) * (0.75 + 0.5 * acak(n, 10)) * ag, a.a * 0.85);
	}
	float kot = (0.55 + 0.75 * acak(n, 11)) * (f.kw == 1 ? 1.35 : f.kw == 2 ? 0.16 : 1.0);                                 // seberapa tua dan kotor gedung ini
	float bawah = f.toko ? 0.0 : ss(0.0, 0.3, f.bk.y - f.q.y) * (1.0 - ss(f.bk.x + 0.05, f.bk.x + 0.25, abs(f.q.x)));  // lelehan di bawah ambang jendela
	float noda = clamp(ss(0.42, 0.78, lel) * (0.30 + 0.85 * bawah) + ss(f.H - 5.0, f.H, f.y) * ss(0.35, 0.75, lel) * 0.7, 0.0, 1.0) * kot * (g == 1 && f.kw == 0 ? 0.25 : 1.0);
	float kaki = (1.0 - ss(0.0, 0.5 + 0.9 * dr.g, f.ketinggian)) * kot;
	wd *= (0.90 + 0.22 * dr.r) * (1.0 - (g == 3 || g == 9 ? 0.13 : 0.42) * noda) * (1.0 - 0.45 * kaki);
	wd = mix(wd, wd * vec3(0.72, 0.70, 0.68), 0.55 * ss(0.5, 0.85, dr.b) * kot);
	vec2 rn = (r.rg * 2.0 - 1.0) * (l == 3 ? 0.5 : 1.0); float dinding = clamp(1.0 - b.kaca - b.kusen - b.trim - b.panel - b.logam - b.nama, 0.0, 1.0);
	if (f.kw == 1) wd *= mix(2.15, 1.0, st_malam);                          // siang: mata menyesuaikan diri dengan ngarai jalan yang teduh
	float rong = mix(1.0, r.a, 0.75);
	alb = wd * rong * dinding; kasar = r.b * dinding; logam = 0.0; vec2 dn = rn * dinding; spek = 0.45; emi = vec3(0.0);
	// lobi di kawasan cyberpunk: sebagian ditutup pintu gulung baja, sisanya berkaca gelap
	if (f.kw == 1 && f.toko && g != 12 && g != 2 && acak(n * 7 + f.si, 96) < 0.42) {
		float kc = b.kaca + b.panel; b.kaca = 0.0; b.panel = 0.0; float rb = f.y / 0.085; float cr = fract(rb); float hl = 1.0 - ss(0.25, 0.7, f.fw / 0.085); dn.y += kc * hl * (cr < 0.5 ? 0.55 : -0.55) * ss(0.0, 0.12, min(cr, 1.0 - cr));
		float cat = ss(0.02, 0.09, textureGrad(kota_dasar, vec3(uy / 1.3, 3.0), dux / 1.3, duy / 1.3).a - 0.05 * dr2); float qg = acak(n * 7 + f.si, 97); vec3 wg = qg < 0.35 ? vec3(0.105, 0.110, 0.115) : qg < 0.55 ? vec3(0.030, 0.075, 0.080) : qg < 0.75 ? vec3(0.150, 0.045, 0.026) : vec3(0.055, 0.050, 0.075);
		alb += kc * mix(vec3(0.105, 0.052, 0.030), wg * (0.8 + 0.35 * dr2), cat) * mix(1.0, cr < 0.5 ? 1.12 : 0.72, hl) * (1.0 - 0.5 * noda) * (1.0 - 0.45 * kaki); kasar += kc * 0.5; logam += kc * 0.25;
	}
	// ---- ambang, kusen, panel, logam ----
	float bt = b.trim + b.kusen + b.panel + b.logam;
	if (bt > 0.004) {
		vec4 ra = textureGrad(kota_rinci, vec3(uy / 2.2 + 0.31, 2.0), dux / 2.2, duy / 2.2); vec4 da = textureGrad(kota_dasar, vec3(uy / 1.3, 3.0), dux / 1.3, duy / 1.3);
		float debu = 0.82 + 0.26 * dr2; vec3 wk = warna_kusen(g, n); vec3 wt = warna_trim(g, n, f.dd); vec3 wp = g == 3 || g == 9 ? pintu_rumah(g, n) : industri(g) ? cat_pintu_gudang(n * 5 + f.bi) : g == 13 ? (acak(n, 12) < 0.4 ? f.dd * 0.9 : acak(n, 12) < 0.75 ? vec3(0.030, 0.040, 0.034) : vec3(0.075, 0.050, 0.030)) : f.dd * 0.35 + 0.02;
		if (f.kw == 1) {
			float qa = acak(n, 85); wk = qa < 0.5 ? vec3(0.020, 0.021, 0.024) : qa < 0.8 ? vec3(0.062, 0.032, 0.020) : vec3(0.105, 0.110, 0.115); wt = f.dd * 0.62 + 0.012; float qb = acak(n, 86);
			wp = qb < 0.24 ? vec3(0.17, 0.020, 0.014) : qb < 0.44 ? vec3(0.30, 0.145, 0.018) : qb < 0.64 ? vec3(0.014, 0.085, 0.090) : qb < 0.80 ? vec3(0.055, 0.020, 0.095) : vec3(0.33, 0.30, 0.25); if (g == 1) wp *= 0.45;
		}
		if (f.kw == 2) {                                         // keramik putih, kusen perunggu atau putih; panelnya kayu laminasi atau sel surya
			float qa = acak(n, 85); wk = qa < 0.45 ? vec3(0.42, 0.42, 0.40) : qa < 0.8 ? vec3(0.075, 0.058, 0.040) : vec3(0.045, 0.050, 0.054); wt = vec3(0.60, 0.60, 0.57) * mix(vec3(1.0), f.dd / max(max(f.dd.r, f.dd.g), 0.05), 0.35);
			bool sel = f.lb == 25 || f.lb == 26 || f.lb == 28; vec2 us = uy / vec2(0.158); vec2 fs_ = abs(fract(us) - 0.5); float gs = 1.0 - ss(0.25, 0.7, f.fw / 0.158);
			vec4 ky = vec4(0.5); if (!sel && b.panel > 0.02) ky = textureGrad(kota_dasar, vec3(uy.yx / vec2(1.2, 2.4) * vec2(1.0, 1.0), 11.0), dux.yx / vec2(1.2, 2.4), duy.yx / vec2(1.2, 2.4)); vec3 kw_ = qa < 0.6 ? vec3(0.30, 0.165, 0.075) : vec3(0.20, 0.105, 0.050);
			wp = sel ? mix(vec3(0.010, 0.016, 0.036) * (0.8 + 0.5 * acak(int(floor(us.x)) * 7 + int(floor(us.y)) * 131, 3)), vec3(0.10, 0.11, 0.12), gs * ss(0.475, 0.49, max(fs_.x, fs_.y)) * 0.6) : kw_ * ky.rgb * 1.99;
		}
		if (f.toko) { vec3 tk = warna_toko(acak(n * 7 + f.si, 42)); float qk = acak(n * 7 + f.si, 43); wp = qk < 0.5 ? tk : qk < 0.75 ? vec3(0.10, 0.052, 0.026) : wk; wt = qk < 0.35 ? tk * 0.9 : acak(n, 13) < 0.6 ? warna_trim(g, n, f.dd) : wk; if (qk < 0.6) wk = qk < 0.3 ? vec3(0.040, 0.041, 0.043) : tk; }
		float kl = ss(0.02, 0.10, da.a - 0.07 * kot);                       // cat mengelupas
		vec3 wk2 = mix(vec3(0.17, 0.15, 0.125), wk * debu, kl) * da.rgb * 1.99;
		alb += b.trim * wt * (0.86 + 0.24 * dr2) * (1.0 - 0.38 * noda) * (1.0 - 0.4 * kaki) + b.kusen * wk2 + b.panel * wp * debu * (1.0 - 0.3 * kaki) + b.logam * vec3(0.055, 0.056, 0.058) * debu;
		kasar += b.trim * 0.80 + b.kusen * 0.42 + b.panel * (f.kw == 2 && !f.toko ? (f.lb == 25 || f.lb == 26 || f.lb == 28 ? 0.16 : 0.55) : g == 1 ? 0.10 : 0.45) + b.logam * 0.42; logam += b.logam * 0.35;
		dn += (ra.rg * 2.0 - 1.0) * b.trim * 0.8;
	}
	// ---- garis cahaya di dinding kawasan ----
	if (b.nama > 0.004 && f.lb >= 16) {
		vec3 wl = warna_led(f.kw, n); float mati = f.kw == 1 && f.lb != 22 ? step(acak(n * 5 + f.fi * 3 + (f.lb == 21 ? 0 : f.bi), 83), 0.30) : 0.0; float kd = f.kw == 1 && acak(n * 7 + f.bi * 13 + f.fi, 87) > 0.985 ? step(0.25, fract(sin(floor(TIME * 11.0) * 12.9898) * 43758.5453)) : 1.0;
		alb += b.nama * 0.05; kasar += b.nama * 0.3; emi += b.nama * wl * (1.0 - mati) * kd * mix(0.50, 1.05, st_malam);
	}
	// ---- papan nama ----
	else if (b.nama > 0.004) {
		vec3 tk = warna_toko(acak(n * 7 + f.si, 42)); int kt = kata_toko(n, f.si); vec2 q = f.papan_uv * vec2(1.0 / 3.6, 1.0 / 0.45) + 0.5;
		vec2 uv = (vec2(float(kt & 1), float(kt >> 1)) + vec2(clamp(q.x, 0.0, 1.0), clamp(1.0 - q.y, 0.02, 0.98))) / vec2(2.0, 16.0);
		float h = abs(q.y - 0.5) < 0.5 && abs(q.x - 0.5) < 0.5 ? textureLod(papan, uv, clamp(log2(f.fw * 285.0), 0.0, 4.0)).r : 0.0;
		bool terang = dot(tk, vec3(0.33)) > 0.28; vec3 wh = terang ? vec3(0.03) : acak(n * 7 + f.si, 44) < 0.6 ? vec3(0.62, 0.50, 0.26) : vec3(0.68, 0.66, 0.60);
		
#ifdef TANPA_KAWASAN
		float kwt = 0.0;
#else
		float kwt = f.kw == 1 ? 1.0 : step(acak(n * 7 + f.si, 88), kadar_kw(0, vec2(atan(f.p.y, f.p.x) * R_ST, f.p.z + 4000.0)));
#endif
      // papan toko di kawasan cyberpunk: dasar gelap, huruf neon berwarna
		if (kwt > 0.5) { tk = vec3(0.014, 0.014, 0.018); terang = false; wh = NEON_CY[int(acak(n * 7 + f.si, 89) * 7.99)]; }
		
#ifdef TANPA_KAWASAN
		float kwm = 0.0;
#else
		float kwm = f.kw == 2 ? 1.0 : step(acak(n * 7 + f.si, 88), kadar_kw(1, vec2(atan(f.p.y, f.p.x) * R_ST, f.p.z + 4000.0)));
#endif
      // kawasan modern: papan putih berhuruf gelap, cahaya lembut dari balik papan
		if (kwm > 0.5) { tk = vec3(0.60, 0.59, 0.55); terang = true; wh = vec3(0.045, 0.050, 0.052); kwt = 0.0; }
		alb += b.nama * mix(tk * (0.85 + 0.25 * dr2), wh, h); kasar += b.nama * mix(0.38, 0.3, h);
		float neon = !terang && (kwt > 0.5 || acak(n * 7 + f.si, 45) < 0.5) ? 1.0 : 0.0; if (kwm > 0.5) tk *= vec3(1.0, 0.86, 0.66); if (kwt > 0.5) emi += b.nama * h * wh * mix(0.5, 1.4, st_malam); emi += b.nama * st_malam * (neon * h * wh * (kwt > 0.5 ? 0.6 : 3.2) + (1.0 - neon) * (tk * (kwm > 0.5 ? 1.0 - 0.94 * h : 1.0) + wh * h) * 0.55 * exp(-pow(abs(f.papan_uv.x) / 1.8, 2.0)));
	}
	// ---- kaca ----
	if (b.kaca > 0.004) {
		vec3 rl; float jh = ss(0.25, 0.9, f.fw / max(f.bay, 0.8) * 2.0); bool hunian = g == 12 || g == 2 || g == 3 || g == 9; vec3 cahaya = (st_garis * 0.55 + st_ambien) * mix(0.6, 1.0, ss(0.0, 25.0, f.ketinggian));
		int wn = n * 31 + f.bi * 7 + f.fi * 131 + (abs(f.N.z) > 0.5 ? (f.N.z > 0.0 ? 1 : 2) : (f.T.z > 0.0 ? 3 : 4)) * 977; if (f.toko) wn = n * 7 + f.si;
		bool atas = f.q.y > (f.bk.y + f.bk.z) * 0.5; int dn_ = wn * 2 + (atas ? 1 : 0);
		// tiap lembar kaca sedikit miring dan bergelombang, jadi pantulannya patah di tiap daun jendela
		vec2 mr = (vec2(acak(dn_, 61), acak(dn_, 62)) - 0.5) * (g == 1 ? 0.012 : 0.018); vec3 gl = textureLod(derau, uy * (hunian ? 0.09 : 0.06) + float(dn_ & 63) * 0.31, 3.5).rgb - 0.5;      // tingkat kabur: kaca bergelombang pelan, bukan berbintik
		vec3 nk = normalize(vec3((mr + gl.xy * (hunian ? 0.012 : 0.010) * (1.0 - jh)) * mix(1.0, 0.45, ss(20.0, 60.0, f.jarak)), 1.0));
		vec3 vl = vec3(dot(f.V, f.T), dot(f.V, f.up), dot(f.V, f.N)); float c = clamp(dot(vl, nk), 0.0, 1.0); rl = reflect(-vl, nk); rl.z = abs(rl.z);
		float F0 = mix(0.15, 0.08, st_malam); float F = F0 + (1.0 - F0) * pow(1.0 - c, 5.0); if (g == 1) F = mix(F, 1.0, 0.22);
		vec3 rd = normalize(f.T * rl.x + f.up * rl.y + f.N * rl.z);
		vec3 env = pantul_kota(f.p, rd, rl, f.u, f.ketinggian, n, jh * 0.25 + (g == 1 ? 0.07 : 0.03 + 0.12 * ss(15.0, 60.0, f.jarak)), f.p.z < -2700.0, g); env = cermin_kaca(f.p, f.N, f.p + f.V * f.jarak, f.T * nk.x + f.up * nk.y, env) * mix(0.55, 1.0, f.ao); env = mix(vec3(dot(env, vec3(0.3, 0.55, 0.15))), env, 0.72); env = min(env, 0.9 + (env - 0.9) * 0.12 + vec3(0.0));
		float k5 = acak(n, 14); vec3 tn = g == 1 ? (k5 < 0.35 ? vec3(0.72, 0.86, 1.0) : k5 < 0.55 ? vec3(0.72, 0.96, 0.86) : k5 < 0.8 ? vec3(0.88, 0.90, 0.94) : vec3(1.0, 0.84, 0.66)) : vec3(0.94, 0.97, 0.96);
		// ruangan
		vec2 pr; vec3 hs; int rg; float R2; float lt0 = f.toko ? 1.0 : 0.0; int rn_;
		if (f.toko) { rn_ = wn; if (g == 12 || g == 2) { hs = vec3(f.lt * 0.5, 1.62, 6.0); pr = vec2(f.xt / hs.x, (f.q.y - 1.62) / 1.62); rg = ISI_TOKO[kata_toko(n, f.si)]; }
			else { int i0 = f.si & 15; int r3 = i0 / 3; hs = vec3(f.lt * 1.5, 2.3, 9.0); pr = vec2(((float(i0 - r3 * 3) - 1.0) * f.lt + f.xt) / hs.x, (f.q.y - 2.3) / 2.3); rn_ = n * 7 + r3 + (f.si & 48); rg = r3 % 2 == 0 ? 23 : 10; } }
		else {
			int nr = hunian ? 1 : int(max(1.0, round(6.0 / f.bay))); int ri = f.bi / nr; float xr = (float(f.bi - ri * nr) + 0.5) * f.bay + f.q.x;
			hs = vec3(float(nr) * f.bay * 0.5, f.fh * 0.5, hunian ? 4.0 : 6.0); pr = vec2(xr / hs.x - 1.0, f.q.y / hs.y - 1.0); rn_ = n * 31 + ri * 7 + f.fi * 131 + (wn - (n * 31 + f.bi * 7 + f.fi * 131));
			rg = hunian ? int(acak(rn_, 63) * 8.0) : 8 + int(acak(rn_, 63) * 4.0);
		}
		vec3 dl = -vl; bool balik = acak(rn_, 64) < 0.5; if (f.toko && (g == 12 || g == 2)) balik = muka_toko(g, n, f.si) == 10 && acak(n * 7 + f.si, 22) < 0.5;      // etalase di sisi kaca lebar, sama dengan isi sungguhannya
		if (balik) { pr.x = -pr.x; dl.x = -dl.x; }
#ifndef KACA_TOKO
		vec3 is_ = isi_ruang(clamp(pr, vec2(-0.999), vec2(0.999)), dl / hs * vec3(1.0, 1.0, 1.0), rg, clamp(log2(f.fw * 230.0 / hs.x) + 0.3, 0.0, 9.0));
		// lampu ruangan: siang sebagian, malam menurut peluang tiap gaya
		float pl = clamp((f.kw == 1 ? 0.58 : f.kw == 2 ? 0.64 : g == 1 ? 0.35 : g == 0 || g == 11 ? 0.4 : hunian ? 0.48 : 0.4) * (0.4 + 1.2 * acak(n, 15)), 0.0, 0.9);
		float hid = f.toko ? (acak(wn, 65) < 0.6 ? 1.0 : 0.06) : mix(step(fract(acak(rn_, 65) + floor(TIME / 260.0 + acak(rn_, 68)) * 0.37), pl), pl, jh); vec3 wl = hunian || f.toko ? vec3(1.0, 0.74, 0.44) : acak(rn_, 66) < 0.35 ? vec3(0.80, 0.90, 1.0) : vec3(1.0, 0.86, 0.66);
		if (f.kw == 1) { float qw = acak(rn_, 90); vec3 wc = qw < 0.42 ? vec3(1.0, 0.70, 0.40) : qw < 0.56 ? vec3(1.0, 0.42, 0.10) : qw < 0.68 ? vec3(0.16, 0.72, 1.0) : qw < 0.79 ? vec3(1.0, 0.16, 0.48) : qw < 0.88 ? vec3(0.42, 1.0, 0.24) : vec3(0.62, 0.72, 0.85); wl = mix(wc, vec3(1.0, 0.72, 0.46), f.toko ? 0.0 : jh * 0.6); }
		if (f.kw == 2) wl = mix(wl, vec3(1.0, 0.80, 0.56), 0.75);
		float terang = f.toko ? mix(0.27, 0.95, st_malam) * mix(1.0, hid, st_malam) : 0.0;
		vec3 dalam_ = is_ * (cahaya * (f.toko ? 0.20 : 0.15) + (f.toko ? (f.kw == 1 && g != 12 && g != 2 ? wl * 0.36 : vec3(1.0, 0.88, 0.70)) * terang : wl * hid * mix(f.kw == 1 ? 0.26 : 0.10, f.kw == 1 ? 1.05 : 0.85, st_malam)));
		// kerai, tirai gulung, dan gorden tepat di balik kaca
		if (!f.toko) {
			float tb = clamp((f.q.y - f.bk.y) / max(f.bk.z - f.bk.y, 0.1), 0.0, 1.0); float jn = acak(wn, 67); float tur = acak(wn, 68); tur = tur < 0.25 ? 1.0 : tur * 0.9;
			float ker = jn < (hunian ? 0.55 : 0.62) ? 1.0 : 0.0; float tutup = ker * ss(-0.004, 0.004, tb - (1.0 - tur)); float w2 = acak(wn, 69);
			vec3 kain = hunian ? (w2 < 0.6 ? vec3(0.56, 0.53, 0.46) : w2 < 0.85 ? vec3(0.40, 0.41, 0.42) : vec3(0.35, 0.25, 0.17)) : vec3(0.50, 0.50, 0.48);
			float bil = hunian && w2 < 0.45 ? 0.0 : 1.0; float py = f.q.y / 0.05; float bl = mix(0.86, 0.62 + 0.38 * ss(0.05, 0.75, fract(py)), 1.0 - ss(0.2, 0.7, f.fw / 0.05)); kain *= mix(1.0, bl, bil);
			if (hunian && ker < 0.5 && jn < 0.86) { float xg = abs(f.q.x) / f.bk.x; tutup = ss(0.50, 0.53, xg + 0.03 * sin(f.q.y * 2.0)); kain *= 0.78 + 0.30 * sin(f.q.x * 62.0) * (1.0 - ss(0.01, 0.05, f.fw)); }
			dalam_ = mix(dalam_, kain * (cahaya * 0.52 * (0.7 + 0.3 * tb) + wl * hid * mix(0.03, 0.36, st_malam)), mix(tutup, 0.33, jh));
		}
#else
		vec3 dalam_ = vec3(0.0); logam = b.kaca * (1.0 - F) * 0.79;      // bagian cahaya dari dalam toko yang menembus kaca
#endif
		if (f.kw == 1) dalam_ *= mix(0.55, 0.85, st_malam);                 // kaca gelap berjelaga
		float debu = 0.012 + 0.02 * dr2 * kot;                              // debu tipis di kaca
		emi += b.kaca * (dalam_ * tn * (1.0 - F) * 0.82 + env * F * mix(vec3(1.0), tn, g == 1 ? 0.8 : 0.15) + debu * cahaya) * mix(0.75, 1.0, f.ao);
		kasar += b.kaca * 0.045; alb += b.kaca * vec3(0.004); dn *= 1.0 - b.kaca; spek = mix(spek, 0.5, b.kaca);
	}
	nt = normalize(nt + vec3(dn * dkt * vec2(1.0, 1.0), 0.0));
	alb = max(alb, vec3(0.0)); kasar = clamp(kasar, 0.04, 1.0);
}

Bagian baca_bagian(vec4 m) {                                              // lembar modul_bagian ke bobot bagian
	float lain = clamp(1.0 - m.r - m.g - m.b, 0.0, 1.0); int k = int(m.a * 3.0 + 0.5);
	return Bagian(m.r, m.g, m.b, k == 1 ? lain : 0.0, k == 2 ? lain : 0.0, k == 3 ? lain : 0.0);
}

// Cahaya tidak langsung untuk dinding kota: langit makin terbuka ke atas ngarai jalan.
vec3 rata_kota(vec3 p, vec3 nd, float ao, float buka, float tinggi, bool g_rumah) {
	float ng = mix(g_rumah ? 0.92 : 0.74, 1.0, ss(0.0, 34.0, tinggi)); float d = dot(nd, atas_di(p));
	vec3 pantul = st_garis * vec3(0.095, 0.092, 0.085) * (0.5 - 0.5 * d) * (1.0 - ss(0.0, 18.0, tinggi) * 0.7);      // aspal dan trotoar terang memantulkan cahaya ke atas
	vec3 sorot = vec3(0.0);
	if (st_malam > 0.02 && !g_rumah && tinggi < 26.0 && abs(d) < 0.5) {      // lampu sorot dinding di kaki sebagian gedung kota
		float s = atan(p.y, p.x) * R_ST; vec2 c = floor(vec2(s, p.z) / 34.0); float h = fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453);
		if (h < 0.38) { float u = abs(nd.z) > 0.7 ? s : p.z; float w = 0.5 + 0.5 * cos(u / 5.2 * 6.28318); float t = max(tinggi, 0.0); sorot = mix(vec3(1.0, 0.70, 0.40), vec3(0.95, 0.90, 0.80), step(0.25, h)) * 1.5 * st_malam * pow(max(w, 0.0), 2.6 / (0.5 + t * 0.22)) * exp(-t / 6.5) * smoothstep(0.1, 0.9, t); }
	}
	return cahaya_rata(p, nd) * (0.10 + 0.90 * ao) * ng + pantul * (1.0 + 1.1 * (1.0 - ss(2.0, 9.0, tinggi))) * (0.35 + 0.65 * ao) + sorot * (0.4 + 0.6 * ao) + (g_rumah ? vec3(0.0) : neon_kw3(p + nd * 1.4)) * (0.35 + 0.65 * ao);
}
