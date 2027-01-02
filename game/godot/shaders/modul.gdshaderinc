#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
#include "fasad.gdshaderinc"
// Modul fasad dekat (Modul.glb), ditata kota_dekat.gd. INSTANCE_CUSTOM: x = (lebar petak, tinggi lantai), y = (lebar muka, tinggi gedung), z = (u, y pangkal),
// masing-masing dua half-float; w = gaya + 16 x lembar + 512 x bi + 32768 x fi + 2097152 x p2 (8 tingkat). COLOR instans = warna dinding, a = benih / 1024.
// Bagian rumah (Rumah.glb, ditata rumah_dekat.gd) memakai jenis 5 sampai 11.
// CUSTOM0 titik = (AO, keterbukaan, bagian x 16 / 255), dipindah dari warna titik glb oleh kota_dekat.gd.
uniform int jenis = 0;                       // 0 jendela, 1 muka toko, 2 lis atau pita sepanjang dinding, 3 balkon, 4 dinding polos, 5 lis (x ditarik), 6 tegak (y), 7 pintu dan garasi, 8 tritisan (x, z), 9 bubungan, 10 benda kaku, 11 segitiga, 12 ditarik tiga arah
uniform vec2 acuan = vec2(3.0, 3.2);
uniform vec3 bukaan = vec3(0.5, 0.6, 2.5);
uniform vec3 titik_toko = vec3(0.0); uniform float jarak_toko = 0.0;      // toko dalam jarak ini berisi sungguhan (toko_isi.gd); kacanya digambar kaca_toko.gdshader
uniform vec4 pintu = vec4(0.0); uniform vec4 daun_pintu = vec4(9.0, 9.0, 1.0, 0.0);      // toko yang pintunya terbuka (letak dan sudut), dan tepi daun pintu modul ini serta sisi engselnya
varying vec3 v_dunia; varying vec3 v_ref; varying vec3 v_n; varying vec2 v_q; varying float v_ao; varying float v_bk; varying float v_buka;
varying flat int v_k; varying flat ivec4 v_i; varying flat vec4 v_a; varying flat vec4 v_c; varying flat vec3 v_dd; varying flat float v_naik;

#ifdef TANPA_KAWASAN
const int v_kw = 0;
#else
varying flat int v_kw;
#endif
 varying flat vec3 v_T; varying flat vec3 v_U; varying flat vec3 v_Z;

void vertex() {
	vec2 a = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.x)); vec2 b = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.y)); vec2 c = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.z));
	int w = int(INSTANCE_CUSTOM.w + 0.5); v_i = ivec4(w & 15, (w >> 4) & 31, (w >> 9) & 63, (w >> 15) & 63); float p2 = float(w >> 21) / 8.0;
	v_ref = VERTEX; v_n = NORMAL;
	v_k = int(CUSTOM0.z * 255.0 / 16.0 + 0.5); v_ao = CUSTOM0.x; v_bk = CUSTOM0.y;
	v_dd = COLOR.rgb; int sd = int(COLOR.a * 1024.0 + 0.5); 
#ifndef TANPA_KAWASAN
	v_kw = sd >> 11;
#endif
	sd &= 1023;
	v_a = vec4(a, b); v_c = vec4(c, float(sd), p2);
	vec3 p = VERTEX;
	if (jenis == 0) {
		float hw = 0.0; Tata t = tata(v_i.x, sd, b.x, b.y, 0.0, p2, true, 0); vec4 jd = t.jd;
		if (v_i.x == 12) { float l = min((1.0 + 0.3 * p2) / a.x, 0.7) * 0.5; jd = vec4(0.5 - l, 0.5 + l, 0.2, 0.8); }
		if (v_i.y > 15 && v_i.y < 31) jd = jd_lembar(v_i.y);
		p.xy = petakan(p.xy, bukaan, acuan, vec3((jd.y - jd.x) * 0.5 * a.x, jd.z * a.y, jd.w * a.y), a);
	} else if (jenis == 1) { p.x *= a.x / acuan.x; if (a.y < acuan.y) p.y *= a.y / acuan.y; else if (p.y > acuan.y - 0.01) p.y = a.y;
		if (VERTEX.z > 0.0 && VERTEX.x < -acuan.x * 0.5 + 0.004 && (v_i.w & 1) == 1) p.x -= VERTEX.z; if (VERTEX.z > 0.0 && VERTEX.x > acuan.x * 0.5 - 0.004 && (v_i.w & 2) == 2) p.x += VERTEX.z; }   // sudut gedung: sambungan serong
	else if (jenis == 2) {                                         // ujung lis dipotong 45 derajat di sudut gedung; v_i.z = 1 kiri, 2 kanan, 3 keduanya
		float x = p.x / acuan.x * a.x; if (p.x < -acuan.x * 0.499 && (v_i.z & 1) == 1) x -= p.z; if (p.x > acuan.x * 0.499 && (v_i.z & 2) == 2) x += p.z; p.x = x;
	} else if (jenis == 3) p.x *= a.x / acuan.x;
	else if (jenis == 5) p.x *= a.x;
	else if (jenis == 6) p.y *= a.y;
	else if (jenis == 7) p.xy = petakan(p.xy, bukaan, acuan, vec3(v_i.x == 9 ? min(a.x - 1.0, 3.0) * 0.5 : bukaan.x, bukaan.y, v_i.x == 9 ? bukaan.z * min(a.y / 2.45, 1.0) : bukaan.z), a);
	else if (jenis == 8) { p.x *= a.x; p.z *= a.y; }
	else if (jenis == 9) { p.x *= a.x; p.y -= abs(p.z) * c.x - 0.0; }
	else if (jenis == 12) p *= vec3(a.x, b.y, a.y);
	else if (jenis != 10) p.xy *= a;
	if (jenis == 1 && pintu.w != 0.0 && VERTEX.x > daun_pintu.x - 0.002 && VERTEX.x < daun_pintu.y + 0.002 && VERTEX.y > 0.03 && VERTEX.y < 2.33 && VERTEX.z < -0.02 && VERTEX.z > -0.96 && distance(MODEL_MATRIX[3].xyz, pintu.xyz) < 0.3) {      // daun pintu berayun ke dalam
		vec2 en = vec2((daun_pintu.z > 0.0 ? daun_pintu.x : daun_pintu.y) * a.x / acuan.x, daun_pintu.x > 0.7 && daun_pintu.y < 1.75 || daun_pintu.y < -0.7 ? -0.945 : -0.125); float sd2 = pintu.w * daun_pintu.z; vec2 r = p.xz - en; p.xz = en + vec2(r.x * cos(sd2) + r.y * sin(sd2), -r.x * sin(sd2) + r.y * cos(sd2));
		v_n.xz = vec2(v_n.x * cos(sd2) + v_n.z * sin(sd2), -v_n.x * sin(sd2) + v_n.z * cos(sd2));
	}
#ifndef KACA_TOKO
	if (jenis == 1 && (v_k == 3 || (VERTEX.z < -0.955 && NORMAL.z > 0.9)) && (v_i.w & 4) != 0 && distance(MODEL_MATRIX[3].xyz, titik_toko) < jarak_toko) p = vec3(0.0);
#endif
	if (jenis == 1 && acuan.x < 3.0 && jarak_toko > 0.0) {              // lobi (gedung_dalam.gd): kaca dekat digambar terpisah, dan di petak pintu kaca bawah serta ambangnya dilepas
#ifdef KACA_TOKO
		if (distance(MODEL_MATRIX[3].xyz, titik_toko) >= jarak_toko) p = vec3(0.0);
#endif
		if ((v_i.w & 8) != 0 && distance(MODEL_MATRIX[3].xyz, titik_toko) < jarak_toko && ((v_k == 3 && VERTEX.y < 2.56) || (v_k == 4 && VERTEX.y < 0.101))) p = vec3(0.0);
	}
	v_T = normalize(MODEL_MATRIX[0].xyz); v_U = normalize(MODEL_MATRIX[1].xyz); v_Z = normalize(MODEL_MATRIX[2].xyz);
	VERTEX = p; v_q = p.xy; v_dunia = (MODEL_MATRIX * vec4(p, 1.0)).xyz; v_naik = max(R_ST - length(MODEL_MATRIX[3].xy) - c.y, 0.0);
}

#ifdef MUKA_DALAM
uniform float buka = 1.0;
void fragment() {                                               // sisi dalam muka toko, dilihat pembeli: cahaya lampu toko, bukan cahaya jalan
	if (v_k == 3) discard;
	int n = int(v_c.z + 0.5); vec3 tk = warna_toko(acak(n * 7 + v_i.z, 42)); vec3 c = v_k == 2 ? tk * 0.8 + 0.03 : v_k == 5 || v_k == 9 ? tk + 0.02 : v_k == 4 || v_k == 10 ? vec3(0.10) : vec3(0.62, 0.58, 0.50);
	vec3 L = normalize(vec3(0.25, 0.80, -0.55)); float d = 0.45 + 0.55 * abs(dot(normalize(v_n), L)); vec3 dr = texture(derau, v_q * 0.6).rgb;
	vec3 siang = (st_garis * 0.55 + st_ambien) * 0.6; float terang = mix(0.36, 1.0, st_malam) * mix(1.0, buka, st_malam);
	ALBEDO = c * (0.88 + 0.24 * dr.g) * d * (vec3(1.0, 0.86, 0.66) * terang * 0.62 + siang * 0.22) * (0.75 + 0.25 * v_ao);
}
#else
void fragment() {
	int g = v_i.x; int n = int(v_c.z + 0.5); float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	Fas f; f.g = g; f.n = n; f.dd = v_dd; f.W = v_a.z; f.H = v_a.w; f.bay = v_a.x; f.fh = v_a.y; f.bi = v_i.z; f.fi = v_i.w;
	f.T = v_T; f.up = v_U; f.N = v_Z;
	f.u = v_c.x + v_q.x; f.y = v_c.y + v_q.y; f.q = v_q; f.p = v_dunia; f.V = normalize(CAMERA_POSITION_WORLD + mat3(INV_VIEW_MATRIX) * EYE_OFFSET - v_dunia); f.jarak = jarak; f.ketinggian = v_naik + f.y;
	f.fw = length(fwidth(v_dunia)) * 0.7; f.toko = jenis == 1; f.si = v_i.z; f.lt = v_a.x; f.xt = v_q.x; f.papan_uv = vec2(v_q.x, v_ref.y - 3.5);
	vec4 jd = tata(g, n, v_a.z, v_a.w, 0.0, v_c.w, true, 0).jd; if (g == 12) { float l = min((1.0 + 0.3 * v_c.w) / v_a.x, 0.7) * 0.5; jd = vec4(0.5 - l, 0.5 + l, 0.2, 0.8); } if (v_i.y > 15 && v_i.y < 31) jd = jd_lembar(v_i.y); f.kw = v_kw; f.lb = v_i.y < 31 ? v_i.y : 0;
	f.bk = vec3((jd.y - jd.x) * 0.5 * v_a.x, jd.z * v_a.y, jd.w * v_a.y); if (jenis != 0) f.bk = vec3(0.4, -9.0, 9.0); bool rumah = g == 3 || g == 9; bool ind = industri(g); if (jenis == 7) f.bk = vec3(g == 9 ? min(v_a.x - 1.0, 3.0) * 0.5 : bukaan.x, bukaan.y, bukaan.z);
	int k = v_k; f.b = Bagian(k == 3 ? 1.0 : 0.0, k == 2 ? 1.0 : 0.0, k == 1 || k == 8 ? 1.0 : 0.0, k == 5 || k == 9 ? 1.0 : 0.0, k == 4 || k == 10 ? 1.0 : 0.0, k == 7 ? 1.0 : 0.0);
	float khusus = 0.0; if (v_kw > 0 && k == 6 && v_i.y > 15) khusus = 8.0; if (ind) { if (k == 8) { khusus = 1.0; f.b.trim = 1.0; } else if (k == 7) { khusus = 3.0; f.b.nama = 0.0; f.b.trim = 1.0; } else if (k == 6) khusus = 4.0; else if (k == 5) { khusus = 6.0; f.b.trim = 1.0; } else if (k == 4) khusus = 7.0; }
	if (rumah) { if (k == 8) { khusus = 1.0; f.b.trim = 1.0; } else if (k == 7) { khusus = jenis == 10 ? 3.0 : 2.0; f.b.nama = 0.0; f.b.trim = 1.0; } else if (k == 6) khusus = 4.0; else if (k == 5) khusus = 5.0; }
	float ao = v_ao; float bk = v_bk; vec3 nt = normalize(v_n);
	if (v_i.y < 31 && nt.z > 0.7 && (jenis < 3 || jenis == 7)) {                   // AO halus dari lembar modul untuk bidang yang menghadap ke luar
		vec3 qr = vec3(v_ref.x / acuan.x + 0.5, 1.0 - v_ref.y / acuan.y, float(v_i.y)); vec4 r = rumah ? texture(rumah_modul_rinci, qr) : texture(modul_rinci, qr); float w = ss(0.7, 0.95, nt.z) * 0.85; ao = mix(ao, r.b, w); bk = mix(bk, r.a, w);
	}
	f.ao = ao; f.buka = bk; vec3 alb; vec3 emi; float kasar; float logam; float spek; vec3 n0 = nt;
	if (abs(nt.x) > 0.7) { f.u = v_c.x + v_ref.z; } else if (abs(nt.y) > 0.7) { f.y += v_ref.z; }
	if (g == 6 && jenis == 12) f.u = atan(v_ref.z, v_ref.x) * v_a.x;
	fasad(f, nt, alb, emi, kasar, logam, spek);
	if (khusus > 0.5) {                                             // bahan khas rumah: fondasi, atap, kaca lampu, karet, tanah liat
		vec2 uy = abs(n0.x) > 0.7 ? vec2(v_ref.z, f.y) : abs(n0.y) > 0.7 ? vec2(f.u, v_ref.z) : vec2(f.u, f.y); vec3 dr = texture(derau, uy * 0.07 + float(n) * 0.13).rgb; float d2 = texture(derau, uy * 0.9).g;
		if (khusus < 1.5) { vec4 a = texture(kota_dasar, vec3(uy * 0.6, 2.0)); alb = vec3(0.27, 0.262, 0.245) * a.rgb * 1.99 * (0.7 + 0.45 * dr.r) * (1.0 - 0.4 * (1.0 - ss(0.0, 0.18, f.ketinggian))); kasar = 0.9; nt = n0; }
		else if (khusus < 2.5) { float ro; vec2 na; atap_rumah(g, n, uy, dr, d2, alb, kasar, na, ro, logam); alb *= 0.92; nt = n0; }
		else if (khusus < 3.5) { alb = vec3(0.35, 0.33, 0.28); emi = vec3(1.0, 0.72, 0.40) * (0.02 + 5.0 * st_malam); kasar = 0.2; }
		else if (khusus < 4.5) { alb = vec3(0.022); kasar = 0.75; }
		else if (khusus > 7.5) {                                   // jemuran dan tanaman di balkon kawasan
			float kc = acak(n * 3 + f.bi * 11 + f.fi * 29 + int(floor(v_ref.x * 2.7 + 9.0)), 95); alb = v_kw == 2 ? mix(vec3(0.040, 0.095, 0.020), vec3(0.115, 0.190, 0.042), kc) * (acak(n * 5 + int(floor(v_ref.x * 1.3 + 9.0)), 97) < 0.12 ? vec3(2.4, 0.9, 2.2) : vec3(1.0)) : v_ref.y < 1.0 ? mix(vec3(0.045, 0.10, 0.022), vec3(0.10, 0.17, 0.035), kc) : kc < 0.2 ? vec3(0.42, 0.40, 0.36) : kc < 0.4 ? vec3(0.05, 0.08, 0.16) : kc < 0.55 ? vec3(0.30, 0.05, 0.03) : kc < 0.7 ? vec3(0.34, 0.20, 0.04) : kc < 0.85 ? vec3(0.03, 0.03, 0.035) : vec3(0.05, 0.20, 0.19);
			alb *= 0.75 + 0.4 * d2; kasar = 0.92; nt = n0;
		}
		else if (khusus > 5.5) { vec4 m = texture(kota_dasar, vec3(uy / 0.9, 3.0)); float kt = smoothstep(0.03, 0.07, m.a - 0.05 * dr.b); if (khusus < 6.5) { alb = mix(vec3(0.15, 0.07, 0.035), vec3(0.62, 0.40, 0.045) * (0.8 + 0.3 * dr.r), kt); kasar = 0.5; logam = 0.0; } else { alb = mix(vec3(0.17, 0.085, 0.045), vec3(0.42, 0.43, 0.44) * (0.75 + 0.45 * d2), smoothstep(0.02, 0.05, m.a - 0.03 * dr.b)); kasar = 0.44 + 0.15 * dr.g; logam = 0.35; } nt = n0; }
		else { alb = vec3(0.30, 0.125, 0.070) * (0.7 + 0.5 * dr.r); kasar = 0.85; nt = n0; }
	}
	vec3 nd = normalize(f.T * nt.x + f.up * nt.y + f.N * nt.z); if (abs(n0.x) > 0.7 || abs(n0.y) > 0.7) nd = normalize(f.T * n0.x + f.up * n0.y + f.N * n0.z);
	#ifdef KACA_TOKO
	ALPHA = 1.0 - logam; PREMUL_ALPHA_FACTOR = 1.0; logam = 0.0;
#endif
	ALBEDO = max(alb, vec3(0.020)); ROUGHNESS = kasar; METALLIC = logam; SPECULAR = spek; EMISSION = emi; NORMAL = normalize((VIEW_MATRIX * vec4(nd, 0.0)).xyz); AO = 1.0;
	v_buka = bk * mix(rumah || ind ? 0.96 : 0.80, 1.0, ss(0.0, 26.0, f.ketinggian)) * (1.0 - f.b.kaca);
	IRRADIANCE = vec4(rata_kota(v_dunia, nd, ao, bk, f.ketinggian, rumah || ind), 1.0);
	RADIANCE = vec4(mix(pantulan(v_dunia, reflect(-f.V, nd), max(kasar, 0.6)), st_kabut, 0.2) * ao * (1.0 - f.b.kaca) * 0.7, 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_kota.gdshaderinc"
#endif
