shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Lantai teraso terminal: ubin 2 m, butir batu tiga ukuran, nat kuningan, dan pantulan deret lampu plafon (y 10,5) yang dihitung dari letaknya. UV = (x, z) meter dari pusat aula.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform vec3 langit2 = vec3(0.5);
varying vec3 v_dunia; varying float v_buka;

vec2 h2(vec2 p) { return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
// butir batu: segi banyak acak per petak; kembali (tutupan, acak)
vec2 butir(vec2 p, float isi) {
	vec2 c = floor(p); vec2 r = vec2(0.0);
	for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) {
		vec2 g = c + vec2(float(i), float(j)); vec2 a = h2(g); if (h2(g + 7.7).x > isi) continue;
		vec2 d = p - g - a; float sd = a.x * 6.283; d = mat2(vec2(cos(sd), sin(sd)), vec2(-sin(sd), cos(sd))) * d;
		float u = 0.22 + 0.24 * a.y; float t = max(max(abs(d.x) * (1.0 + 0.5 * a.x), abs(d.y)), (abs(d.x) + abs(d.y)) * (0.62 + 0.2 * a.y));
		float k = 1.0 - smoothstep(u - fwidth(p.x) - 0.02, u + 0.02, t); if (k > r.x) r = vec2(k, h2(g + 3.1).y);
	}
	return r;
}

void vertex() { v_buka = 0.12; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 p = UV; float jarak = length(v_dunia - CAMERA_POSITION_WORLD); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 n = atas_di(v_dunia);
	vec3 d1 = texture(derau, p * 0.05).rgb; vec3 d2 = texture(derau, p * 0.7).rgb;
	vec2 ub = floor(p / 2.0); float lajur = step(abs(p.x), 4.0) * step(-26.0, p.y) + step(abs(p.y), 4.0) * step(p.x, -4.0); lajur = min(lajur, 1.0);   // jalur utama lebih gelap
	vec3 dasar = mix(vec3(0.47, 0.44, 0.39), vec3(0.17, 0.175, 0.18), lajur) * (0.93 + 0.12 * h2(ub).x);
	vec3 c = dasar; float dekat = 1.0 - smoothstep(9.0, 28.0, jarak);
	if (dekat > 0.0) {
		vec2 b1 = butir(p * 42.0, 0.75); vec2 b2 = butir(p * 95.0 + 13.0, 0.8);
		vec3 k1 = b1.y < 0.3 ? vec3(0.10, 0.10, 0.105) : (b1.y < 0.6 ? vec3(0.72, 0.68, 0.60) : (b1.y < 0.82 ? vec3(0.36, 0.25, 0.17) : vec3(0.08, 0.20, 0.20)));
		vec3 k2 = b2.y < 0.45 ? vec3(0.13) : vec3(0.76, 0.73, 0.67);
		c = mix(c, k2, b2.x * 0.75 * dekat); c = mix(c, k1, b1.x * 0.9 * dekat);
	}
	c = mix(c, mix(vec3(0.40, 0.375, 0.33), vec3(0.22), lajur), (1.0 - dekat) * 0.6);
	vec2 e = abs(fract(p / 4.0 + 0.5) - 0.5) * 4.0; float lb = 0.004 + 0.6 * fwidth(p.x); float nat = 1.0 - smoothstep(0.004, lb + 0.002, min(e.x, e.y)); nat *= min(1.0, 0.010 / lb);
	vec2 e2 = abs(fract(p / 2.0 + 0.5) - 0.5) * 2.0; float ret = (1.0 - smoothstep(0.0015, 0.0035, min(e2.x, e2.y))) * dekat;
	c = mix(c, c * 0.45, ret); c = mix(c, vec3(0.62, 0.44, 0.20), nat);
	float lalu = smoothstep(0.35, 0.75, d1.g) * 0.5 + 0.5 * d2.r; float kasar = mix(0.07, 0.24, lalu);
	// pantulan: talang lampu tiap 8 m sejajar z, bilah kayu di antaranya, lalu kaca dan langit stasiun
	vec3 r = reflect(-V, n); vec3 tg = normalize(cross(n, vec3(0.0, 0.0, 1.0))); float rx = dot(r, tg); float ry = max(dot(r, n), 0.001); float t = 10.45 / ry;
	vec2 q = p + vec2(rx, r.z) * t; float bl = 0.04 + kasar * t * 0.35;
	float lx = abs(fract((q.x - 2.0) / 8.0 + 0.5) - 0.5) * 8.0; float lampu = 1.0 - smoothstep(0.20 - bl * 0.4, 0.20 + bl, lx); lampu *= 0.24 / (0.24 + bl * 0.8) * 1.2;
	float lb2 = 2.0 + bl * 5.0; float dl = (1.0 - smoothstep(60.0 - lb2, 60.0 + lb2, abs(q.x))) * (1.0 - smoothstep(32.0 - lb2, 32.0 + lb2, abs(q.y))); float bilah = 0.75 + 0.25 * sin(q.x * 15.708) * (1.0 - smoothstep(0.03, 0.2, bl));
	vec3 env = mix(pantulan(v_dunia, r, 0.05) * 0.30 + langit2 * vec3(0.10, 0.09, 0.08), vec3(0.20, 0.13, 0.075) * bilah * langit2 + vec3(2.6, 2.4, 2.1) * lampu, dl);
	float cs = clamp(dot(V, n), 0.0, 1.0); float F = 0.04 + 0.96 * pow(1.0 - cs, 5.0) * (1.0 - kasar); F = mix(F, 0.02, nat);
	ALBEDO = c; ROUGHNESS = 0.35 + kasar; METALLIC = 0.0; SPECULAR = 0.3; EMISSION = env * F;
	float tepi = min(60.0 - abs(p.x), 32.0 - abs(p.y)); float ao = 0.55 + 0.45 * smoothstep(0.0, 2.5, tepi);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * mix(0.75, 0.28, smoothstep(0.0, 12.0, tepi)) + langit2 * ao, 1.0); RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_kota.gdshaderinc"
