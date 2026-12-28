// Cahaya etalase yang tumpah ke trotoar dan tepi jalan di malam hari. Letak gedung dari peta pantulan (scripts/peta_pantul.gd), jadi hanya ada di depan gedung yang nyata.
#ifndef PETA_PANTUL
#define PETA_PANTUL
global uniform sampler2D st_pantul : filter_linear, repeat_enable;
#endif
vec3 tumpah_toko(vec2 P) {
	if (st_malam < 0.02 || P.y < 240.0 || P.y > 1240.0) return vec3(0.0);
	vec3 cah = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 d = i == 0 ? vec2(1.0, 0.0) : i == 1 ? vec2(-1.0, 0.0) : i == 2 ? vec2(0.0, 1.0) : vec2(0.0, -1.0);
		float dekat = 0.0; float u = i < 2 ? P.y : P.x;
		for (int j = 0; j < 5; j++) {                                          // makin dekat dinding makin banyak titik yang jatuh di dalam gedung: terangnya turun mulus tanpa pita
			vec2 q = P + d * (0.8 + 2.0 * float(j)); float a = textureLod(st_pantul, vec2(q.x / 6284.0, (q.y - 225.0) / 2300.0), 0.0).a * 255.0;
			dekat += smoothstep(58.0, 80.0, a) * (j == 0 ? 0.42 : j == 1 ? 0.27 : j == 2 ? 0.16 : j == 3 ? 0.10 : 0.05);
		}
		if (dekat < 0.01) continue;
		float c = floor(u / 5.4); float x = fract(u / 5.4); vec3 w0 = vec3(0.0);
		for (int k = -1; k < 2; k++) {
			float h = fract(sin((c + float(k)) * 12.9898 + float(i) * 4.1 + floor((i < 2 ? P.x : P.y) / 40.0) * 7.7) * 43758.5453); float r = abs(x - 0.5 - float(k));
			w0 += (h < 0.25 ? vec3(0.06, 0.05, 0.04) : h < 0.72 ? vec3(1.0, 0.72, 0.42) : vec3(0.88, 0.90, 0.94)) * (1.0 - smoothstep(0.25, 0.95, r));
		}
		cah += w0 * dekat;
	}
	return cah * 0.62 * st_malam;
}
