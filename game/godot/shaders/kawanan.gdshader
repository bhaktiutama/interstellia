shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
#include "stasiun.gdshaderinc"
// Kawanan cahaya (scripts/kawasan.gd _kawanan): 120 titik lampu kecil menempuh jalur lingkar yang sama dengan sedikit selisih, jadi kawanannya memuai dan merapat.
// Tiap titik berupa inti terang dengan pendar lembut dan ekor pendek searah geraknya. Menyala saat hari gelap saja; siang tidak digambar.
varying vec2 v_q; varying float v_kuat; varying vec3 v_warna;

vec3 jalur(float t, vec4 a) {
	float w = 0.34 * t + a.x * 2.2 + 0.25 * sin(t * 0.21 + a.x * 9.0); float r = 8.5 + 2.6 * sin(w * 2.0 + t * 0.13) + (a.y - 0.5) * (3.0 + 1.6 * sin(t * 0.17));
	return vec3(r * cos(w), 2.6 * sin(w * 1.5 + 0.4) + (a.z - 0.5) * (2.6 + 1.2 * sin(t * 0.23 + 1.0)) + 0.35 * sin(t * 1.1 + a.w * 20.0), r * sin(w));
}

void vertex() {
	vec4 a = INSTANCE_CUSTOM; float nyala = smoothstep(0.12, 0.6, st_malam); vec3 p = jalur(TIME, a); vec3 d = normalize(jalur(TIME + 0.05, a) - p); vec3 pd = (MODELVIEW_MATRIX * vec4(p, 1.0)).xyz; vec3 dv = (MODELVIEW_MATRIX * vec4(d, 0.0)).xyz;
	vec2 sb = length(dv.xy) > 0.05 ? normalize(dv.xy) : vec2(1.0, 0.0); float pj = 1.0 + 0.9 * length(dv.xy); float jauh = -pd.z; float s = (0.085 + 0.055 * a.w) * (1.0 + jauh * 0.010); v_q = VERTEX.xy; vec2 o = sb * VERTEX.x * s * pj + vec2(-sb.y, sb.x) * VERTEX.y * s;
	v_kuat = nyala * (0.75 + 0.25 * sin(TIME * (1.3 + a.w) + a.x * 40.0)); v_warna = mix(vec3(1.0, 0.72, 0.40), vec3(1.0, 0.90, 0.74), a.y); VERTEX = pd + vec3(o, 0.0); POSITION = nyala < 0.01 ? vec4(2.0, 2.0, 2.0, 1.0) : PROJECTION_MATRIX * vec4(VERTEX, 1.0);
}

void fragment() {
	float r = length(v_q); float inti = exp(-r * r * 34.0); float pendar = exp(-r * r * 5.5) * (1.0 - smoothstep(0.75, 1.0, r)); ALBEDO = v_warna * v_kuat * (inti * 7.0 + pendar * 0.55); FOG = vec4(0.0);
}
