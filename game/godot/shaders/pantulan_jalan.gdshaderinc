// Pantulan keadaan jalan yang sebenarnya: sinar pantul ditelusuri di atas peta gedung dan pohon (scripts/peta_pantul.gd). Butuh pantulan.gdshaderinc.
// Letak, tinggi, dan warna gedung di pantulan sama dengan yang berdiri di sana, dari sudut pandang mana pun. Di luar kota kembali ke pantulan daratan.
global uniform int st_hemat;          // 0 Ultra dan Tinggi, 1 Sedang, 2 Rendah dan Hemat (setelan.gd): langkah telusur lebih sedikit dan lebih panjang
#ifndef PETA_PANTUL
#define PETA_PANTUL
global uniform sampler2D st_pantul : filter_linear, repeat_enable;
#endif
vec4 petak_pantul(vec2 q) { ivec2 c = ivec2(int(mod(q.x, 6284.0) * 0.5), clamp(int((q.y - 225.0) * 0.5), 0, 1149)); return texelFetch(st_pantul, c, 0); }      // tanpa campuran tetangga: tinggi gedung tidak boleh tercampur dengan jalan
// PANTUL_LUNAK (jalan basah): tajuk pohon di pantulan bertepi daun, tidak kotak menurut petak peta 2 m. Kaca toko tidak memerlukannya karena pantulannya tipis.
#ifdef PANTUL_LUNAK
vec2 goyang_daun(vec2 q, float h) { return (vec2(textureLod(derau, (q + h) / 6.1, 1.0).g, textureLod(derau, (q - h) / 7.3 + 0.4, 1.0).g) - 0.5) * 7.0; }
#endif
vec3 pantulan_jalan(vec3 p, vec3 r, float kasar, float mula) {
	vec3 jauh = pantulan(p, r, kasar); vec2 P = vec2(atan(p.y, p.x) * R_ST, p.z + 4000.0);
	if (P.y < 230.0 || P.y > 2520.0) return jauh;
	vec3 up = atas_di(p); vec2 d = vec2(dot(r.xy, vec2(up.y, -up.x)), r.z); float dh = dot(r, up); float h0 = R_ST - length(p.xy); vec3 cahaya = st_garis * 0.62 + st_ambien;
	if (length(d) < 0.03) return jauh;
	float t = mula; float t0 = mula; vec4 c = vec4(0.0); float kena = 0.0; float h = h0;
	int langkah = 18 - st_hemat * 5; float lebar = 0.20 + 0.08 * float(st_hemat);
	for (int i = 0; i < langkah; i++) {
		vec2 q = P + d * t; h = h0 + dh * t - d.x * d.x * t * t / (2.0 * R_ST);
		if (h < 0.05 || h > 160.0) break;
		c = petak_pantul(q); float a = c.a * 255.0;
		if (a > 63.5 && h < (a - 63.0) / 1.3) { kena = 1.0; break; }
#ifdef PANTUL_LUNAK
		if (a < 61.0 && i > 0 && h < 24.0) { vec4 e = petak_pantul(q + goyang_daun(q, h)); float ae = e.a * 255.0; if (ae > 0.5 && ae < 61.0 && h < ae / 3.0 && h > ae / 9.5) { c = e; kena = 2.0; break; } }
#else
		if (a > 0.5 && a < 61.0 && h < a / 3.0 && h > a / 9.5 && i > 0) { kena = 2.0; break; }
#endif
		t0 = t; t += 1.2 + t * lebar;
	}
	if (kena < 0.5) {
		if (h < 0.05) {                                                        // jatuh di tanah: warna lahan di titik itu, aspal, atau trotoar
			float tt = h0 / max(-dh, 1e-3); vec2 q = P + d * min(tt, 400.0); vec3 g = textureLod(st_lahan, vec2(q.x / KEL, 1.0 - q.y / 8000.0), 1.0 + kasar * 5.0).rgb * cahaya;
			return mix(g + vec3(0.5, 0.34, 0.18) * 0.05 * st_malam, st_kabut, kabut_di(tt));
		}
		return jauh;
	}
	if (kena < 1.5) for (int j = 0; j < 3; j++) { float tm = (t0 + t) * 0.5; vec4 e = petak_pantul(P + d * tm); if (e.a * 255.0 > 63.5) { t = tm; c = e; } else t0 = tm; }
	h = h0 + dh * t - d.x * d.x * t * t / (2.0 * R_ST); vec2 q = P + d * t; vec3 w = c.rgb * c.rgb; vec3 has;
	if (kena > 1.5) { float gd = textureLod(derau, q / 3.1 + h * 0.21, 1.0 + kasar * 6.0).g; has = w * cahaya * (0.45 + 0.9 * gd) * smoothstep(0.0, 9.0, h + 3.0); }
	else {
		// muka gedung: gelap di kaki, jendela menurut lantai dan lajur
		float u = (q.x + q.y) / 2.9; float hl = clamp(t / 160.0 + kasar * 1.5, 0.04, 0.30); vec2 f = abs(fract(vec2(u, h / 3.4)) - 0.5);
		float jn = (1.0 - smoothstep(0.20 - hl * 0.5, 0.20 + hl, f.x)) * (1.0 - smoothstep(0.27 - hl * 0.5, 0.27 + hl, f.y)); float ac = fract(sin(dot(floor(vec2(u, h / 3.4)), vec2(12.9898, 78.233))) * 43758.5453);
		float dk = 1.0 - smoothstep(mula > 1.5 ? 14.0 : 4.0, mula > 1.5 ? 45.0 : 16.0, t);                                  // muka gedung yang menempel: cahayanya dirata-rata, bukan bercak jendela bertepi tajam
		has = mix(w * cahaya * mix(0.42, 0.85, smoothstep(0.0, 24.0, h)), jauh * 0.25 + w * 0.10 * cahaya, jn * 0.85) + vec3(1.0, 0.72, 0.42) * 0.34 * st_malam * jn * mix(step(ac, 0.34), 0.30, dk);
		has += vec3(1.0, 0.78, 0.50) * mix(0.10, 0.42, st_malam) * (1.0 - 0.75 * smoothstep(0.03, 0.18, kasar)) * (1.0 - smoothstep(mix(2.6, 1.0, dk), mix(3.4, 5.0, dk), h)) * mix(step(ac, 0.75), 0.55, dk);      // etalase toko di lantai dasar
	}
	return mix(has, st_kabut, kabut_di(t));
}
