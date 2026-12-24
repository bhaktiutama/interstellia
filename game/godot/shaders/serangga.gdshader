shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
#include "tanaman.gdshaderinc"
// Hewan kecil di padang dan ladang di sekitar pemain: kunang-kunang malam hari, kupu-kupu dan serbuk melayang siang hari.
// INSTANCE_CUSTOM = (acak1, acak2, acak3, jenis: 0 kunang-kunang, 1 kupu-kupu, 2 serbuk). Letaknya berulang tiap KOTAK meter, jadi ikut pemain tanpa terlihat melompat.
uniform float tanah = 0.0;               // tinggi tanah di kaki pemain
uniform float ada = 1.0;                 // 0 di kota, di dalam ruangan, atau saat hujan
const float KOTAK = 26.0;
varying vec4 v_c; varying flat float v_j; varying flat vec3 v_w;

void vertex() {
	vec4 r = INSTANCE_CUSTOM; float j = r.w; float t = TIME;
	vec2 dasar = r.xy * KOTAK;
	vec2 gerak = vec2(sin(t * (0.31 + r.z * 0.2) + r.x * 40.0) + 0.5 * sin(t * 0.83 + r.y * 31.0), cos(t * (0.27 + r.x * 0.2) + r.y * 40.0) + 0.5 * cos(t * 0.71 + r.z * 29.0));
	gerak *= j < 0.5 ? 0.9 : (j < 1.5 ? 1.7 : 0.6); if (j > 1.5) gerak += vec2(0.22, 0.16) * t;
	vec2 P = mata + mod(dasar + gerak - mata, KOTAK) - KOTAK * 0.5;
	float jr = distance(P, mata); float pd = (1.0 - smoothstep(9.0, 12.5, jr)) * ada;
	float h = j < 0.5 ? 0.35 + 1.1 * r.z + 0.25 * sin(t * 0.7 + r.x * 20.0) : (j < 1.5 ? 0.45 + 0.5 * r.z + 0.20 * sin(t * 2.3 + r.y * 20.0) : 0.3 + 2.6 * fract(r.z + 0.02 * sin(t * 0.4 + r.x * 9.0)));
	float mlm = st_malam; float nyala;
	if (j < 0.5) { float f = fract(t * (0.16 + 0.07 * r.x) + r.z * 7.0); nyala = smoothstep(0.0, 0.06, f) * (1.0 - smoothstep(0.14, 0.48, f)) * smoothstep(0.45, 0.8, mlm); }
	else nyala = 1.0 - smoothstep(0.05, 0.3, mlm);
	pd *= j < 0.5 ? nyala : nyala;
	vec3 up = atas_di(titik_dunia(P, 0.0)); vec3 c = titik_dunia(P, tanah + h);
	vec3 T = vec3(up.y, -up.x, 0.0); vec3 q;
	v_j = j; v_c = vec4(VERTEX.xy, pd, nyala); v_w = vec3(1.0);
	if (pd < 0.01) { VERTEX = vec3(0.0); }
	else if (j > 0.5 && j < 1.5) {                                    // kupu-kupu: dua sayap yang mengepak, badan searah gerak
		float a = 0.25 + 1.05 * abs(sin(t * (9.0 + 4.0 * r.x) + r.y * 20.0)); float ar = atan(cos(t * 0.31 + r.x * 40.0), -sin(t * 0.27 + r.y * 40.0)) + r.z;
		vec3 mj = T * cos(ar) + vec3(0.0, 0.0, 1.0) * sin(ar); vec3 sp = cross(up, mj); float sy = VERTEX.x;
		VERTEX = c + (sp * sign(sy) * cos(a) + up * sin(a)) * abs(sy) * 0.034 + mj * VERTEX.y * 0.026;
		v_w = r.x < 0.4 ? vec3(0.90, 0.88, 0.78) : (r.x < 0.75 ? vec3(0.88, 0.36, 0.05) : vec3(0.20, 0.34, 0.78));
	} else {
		float u = j < 0.5 ? 0.030 : 0.0045 + 0.004 * r.x;
		VERTEX = c + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * u;
		v_w = j < 0.5 ? vec3(0.62, 1.0, 0.18) : vec3(1.0, 0.97, 0.88);
	}
}

void fragment() {
	vec2 p = v_c.xy; float r = length(p);
	if (v_j < 0.5) { float g = exp(-r * r * 26.0) * 5.0 + exp(-r * r * 5.0) * 0.45; ALBEDO = v_w * g; ALPHA = clamp((1.0 - smoothstep(0.6, 1.0, r)) * v_c.z * min(g, 1.0), 0.0, 1.0); }
	else if (v_j < 1.5) {
		float x = abs(p.x); float y = p.y; float s1 = length(vec2(x - 0.55, (y - 0.35) * 1.1)) - 0.45; float s2 = length(vec2(x - 0.42, (y + 0.45) * 1.1)) - 0.36; float d = min(s1, s2);
		if (d > 0.0) discard;
		vec3 c = mix(v_w, v_w * 0.12, smoothstep(-0.10, -0.03, d)); c = mix(c, vec3(0.03), 1.0 - smoothstep(0.02, 0.06, x));
		ALBEDO = c * (st_garis * 0.42 + 0.08); ALPHA = v_c.z;
	} else { ALBEDO = v_w * st_garis * 0.75; ALPHA = (1.0 - smoothstep(0.3, 1.0, r)) * 0.34 * v_c.z; }
}
