shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Pohon model sederhana. INSTANCE_CUSTOM = (templat, tinggi, jari-jari tajuk, hutan). Mesh satuan: tinggi 1, jari-jari 1; COLOR.r = 1 daun.
uniform float bentuk = 0.0;         // 0 tajuk bulat, 1 konifer / kolom
uniform float jauh = 0.0;           // 1 = lapis jauh (hilang di dekat pemain)
uniform float batas = 200.0;
varying vec3 v_dunia; varying float v_daun; varying flat vec4 v_c; varying flat float v_t; varying float v_y;
bool konifer(int j) { return j == 10 || j == 11 || j == 4 || j == 5 || (j >= 34 && j <= 41); }

void vertex() {
	int j = int(INSTANCE_CUSTOM.x + 0.5); bool kn = konifer(j);
	vec3 o = MODEL_MATRIX[3].xyz; float d = length(o - CAMERA_POSITION_WORLD);
	float t = INSTANCE_CUSTOM.y; float r = INSTANCE_CUSTOM.z;
	float ada = (kn == (bentuk > 0.5)) ? 1.0 : 0.0;
	float bt = INSTANCE_CUSTOM.w > 0.5 ? batas * 0.5 : batas;
	if (jauh > 0.5 && d < bt) ada = 0.0;
	if (jauh < 0.5 && d >= bt) ada = 0.0;
	v_daun = UV2.x; v_y = VERTEX.y; v_t = float(j);
	v_c = COLOR;
	vec3 q = VERTEX * vec3(r, t, r);
	if (UV2.x < 0.5) q.xz = VERTEX.xz * 0.34;
	float ay = sin(TIME * 1.3 + o.z * 0.05 + o.x * 0.03) * 0.012 * VERTEX.y * VERTEX.y * t; q.x += ay;
	VERTEX = q * ada;
	NORMAL = normalize(NORMAL / vec3(r, t, r));
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float hs(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }

void fragment() {
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec3 daun = konifer(int(v_t + 0.5)) ? vec3(0.030, 0.062, 0.026) : mix(vec3(0.060, 0.115, 0.028), vec3(0.085, 0.130, 0.030), fract(v_t * 0.37));
	daun = mix(daun, v_c.rgb, clamp(v_c.a, 0.0, 1.0));
	float bt = hs(floor(v_dunia * 2.5)); 
	vec3 col = v_daun > 0.5 ? daun * (0.30 + 0.65 * v_y) * mix(1.0, 0.7 + 0.6 * bt, 1.0 - smoothstep(60.0, 250.0, jarak)) : vec3(0.10, 0.078, 0.058);
	if (v_daun > 0.5 && jarak < 160.0 && hs(floor(v_dunia * 4.0) + 3.0) < 0.22) discard;
	ALBEDO = col; ROUGHNESS = 0.95; SPECULAR = 0.2;
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd) * (v_daun > 0.5 ? 1.0 : 0.7), 1.0);
	RADIANCE = vec4(st_seberang * 0.3, 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
