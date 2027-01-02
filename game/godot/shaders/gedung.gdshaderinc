#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
#include "fasad.gdshaderinc"
uniform float susut = 0.0;                   // kotak pembawa bayangan sedikit lebih kecil dari dindingnya
// Fasad bangunan model sederhana (tahap peta): lantai, jendela, atap, dan lampu malam per gaya, dari parameter versi web
// (docs/app/inventaris/copper2.md 2.9). INSTANCE_CUSTOM = (gaya, muka depan, p1, p2). UV.x = 1 untuk atap.
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl;
varying flat vec4 v_g; varying flat vec3 v_uk; varying flat vec3 v_dd; varying flat float v_bn; varying flat ivec2 v_kt; varying float v_buka; varying flat vec3 v_T; varying flat vec3 v_U; varying float v_atap; varying flat float v_naik; varying flat int v_db; 
#ifdef TANPA_KAWASAN
const int v_kw = 0;                         // bangunan di luar kedua kawasan khusus: semua cabang gaya kawasan hilang saat shader disusun
#else
varying flat int v_kw;
#endif


float hs(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float pita(float x, float a, float b, float f) { return clamp(min(x - a, b - x) / max(f, 1e-4) + 0.5, 0.0, 1.0); }

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_uk = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	v_lok = VERTEX * v_uk; v_nl = NORMAL; v_g = INSTANCE_CUSTOM; v_dd = COLOR.rgb; v_atap = UV.x;
	vec3 o = floor(MODEL_MATRIX[3].xyz * 4.0);
	v_bn = fract(sin(dot(o, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
	int kd = int(COLOR.a * 1024.0 + 0.5); float naik = R_ST - length(MODEL_MATRIX[3].xy);       // a = benih / 1024, + 1 bila modul dekat sedang tampil
	
#ifndef TANPA_KAWASAN
	v_kw = kd >> 11;
#endif
	kd &= 2047; v_kt = ivec2(kd & 1023, naik > 1.0 ? 1 : 0); v_naik = naik;
	float ks = max(susut, kd >= 1024 ? 0.42 : 0.0); if (kd >= 1024 && int(v_g.x + 0.5) == 14) VERTEX *= 0.0;
	bool rmh = int(v_g.x + 0.5) == 3 || int(v_g.x + 0.5) == 9; if (rmh && kd >= 1024) ks = max(susut, 0.22);
	if (kd >= 1024 && (int(v_g.x + 0.5) == 4 || int(v_g.x + 0.5) == 10) && ((v_uk.x < 1.3 && v_uk.z < 1.3) || (v_uk.y < 1.4 && naik > 5.0 && min(v_uk.x, v_uk.z) < 1.8) || (v_uk.y <= 3.6 && naik > 1.0 && max(v_uk.x, v_uk.z) <= 6.2))) VERTEX *= 0.0;
	if (ks > 0.0 && UV.x < 0.5 && (susut > 0.0 || NORMAL.y < 0.8)) VERTEX.xz *= max(vec2(1.0) - 2.0 * ks / v_uk.xz, vec2(0.02));
	if (kd >= 1024 && susut == 0.0 && naik < 1.0 && VERTEX.y < 0.5) { int gt = int(v_g.x + 0.5); float dt = gt == 12 ? 4.2 : gt == 2 ? 3.6 : gt == 13 ? 5.0 : gt == 11 || (gt == 1 && v_uk.y > 12.0) ? 4.6 : gt == 0 && v_uk.y > 12.0 ? 4.4 : 0.0; if (dt > 0.0 && v_uk.y > dt + 1.0) VERTEX.y = dt / v_uk.y; }      // lantai toko kosong: isinya digambar toko_isi.gd
	if (COLOR.r < -0.5) VERTEX *= 0.0;      // pemain di lantai atas gedung ini (gedung_dalam.gd): kotaknya dilepas supaya jendelanya tembus
	v_T = normalize(MODEL_MATRIX[0].xyz); v_U = normalize(MODEL_MATRIX[1].xyz);
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}

bool kota(int g) { return g == 0 || g == 1 || g == 2 || g == 8 || (g >= 11 && g <= 14) || g == 3 || g == 9 || g == 4 || g == 10; }

void fragment() {
	if (kota(int(v_g.x + 0.5)) && v_atap < 0.5 && abs(v_nl.y) < 0.8) {
		int g = int(v_g.x + 0.5); int n = v_kt.x; bool sz = abs(v_nl.z) > abs(v_nl.x); float W = sz ? v_uk.x : v_uk.z; float H = v_uk.y;
		vec3 T; vec3 Z = cross(v_T, v_U);
		vec3 N = sz ? Z * sign(v_nl.z) : v_T * sign(v_nl.x); T = cross(v_U, N);
		Fas f; f.g = g; f.n = n; f.dd = v_dd; f.W = W; f.H = H; f.T = T; f.up = v_U; f.N = N; f.p = v_dunia; f.V = normalize(CAMERA_POSITION_WORLD + mat3(INV_VIEW_MATRIX) * EYE_OFFSET - v_dunia);
		f.u = sz ? v_lok.x * sign(v_nl.z) : -v_lok.z * sign(v_nl.x); f.y = v_lok.y; f.jarak = length(v_dunia - CAMERA_POSITION_WORLD); f.ketinggian = v_naik + f.y;
		bool rumah = g == 3 || g == 9; bool muka = abs((sz ? (v_nl.z < 0.0 ? 1.0 : 2.0) : (v_nl.x < 0.0 ? 3.0 : 4.0)) - v_g.y) < 0.5;
		Tata t = tata(g, n, W, H, v_g.z, floor(v_g.w * 8.0) / 8.0, v_kt.y == 1, v_kw); f.kw = v_kw; f.fw = length(fwidth(v_dunia)) * 0.7;
		f.bay = t.bay; f.fh = t.fh; f.bk = vec3((t.jd.y - t.jd.x) * 0.5 * t.bay, t.jd.z * t.fh, t.jd.w * t.fh); f.toko = false; f.si = 0; f.lt = 1.0; f.xt = 0.0; f.papan_uv = vec2(0.0);
		float lantai = industri(g) ? 0.0 : g == 3 ? (H >= 2.82 ? floor((H - 2.82) / 2.9 + 0.001) + 1.0 : 0.0) : g == 9 ? (muka && f.y < H ? 1.0 : 0.0) : floor((H - puncak(g) - t.ds) / t.fh + 0.001); float yy = f.y - t.ds; int lb = -1; vec2 uv; vec2 uk; vec2 sk = vec2(1.0);
		if (g == 14) { lb = v_kw == 1 ? 22 : v_kw == 2 ? 29 : 14 + int(acak(n, 7) * 2.0); uk = MD_UK[lb]; uv = vec2(f.u / uk.x, f.y / H); f.q = vec2(0.0); f.bi = 0; f.fi = 0; }
		else if (f.y < t.ds) {
			float lt = lebar_toko(g, W, v_g.z); float x = f.u + W * 0.5; int si = int(floor(x / lt)); f.xt = x - (float(si) + 0.5) * lt; int nd = int(round(v_uk.x / lebar_toko(g, v_uk.x, v_g.z))); bool pj = (g == 12 || g == 2) && !sz; if (pj && si == 0) si = v_nl.x > 0.0 ? nd - 1 : 16 + nd - 1; else if (pj && si == int(round(W / lt)) - 1) si = v_nl.x > 0.0 ? 16 : 0; else si += sz ? (N.z > 0.0 ? 0 : 16) : (v_nl.x > 0.0 ? 32 : 48);
			f.toko = true; f.si = si; f.lt = lt; f.fh = t.ds; f.bi = si; f.fi = 0; lb = muka_toko(g, n, si); uk = MD_UK[lb]; float yr = t.ds < uk.y ? f.y * uk.y / t.ds : min(f.y, uk.y - 0.02);
			f.q = vec2(f.xt, f.y); f.papan_uv = vec2(f.xt, yr - 3.5); uv = vec2((lb == 10 && acak(n * 7 + si, 22) < 0.5 ? -1.0 : 1.0) * f.xt / lt + 0.5, yr / uk.y); f.bk = vec3(0.4, -9.0, 9.0); sk = vec2(uk.x / lt, 1.0);
		} else if (yy < lantai * t.fh) {
			float bx = (f.u / W + 0.5) * round(W / t.bay); f.bi = int(floor(bx)); f.fi = int(floor(yy / t.fh)); f.q = vec2((fract(bx) - 0.5) * t.bay, yy - float(f.fi) * t.fh);
			lb = t.lapis; if (v_kw > 0) { lb = petak_kw(v_kw, lb, n, f.bi, f.fi); vec4 jd = jd_lembar(lb); f.bk = vec3((jd.y - jd.x) * 0.5 * t.bay, jd.z * t.fh, jd.w * t.fh); }
			if (rumah) {                                           // nomor petak rumah dihitung searah sumbu +s atau +za; pintu di petak tengah muka depan
				float ub = (sz ? v_lok.x : -v_lok.z) * (sz ? 1.0 : -1.0); int bu = int(floor((ub / W + 0.5) * round(W / t.bay)));
				if (g == 3 && muka && f.fi == 0 && bu == int(round(W / t.bay)) / 2) { lb = pintu_jenis(n); f.bk = RM_BK[lb]; }
				if (g == 9) f.bk = vec3(min(W - 1.0, 3.0) * 0.5, 0.0, 2.3 * min(H / 2.45, 1.0));
				uk = RM_UK[lb]; vec2 r = petakan(f.q, f.bk, vec2(t.bay, t.fh), RM_BK[lb], uk); uv = r / uk + vec2(0.5, 0.0);
			} else { uk = MD_UK[lb]; vec2 r = petakan(f.q, f.bk, vec2(t.bay, t.fh), MD_BK[lb], uk); uv = r / uk + vec2(0.5, 0.0); }
		} else { f.q = vec2(9.0, 9.0); f.bi = 0; f.fi = 0; }
		vec3 nt = vec3(0.0, 0.0, 1.0); f.ao = 1.0; f.buka = 1.0; f.b = Bagian(0.0, 0.0, 0.0, 0.0, 0.0, 0.0);
		if (industri(g) && H > 3.6 && W > 4.0 && !(max(v_uk.x, v_uk.z) < 7.2 && H > 20.0)) {               // pita jendela 1,6 m di bawah tepi atap
			float bx = (f.u / W + 0.5) * round(W / t.bay); f.bi = int(floor(bx)); f.fi = 0; f.fh = 3.0; f.q = vec2((fract(bx) - 0.5) * t.bay, f.y - (H - 3.0)); f.bk = vec3(0.42 * t.bay, 0.4, 2.0); float e = max(f.fw, 0.01);
			float jl = pita(f.q.x, -f.bk.x, f.bk.x, e) * pita(f.q.y, 0.4, 2.0, e); float ks_ = f.bk.x / 3.0; float tk = clamp((0.035 - abs(fract(f.q.x / ks_ + 0.5) - 0.5) * ks_) / e + 0.5, 0.0, 1.0) * min(1.0, 0.07 / e); f.b.kaca = jl * (1.0 - tk); f.b.kusen = jl * tk;
			f.b.trim = clamp(pita(f.q.x, -f.bk.x - 0.08, f.bk.x + 0.08, e) * pita(f.q.y, 0.33, 2.07, e) - jl, 0.0, 1.0);
		}
		if (industri(g) && H > 2.0) { float tp = max(step(H - 0.22, f.y), step(W * 0.5 - abs(f.u), 0.17)); f.b.trim = max(f.b.trim, tp); }
		if (lb >= 0) {
			vec2 du = vec2(dFdx(f.u), dFdx(f.y)) * sk / uk; vec2 dv = vec2(dFdy(f.u), dFdy(f.y)) * sk / uk; vec3 c = vec3(uv.x, 1.0 - uv.y, float(lb));
			vec4 r; vec4 m; if (rumah) { r = textureGrad(rumah_modul_rinci, c, du, dv); m = textureGrad(rumah_modul_bagian, c, du, dv); if (m.a > 0.6) m = vec4(0.0, 0.0, 1.0, 0.0); } else { r = textureGrad(modul_rinci, c, du, dv); m = textureGrad(modul_bagian, c, du, dv); } f.b = baca_bagian(m); f.ao = r.b; f.buka = r.a;
			vec2 q = r.rg * 2.0 - 1.0; nt = normalize(vec3(q, sqrt(max(1.0 - dot(q, q), 0.05))));
			if (!rumah && (lb == 8 || lb == 9)) {                               // sirip tegak menutup kaca di sampingnya bila dilihat serong
				float vx = dot(f.V, T); float jk = (lb == 9 ? 0.36 : 0.10) * abs(vx) / max(dot(f.V, N), 0.05); float dx = t.bay * 0.5 - f.q.x * sign(vx); float fu = length(vec2(dFdx(f.u), dFdy(f.u)));
				float tt = mix(clamp((jk - dx) / max(fu, 1e-3) + 0.5, 0.0, 1.0), min(jk / t.bay, 1.0), ss(0.35, 1.0, fu / t.bay)); float s1 = 1.0 - tt;
				f.b = Bagian(f.b.kaca * s1, f.b.kusen * s1 + tt, f.b.trim * s1, f.b.panel * s1, f.b.logam * s1, 0.0); nt = normalize(mix(nt, vec3(sign(vx), 0.0, 0.3), tt)); f.ao = mix(f.ao, 0.8, tt); f.buka = mix(f.buka, 0.6, tt);
			}
		} else if (rumah) f.b.trim = step(W * 0.5 - abs(f.u), 0.115);
		else if (g == 12 || g == 13) { float yp = f.y - (H - 1.2); f.b.trim = pita(yp, 0.0, 0.25, f.fw); }
		if (g == 3) f.ao *= 1.0 - 0.42 * (1.0 - ss(0.04, 0.60, H - f.y));                       // bayangan tritisan atap di dinding rumah jauh
		if (rumah && W * 0.5 - abs(f.u) < 0.115) f.b = Bagian(0.0, 0.0, 1.0, 0.0, 0.0, 0.0);
		if (rumah && f.ketinggian < 0.27 && f.b.panel + f.b.kusen + f.b.kaca < 0.3) { f.b = Bagian(0.0, 0.0, 1.0, 0.0, 0.0, 0.0); }
		f.lb = lb;
		vec3 alb; vec3 emi; float kasar; float logam; float spek; fasad(f, nt, alb, emi, kasar, logam, spek);
		vec3 nd = normalize(T * nt.x + v_U * nt.y + N * nt.z);
		ALBEDO = max(alb, vec3(0.020)); ROUGHNESS = kasar; METALLIC = logam; SPECULAR = spek; EMISSION = emi; NORMAL = normalize((VIEW_MATRIX * vec4(nd, 0.0)).xyz);
		v_buka = f.buka * mix(rumah || industri(g) ? 0.96 : 0.80, 1.0, ss(0.0, 26.0, f.ketinggian)) * (1.0 - f.b.kaca);
		IRRADIANCE = vec4(rata_kota(v_dunia, nd, f.ao, f.buka, f.ketinggian, rumah || industri(g)), 1.0);
		RADIANCE = vec4(mix(pantulan(v_dunia, reflect(-f.V, nd), max(kasar, 0.6)), st_kabut, 0.2) * f.ao * (1.0 - f.b.kaca) * 0.7, 1.0);
		FOG = vec4(st_kabut, kabut_di(f.jarak));
	} else {
	int g = int(v_g.x + 0.5); float H = v_uk.y; float sd = v_bn;
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec3 nmiring = vec3(0.0); float ro_ = 1.0; float logam_ = 0.0; vec3 col = v_dd; float kasar = 0.85; vec3 nyala = vec3(0.0); float kc = 0.0;
	bool sisi_z = abs(v_nl.z) > abs(v_nl.x);
	float W = sisi_z ? v_uk.x : v_uk.z; float u = sisi_z ? v_lok.x : v_lok.z; float y = v_lok.y;
	if (v_atap > 0.5 || abs(v_nl.y) > 0.8) {
		if (g == 6) {
			float at = atan(v_lok.z, v_lok.x) / 6.28318; float rr = length(v_lok.xz); vec3 dr = texture(derau, v_lok.xz * 0.11 + sd).rgb; float e = fwidth(rr) * 1.5 + 0.02;
			float rs = (1.0 - ss(0.02, 0.02 + e, abs(fract(at * 24.0 + 0.5) - 0.5) / 24.0 * 6.28318 * rr)) * min(1.0, 0.05 / e); col = mix(v_dd, vec3(0.30, 0.305, 0.31), 0.45) * (0.72 + 0.35 * dr.r) * (1.0 - 0.35 * rs); kasar = 0.5; logam_ = 0.2;
			nmiring = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		}
		else if (abs(v_nl.y) > 0.95) {
			vec4 ka = texture(kota_dasar, vec3(v_lok.xz / 2.0, 4.0)); float d1 = texture(derau, v_lok.xz * 0.06 + sd).r; float d2 = texture(derau, v_lok.xz * 0.021 + sd).b;
			vec3 krk = vec3(0.21, 0.205, 0.195) * ka.rgb * 1.99; vec3 aspal = vec3(0.045, 0.046, 0.050) * (0.8 + 0.5 * d1); vec3 putih = vec3(0.42, 0.42, 0.41) * (0.75 + 0.4 * d1);
			col = (sd < 0.45 ? krk : sd < 0.75 ? aspal : putih) * (0.75 + 0.5 * d2); col *= 1.0 - 0.35 * ss(0.55, 0.75, d2);
			float tp = min(v_uk.x * 0.5 - abs(v_lok.x), v_uk.z * 0.5 - abs(v_lok.z)); if (v_kw == 1) col = mix(col, aspal * 1.3, 0.75); else if (v_kw == 2) col = mix(col, vec3(0.44, 0.43, 0.40), 0.55);
			if (v_kw == 2 ? v_uk.x * v_uk.z > 60.0 && fract(sd * 7.31) < 0.62 : H < 22.0 && v_uk.x * v_uk.z > 150.0 && fract(sd * 7.31) < 0.14 && kota(g)) {      // atap hijau: hamparan sedum dalam bak, tepi kerikil (web g34, peluang 0,14)
				float d3 = texture(derau, v_lok.xz * 0.9 + sd).g; float d4 = texture(derau, v_lok.xz * 0.23 + sd).b; vec3 sed = mix(vec3(0.075, 0.13, 0.03), vec3(0.17, 0.20, 0.05), d3); sed = mix(sed, vec3(0.24, 0.10, 0.06), ss(0.55, 0.75, d4) * 0.7);
				float gr = step(min(abs(fract(v_lok.x / 6.0) - 0.5) * 6.0, 9.0), 0.0); vec2 bk = abs(fract(v_lok.xz / 1.2) - 0.5); col = mix(sed * (0.6 + 0.8 * d3), vec3(0.20, 0.19, 0.17) * (0.7 + 0.6 * d3), step(tp, 1.1) + gr); col *= 1.0 - 0.25 * ss(0.485, 0.495, max(bk.x, bk.y)); kasar = 0.95;
			}
			col = mix(col, v_kw == 1 ? vec3(0.075, 0.074, 0.072) : v_kw == 2 ? vec3(0.58, 0.57, 0.54) : vec3(0.34, 0.335, 0.31), step(tp, 0.45));
		} else {
			vec3 nr = normalize(v_nl / v_uk); bool az = abs(nr.z) > abs(nr.x); float naik_ = v_lok.y / max(length(nr.xz), 0.05);
			vec2 ua = vec2(az ? v_lok.x : v_lok.z, naik_); vec3 dr = texture(derau, ua * 0.055 + float(v_kt.x) * 0.137).rgb; float dr2 = texture(derau, ua * 0.43).b;
			if (FRONT_FACING) {
				float ro; vec2 na; atap_rumah(g, v_kt.x, ua, dr, dr2, col, kasar, na, ro, logam_); col *= mix(1.0, ro, 0.8);
				vec3 Tx = az ? v_T : cross(v_T, v_U); vec3 Nw = normalize(v_T * nr.x + v_U * nr.y + cross(v_T, v_U) * nr.z); vec3 Bw = normalize(v_U - Nw * dot(Nw, v_U)); nmiring = normalize(Nw + (Tx * na.x + Bw * na.y) * (1.0 - ss(35.0, 110.0, jarak)) * 1.1); ro_ = ro;
			} else { col = (g == 3 || g == 9 ? warna_trim(3, v_kt.x, v_dd) : vec3(0.30, 0.26, 0.20)) * (0.75 + 0.2 * dr.r) * (1.0 - 0.35 * step(0.94, fract(ua.x / 0.6))); ro_ = 0.55; }
		}
	} else if (g == 6) {
		float at = atan(v_lok.z, v_lok.x); vec2 uy = vec2(at * v_uk.x * 0.5, -y); vec3 dr = texture(derau, uy * 0.055 + sd).rgb; float dr2 = texture(derau, uy * 0.43).b; vec4 r; vec3 wd; int l;
		vec2 dx_ = dFdx(v_lok.xz); vec2 dy_ = dFdy(v_lok.xz); vec2 tg = vec2(-sin(at), cos(at)); vec2 dux = vec2(dot(dx_, tg), -dFdx(y)); vec2 duy = vec2(dot(dy_, tg), -dFdy(y));
		dinding_gudang(6, v_kt.x, v_dd, uy.x, y, H, v_naik + y, dux, duy, dr, dr2, r, wd, l); float lel = texture(derau, vec2(uy.x * 0.62, y * 0.038) + sd).g;
		col = wd * (1.0 - 0.30 * ss(0.45, 0.8, lel)) * (0.88 + 0.2 * dr.r); kasar = r.b; vec3 nw = normalize((INV_VIEW_MATRIX * vec4(normalize(NORMAL), 0.0)).xyz); vec3 rd = normalize(v_T * cos(at) + cross(v_T, v_U) * sin(at)); nmiring = rd * sign(dot(rd, nw) + 1e-4);
	} else {
		// lantai fh, lebar bay, jendela (x0, x1, y0, y1), tinggi dasar, peluang menyala
		float fh = 3.2; float bay = 3.0; vec4 jd = vec4(0.2, 0.8, 0.3, 0.82); float ds = 0.0; float pl = 0.4; bool ada = true;
		float k2 = hs(vec2(sd * 29.0, 5.7));
		if (g == 1) { fh = 3.6 + 0.8 * k2; bay = 1.2 + 1.8 * hs(vec2(sd * 53.0, 1.3)); jd = vec4(0.03, 0.97, 0.06, 0.94); pl = 0.35; }
		else if (g == 0) { ds = H > 12.0 ? 4.4 : 0.0; }
		else if (g == 2) { fh = 3.0 + 0.5 * k2; bay = 3.4; jd = vec4(0.2, 0.8, 0.28, 0.86); ds = 3.6; pl = 0.5; }
		else if (g == 3) { fh = 2.9; bay = 3.4; jd = vec4(0.3, 0.7, 0.32, 0.8); pl = 0.45; }
		else if (g == 4 || g == 10) { fh = H; bay = 6.0; jd = vec4(0.08, 0.92, 1.0 - 2.6 / max(H, 3.0), 1.0 - 1.0 / max(H, 3.0)); pl = 0.2; }
		else if (g == 7) { fh = H; bay = 4.0; jd = vec4(0.36, 0.64, 0.22, 0.85); pl = 0.7; }
		else if (g == 8) { fh = (H - 0.5) / max(1.0, round((H - 0.5) / 3.8)); bay = 3.2; jd = vec4(0.1, 0.9, 0.3, 0.85); pl = 0.3; }
		else if (g == 11) { fh = 3.9; bay = 3.6; jd = vec4(0.1, 0.9, 0.2, 0.85); ds = 4.6; }
		else if (g == 12) { bay = 2.5 + 0.9 * v_g.z; jd = vec4(0.3, 0.7, 0.2, 0.8); ds = 4.2; pl = 0.45; }
		else if (g == 13) { fh = 3.6; bay = 1.6 + 0.7 * v_g.z; jd = vec4(0.18, 0.82, 0.16, 0.84); ds = v_lok.y > H ? 0.0 : 5.0; }
		else ada = false;
		float nB = max(1.0, round(W / bay)); float bx = (u / W + 0.5) * nB; float yy = y - ds;
		float fx = fract(bx); float bi = floor(bx); float fy = fract(yy / fh); float fi = floor(yy / fh);
		float ax = fwidth(u) * nB / W; float ay = fwidth(y) / fh;
		float rx = ss(0.12, 0.35, ax); float ry = ss(0.12, 0.35, ay);
		// bahan dinding
		float dk = 1.0 - ss(15.0, 60.0, jarak);
		if (g == 12 || g == 8) { float br = floor(y / 0.075); vec2 bt = vec2(floor(u / 0.22 + 0.5 * mod(br, 2.0)), br); col *= mix(1.0, 0.8 + 0.4 * hs(bt), dk); }
		else if (g == 3 || g == 9) col *= mix(1.0, 1.0 - 0.3 * ss(0.82, 1.0, fract(y / 0.2)), dk);
		else if (g == 5) col *= mix(1.0, 1.0 - 0.35 * ss(0.88, 1.0, fract(u / 0.3)), dk);
		else if (g == 4 || g == 10 || g == 6) col *= mix(1.0, 0.86 + 0.14 * cos(u / 0.25 * 6.28), dk * (g == 6 ? 0.0 : 1.0));
		else if (g == 13) col *= mix(1.0, 1.0 - 0.3 * max(ss(0.95, 1.0, fract(y / 0.55)), ss(0.97, 1.0, fract(u / 1.1 + 0.5 * mod(floor(y / 0.55), 2.0)))), dk);
		if (g == 6) col *= 1.0 - 0.15 * ss(0.9, 1.0, fract(y / 0.8));
		float win = 0.0;
		if (ada && yy > 0.0 && y < H - 0.5) win = mix(pita(fx, jd.x, jd.y, ax), jd.y - jd.x, rx) * mix(pita(fy, jd.z, jd.w, ay), jd.w - jd.z, ry);
		bool toko = ds > 0.0 && y < ds;
		if (toko) { win = pita(fract(u / 4.2 + 0.5), 0.07, 0.93, fwidth(u) / 4.2) * pita(y, 0.55, 2.95, fwidth(y)); fi = -1.0; bi = floor(u / 4.2 + 0.5);
			float pp = pita(y, 3.1, 3.9, fwidth(y)); float w6 = hs(vec2(bi, sd * 53.0)); vec3 pc = w6 < 0.2 ? vec3(0.03, 0.12, 0.07) : w6 < 0.4 ? vec3(0.28, 0.04, 0.03) : w6 < 0.6 ? vec3(0.03, 0.07, 0.2) : w6 < 0.8 ? vec3(0.03) : vec3(0.5, 0.42, 0.28);
			col = mix(col, pc, pp * 0.9); }
		// pintu, lis putih rumah
		float muka = sisi_z ? (v_nl.z < 0.0 ? 1.0 : 2.0) : (v_nl.x < 0.0 ? 3.0 : 4.0); bool depan = abs(muka - v_g.y) < 0.5;
		if (depan && (g == 3 || g == 9 || g == 5 || g == 10 || g == 7)) {
			vec2 pt = g == 3 ? vec2(1.0, 2.1) : g == 9 ? vec2(3.0, 2.3) : g == 7 ? vec2(2.2, 3.4) : g == 5 ? vec2(0.4 * W, 0.62 * H) : vec2(0.6 * W, 0.8 * H);
			float pi = pita(u, -pt.x * 0.5, pt.x * 0.5, fwidth(u)) * step(y, pt.y); float rk = pita(u, -pt.x * 0.5 - 0.14, pt.x * 0.5 + 0.14, fwidth(u)) * step(y, pt.y + 0.14);
			float q = hs(vec2(sd * 7.0, 1.0)); vec3 pw = g == 5 ? vec3(0.32, 0.06, 0.05) : g == 3 ? (q < 0.25 ? vec3(0.13, 0.07, 0.04) : q < 0.45 ? vec3(0.04, 0.11, 0.07) : q < 0.62 ? vec3(0.04, 0.08, 0.17) : q < 0.78 ? vec3(0.25, 0.03, 0.03) : vec3(0.6)) : vec3(0.45, 0.46, 0.46);
			win *= 1.0 - rk; col = mix(col, vec3(0.7, 0.69, 0.66), rk); col = mix(col, pw * (g == 9 || g == 10 ? 1.0 - 0.3 * ss(0.85, 1.0, fract(y / 0.5)) : 1.0), pi);
		}
		if (g == 3 || g == 5 || g == 7) col = mix(col, vec3(0.7, 0.69, 0.66), step(W * 0.5 - abs(u), 0.14) * dk);
		if (ada && !toko) { float bk = clamp(mix(pita(fx, jd.x - 0.03, jd.y + 0.03, ax), 0.0, rx) * mix(pita(fy, jd.z - 0.04, jd.w + 0.04, ay), 0.0, ry) - win, 0.0, 1.0) * step(0.0, yy) * step(y, H - 0.5); col = mix(col, g == 1 ? vec3(0.2, 0.22, 0.24) : vec3(0.62, 0.61, 0.58), bk); }
		// kaca
		float k5 = hs(vec2(sd * 43.0, 7.7)); vec3 tn = k5 < 0.35 ? vec3(0.75, 0.88, 1.0) : k5 < 0.55 ? vec3(0.78, 1.0, 0.9) : k5 < 0.8 ? vec3(0.92, 0.92, 0.94) : vec3(1.0, 0.86, 0.7);
		float id = hs(vec2(bi, fi) + sd * 31.0);
		col = mix(col, tn * (0.03 + 0.05 * id), win); kasar = mix(kasar, 0.12, win); kc = win;
		float lt = clamp(pl * 0.7 * (0.4 + 1.2 * hs(vec2(sd * 41.0, 3.7))), 0.0, 0.9);
		float hid = mix(step(id, lt), lt, max(rx, ry)); if (toko) hid = step(id, 0.6);
		vec3 wl = (g == 0 || g == 1 || g == 8 || g == 13) ? (id < 0.2 ? vec3(0.8, 0.9, 1.0) : vec3(1.0, 0.9, 0.75)) : vec3(1.0, 0.72, 0.42);
		nyala = wl * hid * st_malam * win * 0.5 * (0.6 + 0.6 * hs(vec2(fi, bi + sd * 9.0)));
		col *= mix(0.65, 1.0, ss(0.0, 1.2, y));
	}
	ALBEDO = col; ROUGHNESS = kasar; EMISSION = nyala; SPECULAR = mix(0.4, 0.7, kc);
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); METALLIC = logam_;
	if (dot(nmiring, nmiring) > 0.5) { nd = nmiring; NORMAL = normalize((VIEW_MATRIX * vec4(nd, 0.0)).xyz); }
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd) * ro_, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.45) * mix(0.4, 1.3, kc), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak)); v_buka = 1.0;
	}
}

#include "cahaya_kota.gdshaderinc"
