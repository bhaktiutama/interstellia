shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "tanaman.gdshaderinc"
// Pakis di lantai Hutan Lebat (s 2424,6..2891,9, za 4260..4940), bergerombol, tidak tumbuh di jalan setapak selebar 3,2 m.
varying vec3 v_warna; varying float v_t; varying float v_tb; varying vec2 v_g; varying flat float v_a;

float jejak(float z) { float u = z - 4260.0; return 2658.27 + 55.0 * sin(u / 680.0 * 6.2831853 * 1.1) + 16.0 * sin(u / 95.0); }

void vertex() {
	vec2 id = pusat + INSTANCE_CUSTOM.xy; float h1 = acak(id); float h2 = acak(id + vec2(71.0, 13.0)); float h3 = acak(id + vec2(5.0, 97.0));
	vec2 P = (id + vec2(h1, h2)) * sel; float d = distance(P, mata); P.x = mod(P.x, KEL);
	float k = smoothstep(pudar.x, pudar.y, d) * (1.0 - smoothstep(pudar.z, pudar.w, d));
	float dj = abs(P.x - jejak(P.y)); float gb = textureLod(derau, P / 38.0, 0.0).r * 0.6 + textureLod(derau, P / 11.0, 0.0).g * 0.4;
	bool ada = P.x > 2426.0 && P.x < 2890.0 && P.y > 4262.0 && P.y < 4938.0 && dj > 2.3 + h3 * 0.8 && h3 < smoothstep(0.30, 0.62, gb) * 0.95;
	v_dunia = vec3(0.0);
	if (!ada || k < 0.02 || k < h1 * 0.98) VERTEX = vec3(0.0);
	else {
		float a = h2 * 6.2832; float c = cos(a); float s = sin(a); mat2 m = mat2(vec2(c, s), vec2(-s, c)); float H = 0.75 * mix(0.55, 1.30, h1) * mix(0.8, 1.15, gb);
		float jr = length(VERTEX.xz); vec2 xz = m * VERTEX.xz * H; float y = VERTEX.y * H; NORMAL.xz = m * NORMAL.xz;
		xz += vec2(0.8, 0.6) * sin(TIME * 1.3 + h1 * 6.28 + VERTEX.x * 3.0) * 0.012 * jr; y += sin(TIME * 1.7 + h2 * 6.28 + jr * 4.0) * 0.010 * jr;
		vec2 dp = P - mata; float dl = length(dp); if (dl < 1.0) { xz += dp / max(dl, 0.05) * (1.0 - dl) * 0.35 * jr; y *= mix(0.45, 1.0, dl); }
		vec3 o = titik_dunia(P, tinggi_halus(P)); vec3 up = atas_di(o); vec3 T = vec3(up.y, -up.x, 0.0);
		VERTEX = o + T * xz.x + vec3(0.0, 0.0, 1.0) * xz.y + up * (y - 0.02); NORMAL = normalize(T * NORMAL.x + vec3(0.0, 0.0, 1.0) * NORMAL.z + up * (NORMAL.y + 0.25));
		v_warna = COLOR.rgb * (0.75 + 0.5 * h2) * mix(vec3(1.0), vec3(1.25, 1.05, 0.65), step(0.86, h3) * 0.8); v_t = clamp(0.35 + jr * 0.55, 0.0, 1.0); v_tb = UV2.x; v_g = UV; v_a = h1;
	}
	v_dunia = VERTEX;
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 up = atas_di(v_dunia); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); if (dot(n, V) < 0.0) n = reflect(n, V);
	float hl = 1.0 - smoothstep(0.03, 0.12, abs(v_g.x - 0.5)); vec3 col = v_warna * (1.0 + 0.25 * hl) * (0.85 + 0.3 * textureLod(derau, v_g + v_a, 0.0).r); float ao = v_t;
	float tb = v_tb * pow(clamp(1.0 - abs(dot(n, up)), 0.0, 1.0), 1.5) * 0.7;
	ALBEDO = clamp(col * ao * 1.5 * (1.0 + tb * vec3(0.9, 1.0, 0.4)), 0.0, 0.8); ROUGHNESS = 0.55; SPECULAR = 0.35; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * mix(0.6, 1.0, ao), 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) { vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); DIFFUSE_LIGHT += st_garis * max(0.58 + 0.42 * dot(NORMAL, L), 0.12) * max(ATTENUATION, 0.45); }
	else DIFFUSE_LIGHT += (0.35 + 0.65 * clamp(dot(NORMAL, LIGHT), 0.0, 1.0)) * ATTENUATION * LIGHT_COLOR / 3.14159;
}
