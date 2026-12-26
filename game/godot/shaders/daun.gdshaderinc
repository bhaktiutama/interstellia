// Angin dan warna tajuk bersama untuk pohon dekat dan jauh.
vec3 goyang(vec3 akar, vec3 lokal, float lentur, float fase, float daun) {
	float ph = dot(akar, vec3(0.13, 0.07, 0.11)); float gu = 0.35 + 0.65 * sin(TIME * 0.21 + ph * 0.3) * sin(TIME * 0.13 + ph * 0.2);
	vec3 b = vec3(sin(0.83 * TIME + ph) + 0.35 * sin(1.9 * TIME + 1.7 * ph), 0.0, 0.6 * cos(0.71 * TIME + 1.3 * ph)) * (0.05 + 0.10 * gu) * lentur;
	float p = fase * 6.28 + dot(lokal, vec3(1.3, 0.7, 1.1));
	return b + daun * vec3(sin(1.7 * TIME + p), 0.6 * sin(2.3 * TIME + 1.3 * p), cos(1.9 * TIME + p)) * (0.012 + 0.035 * gu) * (0.3 + lentur);
}
vec3 musim(vec3 daun, vec4 w) { float l = dot(daun, vec3(0.3, 0.6, 0.1)); return mix(daun, w.rgb * l * 3.8, clamp(w.a, 0.0, 1.0)); }
// Hijau daun asli tidak sejenuh cat: tarik sedikit ke luminansnya.
vec3 kalem(vec3 c) { float l = dot(c, vec3(0.3, 0.6, 0.1)); return mix(c, vec3(l) * vec3(0.98, 1.02, 0.80), 0.20 * smoothstep(1.15, 2.2, c.g / max(c.r, 0.004))); }
// Musim per helai: di satu tajuk ada daun yang masih hijau, hijau kekuningan, berwarna penuh, dan yang mulai cokelat. w = warna dan banyaknya, id = nomor helai, tk = acak ranting.
vec3 musim_helai(vec3 daun, vec4 w, float id, vec2 tk, float hijau) {
	if (w.a < 0.004) return mix(daun, daun * vec3(1.35, 1.12, 0.62), 0.55 * smoothstep(0.90, 1.0, id) * hijau);      // pohon hijau pun punya beberapa helai menguning
	float l = dot(daun, vec3(0.3, 0.6, 0.1)); float r = 0.62 * id + 0.38 * tk.y; float k = smoothstep(r - 0.28, r + 0.10, w.a * 1.08) * hijau; float x = fract(id * 5.31 + tk.x * 0.6);
	vec3 pn = w.rgb * mix(vec3(0.84, 1.10, 1.15), vec3(1.05, 0.95, 0.85), x);                    // rona tiap helai sedikit ke hijau atau ke jingga
	vec3 kn = mix(daun * vec3(1.9, 1.25, 0.55), pn * l * 5.0, smoothstep(0.35, 0.85, k));          // lewat hijau kekuningan dulu
	kn = mix(kn, vec3(0.155, 0.088, 0.040) * (0.55 + l * 4.0), 0.75 * smoothstep(0.93, 1.0, fract(id * 3.77 + tk.y)));      // sedikit helai sudah cokelat
	return mix(daun, kn, smoothstep(0.0, 0.35, k));
}

// ---- daun menurut sifat pantulan daun asli, bukan warna cat (uniform riil; baru birch) ----
// Pantulan linear muka atas: hijau tua, hijau muda, hijau kekuningan, kuning, emas tua, cokelat. Angkanya dipilih dengan mata dari sifat umum daun (docs/app/analisa-pohon.md), bukan dibaca dari tabel ukur. Kuning daun asli masih memantulkan sedikit biru, jadi kusam;
// kuning palet web hampir tanpa biru dan itulah yang tampak seperti plastik.
vec3 pantul_daun(float u) {
	const vec3 W[6] = {vec3(0.060, 0.104, 0.032), vec3(0.105, 0.158, 0.040), vec3(0.250, 0.258, 0.046), vec3(0.520, 0.395, 0.052), vec3(0.450, 0.285, 0.046), vec3(0.135, 0.082, 0.042)};
	float x = clamp(u, 0.0, 1.0) * 5.0; int i = int(min(floor(x), 4.0)); return mix(W[i], W[i + 1], smoothstep(0.0, 1.0, x - float(i)));
}
// Umur warna satu helai: banyaknya musim, tinggi di tajuk dan sisi luar lebih dulu menguning, tiap dahan sedikit berbeda, lalu acak per helai.
float umur_daun(float banyak, float tinggi, float dahan, float luar, float id, float pohon) {
	float t = 0.06 + banyak * 0.65 + (pohon - 0.5) * 0.14 * banyak + (0.16 * (tinggi - 0.5) + 0.22 * (dahan - 0.5) + 0.12 * (luar - 0.5)) * smoothstep(0.02, 0.4, banyak);
	float a = id * 2.0 - 1.0; t += (0.10 + 0.10 * smoothstep(0.1, 0.6, banyak)) * a * abs(a) + 0.05 * a;
	return t + 0.32 * smoothstep(0.955, 1.0, fract(id * 7.77 + dahan)) * smoothstep(0.02, 0.3, banyak + 0.02);      // beberapa helai sudah emas tua atau cokelat
}
// Tembus cahaya terhadap pantulan: hijau meneruskan hijau, kuning meneruskan kuning hangat, birunya hampir habis.
vec3 tembus_daun(float u) { return mix(vec3(0.62, 1.12, 0.22), vec3(0.98, 0.82, 0.30), smoothstep(0.25, 0.60, u)) * (1.0 - 0.55 * smoothstep(0.80, 1.0, u)); }
