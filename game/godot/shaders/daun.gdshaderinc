// Angin dan warna tajuk bersama untuk pohon dekat dan jauh.
vec3 goyang(vec3 akar, vec3 lokal, float lentur, float fase, float daun) {
	float ph = dot(akar, vec3(0.13, 0.07, 0.11)); float gu = 0.35 + 0.65 * sin(TIME * 0.21 + ph * 0.3) * sin(TIME * 0.13 + ph * 0.2);
	vec3 b = vec3(sin(0.83 * TIME + ph) + 0.35 * sin(1.9 * TIME + 1.7 * ph), 0.0, 0.6 * cos(0.71 * TIME + 1.3 * ph)) * (0.05 + 0.10 * gu) * lentur;
	float p = fase * 6.28 + dot(lokal, vec3(1.3, 0.7, 1.1));
	return b + daun * vec3(sin(1.7 * TIME + p), 0.6 * sin(2.3 * TIME + 1.3 * p), cos(1.9 * TIME + p)) * (0.012 + 0.035 * gu) * (0.3 + lentur);
}

// ---- daun menurut sifat pantulan daun asli, bukan warna cat ----
// Enam warna satu helai menurut umurnya (pantulan linear muka atas): hijau tua, hijau muda, peralihan, warna musim penuh, warna tua, cokelat. Hijau tiap jenis dan warna musim tiap pohon
// diisi scripts/warna_daun.gd. Angkanya dipilih dengan mata dari sifat umum daun (docs/app/analisa-pohon.md), bukan dibaca dari tabel ukur. Warna musim asli masih memantulkan sedikit biru, jadi
// kusam; palet web hampir tanpa biru dan itulah yang tampak seperti plastik.
vec3 pantul_daun(float u, vec3 tua, vec3 muda, vec3 penuh) {
	float x = clamp(u, 0.0, 1.0) * 5.0; float t = smoothstep(0.0, 1.0, fract(x)); vec3 alih = mix(muda, penuh, 0.42);
	if (x < 1.0) return mix(tua, muda, t);
	if (x < 2.0) return mix(muda, alih, t);
	if (x < 3.0) return mix(alih, penuh, t);
	vec3 ujung = penuh * vec3(0.865, 0.72, 0.90);
	return x < 4.0 ? mix(penuh, ujung, t) : mix(ujung, vec3(0.135, 0.082, 0.042), x < 5.0 ? t : 1.0);
}
// Warna musim satu helai: helai di dalam dan bawah tajuk kurang kena cahaya, jadi warnanya lebih dekat ke `dalam` (maple merah di luar tetap jingga atau kuning di dalam).
vec3 penuh_daun(vec3 luar_, vec4 dalam, float tinggi, float dahan, float luar, float id) {
	return mix(luar_, dalam.rgb, dalam.a * clamp(0.95 - 0.85 * luar - 0.45 * (tinggi - 0.5) + 0.9 * (dahan - 0.5) + 0.6 * (id - 0.5), 0.0, 1.0));
}
// Umur warna satu helai: banyaknya musim, tinggi di tajuk dan sisi luar lebih dulu menguning, tiap dahan sedikit berbeda, lalu acak per helai.
float umur_daun(float banyak, float tinggi, float dahan, float luar, float id, float pohon) {
	float hj = 1.0 - smoothstep(0.02, 0.4, banyak);                                             // pohon hijau: pucuk muda di luar lebih terang, helai lama di dalam lebih tua
	float t = 0.06 + banyak * 0.65 + (pohon - 0.5) * (0.14 * banyak + 0.07 * hj) + (0.16 * (tinggi - 0.5) + 0.22 * (dahan - 0.5) + 0.12 * (luar - 0.5)) * (1.0 - hj) + hj * (0.07 * (luar - 0.4) + 0.08 * (dahan - 0.5));
	float a = id * 2.0 - 1.0; t += (0.10 + 0.10 * smoothstep(0.1, 0.6, banyak)) * a * abs(a) + 0.05 * a;
	return t + 0.32 * smoothstep(0.955, 1.0, fract(id * 7.77 + dahan)) * smoothstep(0.02, 0.3, banyak + 0.02);      // beberapa helai sudah tua atau cokelat
}
// Tembus cahaya terhadap pantulan: hijau meneruskan hijau, warna musim meneruskan warnanya sendiri yang lebih hangat, birunya hampir habis.
vec3 tembus_daun(float u, vec3 penuh) {
	vec3 w = penuh / max(max(penuh.r, penuh.g), 0.01); return mix(vec3(0.80, 1.10, 0.26), vec3(0.98, 0.13 + 0.91 * w.g, 0.10 + 0.26 * w.g), smoothstep(0.25, 0.60, u)) * (1.0 - 0.55 * smoothstep(0.80, 1.0, u));
}
