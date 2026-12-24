shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Kaca mobil: sedikit gelap dari luar, nyaris bening dari kursi pengemudi; lensa lampu memakai mesh yang sama (bahan 13 = merah).
uniform float dalam = 0.0;                 // 1 = kamera di dalam mobil ini
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
#include "pantulan_jalan.gdshaderinc"
varying vec3 v_dunia; varying vec3 v_lok; varying vec3 v_w; varying flat int v_k;
uniform bool jalan = false;
uniform float hujan = 0.0; uniform float laju = 0.0;    // kuat hujan di kaca mobil pemain, laju m/s (copper7.md 2.6)
float hk(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// satu lapis tetes: kembali (tutupan, x, y di dalam tetes)
vec3 tetes(vec2 uv, float sel, float r0, float r1, float isi, float periode, float panjang) {
	vec2 g = floor(uv / vec2(sel, sel * panjang)); vec2 f = fract(uv / vec2(sel, sel * panjang)); float a = hk(g); float b = hk(g + 3.7); float t = TIME / periode + a * 7.0; float n = floor(t); float u = t - n;
	if (hk(g + n * 1.37 + 9.1) > isi) return vec3(0.0); float r = mix(r0, r1, b) * smoothstep(0.0, 0.06, u) * (1.0 - smoothstep(0.75, 1.0, u)); if (r < 0.02) return vec3(0.0);
	vec2 c = vec2(0.5) + (vec2(hk(g + n + 1.3), hk(g + n + 5.9)) - 0.5) * (1.0 - 2.0 * r); vec2 d = (f - c) / vec2(r, r); d.x *= 1.0 + 0.25 * sin(f.y * 9.0 + a * 6.0); float l = length(d);
	return vec3(1.0 - smoothstep(0.82, 1.0, l), d);
}
global uniform float st_lalu;
void vertex() { if (jalan) VERTEX.z += INSTANCE_CUSTOM.x * st_lalu + INSTANCE_CUSTOM.w * st_lalu * st_lalu; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_lok = VERTEX; v_w = CUSTOM0.rgb * CUSTOM0.rgb; v_k = int(CUSTOM0.a * 255.0 / 16.0 + 0.5); }
void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float c = clamp(abs(dot(n, V)), 0.0, 1.0); float F = 0.043 + 0.957 * pow(1.0 - c, 5.0);
	vec3 up = atas_di(v_dunia); vec3 r = reflect(-V, n); vec3 terang = st_garis + st_ambien; vec3 e = min(pantulan_jalan(v_dunia, r, 0.02, 1.2), vec3(2.5));
	float u = dot(r, up); float gd = texture(derau, vec2(atan(r.z, length(r.xy)) * 0.9 + v_dunia.z * 0.004, 0.31)).r; e = mix(e, vec3(0.24, 0.20, 0.17) * (st_garis * 0.55 + st_ambien) * (0.5 + 0.7 * gd), (1.0 - smoothstep(0.30 + 0.30 * gd, 0.36 + 0.30 * gd, u)) * smoothstep(-0.02, 0.03, u) * 0.75); e = mix(e, vec3(0.09) * (st_garis * 0.55 + st_ambien), 1.0 - smoothstep(-0.08, 0.0, u));
	bool balik = !FRONT_FACING; vec3 dasar = vec3(0.004, 0.006, 0.0055) * terang; float gelap = balik ? 0.05 : 0.20;
	if (v_k == 13) { dasar = v_w * terang * (0.35 + 0.25 * sin(v_lok.x * 700.0) * sin(v_lok.y * 700.0)); gelap = 0.55; } else if (v_w.r > 0.80) gelap = 0.06;
	if (balik) e *= 0.25; if (dalam > 0.5 && balik) { e *= 0.4; gelap = 0.03; }
	vec3 basah = vec3(0.0); float ab = 0.0;
	if (hujan > 0.01 && v_k != 13 && v_w.r < 0.80) {
		vec2 uv = vec2(abs(v_lok.x) > 0.62 && abs(n.x + n.y) >= 0.0 && abs(NORMAL.y) < 0.35 ? v_lok.z : v_lok.x, v_lok.y); float run = clamp(laju / 25.0, 0.0, 1.0); float jd = length(CAMERA_POSITION_WORLD - v_dunia); float hal = 1.0 - smoothstep(3.0, 7.0, jd);
		vec3 t1 = tetes(uv, 0.011, 0.16, 0.36, 0.55 * (1.0 - 0.6 * run) * hujan, 5.0, 1.0); vec3 t2 = tetes(uv + vec2(0.0, run > 0.05 ? -TIME * (0.02 + 0.5 * run) : TIME * 0.012), 0.026, 0.20, 0.42, 0.42 * hujan, 3.2, 1.0 + 2.5 * run);
		vec3 q = t2.x > t1.x ? t2 : t1; float tepi = smoothstep(0.45, 0.95, length(q.yz)); float kilau = 1.0 - smoothstep(0.10, 0.30, length(q.yz - vec2(-0.3, 0.35)));
		ab = q.x * hal * (0.12 + 0.5 * tepi) + 0.04 * hujan; basah = (terang * 0.10 * (1.0 - tepi) + terang * 0.9 * kilau * q.x) * hal; ab = max(ab, kilau * q.x * hal * 0.7);
	}
	float a = clamp(F + (1.0 - F) * gelap, 0.0, 1.0); ALBEDO = (e * F + dasar * (1.0 - F) * gelap) / max(a, 0.02); ALBEDO = mix(ALBEDO, basah / max(ab, 0.02), ab * (1.0 - a)); ALPHA = a + ab * (1.0 - a); FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)));
}
