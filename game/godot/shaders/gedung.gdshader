shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Fasad bangunan model sederhana (tahap peta): lantai, jendela, atap, dan lampu malam per gaya, dari parameter versi web
// (docs/app/inventaris/copper2.md 2.9). INSTANCE_CUSTOM = (gaya, muka depan, p1, p2). UV.x = 1 untuk atap.
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_nl;
varying flat vec4 v_g; varying flat vec3 v_uk; varying flat vec3 v_dd; varying flat float v_bn; varying float v_atap;

float hs(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float ss(float a, float b, float x) { return smoothstep(a, b, x); }
float pita(float x, float a, float b, float f) { return clamp(min(x - a, b - x) / max(f, 1e-4) + 0.5, 0.0, 1.0); }

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_uk = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	v_lok = VERTEX * v_uk; v_nl = NORMAL; v_g = INSTANCE_CUSTOM; v_dd = COLOR.rgb; v_atap = UV.x;
	vec3 o = floor(MODEL_MATRIX[3].xyz * 4.0);
	v_bn = fract(sin(dot(o, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
}

void fragment() {
	int g = int(v_g.x + 0.5); float H = v_uk.y; float sd = v_bn;
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec3 col = v_dd; float kasar = 0.85; vec3 nyala = vec3(0.0); float kc = 0.0;
	bool sisi_z = abs(v_nl.z) > abs(v_nl.x);
	float W = sisi_z ? v_uk.x : v_uk.z; float u = sisi_z ? v_lok.x : v_lok.z; float y = v_lok.y;
	if (v_atap > 0.5 || abs(v_nl.y) > 0.8) {
		if (g == 6) col = vec3(0.26, 0.27, 0.28);
		else if (abs(v_nl.y) > 0.95) {
			col = vec3(0.17) * (0.8 + 0.4 * hs(floor(v_lok.xz * 3.0)));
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
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
