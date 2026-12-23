shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
#include "stasiun.gdshaderinc"
#include "pantulan.gdshaderinc"
// Kaca trem, bus, kereta, dan kapsul: berwarna tipis, memantulkan stasiun dari luar dan nyaris bening dari dalam.
uniform float dalam = 0.0;
uniform float bening = 0.0;                // aula stasiun dan tabung: pantulan lemah supaya langit tetap terlihat
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia;
void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float c = clamp(abs(dot(n, V)), 0.0, 1.0); float F = 0.05 + 0.95 * pow(1.0 - c, 5.0); F *= mix(!FRONT_FACING && dalam > 0.5 ? 0.25 : 1.0, 0.16, bening);
	vec3 up = atas_di(v_dunia); vec3 r = reflect(-V, n); vec3 terang = st_garis + st_ambien; vec3 e = min(pantulan(v_dunia, r, 0.02), vec3(2.5)); float u = dot(r, up); float gd = texture(derau, vec2(atan(r.z, length(r.xy)) * 0.9 + v_dunia.z * 0.004, 0.31)).r;
	e = mix(e, vec3(0.24, 0.20, 0.17) * (st_garis * 0.55 + st_ambien) * (0.5 + 0.7 * gd), (1.0 - smoothstep(0.30 + 0.30 * gd, 0.36 + 0.30 * gd, u)) * smoothstep(-0.02, 0.03, u) * 0.75); e = mix(e, vec3(0.10) * terang * 0.6, 1.0 - smoothstep(-0.08, 0.0, u));
	bool balik = !FRONT_FACING; float gelap = balik ? 0.04 : 0.16; if (balik) e *= dalam > 0.5 ? 0.12 : 0.25; if (dalam > 0.5) gelap = 0.03;
	float a = clamp(F + (1.0 - F) * gelap, 0.0, 1.0); ALBEDO = (e * F + vec3(0.004, 0.006, 0.0055) * terang * (1.0 - F) * gelap) / max(a, 0.02); ALPHA = a; FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)));
}
