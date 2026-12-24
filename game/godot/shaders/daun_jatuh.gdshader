shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Satu daun per instans: umur berputar tiap 45 detik, jatuh 0,8 sampai 1,4 m/s, melayang zig-zag, lalu rebah di tanah.
uniform vec4 sumber[48];           // s, za, tinggi tajuk (mutlak), jari-jari
uniform vec4 rona[48];             // warna linear, tinggi tanah
varying vec3 v_w; varying vec3 v_dunia;
global uniform sampler2D st_tinggi : filter_nearest, repeat_enable;

void vertex() {
	int j = int(INSTANCE_CUSTOM.a + 0.5); vec4 S = sumber[j]; float h1 = INSTANCE_CUSTOM.r; float h2 = INSTANCE_CUSTOM.g; float h3 = INSTANCE_CUSTOM.b;
	float um = fract(TIME / 45.0 + h1 * 7.31 + h2) * 45.0; float rk = floor(TIME / 45.0 + h1 * 7.31 + h2); float a = fract(h2 * 17.0 + rk * 0.618) * 6.2832; float rr = sqrt(fract(h3 * 13.0 + rk * 0.414)) * S.w * 0.95;
	vec2 P0 = S.xy + vec2(cos(a), sin(a)) * rr; float tn = rona[j].w; float z0 = max(1.0, S.z - tn + (h3 - 0.35) * S.w * 0.7); float vf = 0.8 + 0.6 * h3; float tj = z0 / vf; float tf = min(um, tj);
	vec2 dr = vec2(0.45, 0.32) * tf + vec2(-2.0 * 0.0990454 * vf * vf / 9.81, 0.0) * tf + vec2(sin(tf * 1.7 + h1 * 6.0), cos(tf * 1.3 + h2 * 6.0)) * 0.7 * min(tf, 1.5);
	vec2 P = P0 + dr; vec2 g = vec2(P.x / KEL * 1568.0, P.y / 4.0); ivec2 q = ivec2(floor(g + 0.5)); float th = texelFetch(st_tinggi, ivec2(((q.x % 1568) + 1568) % 1568, clamp(q.y, 0, 2000)), 0).r;
	float h = um < tj ? max(z0 - vf * um + tn, th + 0.03) : th + 0.02 + 0.012 * h3; float uk = (0.8 + 0.6 * h1) * (1.0 - smoothstep(41.0, 45.0, um));
	float al = P.x / R_ST; vec3 o = vec3((R_ST - h) * cos(al), (R_ST - h) * sin(al), P.y - 4000.0); vec3 up = atas_di(o); vec3 T = vec3(up.y, -up.x, 0.0); vec3 Z = vec3(0.0, 0.0, 1.0);
	float sp = tf * (2.0 + 3.0 * h2) + h1 * 6.28; vec3 x1 = normalize(T * cos(sp) + Z * sin(sp)); vec3 x2 = um < tj ? normalize(cross(up, x1) * cos(sp * 0.7) + up * sin(sp * 0.7)) : normalize(cross(up, x1)); vec3 n = normalize(cross(x2, x1)); if (dot(n, up) < 0.0) n = -n;
	float ln = (VERTEX.x * VERTEX.x) * 6.0; VERTEX = o + (x1 * VERTEX.x + x2 * VERTEX.z + n * ln) * uk; NORMAL = n; v_w = rona[j].rgb * (0.7 + 0.5 * h1); v_dunia = VERTEX;
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0; float tp = pow(max(0.0, 1.0 - q.x * q.x), 0.7) * (0.86 + 0.14 * sin(q.x * 26.0)); if (abs(q.y) > tp) discard;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); float tl = 1.0 - smoothstep(0.02, 0.10, abs(q.y));
	ALBEDO = v_w * (0.85 + 0.35 * tl); ROUGHNESS = 0.6; SPECULAR = 0.3; IRRADIANCE = vec4(cahaya_rata(v_dunia, n), 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) { vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); DIFFUSE_LIGHT += st_garis * (0.35 + 0.65 * abs(dot(NORMAL, L))) * ATTENUATION; }
	else DIFFUSE_LIGHT += (0.35 + 0.65 * abs(dot(NORMAL, LIGHT))) * ATTENUATION * LIGHT_COLOR / 3.14159;
}
