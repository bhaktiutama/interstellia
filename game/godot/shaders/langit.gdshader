shader_type sky;
// Langit luar: bintang, pita galaksi, Matahari, Saturnus dengan pita dan heksagon kutub, cincinnya, dan delapan bulan, dalam kerangka inersia
// yang berputar terhadap stasiun. Saturnus: Minnaert dan bayangan cincin; cincin: hamburan tunggal lapisan tipis (rumus versi web, angkasa.gd).
global uniform float st_putar;      // sudut putar stasiun (rad)
global uniform vec3 st_saturnus;    // arah Saturnus (inersia)
uniform sampler2D cincin : filter_linear_mipmap, repeat_disable;
uniform sampler2D pita : filter_linear_mipmap, repeat_disable;
uniform mat3 ke_lokal;              // inersia ke kerangka Saturnus (+y kutub utara)
uniform float putar_planet = 0.0;
uniform float terang_surya = 1.0;   // bagian cakram Matahari yang terlihat (0 = gerhana)
uniform vec4 bulan[8];              // arah inersia, jari-jari sudut (rad)
uniform vec4 bulan_w[8];            // warna, terang
uniform vec3 SKALA = vec3(60.268, 54.364, 60.268); uniform float JARAK = 260.0;    // ribu km
uniform bool jupiter = false; uniform sampler2D peta_jupiter : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
const vec3 SURYA = vec3(0.0, 0.422618, 0.906308);

float h1(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
vec3 h3(vec3 p) { return fract(sin(vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6)))) * 43758.5453); }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); vec3 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h1(i), h1(i + vec3(1, 0, 0)), u.x), mix(h1(i + vec3(0, 1, 0)), h1(i + vec3(1, 1, 0)), u.x), u.y), mix(mix(h1(i + vec3(0, 0, 1)), h1(i + vec3(1, 0, 1)), u.x), mix(h1(i + vec3(0, 1, 1)), h1(i + vec3(1, 1, 1)), u.x), u.y), u.z);
}
float tau_di(float r) { if (jupiter) return 0.0; float a = textureLod(cincin, vec2((r - 66.9) / 74.1, 0.5), 0.0).a; return r < 66.9 || r > 141.0 ? 0.0 : a * a * 2.5; }

// Satu bintang per sel di muka kubus. lp = lebar satu piksel (rad). Dua hal dulu membuat bintang hilang saat kepala menoleh: resolusi gambar turun (skala
// dinamis) sehingga terangnya ikut dibagi luas piksel yang membesar, dan titik sekecil itu melompat puluhan piksel tiap bingkai sehingga layar dan mata tidak sempat
// menangkapnya. Sekarang lebarnya selalu lebih dari satu piksel, terangnya jauh lebih sedikit bergantung resolusi, dan selama menoleh bintang-bintang
// terang menjadi goresan tersambung sepanjang geraknya dalam satu bingkai, yang redup tetap titik (st_gerak, waktu_cahaya.gd). l = gerak layar (rad, kerangka inersia).
vec3 bintang(vec3 d, vec3 l, float n, float ambang, float besar, float acak_letak, float lp) {
	vec3 a = abs(d); bool mx = a.x > a.y && a.x > a.z; bool my = a.y > a.z; vec3 q; vec2 dq;
	if (mx) { q = vec3(d.yz / a.x, d.x > 0.0 ? 0.0 : 1.0); dq = (l.yz - q.xy * l.x * sign(d.x)) / a.x; }
	else if (my) { q = vec3(d.zx / a.y, d.y > 0.0 ? 2.0 : 3.0); dq = (l.zx - q.xy * l.y * sign(d.y)) / a.y; }
	else { q = vec3(d.xy / a.z, d.z > 0.0 ? 4.0 : 5.0); dq = (l.xy - q.xy * l.z * sign(d.z)) / a.z; }
	vec2 g = floor(q.xy * n); vec3 h = h3(vec3(g, q.z + n)); if (h.x > ambang) return vec3(0.0);
	vec2 f = (fract(q.xy * n) - 0.5 - (h.yz - 0.5) * acak_letak) / n;
	vec3 k = h3(vec3(g, q.z + 7.7 + n)); float w = max(besar, lp * 0.90); float m = 0.11 + 0.9 * k.x * k.x * k.x * k.x; float pj = length(dq); float jg = max(0.55 * smoothstep(0.30, 0.42, m), min(0.55, 1.1 * lp / max(pj, 1e-6)));
	f -= dq * clamp(dot(f, dq) / max(pj * pj, 1e-12), -jg, jg);
	return mix(vec3(1.0, 0.78, 0.58), vec3(0.68, 0.80, 1.0), smoothstep(0.15, 0.75, k.y)) * m * exp(-dot(f, f) / (w * w)) * pow(besar / w, 0.70);
}
global uniform vec3 st_gerak;       // putaran kamera dalam satu bingkai (sumbu x sudut, rad, kerangka stasiun); nol di headset VR
vec3 redup(vec3 d, vec3 l, float lp) { return bintang(d, l, 61.0, 0.40, 0.00056, 0.7, lp) * 1.5 + bintang(d, l, 140.0, 0.36, 0.00046, 0.45, lp) * 0.62; }

void sky() {
	float c = cos(st_putar); float s = sin(st_putar); vec3 d = vec3(EYEDIR.x * c - EYEDIR.y * s, EYEDIR.x * s + EYEDIR.y * c, EYEDIR.z);
	float lp = clamp(max(length(dFdx(EYEDIR)), length(dFdy(EYEDIR))), 0.0002, 0.004);
	vec3 gk = vec3(st_gerak.x * c - st_gerak.y * s, st_gerak.x * s + st_gerak.y * c, st_gerak.z); vec3 l = cross(gk, d); float gp = length(l) / lp; vec3 col;      // gp = gerak dalam piksel
	if (gp < 1.0) col = bintang(d, vec3(0.0), 26.0, 0.42, 0.00072, 0.7, lp) * 3.6 + redup(d, vec3(0.0), lp);
	else {                                                                        // goresan dibagi beberapa ruas supaya tidak terpotong di batas sel
		int n = clamp(int(gp / 9.0) + 1, 1, 7); vec3 lk = l / float(n); col = vec3(0.0); for (int i = 0; i < n; i++) col = max(col, bintang(normalize(d + lk * (float(i) + 0.5 - 0.5 * float(n))), lk, 26.0, 0.42, 0.00072, 0.7, lp));
		float u = smoothstep(1.0, 12.0, gp); col = col * 3.6 * (1.0 + 0.35 * u) + redup(d, l * min(1.0, 1.6 / gp), lp) * (1.0 + 0.25 * u);
	}
	vec3 gl = normalize(vec3(0.35, 0.78, -0.52)); float pt = dot(d, gl);           // pita galaksi
	if (abs(pt) < 0.42) { float w = n3(d * 4.0) * 0.55 + n3(d * 11.0) * 0.3 + n3(d * 27.0) * 0.15; float debu = smoothstep(0.42, 0.66, n3(d * 7.0 + 3.0) * 0.6 + n3(d * 21.0) * 0.4) * exp(-pt * pt * 90.0); col += mix(vec3(0.030, 0.034, 0.046), vec3(0.060, 0.050, 0.040), exp(-pt * pt * 40.0)) * exp(-pt * pt * 26.0) * 0.55 * smoothstep(0.12, 0.85, w) * (1.0 - 0.75 * debu); }
	for (int i = 0; i < 8; i++) {                                                 // bulan
		vec3 b = bulan[i].xyz; float ct = dot(d, b); if (ct < 0.99) continue; float r = length(d - b * ct); float R = bulan[i].w; float px = max(0.0007, lp * 0.8);
		if (R > px * 1.5) { if (r < R + px) { vec3 e = (d - b * ct) / R; vec3 n = normalize(e - b * sqrt(max(0.0, 1.0 - dot(e, e)))); col = mix(col, bulan_w[i].rgb * bulan_w[i].w * (max(dot(n, SURYA), 0.0) * 0.85 + 0.01) * (0.8 + 0.4 * n3(n * 9.0 + float(i) * 5.0)), smoothstep(R + px, R, r)); } }
		else col += bulan_w[i].rgb * bulan_w[i].w * exp(-r * r / (px * px)) * 0.9;
	}
	vec3 o = ke_lokal * (-st_saturnus * JARAK); vec3 e = ke_lokal * d; vec3 sl = ke_lokal * SURYA;        // kamera dan arah di kerangka Saturnus (ribu km)
	vec3 oo = o / SKALA; vec3 ee = e / SKALA; float A = dot(ee, ee); float B = dot(oo, ee); float C = dot(oo, oo) - 1.0; float det = B * B - A * C; float tb = 1e9;
	float dekat = sqrt(max(dot(oo, oo) - B * B / A, 0.0));                        // jarak garis pandang ke pusat (1 = tepi planet)
	float belakang = smoothstep(0.2, 0.98, dot(d, SURYA)); if (B < 0.0) col += (jupiter ? vec3(0.86, 0.70, 0.52) : vec3(1.0, 0.62, 0.30)) * exp(-max(dekat - 1.0, 0.0) * 130.0) * step(1.0, dekat) * belakang * 1.6;     // atmosfer menyala saat Matahari di belakangnya
	if (det > 0.0 && -B - sqrt(det) > 0.0) {
		tb = (-B - sqrt(det)) / A; vec3 vL = o + e * tb; vec3 p = normalize(vL / SKALA); float lat = asin(clamp(p.y, -1.0, 1.0)); float sp = putar_planet * (1.0 + 0.04 * exp(-pow(abs(lat) / 0.3, 2.0))); float cs = cos(sp); float sn = sin(sp);
		vec3 q = vec3(cs * p.x + sn * p.z, p.y, -sn * p.x + cs * p.z); float wob = (n3(q * vec3(3.0, 16.0, 3.0)) - 0.5) * 0.012 + (n3(q * vec3(11.0, 60.0, 11.0) + 7.0) - 0.5) * 0.004;
		vec3 k = textureLod(pita, vec2((lat + wob) / PI + 0.5, 0.5), 0.0).rgb; k *= k; k *= 0.95 + 0.08 * n3(q * vec3(2.5, 140.0, 2.5)) + 0.04 * (n3(q * vec3(22.0, 90.0, 22.0)) - 0.5); k *= 1.0 + 0.05 * (n3(q * vec3(46.0, 210.0, 46.0)) - 0.5);
		if (jupiter) {                                                           // peta global NASA/JPL (Bjorn Jonsson), butir halus, dan awan pita yang terus bergerak
			float c2 = cos(putar_planet); float s2 = sin(putar_planet); vec3 j = vec3(c2 * p.x - s2 * p.z, p.y, s2 * p.x + c2 * p.z); float lon = atan(j.z, j.x + 1e-6);
			vec2 u = vec2(-lon / TAU, 0.5 - lat / PI); float lb = tb * 0.0011 / 71.5 / max(0.15, abs(dot(p, normalize(e)))) * 8192.0 / TAU; k = textureLod(peta_jupiter, u, clamp(log2(max(lb, 1.0)), 0.0, 8.0)).rgb;
			k *= 0.90 + 0.10 * n3(j * vec3(60.0, 160.0, 60.0)) + 0.10 * n3(j * vec3(170.0, 420.0, 170.0)); k = mix(k, k * vec3(0.78, 0.84, 0.95), smoothstep(1.0, 1.45, abs(lat)));
		} else if (lat > 1.1) { float lon = atan(q.z, q.x); float co = PI * 0.5 - lat; float R6 = 0.2094 / cos(mod(lon, PI / 3.0) - PI / 6.0); k = mix(k, vec3(0.30, 0.34, 0.38), (1.0 - smoothstep(R6 - 0.006, R6 + 0.006, co)) * 0.55); k *= 1.0 - 0.25 * exp(-pow(abs(co - R6) / 0.008, 2.0)); k *= 1.0 - 0.4 * exp(-pow(abs(co) / 0.03, 2.0)); }
		vec3 n = normalize(p / SKALA); vec3 V = -normalize(e); float mu0 = dot(n, sl); float mu = max(dot(n, V), 1e-3); float I = pow(max(mu0, 0.0), jupiter ? 0.85 : 0.9) * pow(mu, jupiter ? -0.15 : -0.1) * smoothstep(-0.02, 0.06, mu0);
		if (vL.y * sl.y < 0.0) { vec3 h = vL - sl * (vL.y / sl.y); I *= exp(-tau_di(length(h.xz)) / max(abs(sl.y), 0.02)); }
		col = k * I * 0.95 + k * 0.012 + k * vec3(1.0, 0.95, 0.85) * 0.06 * pow(max(1.0 - mu, 0.0), 4.0) * max(mu0, 0.0);
	}
	float tr = jupiter ? -1.0 : -o.y / e.y;
	if (tr > 0.0 && tr < tb) {
		vec3 q = o + e * tr; float r = length(q.xz); float u = (r - 66.9) / 74.1;
		if (u > 0.0 && u < 1.0) {
			float lebar = clamp(log2(max(tr * 0.0011 / max(abs(e.y), 0.03) / 0.0181 * 0.7, 1.0)), 0.0, 9.0); vec4 x = textureLod(cincin, vec2(u, 0.5), lebar); float tau = x.a * x.a * 2.5; float mu = max(abs(e.y), 0.02); float mu0 = max(abs(sl.y), 0.02); float I;
			if (-e.y * sl.y > 0.0) I = 2.0 * mu0 / (mu0 + mu) * (1.0 - exp(-tau * (1.0 / mu0 + 1.0 / mu))); else { float g = mu0 - mu; I = abs(g) < 1e-3 ? 2.0 * (tau / mu) * exp(-tau / mu) : 2.0 * mu0 / g * (exp(-tau / mu0) - exp(-tau / mu)); }
			vec3 q0 = q / SKALA; vec3 dd = sl / SKALA; float tc = -dot(q0, dd) / dot(dd, dd); float bay = tc > 0.0 ? smoothstep(0.99, 1.01, length(q0 + tc * dd)) : 1.0;
			col = col * exp(-tau / mu) + x.rgb * I * bay * 0.95;
		}
	}
	float ms = acos(clamp(dot(d, SURYA), -1.0, 1.0)); float k = terang_surya * step(tb, 1e8) * 0.0 + terang_surya;
	col += vec3(1.0, 0.95, 0.86) * k * ((tb > 1e8 ? smoothstep(0.0011, 0.0006, ms) * 60.0 : 0.0) + exp(-ms * 260.0) * 1.6 + exp(-ms * 60.0) * 0.18 + exp(-ms * 14.0) * 0.02);
	COLOR = col;
}
