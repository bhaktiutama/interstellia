shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
#include "fasad.gdshaderinc"
uniform float susut = 0.0;                   // kotak pembawa bayangan sedikit lebih kecil dari dindingnya
// Fasad bangunan model sederhana (tahap peta): lantai, jendela, atap, dan lampu malam per gaya, dari parameter versi web
// (docs/app/inventaris/copper2.md 2.9). INSTANCE_CUSTOM = (gaya, muka depan, p1, p2). UV.x = 1 untuk atap.
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl;
varying flat vec4 v_g; varying flat vec3 v_uk; varying flat vec3 v_dd; varying flat float v_bn; varying flat ivec2 v_kt; varying float v_buka; varying flat vec3 v_T; varying flat vec3 v_U; varying float v_atap; varying flat float v_naik;

float hs(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float pita(float x, float a, float b, float f) { return clamp(min(x - a, b - x) / max(f, 1e-4) + 0.5, 0.0, 1.0); }

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_uk = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	v_lok = VERTEX * v_uk; v_nl = NORMAL; v_g = INSTANCE_CUSTOM; v_dd = COLOR.rgb; v_atap = UV.x;
	vec3 o = floor(MODEL_MATRIX[3].xyz * 4.0);
	v_bn = fract(sin(dot(o, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
	int kd = int(COLOR.a * 1024.0 + 0.5); float naik = R_ST - length(MODEL_MATRIX[3].xy);       // a = benih / 1024, + 1 bila modul dekat sedang tampil
	v_kt = ivec2(kd & 1023, naik > 1.0 ? 1 : 0); v_naik = naik;
	float ks = max(susut, kd >= 1024 ? 0.42 : 0.0); if (kd >= 1024 && int(v_g.x + 0.5) == 14) VERTEX *= 0.0;
	if (ks > 0.0 && UV.x < 0.5 && (susut > 0.0 || NORMAL.y < 0.8)) VERTEX.xz *= max(vec2(1.0) - 2.0 * ks / v_uk.xz, vec2(0.02));
	v_T = normalize(MODEL_MATRIX[0].xyz); v_U = normalize(MODEL_MATRIX[1].xyz);
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

bool kota(int g) { return g == 0 || g == 1 || g == 2 || g == 8 || (g >= 11 && g <= 14); }

void fragment() {
	if (kota(int(v_g.x + 0.5)) && v_atap < 0.5 && abs(v_nl.y) < 0.8) {
		int g = int(v_g.x + 0.5); int n = v_kt.x; bool sz = abs(v_nl.z) > abs(v_nl.x); float W = sz ? v_uk.x : v_uk.z; float H = v_uk.y;
		vec3 T; vec3 Z = cross(v_T, v_U);
		vec3 N = sz ? Z * sign(v_nl.z) : v_T * sign(v_nl.x); T = cross(v_U, N);
		Fas f; f.g = g; f.n = n; f.dd = v_dd; f.W = W; f.H = H; f.T = T; f.up = v_U; f.N = N; f.p = v_dunia; f.V = normalize(CAMERA_POSITION_WORLD - v_dunia);
		f.u = sz ? v_lok.x * sign(v_nl.z) : -v_lok.z * sign(v_nl.x); f.y = v_lok.y; f.jarak = length(v_dunia - CAMERA_POSITION_WORLD); f.ketinggian = v_naik + f.y;
		Tata t = tata(g, n, W, H, v_g.z, floor(v_g.w * 8.0) / 8.0, v_kt.y == 1); f.fw = length(fwidth(v_dunia)) * 0.7;
		f.bay = t.bay; f.fh = t.fh; f.bk = vec3((t.jd.y - t.jd.x) * 0.5 * t.bay, t.jd.z * t.fh, t.jd.w * t.fh); f.toko = false; f.si = 0; f.lt = 1.0; f.xt = 0.0; f.papan_uv = vec2(0.0);
		float lantai = floor((H - puncak(g) - t.ds) / t.fh + 0.001); float yy = f.y - t.ds; int lb = -1; vec2 uv; vec2 uk; vec2 sk = vec2(1.0);
		if (g == 14) { lb = 14 + int(acak(n, 7) * 2.0); uk = MD_UK[lb]; uv = vec2(f.u / uk.x, f.y / H); f.q = vec2(0.0); f.bi = 0; f.fi = 0; }
		else if (f.y < t.ds) {
			float lt = lebar_toko(g, W, v_g.z); float x = f.u + W * 0.5; int si = int(floor(x / lt)); f.xt = x - (float(si) + 0.5) * lt; si += sz ? (N.z > 0.0 ? 0 : 16) : (v_nl.x > 0.0 ? 32 : 48);
			f.toko = true; f.si = si; f.lt = lt; f.fh = t.ds; f.bi = si; f.fi = 0; lb = muka_toko(g, n, si); uk = MD_UK[lb]; float yr = t.ds < uk.y ? f.y * uk.y / t.ds : min(f.y, uk.y - 0.02);
			f.q = vec2(f.xt, f.y); f.papan_uv = vec2(f.xt, yr - 3.5); uv = vec2((lb == 10 && acak(n * 7 + si, 22) < 0.5 ? -1.0 : 1.0) * f.xt / lt + 0.5, yr / uk.y); f.bk = vec3(0.4, -9.0, 9.0); sk = vec2(uk.x / lt, 1.0);
		} else if (yy < lantai * t.fh) {
			float bx = (f.u / W + 0.5) * round(W / t.bay); f.bi = int(floor(bx)); f.fi = int(floor(yy / t.fh)); f.q = vec2((fract(bx) - 0.5) * t.bay, yy - float(f.fi) * t.fh);
			lb = t.lapis; uk = MD_UK[lb]; vec2 r = petakan(f.q, f.bk, vec2(t.bay, t.fh), MD_BK[lb], uk); uv = r / uk + vec2(0.5, 0.0);
		} else { f.q = vec2(9.0, 9.0); f.bi = 0; f.fi = 0; }
		vec3 nt = vec3(0.0, 0.0, 1.0); f.ao = 1.0; f.buka = 1.0; f.b = Bagian(0.0, 0.0, 0.0, 0.0, 0.0, 0.0);
		if (lb >= 0) {
			vec2 du = vec2(dFdx(f.u), dFdx(f.y)) * sk / uk; vec2 dv = vec2(dFdy(f.u), dFdy(f.y)) * sk / uk; vec3 c = vec3(uv.x, 1.0 - uv.y, float(lb));
			vec4 r = textureGrad(modul_rinci, c, du, dv); vec4 m = textureGrad(modul_bagian, c, du, dv); f.b = baca_bagian(m); f.ao = r.b; f.buka = r.a;
			vec2 q = r.rg * 2.0 - 1.0; nt = normalize(vec3(q, sqrt(max(1.0 - dot(q, q), 0.05))));
			if (lb == 8 || lb == 9) {                               // sirip tegak menutup kaca di sampingnya bila dilihat serong
				float vx = dot(f.V, T); float jk = (lb == 9 ? 0.36 : 0.10) * abs(vx) / max(dot(f.V, N), 0.05); float dx = t.bay * 0.5 - f.q.x * sign(vx); float fu = length(vec2(dFdx(f.u), dFdy(f.u)));
				float tt = mix(clamp((jk - dx) / max(fu, 1e-3) + 0.5, 0.0, 1.0), min(jk / t.bay, 1.0), ss(0.35, 1.0, fu / t.bay)); float s1 = 1.0 - tt;
				f.b = Bagian(f.b.kaca * s1, f.b.kusen * s1 + tt, f.b.trim * s1, f.b.panel * s1, f.b.logam * s1, 0.0); nt = normalize(mix(nt, vec3(sign(vx), 0.0, 0.3), tt)); f.ao = mix(f.ao, 0.8, tt); f.buka = mix(f.buka, 0.6, tt);
			}
		} else if (g == 12 || g == 13) { float yp = f.y - (H - 1.2); f.b.trim = pita(yp, 0.0, 0.25, f.fw); }
		vec3 alb; vec3 emi; float kasar; float logam; float spek; fasad(f, nt, alb, emi, kasar, logam, spek);
		vec3 nd = normalize(T * nt.x + v_U * nt.y + N * nt.z);
		ALBEDO = alb; ROUGHNESS = kasar; METALLIC = logam; SPECULAR = spek; EMISSION = emi; NORMAL = normalize((VIEW_MATRIX * vec4(nd, 0.0)).xyz);
		v_buka = f.buka * mix(0.80, 1.0, ss(0.0, 26.0, f.ketinggian)) * (1.0 - f.b.kaca);
		IRRADIANCE = vec4(rata_kota(v_dunia, nd, f.ao, f.buka, f.ketinggian), 1.0);
		RADIANCE = vec4(mix(pantulan(v_dunia, reflect(-f.V, nd), kasar), st_kabut, 0.2) * f.ao * (1.0 - f.b.kaca) * 0.7, 1.0);
		FOG = vec4(st_kabut, kabut_di(f.jarak));
	} else {
	int g = int(v_g.x + 0.5); float H = v_uk.y; float sd = v_bn;
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec3 col = v_dd; float kasar = 0.85; vec3 nyala = vec3(0.0); float kc = 0.0;
	bool sisi_z = abs(v_nl.z) > abs(v_nl.x);
	float W = sisi_z ? v_uk.x : v_uk.z; float u = sisi_z ? v_lok.x : v_lok.z; float y = v_lok.y;
	if (v_atap > 0.5 || abs(v_nl.y) > 0.8) {
		if (g == 6) col = vec3(0.26, 0.27, 0.28);
		else if (abs(v_nl.y) > 0.95) {
			vec4 ka = texture(kota_dasar, vec3(v_lok.xz / 2.0, 4.0)); float d1 = texture(derau, v_lok.xz * 0.06 + sd).r; float d2 = texture(derau, v_lok.xz * 0.021 + sd).b;
			vec3 krk = vec3(0.21, 0.205, 0.195) * ka.rgb * 1.99; vec3 aspal = vec3(0.045, 0.046, 0.050) * (0.8 + 0.5 * d1); vec3 putih = vec3(0.42, 0.42, 0.41) * (0.75 + 0.4 * d1);
			col = (sd < 0.45 ? krk : sd < 0.75 ? aspal : putih) * (0.75 + 0.5 * d2); col *= 1.0 - 0.35 * ss(0.55, 0.75, d2);
			float tp = min(v_uk.x * 0.5 - abs(v_lok.x), v_uk.z * 0.5 - abs(v_lok.z)); col = mix(col, vec3(0.34, 0.335, 0.31), step(tp, 0.45));
		} else {
			float q = hs(vec2(sd * 91.0, 2.0));
			col = g == 5 ? vec3(0.33, 0.07, 0.05) : g == 7 ? vec3(0.12, 0.13, 0.15) : q < 0.3 ? vec3(0.30, 0.10, 0.06) : q < 0.6 ? vec3(0.10, 0.105, 0.12) : q < 0.8 ? vec3(0.21, 0.135, 0.09) : vec3(0.19, 0.205, 0.21);
			float br = fract(y / 0.28); col *= 1.0 - 0.25 * ss(0.8, 1.0, br) * (1.0 - ss(30.0, 90.0, jarak));
		}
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
		else if (g == 8) { fh = 3.8; bay = 3.2; jd = vec4(0.1, 0.9, 0.3, 0.85); pl = 0.3; }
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
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.45) * mix(0.4, 1.3, kc), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak)); v_buka = 1.0;
	}
}

#include "cahaya_kota.gdshaderinc"
