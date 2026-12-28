// Jalan dan trotoar basah: genangan dan aspal lembap memantulkan gedung, pohon, etalase, dan lampu yang benar-benar ada di atasnya. Sinar pantulnya ditelusuri
// di peta gedung yang sama dengan kaca toko (pantulan_jalan.gdshaderinc), jadi kota tidak digambar dua kali. Butuh stasiun, pantulan, derau, dan pantulan_jalan.
// Hanya dihitung selama st_basah > 0; saat kering biayanya nol.
float genangan(vec2 P, float basah) { return smoothstep(0.55, 0.69, texture(derau, P / 11.0).g * 0.66 + texture(derau, P / 3.1).b * 0.34) * smoothstep(0.45, 0.9, basah); }
vec2 cincin_hujan(vec2 P, float jarak) {
	vec2 rk = vec2(0.0);
	for (int i = 0; i < 2; i++) {
		vec2 g = P * (1.6 + float(i) * 0.7) + float(i) * 3.3; vec2 c = floor(g); float a1 = fract(sin(dot(c, vec2(12.9898, 78.233))) * 43758.5453); float t = TIME * 1.3 + a1 * 7.0; float u = fract(t);
		vec2 q = fract(g) - 0.5 - (vec2(fract(a1 * 57.3 + floor(t) * 0.618), fract(a1 * 91.7 + floor(t) * 0.382)) - 0.5) * 0.5; float l = length(q); rk += q / max(l, 0.01) * sin((l - u * 0.42) * 60.0) * exp(-abs(l - u * 0.42) * 26.0) * (1.0 - u);
	}
	return rk * (1.0 - smoothstep(12.0, 32.0, jarak));
}
vec3 pantulan_basah(vec3 p, vec3 V, vec3 n, float kasar) {
	vec3 up = atas_di(p); vec3 r = reflect(-V, n); r = normalize(r + up * max(0.03 - dot(r, up), 0.0)); vec3 w = pantulan_jalan(p, r, kasar * mix(0.35, 0.85, smoothstep(0.08, 0.35, kasar)), 0.6);
	if (st_malam > 0.02) {                                       // kepala lampu jalan setinggi 7,7 m: bulat di genangan, memanjang di aspal lembap
		vec2 P = vec2(atan(p.y, p.x) * R_ST, p.z + 4000.0); vec2 d = vec2(dot(r.xy, vec2(up.y, -up.x)), r.z); float dh = dot(r, up); float t = 7.7 / dh; float e = 0.0; float lb = kasar * 1.1;
		for (int i = -1; i < 2; i++) { float ti = t * (1.0 + lb * float(i)); if (ti < 140.0) e += pow(min(kolam_lampu(P + d * ti), 1.0), mix(70.0, 5.0, clamp(kasar * 2.4, 0.0, 1.0))) * (i == 0 ? 1.0 : 0.45); }
		w += vec3(1.0, 0.72, 0.42) * st_malam * e * mix(9.0, 1.6, clamp(kasar * 2.4, 0.0, 1.0));
	}
	return w;
}
