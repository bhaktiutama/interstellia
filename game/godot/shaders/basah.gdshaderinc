// Jalan dan trotoar basah: genangan dan aspal lembap memantulkan gedung, pohon, etalase, dan lampu yang benar-benar ada di atasnya. Sinar pantulnya ditelusuri
// di peta gedung yang sama dengan kaca toko (pantulan_jalan.gdshaderinc), jadi kota tidak digambar dua kali. Butuh stasiun, pantulan, derau, dan pantulan_jalan.
// Hanya dihitung selama st_basah > 0; saat kering biayanya nol.
// Basah di satu titik: hanya di tempat yang dilewati awan hujan, tepinya landai (peta dari hujan.gd; G = sedang hujan).
global uniform sampler2D st_basah_peta : filter_linear, repeat_enable;
vec2 basah_di(vec2 P) { return st_basah <= 0.02 ? vec2(0.0) : textureLod(st_basah_peta, vec2(P.x / KEL, 1.0 - P.y / 8000.0), 0.0).rg; }
// Genangan: sedikit, lebar, bertepi landai, di cekungan besar aspal; dulu kecil dan berserak sehingga tampak seperti pecahan kaca berwarna. Tepinya diambil dari derau yang dihaluskan: air tidak bergerigi.
float genangan(vec2 P, float basah) { float c = textureLod(derau, P / 47.0, 3.0).g * 0.68 + textureLod(derau, P / 13.0 + 0.3, 3.0).r * 0.32; c = 0.5 + (c - 0.5) * 1.12; return smoothstep(0.560, 0.640, c) * smoothstep(0.45, 0.9, basah); }
vec2 cincin_hujan(vec2 P, float jarak, float hujan) {
	vec2 rk = vec2(0.0);
	for (int i = 0; i < 2; i++) {
		vec2 g = P * (1.6 + float(i) * 0.7) + float(i) * 3.3; vec2 c = floor(g); float a1 = fract(sin(dot(c, vec2(12.9898, 78.233))) * 43758.5453); float t = TIME * 1.3 + a1 * 7.0; float u = fract(t);
		vec2 q = fract(g) - 0.5 - (vec2(fract(a1 * 57.3 + floor(t) * 0.618), fract(a1 * 91.7 + floor(t) * 0.382)) - 0.5) * 0.5; float l = length(q); rk += q / max(l, 0.01) * sin((l - u * 0.42) * 60.0) * exp(-abs(l - u * 0.42) * 26.0) * (1.0 - u);
	}
	return rk * (1.0 - smoothstep(12.0, 32.0, jarak)) * smoothstep(0.02, 0.35, hujan);
}
// Sinar pantul sebagai kerucut: di genangan nyaris cermin, di aspal lembap melebar. Tajuk pohon ditimbun sedikit demi sedikit dari peta tajuk yang dikaburkan
// menurut lebar kerucut, dan puncak gedung memudar, jadi pantulannya sapuan lembut seperti aspal basah sungguhan, bukan bercak daun bertepi tajam.
global uniform sampler2D st_tajuk : filter_linear_mipmap, repeat_enable;
vec3 pantulan_lunak(vec3 p, vec3 r, float kasar) {
	vec2 P = vec2(atan(p.y, p.x) * R_ST, p.z + 4000.0); vec3 jauh = pantulan(p, r, min(kasar * 1.5, 0.9)); jauh = mix(jauh, vec3(dot(jauh, vec3(0.30, 0.59, 0.11))), 0.62);
	if (P.y < 230.0 || P.y > 2520.0) return jauh;
	vec3 up = atas_di(p); vec2 d = vec2(dot(r.xy, vec2(up.y, -up.x)), r.z); float dh = dot(r, up); float h0 = R_ST - length(p.xy); vec3 cahaya = st_garis * 0.62 + st_ambien; if (length(d) < 0.03) return jauh;
	// butir aspal membelokkan sinar ke samping: pantulan gedung pecah halus menurut kasarnya permukaan, bukan pita berbatas lurus
	vec2 bt = texture(derau, P / 0.37).rg * 0.6 + texture(derau, P / 1.27).gb * 0.4 - 0.5; d += vec2(-d.y, d.x) * bt.x * (0.012 + 2.4 * max(kasar - 0.045, 0.0));
	float lebar = 0.02 + 0.62 * kasar; float t = 0.6 + bt.y * 1.6 * min(kasar * 3.0, 1.0); float A = 0.0; vec3 pohon = vec3(0.0); float gd = 0.0; vec4 c = vec4(0.0); float tg = 0.0; float dt_kena = 0.0;
	// kerucut lebar cukup langkah jarang
	bool lebar_ = kasar > 0.14; int langkah = 18 - st_hemat * (lebar_ ? 10 : 5); float laju = 0.20 + (lebar_ ? 0.30 : 0.09) * float(st_hemat); float tepi = 1.0 - smoothstep(0.05, 0.14, kasar);
	for (int i = 0; i < langkah; i++) {
		float dt = 1.0 + t * laju; float tm = t + dt * 0.5; vec2 q = P + d * tm; float h = h0 + dh * tm - d.x * d.x * tm * tm / (2.0 * R_ST); if (h > 150.0) break; float s = 0.35 + lebar * tm * 0.7;
		if (h - s < 21.0) {
			vec4 j = textureLod(st_tajuk, vec2(q.x / KEL, (q.y - 225.0) / 2300.0), log2(max(lebar * tm * 0.35, 1.0))); float H = j.a * 20.0;
			if (H > 0.6) {
				float hd = h + (tepi > 0.01 ? (textureLod(derau, vec2(q.x + q.y, h) / 4.3, 1.0).g - 0.5) * 5.0 * tepi : 0.0); float isi = smoothstep(-s, s + 0.25 * H, H - hd) * smoothstep(-s, s, hd - 0.30 * H);
				float al = 1.0 - exp(-isi * dt * 0.34); vec3 w = j.rgb / j.a; w *= w; w = mix(vec3(dot(w, vec3(0.30, 0.59, 0.11))), w, 0.5); pohon += (1.0 - A) * al * w * cahaya * mix(0.45, 1.05, clamp(h / H, 0.0, 1.0)); A += (1.0 - A) * al; if (A > 0.97) break;
			}
		}
		vec4 e = petak_pantul(q); float a = e.a * 255.0;
		if (a > 63.5) { float k = clamp(0.5 + 0.5 * ((a - 63.0) / 1.3 - h) / s, 0.0, 1.0); if (k > gd) { gd = k; c = e; tg = tm; dt_kena = dt; } if (gd > 0.98) break; }      // puncak gedung memudar selebar kerucut
		t += dt;
	}
	vec3 has = jauh;
	if (gd > 0.0) {
		float ta = max(tg - dt_kena, 0.0); float tb = tg;                                        // haluskan titik kena: tanpa ini tiap langkah sinar menjadi pita warna di genangan
		for (int i = 0; i < (lebar_ ? 2 : 4); i++) { float tm = 0.5 * (ta + tb); vec2 q = P + d * tm; if (petak_pantul(q).a > 0.249) tb = tm; else ta = tm; }
		tg = tb;
		float h = h0 + dh * tg - d.x * d.x * tg * tg / (2.0 * R_ST); vec2 q = P + d * tg; vec3 w = c.rgb * c.rgb; w = mix(vec3(dot(w, vec3(0.30, 0.59, 0.11))), w, 0.75); float hl = clamp(tg / 160.0 + kasar * 1.6, 0.04, 0.5);
		vec2 f = abs(fract(vec2((q.x + q.y) / 2.9, h / 3.4)) - 0.5); float jn = (1.0 - smoothstep(0.20 - hl * 0.5, 0.20 + hl, f.x)) * (1.0 - smoothstep(0.27 - hl * 0.5, 0.27 + hl, f.y)); jn = mix(jn, 0.32, smoothstep(0.15, 0.40, hl));
		vec3 g = mix(w * cahaya * mix(0.45, 0.85, smoothstep(0.0, 24.0, h)), jauh * 0.25 + w * 0.10 * cahaya, jn * 0.85) + vec3(1.0, 0.72, 0.42) * 0.34 * st_malam * jn * 0.33 + vec3(1.0, 0.78, 0.50) * mix(0.10, 0.42, st_malam) * (1.0 - smoothstep(2.6 - lebar * 2.0, 3.4 + lebar * tg * 0.4, h)) * 0.55 * (1.0 - 0.6 * smoothstep(0.05, 0.3, kasar)) * mix(1.0, step(fract(sin(dot(floor((q.xx + q.yy) / 2.9), vec2(12.9898, 78.233))) * 43758.5453), 0.30), step(max(abs(bungkus(q.x + 121.0)), abs(q.y - 375.0)), 125.0));      // etalase; di kawasan cyberpunk kebanyakan lobinya gelap
		if (abs(P.y - 375.0) < 240.0) g += (neon_kw(q - d * 1.6, h) * 0.6 + neon_kw(P + d * tg * 0.7, h * 0.7) * 0.4) * 0.85;
		has = mix(jauh, mix(g, st_kabut, kabut_di(tg)), gd);
	}
	return has * (1.0 - A) + pohon;
}
vec3 pantulan_basah(vec3 p, vec3 V, vec3 n, float kasar) {
	vec3 up = atas_di(p); vec3 r = reflect(-V, n); r = normalize(r + up * max(0.03 - dot(r, up), 0.0)); vec3 w = pantulan_lunak(p, r, kasar * mix(0.35, 0.85, smoothstep(0.08, 0.35, kasar)));
	if (st_malam > 0.02) {                                       // kepala lampu jalan setinggi 7,7 m: bulat di genangan, memanjang di aspal lembap
		vec2 P = vec2(atan(p.y, p.x) * R_ST, p.z + 4000.0); vec2 d = vec2(dot(r.xy, vec2(up.y, -up.x)), r.z); float dh = dot(r, up); float t = 7.7 / dh; float e = 0.0; float lb = kasar * 1.1;
		for (int i = -1; i < 2; i++) { float ti = t * (1.0 + lb * float(i)); if (ti < 140.0) e += pow(min(kolam_lampu(P + d * ti), 1.0), mix(70.0, 5.0, clamp(kasar * 2.4, 0.0, 1.0))) * (i == 0 ? 1.0 : 0.45); }
		w += vec3(1.0, 0.72, 0.42) * st_malam * e * mix(9.0, 1.6, clamp(kasar * 2.4, 0.0, 1.0));
	}
	return w;
}
