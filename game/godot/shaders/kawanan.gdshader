shader_type spatial;
render_mode cull_disabled, shadows_disabled;
#include "stasiun.gdshaderinc"
// Kawanan cahaya (scripts/kawasan.gd _kawanan): tiap lembar menempuh jalur lingkar yang sama dengan sedikit selisih, jadi kawanannya memuai dan merapat.
varying float v_lipat;

vec3 jalur(float t, vec4 a) {
	float w = 0.34 * t + a.x * 2.2 + 0.25 * sin(t * 0.21 + a.x * 9.0); float r = 8.5 + 2.6 * sin(w * 2.0 + t * 0.13) + (a.y - 0.5) * (3.0 + 1.6 * sin(t * 0.17));
	return vec3(r * cos(w), 2.6 * sin(w * 1.5 + 0.4) + (a.z - 0.5) * (2.6 + 1.2 * sin(t * 0.23 + 1.0)) + 0.35 * sin(t * 1.1 + a.w * 20.0), r * sin(w));
}

void vertex() {
	vec4 a = INSTANCE_CUSTOM; vec3 p = jalur(TIME, a); vec3 d = normalize(jalur(TIME + 0.05, a) - p); vec3 kn = normalize(cross(vec3(0.0, 1.0, 0.0), d)); vec3 at = cross(d, kn);
	vec3 bl = normalize(at - kn * 0.35); kn = normalize(cross(bl, d)); at = cross(d, kn);
	float kp = sin(TIME * (5.0 + 2.0 * a.w) + a.w * 40.0) * smoothstep(0.1, 0.5, fract(TIME * 0.09 + a.z)); float s = (0.7 + 0.5 * a.w);
	v_lipat = kp; vec3 v = VERTEX * s; v.y += abs(VERTEX.x) * s * (0.25 + 0.75 * kp); VERTEX = p + kn * v.x + at * v.y + d * v.z; NORMAL = at;
}

void fragment() {
	ALBEDO = vec3(0.80, 0.79, 0.75); ROUGHNESS = 0.7; EMISSION = mix(vec3(0.10), vec3(1.0, 0.84, 0.62) * 1.15, st_malam) * (0.85 + 0.15 * v_lipat);
}
