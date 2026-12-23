shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
// Gumpalan awan: kartu yang menghadap kamera dengan cahaya dari enam arah (game/blender/scripts/langit/awan.py), jadi sisi terang selalu menghadap garis matahari.
// INSTANCE_CUSTOM = (bentuk 0..7, kepekatan, putaran, acak).
uniform sampler2D awan_a : filter_linear_mipmap, repeat_disable;
uniform sampler2D awan_b : filter_linear_mipmap, repeat_disable;
uniform float mendung = 0.0;
uniform vec3 fajar = vec3(0.0);
uniform sampler2D kedalaman : hint_depth_texture, filter_nearest;
varying flat vec4 v_i; varying vec3 v_dunia; varying vec3 v_cahaya; varying vec3 v_pusat;

void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz; float uk = length(MODEL_MATRIX[0].xyz); vec3 mt = INV_VIEW_MATRIX[3].xyz;
	vec3 f = normalize(mt - c); vec3 up = atas_di(c); vec3 kup = INV_VIEW_MATRIX[1].xyz;
	vec3 t = mix(up, kup, smoothstep(0.75, 0.97, abs(dot(up, f)))); vec3 kn = normalize(cross(t, f)); vec3 at = cross(f, kn);
	float a = INSTANCE_CUSTOM.z; vec2 q = VERTEX.xy; q = vec2(q.x * cos(a) - q.y * sin(a), q.x * sin(a) + q.y * cos(a));
	v_pusat = c; v_dunia = c + (kn * q.x + at * q.y) * uk; v_i = INSTANCE_CUSTOM;
	vec3 kn2 = kn * cos(a) + at * sin(a); vec3 at2 = at * cos(a) - kn * sin(a); v_cahaya = vec3(dot(up, kn2), dot(up, at2), dot(up, f));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(v_dunia, 1.0);
}

float enam(vec3 L, vec4 a, vec4 b) { vec3 p = max(L, vec3(0.0)); vec3 n = max(-L, vec3(0.0)); return dot(p * p, vec3(a.r, a.g, b.b)) + dot(n * n, vec3(b.r, b.g, a.b)); }

void fragment() {
	int k = int(v_i.x + 0.5); vec2 uv = (clamp(UV, vec2(0.003), vec2(0.997)) + vec2(float(k % 4), float(k / 4))) / vec2(4.0, 2.0);
	vec4 a = texture(awan_a, uv); vec4 b = texture(awan_b, uv); float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	float pekat = v_i.y; float al = smoothstep(0.0, 1.0, clamp(a.a * (1.0 + 0.5 * mendung) - (1.0 - pekat) * 0.45, 0.0, 1.0)) * pekat;
	al *= smoothstep(20.0, 120.0, jarak); if (al < 0.004) discard;
	float z = texture(kedalaman, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); al *= clamp((length(v.xyz / v.w) - jarak) / 25.0, 0.0, 1.0);
	vec3 L = normalize(v_cahaya); float utama = enam(L, a, b); float rata = (a.r + a.g + a.b + b.r + b.g + b.b) / 6.0;
	vec3 mt = normalize(CAMERA_POSITION_WORLD - v_dunia); float tembus = pow(max(dot(-mt, atas_di(v_dunia)), 0.0), 8.0) * (1.0 - a.a);      // tepi bercahaya saat melihat ke garis matahari
	vec3 kap = vec3(1.0, 0.7, 0.36) * st_cap * (0.5 + 0.5 * abs(mt.z)) * 0.35;
	vec3 col = st_garis * (1.55 * utama * (1.0 - 0.45 * mendung) + 0.5 * tembus) + (st_ambien * 1.25 + kap + fajar) * (0.55 + 0.75 * rata);
	col += vec3(1.0, 0.72, 0.42) * 0.035 * st_malam * b.g;                                                       // cahaya kota dari bawah waktu malam
	float lum = dot(col, vec3(0.3, 0.55, 0.15)); col = mix(col, vec3(lum) * vec3(0.97, 1.0, 1.05), 0.7 * mendung);
	float kb = kabut_di(jarak); ALBEDO = mix(col, st_kabut, kb * 0.8); ALPHA = al * (0.94 + 0.06 * mendung) * (1.0 - 0.45 * kb);
}
