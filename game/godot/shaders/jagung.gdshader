shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "tanaman.gdshaderinc"
// Ladang jagung: baris sejajar za berjarak 0,76 m (sama dengan baris di tanah dan versi web), tanaman tiap 0,25 m.
// kartu = 1: satu petak bergambar 8 tanaman per 2 m untuk jarak jauh.
uniform bool kartu = false;
uniform sampler2D gambar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gambar_n : filter_linear_mipmap, repeat_enable;
varying vec3 v_warna; varying float v_t; varying float v_tembus; varying float v_pudar; varying flat vec2 v_id;

void vertex() {
	vec2 id = pusat + INSTANCE_CUSTOM.xy;
	float h1 = acak(id); float h2 = acak(id + vec2(71.0, 13.0)); float h3 = acak(id + vec2(5.0, 97.0));
	vec2 P = kartu ? vec2(id.x * 0.76, (id.y + acak(vec2(id.x, 7.0))) * 2.0) : vec2(id.x * 0.76 + (h1 - 0.5) * 0.08, (id.y + 0.5) * 0.25 + (h2 - 0.5) * 0.10);
	float d = distance(P, mata);
	float k = smoothstep(pudar.x, pudar.y, d) * (1.0 - smoothstep(pudar.z, pudar.w, d));
	P.x = mod(P.x, KEL);
	vec4 kd = kode_ladang(P); float ada = 1.0 - step(0.035, abs(kd.b - 0.784));
	if (kartu) ada *= 1.0 - step(0.035, abs(kode_ladang(P + vec2(0.0, 1.0)).b - 0.784)) ;
	ada *= step(0.4, jarak_kosong(P)); vec3 sb = kartu ? vec3(0.0, 0.0, 1.0) : sibak(P); ada *= sb.z;
	if (k < 0.02 || ada < 0.5 || (!kartu && k < h3 * 0.98)) { VERTEX = vec3(0.0); }
	else {
		float t = kartu ? 1.0 - UV.y : clamp(VERTEX.y, 0.0, 1.05); float h = tinggi_halus(P);
		float H = (2.2 + 0.45 * h3) * (0.88 + 0.22 * textureLod(derau, P / 90.0, 0.0).r) * tumbuh_lahan(kd);
		vec2 xz; float y;
		if (kartu) { xz = vec2(VERTEX.x + (h2 - 0.5) * 0.10, VERTEX.z * 2.0 + 1.0); y = t * 2.5 * (0.93 + 0.1 * h3) * tumbuh_lahan(kd); H = 2.45; }
		else { float a = (h3 - 0.5) * 1.6 + (h1 > 0.5 ? 1.5708 : -1.5708); float c = cos(a); float s = sin(a); mat2 m = mat2(vec2(c, s), vec2(-s, c)); xz = m * VERTEX.xz * H; y = VERTEX.y * H; NORMAL.xz = m * NORMAL.xz; }
		vec2 wd = normalize(vec2(0.8, 0.6));
		float gu = textureLod(derau, P / 80.0 - wd * TIME * 0.03, 0.0).r;
		float gy = (smoothstep(0.3, 0.8, gu) * 0.20 + 0.035 * sin(TIME * 1.9 + 6.28 * h1 + P.y * 0.6)) * t * t;
		xz += wd * gy;
		vec2 dp = P - mata; float dl = length(dp); if (!kartu && dl < 0.8) xz += dp / max(dl, 0.05) * (1.0 - dl / 0.8) * 0.45 * min(t * 1.5, 1.0);
		xz += sb.xy * t;
		vec3 o = titik_dunia(P, h); vec3 up = atas_di(o); vec3 T = vec3(up.y, -up.x, 0.0);
		VERTEX = o + T * xz.x + vec3(0.0, 0.0, 1.0) * xz.y + up * (y - 0.03);
		NORMAL = normalize(T * NORMAL.x + vec3(0.0, 0.0, 1.0) * NORMAL.z + up * (NORMAL.y + 0.35));
		v_warna = (kartu ? vec3(1.0) : COLOR.rgb) * (0.85 + 0.28 * h2) * mix(vec3(1.0), vec3(1.10, 1.02, 0.80), textureLod(derau, P / 45.0, 0.0).g * 0.6);
		v_t = t; v_tembus = kartu ? 0.6 : UV2.x; v_pudar = k; v_id = id;
	}
	v_dunia = VERTEX;
}

void fragment() {
	vec3 col = v_warna; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 up = atas_di(v_dunia);
	if (kartu) {
		vec2 uv = vec2(UV.x + floor(acak(v_id) * 8.0) * 0.125, UV.y); vec4 g = texture(gambar, uv);
		float ig = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		if (g.a < 0.45 || v_pudar < ig) discard;
		vec3 m = texture(gambar_n, uv).rgb * 2.0 - 1.0; vec3 T = vec3(up.y, -up.x, 0.0);
		n = normalize(vec3(0.0, 0.0, 1.0) * m.x + T * m.z + up * (m.y + 0.35)); col *= g.rgb * vec3(0.95, 0.80, 0.98);          // disamakan dengan model di depannya
	}
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); if (dot(n, V) < 0.0 && !kartu) n = reflect(n, V) * 1.0;
	float ao = mix(0.24, 1.0, pow(clamp(v_t, 0.0, 1.0), 0.7));
	// cahaya garis di atas menembus helai daun
	float tb = v_tembus * pow(clamp(1.0 - abs(dot(n, up)), 0.0, 1.0), 1.5) * 0.7;
	ALBEDO = clamp(col * ao * 1.45 * (1.0 + tb * vec3(0.9, 1.0, 0.4)), 0.0, 0.8); ROUGHNESS = 0.48; SPECULAR = 0.35;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}


// Tajuk dan ladang: bayangan dilunakkan oleh keterbukaan tajuk, dan sebagian cahaya garis menembus helai daun ke sisi bawah.
void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); float d = dot(NORMAL, L);
		float at = max(ATTENUATION, 0.62 * clamp(v_t, 0.0, 1.0));
		DIFFUSE_LIGHT += st_garis * max(0.58 + 0.42 * d, 0.12) * at;
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.01); float nh = max(dot(NORMAL, H), 0.0); float q = nh * nh * (a * a - 1.0) + 1.0;
		SPECULAR_LIGHT += st_garis * min(a * a / (3.14159 * q * q) * 0.25, 6.0) * 0.04 * max(d, 0.0) * ATTENUATION;
	} else {
		DIFFUSE_LIGHT += (0.35 + 0.65 * clamp(dot(NORMAL, LIGHT), 0.0, 1.0)) * ATTENUATION * LIGHT_COLOR / 3.14159;
	}
}
