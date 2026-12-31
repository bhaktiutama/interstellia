// Cahaya tokoh dekat (Nora): garis cahaya di sumbu, bohlam, dan cahaya aula. v_tembus = kulit yang ditembus cahaya, v_ng = arah permukaan kasar (tanpa pori).
global uniform sampler2D st_awan : filter_linear, repeat_enable;
varying vec3 v_dunia; varying vec3 v_ng; varying float v_tembus; varying float v_lapis;
vec3 cahaya_aula(vec3 p, vec3 n) {
	vec2 q = abs(vec2(bungkus(atan(p.y, p.x) * R_ST - 110.0), p.z + 4000.0 - 196.0)); if (q.x > 60.0 || q.y > 32.0 || length(p.xy) < R_ST - 11.0) return vec3(0.0);
	return vec3(0.62, 0.57, 0.49) * (0.62 + 0.38 * dot(n, atas_di(p)));
}
uniform vec3 cahaya_ruang = vec3(0.0);        // cahaya rata di dalam ruangan (nora.gd), siang maupun malam
uniform float luar_ruang = 1.0;               // 1 di luar, 0 di dalam: cahaya sumbu tidak menembus atap
vec3 rata_nora(vec3 p, vec3 n) { return cahaya_rata(p, n) * mix(0.10, 1.0, luar_ruang) + cahaya_aula(p, n) + cahaya_ruang * (0.68 + 0.32 * dot(n, atas_di(p))); }
float dist_ggx(float nh, float a) { float q = nh * nh * (a * a - 1.0) + 1.0; return a * a / (3.14159 * q * q); }
