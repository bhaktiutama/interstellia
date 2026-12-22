shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "daun.gdshaderinc"
// Pohon Blender dekat dan sedang. INSTANCE_CUSTOM = (acak, 0, 0, 0); COLOR instans = warna musim. Pudar silang lewat titik-titik.
uniform sampler2D ranting : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D ranting_n : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray dasar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rinci : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 pudar = vec4(-2.0, -1.0, 1000.0, 1001.0);
uniform vec3 pemain;
varying vec3 v_dunia; varying flat vec4 v_musim; varying vec3 v_c; varying flat vec2 v_ac; varying float v_jr;
instance uniform float kosong_dipakai = 0.0;

void vertex() {
	vec4 isi = COLOR; v_musim = vec4(INSTANCE_CUSTOM.yzw, 0.0);
	v_musim.a = step(0.001, INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.z + INSTANCE_CUSTOM.w) * fract(INSTANCE_CUSTOM.x) ;
	vec3 akar = MODEL_MATRIX[3].xyz; float g = floor(INSTANCE_CUSTOM.x) / 64.0;
	v_c = isi.rgb; v_ac = vec2(UV2.x, g);
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	vec3 up = atas_di(akar); vec3 T = vec3(up.y, -up.x, 0.0);
	vec3 a = goyang(akar, VERTEX, isi.b * length(MODEL_MATRIX[1].xyz), UV2.y, UV2.x);
	w.xyz += T * a.x + up * a.y + vec3(0.0, 0.0, 1.0) * a.z;
	v_dunia = w.xyz; v_jr = distance(akar, pemain);
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

void fragment() {
	float ig = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	float msk = smoothstep(pudar.x, pudar.y, v_jr); float kel = 1.0 - smoothstep(pudar.z, pudar.w, v_jr);
	if ((kel < 0.995 && kel <= ig) || (msk < 0.995 && msk <= 1.0 - ig)) discard;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 up = atas_di(v_dunia); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	vec3 col; float ao = v_c.r;
	if (v_ac.x > 0.5) {
		vec4 c = texture(ranting, UV); vec4 m = texture(ranting_n, UV);
		float a = c.a * (1.0 + 0.35 * max(textureQueryLod(ranting, UV).x - 1.0, 0.0));
		if (a < 0.42) discard;
		vec2 nt = m.rg * 2.0 - 1.0;
		vec3 X = normalize(cross(up, n) + vec3(1e-4)); n = normalize(n + (X * nt.x + cross(n, X) * nt.y) * 0.65);
		col = c.rgb * mix(vec3(0.86, 0.98, 0.92), vec3(1.10, 1.03, 0.82), v_ac.y); col = musim(col, v_musim);
		float tebal = m.b;
		// daun diterangi dari atas: helai yang terlihat dari bawah bersinar tembus
		float bawah = clamp(-dot(-V, up) * -1.0, 0.0, 1.0); bawah = clamp(dot(-V, up), 0.0, 1.0);
		col *= 1.0 + bawah * 1.1 * (1.0 - 0.7 * tebal) * vec3(0.95, 1.0, 0.40);
		ao *= mix(0.6, 1.0, m.a);
		ROUGHNESS = 0.55; SPECULAR = 0.3;
		if (dot(n, up) < 0.0) n = normalize(n - up * dot(n, up) * 0.9);
	} else {
		float k = floor(v_c.g * 255.0 / 8.0 + 0.5); vec4 c = texture(dasar, vec3(UV, k)); vec4 r = texture(rinci, vec3(UV, k)); vec2 nt = r.rg * 2.0 - 1.0;
		vec3 X = normalize(cross(up, n) + vec3(1e-4)); n = normalize(n + (X * nt.x + up * nt.y) * 1.1);
		col = c.rgb * mix(0.6, 1.0, r.a); ROUGHNESS = 0.92; SPECULAR = 0.3;
	}
	ALBEDO = col * mix(ao, 1.0, 0.35);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}


// Tajuk dan ladang: bayangan dilunakkan oleh keterbukaan tajuk, dan sebagian cahaya garis menembus helai daun ke sisi bawah.
void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); float d = dot(NORMAL, L);
		float at = max(ATTENUATION, 0.18 + 0.52 * v_c.r);
		DIFFUSE_LIGHT += st_garis * max(0.58 + 0.42 * d, 0.12) * at;
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.01); float nh = max(dot(NORMAL, H), 0.0); float q = nh * nh * (a * a - 1.0) + 1.0;
		SPECULAR_LIGHT += st_garis * min(a * a / (3.14159 * q * q) * 0.25, 6.0) * 0.04 * max(d, 0.0) * ATTENUATION;
	} else {
		DIFFUSE_LIGHT += (0.35 + 0.65 * clamp(dot(NORMAL, LIGHT), 0.0, 1.0)) * ATTENUATION * LIGHT_COLOR / 3.14159;
	}
}
