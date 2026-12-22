// Angin dan warna tajuk bersama untuk pohon dekat dan jauh.
vec3 goyang(vec3 akar, vec3 lokal, float lentur, float fase, float daun) {
	float ph = dot(akar, vec3(0.13, 0.07, 0.11)); float gu = 0.35 + 0.65 * sin(TIME * 0.21 + ph * 0.3) * sin(TIME * 0.13 + ph * 0.2);
	vec3 b = vec3(sin(0.83 * TIME + ph) + 0.35 * sin(1.9 * TIME + 1.7 * ph), 0.0, 0.6 * cos(0.71 * TIME + 1.3 * ph)) * (0.05 + 0.10 * gu) * lentur;
	float p = fase * 6.28 + dot(lokal, vec3(1.3, 0.7, 1.1));
	return b + daun * vec3(sin(1.7 * TIME + p), 0.6 * sin(2.3 * TIME + 1.3 * p), cos(1.9 * TIME + p)) * (0.012 + 0.035 * gu) * (0.3 + lentur);
}
vec3 musim(vec3 daun, vec4 w) { float l = dot(daun, vec3(0.3, 0.6, 0.1)); return mix(daun, w.rgb * l * 5.0, clamp(w.a, 0.0, 1.0)); }
