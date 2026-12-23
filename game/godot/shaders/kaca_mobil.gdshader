shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Kaca mobil: sedikit gelap dari luar, nyaris bening dari kursi pengemudi; lensa lampu memakai mesh yang sama (bahan 13 = merah).
uniform float dalam = 0.0;                 // 1 = kamera di dalam mobil ini
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_w; varying flat int v_k;
uniform bool jalan = false;
global uniform float st_lalu;
void vertex() { if (jalan) VERTEX.z += INSTANCE_CUSTOM.x * st_lalu + INSTANCE_CUSTOM.w * st_lalu * st_lalu; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_lok = VERTEX; v_w = CUSTOM0.rgb * CUSTOM0.rgb; v_k = int(CUSTOM0.a * 255.0 / 16.0 + 0.5); }
void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float c = clamp(abs(dot(n, V)), 0.0, 1.0); float F = 0.043 + 0.957 * pow(1.0 - c, 5.0);
	vec3 up = atas_di(v_dunia); vec3 r = reflect(-V, n); vec3 terang = st_garis + st_ambien; vec3 e = min(pantulan(v_dunia, r, 0.02), vec3(2.5));
	float u = dot(r, up); float gd = texture(derau, vec2(atan(r.z, length(r.xy)) * 0.9 + v_dunia.z * 0.004, 0.31)).r; e = mix(e, vec3(0.24, 0.20, 0.17) * (st_garis * 0.55 + st_ambien) * (0.5 + 0.7 * gd), (1.0 - smoothstep(0.30 + 0.30 * gd, 0.36 + 0.30 * gd, u)) * smoothstep(-0.02, 0.03, u) * 0.75); e = mix(e, vec3(0.09) * (st_garis * 0.55 + st_ambien), 1.0 - smoothstep(-0.08, 0.0, u));
	bool balik = !FRONT_FACING; vec3 dasar = vec3(0.004, 0.006, 0.0055) * terang; float gelap = balik ? 0.05 : 0.20;
	if (v_k == 13) { dasar = v_w * terang * (0.35 + 0.25 * sin(v_lok.x * 700.0) * sin(v_lok.y * 700.0)); gelap = 0.55; } else if (v_w.r > 0.80) gelap = 0.06;
	if (balik) e *= 0.25; if (dalam > 0.5 && balik) { e *= 0.4; gelap = 0.03; }
	float a = clamp(F + (1.0 - F) * gelap, 0.0, 1.0); ALBEDO = (e * F + dasar * (1.0 - F) * gelap) / max(a, 0.02); ALPHA = a; FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)));
}
