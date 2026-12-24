shader_type canvas_item;
render_mode unshaded, blend_disabled;
#include "stasiun.gdshaderinc"
#include "awan_lapis.gdshaderinc"
// Awan bervolume: sinar tiap piksel ditelusuri di dalam lapisan awan, terang dihitung dari tebal awan di atasnya (cahaya datang dari garis matahari di sumbu).
// Gambar ini dua kali lebar layar: kiri = awan di sisi dekat, kanan = awan di sisi seberang silinder. Hasil = warna x alfa, alfa; ditempel oleh awan_tempel.gdshader.
uniform sampler2D peta : filter_linear, repeat_enable;             // awan.gd: R lebat, G lebat x tinggi dasar (0..1 = 240..440 m)
uniform sampler3D derau3 : filter_linear_mipmap, repeat_enable;      // blender/scripts/langit/awan_derau.py
uniform vec3 mata; uniform mat3 arah; uniform vec2 bidang = vec2(1.0);        // letak, sumbu kamera, tangen setengah bidang pandang
uniform float geser = 0.0;                                            // hanyut sejak peta terakhir digambar (m)
uniform float mendung = 0.0; uniform float waktu = 0.0; uniform vec3 fajar = vec3(0.0);
uniform float langkah = 0.035; uniform int batas = 72;

vec2 peta_di(vec3 q, vec2 g) { return textureLod(peta, vec2(atan(q.y, q.x) / TAU + g.x / KEL, 0.5 - (q.z - geser + g.y) / 8000.0), 0.0).rg; }
// Pinggir gumpalan digeser derau lebar, jadi awan tidak pernah berbentuk bulatan utuh.
vec2 geser_di(vec3 q) { vec3 p = vec3(atan(q.y, q.x) * R_ST, R_ST - length(q.xy), q.z - waktu * 1.8); return (textureLod(derau3, p * vec3(1.0, 1.6, 1.0) / 349.066, 1.0).rg - vec2(0.5)) * 150.0 + (textureLod(derau3, p * vec3(1.0, 1.4, 1.0) / 130.9 + 0.4, 1.0).gr - vec2(0.5)) * 40.0; }

// Kepekatan 0..1 di titik q. rinci = 0 tanpa gerigi (untuk bayangan), 1 penuh.
float pekat_di(vec3 q, vec2 c, float rinci, float lod) {
	float h = R_ST - length(q.xy); float dasar = 222.0 + 200.0 * c.g / max(c.r, 1e-3); float lb = c.r * (1.0 + 0.35 * mendung); float tebal = mix(26.0, 150.0 + 45.0 * mendung, smoothstep(0.05, 1.15, lb));
	float y = (h - dasar) / tebal; if (y <= -0.04 || y >= 1.25) return 0.0;
	vec3 p = vec3(atan(q.y, q.x) * R_ST, h - waktu * 0.45, q.z - waktu * 1.8); float a = textureLod(derau3, p / 261.799, lod).r;
	float bentuk = smoothstep(0.02, 0.60, lb) * smoothstep(-0.04, 0.09, y) * (1.0 - smoothstep(0.35, 1.25, y) * 0.95); float a2 = textureLod(derau3, p / 104.72 + 0.17, lod + 0.4).g; float d = bentuk - (1.0 - a) * 0.52 - (1.0 - a2) * 0.20;
	if (d <= 0.0) return 0.0;
	if (rinci <= 0.0) return clamp(d * 3.0, 0.0, 1.0);
	float g = textureLod(derau3, vec3(p.x, p.y + waktu * 0.3, p.z) / 78.54, lod + 0.6).g; float g2 = textureLod(derau3, p / 24.0 + 0.31, lod + 1.2).g;
	float gerigi = mix(1.0 - g, g, clamp(0.35 - y * 1.5, 0.0, 0.35)) * 0.70 + (1.0 - g2) * 0.30;
	return clamp((d - gerigi * 0.46 * rinci * (1.0 - clamp(d * 1.3, 0.0, 1.0))) * mix(1.9, 4.6, clamp(y * 1.6, 0.0, 1.0)), 0.0, 1.0);
}

void fragment() {
	bool jauh = UV.x > 0.5; vec2 uv = vec2(fract(UV.x * 2.0), UV.y); vec2 n = vec2(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0) * bidang;
	vec3 d = normalize(arah * vec3(n, -1.0)); vec4 ps = potongan_awan(mata, d); vec2 s = jauh ? ps.zw : ps.xy; COLOR = vec4(0.0);
	if (s.y > s.x) {
		float acak = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))); float T = 1.0; vec3 L = vec3(0.0); float dkt = smoothstep(30.0, 160.0, s.x);
		float t = s.x + clamp(max(s.x, 150.0) * langkah, 7.0, 90.0) * acak; bool dalam = false; int kosong = 0;
		for (int i = 0; i < batas; i++) {
			if (t > s.y || T < 0.02) break;
			float besar = clamp(max(t, 150.0) * langkah, 7.0, 90.0); float ds = dalam ? min(3.0 + t * langkah * 0.20, 15.0) : besar;
			vec3 q = mata + d * t; vec2 gs = geser_di(q); vec2 c = peta_di(q, gs); float lod = clamp(log2(ds / 5.0) * 0.7, 0.0, 3.0); float k = 0.0;
			if (c.r > 0.02) {
				if (!dalam) { if (pekat_di(q, c, 0.0, 1.0) > 0.0) { dalam = true; kosong = 0; t -= besar * 0.9 - min(3.5 + t * langkah * 0.24, 15.0) * fract(acak * 7.0 + 0.3); t = max(t, s.x); continue; } }      // masuk awan: mundur, lalu maju dengan langkah halus
				else { k = pekat_di(q, c, 1.0, lod); if (k <= 0.004) { kosong += 1; if (kosong > 5) dalam = false; } else kosong = 0; }
			} else dalam = false;
			if (k > 0.004) {
				vec3 up = atas_di(q); float tau = 0.0; float sb = 0.0;                                 // tebal awan ke arah garis matahari
				for (int j = 0; j < 4; j++) { float x = j == 0 ? 7.0 : j == 1 ? 22.0 : j == 2 ? 50.0 : 95.0; vec3 e = q + up * x; tau += pekat_di(e, peta_di(e, gs), j < 2 ? 0.7 : 0.0, 1.0) * (x - sb); sb = x; }
				float h = R_ST - length(q.xy); float y = clamp((h - 222.0 - 200.0 * c.g / max(c.r, 1e-3)) / 150.0, 0.0, 1.0);
				float ct = dot(d, up); float fase = mix(0.92, 1.9, pow(clamp(ct, 0.0, 1.0), 5.0));                // tepi bercahaya bila awan berada di antara mata dan garis matahari
				float lurus = exp(-tau * 0.085); float baur = 0.24 * exp(-tau * 0.022) + 0.07 * exp(-tau * 0.005); float bubuk = 1.0 - 0.55 * exp(-tau * 0.12 - k * 1.2);
				vec3 sinar = st_garis * vec3(0.98, 1.0, 1.03) * (1.16 * lurus * fase + baur * 1.2) * bubuk * (1.0 - 0.35 * mendung);
				vec3 langit = st_ambien * mix(1.0, 0.13, st_malam) * (0.45 + 0.50 * y) + st_garis * vec3(0.085, 0.090, 0.070) * (1.0 - 0.6 * y);        // pantulan daratan dari bawah dan seberang
				vec3 cap = vec3(1.0, 0.66, 0.33) * st_cap * mix(1.0, 0.22, st_malam) * (0.10 + 0.22 * smoothstep(0.0, 3800.0, abs(q.z))) * exp(-tau * 0.015);
				float kota = smoothstep(50.0, 300.0, q.z + 4000.0) * (1.0 - smoothstep(2350.0, 2900.0, q.z + 4000.0)); vec3 lampu = vec3(1.0, 0.62, 0.30) * 0.020 * st_malam * (0.12 + 0.88 * kota) * exp(-y * 3.2);
				vec3 w3 = sinar + langit + cap + lampu + fajar * 0.6; float lum = dot(w3, vec3(0.3, 0.55, 0.15)); w3 = mix(w3, vec3(lum) * vec3(0.95, 1.0, 1.06), 0.55 * mendung);
				float ek = exp(-k * 0.11 * ds); float b = T * (1.0 - ek); L += mix(w3, st_kabut, kabut_di(t) * 0.85) * b; T *= ek;
			}
			t += ds * (c.r > 0.02 ? 1.0 : 1.6);
		}
		float al = (1.0 - T); if (T < 0.03) { L *= 1.0 / max(al, 1e-4); al = 1.0; }
		COLOR = vec4(L, al) * dkt;
	}
}
