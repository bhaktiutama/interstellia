shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "daun.gdshaderinc"
// Pohon jauh untuk seluruh stasiun: dua petak tegak bersilang dan satu petak datar bergambar pohon Blender.
// INSTANCE_CUSTOM = (templat web, tinggi, jari-jari tajuk, hutan). UV2.x = petak 0, 1 (tegak), 2 (atas).
uniform sampler2D gambar : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D gambar_n : filter_linear_mipmap, repeat_disable;
uniform float jenis[42];
uniform vec2 ukuran[9];            // jari-jari gambar / jari-jari tajuk, tinggi gambar / tinggi pohon
uniform vec2 batas = vec2(62.0, 70.0);
uniform vec3 pemain;
varying vec3 v_dunia; varying flat vec4 v_musim; varying flat float v_j; varying float v_jr; varying flat float v_p; varying flat mat3 v_m; varying flat float v_ac;

void vertex() {
	int j = int(INSTANCE_CUSTOM.x + 0.5); float js = jenis[j]; vec2 u = ukuran[int(js + 0.5)];
	vec3 akar = MODEL_MATRIX[3].xyz; v_jr = distance(akar, pemain);
	float t = INSTANCE_CUSTOM.y * u.y; float r = INSTANCE_CUSTOM.z * u.x;
	VERTEX *= vec3(r, t, r) * (v_jr < batas.x ? 0.0 : 1.0);
	v_m = mat3(normalize(MODEL_MATRIX[0].xyz), normalize(MODEL_MATRIX[1].xyz), normalize(MODEL_MATRIX[2].xyz));
	v_j = js; v_p = UV2.x; v_musim = COLOR; v_ac = fract(akar.x * 0.37 + akar.z * 0.61);
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = vec2((v_j + clamp(UV.x, 0.004, 0.996)) / 9.0, (v_p + clamp(UV.y, 0.004, 0.996)) / 3.0);
	float ld = textureQueryLod(gambar, uv).x; vec4 c = textureLod(gambar, uv, min(ld, 5.0));
	float ig = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 g = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float hadap = abs(dot(g, V));
	float kel = smoothstep(0.10, 0.45, hadap); float msk = smoothstep(batas.x, batas.y, v_jr);   // masuk: pola kebalikan dari model dekat yang keluar
	if (c.a * (1.0 + 0.3 * ld) < 0.40 || kel <= ig || msk <= 1.0 - ig) discard;
	vec3 n = normalize(v_m * (textureLod(gambar_n, uv, min(ld, 5.0)).rgb * 2.0 - 1.0)); vec3 up = atas_di(v_dunia);
	if (dot(n, up) < 0.0) n = normalize(n - up * dot(n, up) * 0.9);
	vec3 col = c.rgb * mix(vec3(0.86, 0.98, 0.92), vec3(1.10, 1.03, 0.82), v_ac); col = c.g > c.r * 1.08 ? musim(col, v_musim) : col;
	ALBEDO = col * 1.05; ROUGHNESS = 0.8; SPECULAR = 0.15;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * 0.85, 1.0); RADIANCE = vec4(st_seberang * 0.4, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}

#include "cahaya_garis.gdshaderinc"
