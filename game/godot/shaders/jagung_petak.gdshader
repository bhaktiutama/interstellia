shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
#include "stasiun.gdshaderinc"
#include "daun_jagung.gdshaderinc"
// Jagung di petak pemain (plot.gd). UV2.x = lentur, UV2.y = acak per daun; COLOR = (naungan, tinggi, organ, 1).
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
instance uniform float tumbuh = 1.0;       // skala dalam tahap ini
instance uniform float berbunga = 1.0;     // 0 = malai dan tongkol belum keluar
instance uniform float layu = 0.0;         // kurang air: daun menggulung dan terkulai
instance uniform float busuk = 0.0;

void vertex() {
	vec3 q = VERTEX * tumbuh; float le = UV2.x;
	vec3 o = MODEL_MATRIX[3].xyz; float ac = fract(sin(dot(o, vec3(12.9, 78.2, 37.7))) * 43758.5);
	v_dunia = (MODEL_MATRIX * vec4(q, 1.0)).xyz;
	vec3 up = atas_di(o); vec3 T = vec3(up.y, -up.x, 0.0);
	float th = atan(o.y, o.x) * R_ST; vec2 P = vec2(mod(th, KEL), o.z + 4000.0);
	vec2 wd = vec2(0.8, 0.6); float gu = textureLod(derau, P / 80.0 - wd * TIME * 0.03, 0.0).r;
	float tg = dot(v_dunia - o, up); float t = clamp(tg / 2.4, 0.0, 1.0);
	float gy = (smoothstep(0.3, 0.8, gu) * 0.16 + 0.03 * sin(TIME * 1.9 + 6.28 * ac)) * t * t;
	float gt = (0.016 + 0.03 * gu) * le * sin(TIME * (2.6 + UV2.y * 1.8) + UV2.y * 40.0 + ac * 9.0) * min(tumbuh, 1.0);
	v_dunia += T * (wd.x * gy + gt * 0.5) + vec3(0.0, 0.0, 1.0) * (wd.y * gy + gt * 0.35) + up * (gt - layu * le * 0.20 * tumbuh * (0.6 + 0.8 * UV2.y) - busuk * le * 0.10);
	VERTEX = v_dunia; NORMAL = normalize(mat3(MODEL_MATRIX) * NORMAL);
	v_ao = COLOR.r; v_organ = COLOR.b;
	v_rona = (0.88 + 0.24 * ac) * mix(vec3(1.0), vec3(1.10, 1.02, 0.82), UV2.y * 0.5);
	v_rona = mix(v_rona, v_rona * vec3(1.05, 1.0, 1.15) * 0.92, layu);
	v_rona = mix(v_rona, vec3(0.36, 0.33, 0.30), busuk * 0.85);
	VERTEX = (VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; NORMAL = normalize((VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	if (v_organ > 0.2 && berbunga < (v_organ > 0.7 ? 0.35 : 0.65)) discard;
	if (texture(warna, UV).a < 0.42) discard;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	vec3 col; float ks; float tb; daun_jagung(UV, v_rona, 0.0, n, V, FRONT_FACING, col, ks, tb);
	v_tembus = tb * (1.0 - 0.8 * busuk);
	ALBEDO = clamp(col * mix(0.72, 1.0, v_ao), 0.0, 0.85); ROUGHNESS = clamp(ks, 0.1, 1.0); SPECULAR = 0.4;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * v_ao + st_garis * vec3(0.10, 0.12, 0.03) * tb * v_ao, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * v_ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
