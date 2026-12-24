// Cahaya etalase yang tumpah ke trotoar dan tepi jalan di malam hari. Letak gedung dari peta pantulan (scripts/peta_pantul.gd), jadi hanya ada di depan gedung yang nyata.
global uniform sampler2D st_pantul : filter_nearest, repeat_enable;
vec3 tumpah_toko(vec2 P) {
	if (st_malam < 0.02 || P.y < 240.0 || P.y > 1240.0) return vec3(0.0);
	vec3 cah = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 d = i == 0 ? vec2(1.0, 0.0) : i == 1 ? vec2(-1.0, 0.0) : i == 2 ? vec2(0.0, 1.0) : vec2(0.0, -1.0);
		for (int j = 0; j < 5; j++) {
			float t = 1.0 + 2.0 * float(j); vec2 q = P + d * t;
			if (textureLod(st_pantul, vec2(q.x / 6284.0, (q.y - 225.0) / 2300.0), 0.0).a * 255.0 < 72.0) continue;
			float u = i < 2 ? P.y : P.x; float c = floor(u / 5.4); float h = fract(sin(c * 12.9898 + float(i) * 4.1 + floor(q.x / 40.0) * 7.7) * 43758.5453); float x = fract(u / 5.4) - 0.5;
			vec3 w = h < 0.25 ? vec3(0.08, 0.07, 0.06) : h < 0.70 ? vec3(1.0, 0.72, 0.42) : vec3(0.92, 0.95, 1.0);
			cah += w * (0.55 + 0.45 * smoothstep(0.55, 0.10, abs(x))) / (0.6 + t * t * 0.10); break;
		}
	}
	return cah * 0.55 * st_malam;
}
