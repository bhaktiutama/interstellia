// Masker halaman versi web (YARDM, 1 m per piksel, za mulai 261): r = beton pelataran toko dan teras, g = aspal parkir; tepinya di 0,5.
global uniform sampler2D st_halaman : filter_linear_mipmap_anisotropic, repeat_enable;
vec2 uv_halaman(vec2 P) { return vec2(P.x / 6284.0, (P.y - 261.0) / 2224.0); }
bool di_halaman(vec2 P) { return P.y > 261.0 && P.y < 2485.0; }
// Jalur kerikil taman versi web (PATHSDF, 2 m per piksel, za 0..3300): jarak bertanda ke tepi jalur dalam meter, negatif di dalam, 6 = jauh.
global uniform sampler2D st_jalur : filter_linear, repeat_enable;
float jalur_d(vec2 P) { return P.y < 1.0 || P.y > 3298.0 ? 6.0 : (textureLod(st_jalur, vec2(P.x / 6283.185307, P.y / 3300.0), 0.0).r - 0.5) * 12.0; }
// Trotoar kota 5 m di kedua sisi jalan arteri (sidewalkD versi web tahap 15c): jarak dari tepi jalan 0..5 m, -1 = bukan trotoar.
float trotoar_d(vec2 P) {
	const float KL = 6283.185307; const float AR = KL / 26.0;
	if (P.y < 225.0 || P.y > 2517.0) return -1.0;
	float sw = mod(P.x + KL * 0.5, KL) - KL * 0.5; if (abs(sw) > KL * 0.5 - 30.0) return -1.0;
	float kS = floor(P.x / AR + 0.5); float dS = abs(P.x - kS * AR); float km = mod(kS, 26.0); float jl = (km < 0.5 || km > 25.5) ? 20.0 : 12.0;
	float kZ = floor(P.y / 250.0 + 0.5); float dZ = abs(P.y - kZ * 250.0); bool cincin = abs(kZ - 4.0) < 0.5 || abs(kZ - 8.0) < 0.5; bool art = kZ >= 1.0 && kZ <= 10.0 && !cincin;
	if (dS < jl || (art && dZ < 12.0) || (cincin && dZ < 8.5)) return -1.0;
	float d = 1e3; if (dS - jl < 5.0) d = dS - jl; if (art && dZ - 12.0 < 5.0) d = min(d, dZ - 12.0);
	return d < 5.0 ? d : -1.0;
}
// Jarak ke tepi luar trotoar (sisi rumput), meter: negatif di atas trotoar dan jalan, 9 = jauh dari trotoar.
float trotoar_tepi(vec2 P) {
	const float KL = 6283.185307; const float AR = KL / 26.0;
	if (P.y < 225.0 || P.y > 2517.0) return 9.0;
	float sw = mod(P.x + KL * 0.5, KL) - KL * 0.5; if (abs(sw) > KL * 0.5 - 30.0) return 9.0;
	float kS = floor(P.x / AR + 0.5); float dS = abs(P.x - kS * AR); float km = mod(kS, 26.0); float jl = (km < 0.5 || km > 25.5) ? 20.0 : 12.0;
	float kZ = floor(P.y / 250.0 + 0.5); float dZ = abs(P.y - kZ * 250.0); bool cincin = abs(kZ - 4.0) < 0.5 || abs(kZ - 8.0) < 0.5; bool art = kZ >= 1.0 && kZ <= 10.0 && !cincin;
	return min(min(dS - jl - 5.0, art ? dZ - 17.0 : 9.0), 9.0);
}
