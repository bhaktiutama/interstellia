shader_type spatial;
render_mode cull_disabled;
// Benda di kulit luar, dermaga, dan kapal. UV + UV2.x = geser tetap (m), UV2.y = nomor bahan (lihat game/blender/scripts/luar/alat.py).
// INSTANCE_CUSTOM.xyz = ukuran benda / ukuran model; .w = benih. "kaku" untuk model yang tidak direntang.
#include "luar.gdshaderinc"
uniform bool kaku = false;
uniform float tukar = 420.0;       // jarak pergantian model dekat dan jauh (m)
uniform int peran = 0;             // 0 selalu, 1 dekat, 2 jauh
uniform vec3 warna = vec3(0.7);
uniform float semburan = 0.0;      // terang nosel mesin kapal
uniform vec3 semburan_w = vec3(1.5, 1.1, 2.4);
uniform bool dalam = false;        // dilihat dari kursi pilot: gelembung kaca dan isi bak kokpit tidak digambar
uniform vec3 bak_a = vec3(0.0);
uniform vec3 bak_b = vec3(0.0);
uniform vec3 gel_a = vec3(0.0);
uniform vec3 gel_b = vec3(0.0);
varying vec3 v_l;
varying vec3 v_nl;
varying flat vec3 v_w;
varying flat float v_b;
varying flat float v_i;

void vertex() {
	vec3 o = vec3(UV, UV2.x); v_i = 0.0; v_w = warna;
	if (!kaku) {
		VERTEX = o + (VERTEX - o) * INSTANCE_CUSTOM.xyz; v_i = INSTANCE_CUSTOM.w; v_w = COLOR.rgb;
		float j = distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz);
		if ((peran == 1 && j > tukar) || (peran == 2 && j <= tukar)) VERTEX = vec3(0.0);
	}
	v_l = VERTEX; v_nl = NORMAL; v_b = floor(UV2.y + 0.5);
}

void fragment() {
	if (dalam && (v_b == 15.0 || (all(greaterThan(v_l, bak_a)) && all(lessThan(v_l, bak_b))) || (all(greaterThan(v_l, gel_a)) && all(lessThan(v_l, gel_b))))) discard;
	vec3 n = normalize(v_nl) * (FRONT_FACING ? 1.0 : -1.0), an = abs(n); vec3 t, b; vec2 q;
	if (an.y >= an.x && an.y >= an.z) { q = v_l.xz; t = vec3(1.0, 0.0, 0.0); b = vec3(0.0, 0.0, 1.0); }
	else if (an.x >= an.z) { q = v_l.zy; t = vec3(0.0, 0.0, 1.0); b = vec3(0.0, 1.0, 0.0); }
	else { q = v_l.xy; t = vec3(1.0, 0.0, 0.0); b = vec3(0.0, 1.0, 0.0); }
	float px = max(fwidth(q.x), fwidth(q.y)); q += vec2(v_i * 13.7, v_i * 7.3);
	int k = int(v_b); vec3 alb = v_w; float ks = 0.55, lg = 0.0, ao = 1.0, kuat = 0.0; vec3 em = vec3(0.0);
	vec4 m = vec4(1.0, 0.5, 0.5, 0.5); vec2 uv = q / 16.0;
	if (k == 0 || k == 1 || k == 11 || k == 12 || k == 4 || k == 2) { float sk = k == 0 || k == 11 ? 1.0 : 2.0; uv *= sk; m = texture(panel_m, uv); kuat = k == 2 ? 0.35 : 1.0; }
	float noda = m.a, d = 0.6 * smoothstep(0.5, 0.95, noda);
	if (k == 0 || k == 11 || k == 12) { if (k == 11) alb = vec3(0.72, 0.73, 0.73); else if (k == 12) alb = vec3(0.33, 0.35, 0.37); alb *= (0.80 + 0.40 * m.b) * mix(1.0, 0.72, d); ks = 0.42 + 0.35 * m.g; }
	else if (k == 1) { alb = vec3(0.075, 0.08, 0.09) * (0.75 + 0.5 * m.b) + 0.03 * d; ks = 0.5 + 0.2 * m.g; lg = 0.35; }
	else if (k == 2) { alb = vec3(0.42, 0.44, 0.46) * (0.8 + 0.4 * m.b); ks = 0.30 + 0.25 * noda; lg = 0.45; }
	else if (k == 3) {                                                  // jendela: 65% menyala hangat
		float ny = step(h21(floor(v_l.zy * 0.37 + v_i * 91.0 + 3.0) * 0.41 + v_i), 0.65); alb = vec3(0.012, 0.016, 0.022); ks = 0.06; em = vec3(1.0, 0.70, 0.36) * ny * 0.9;
	}
	else if (k == 4) { alb = vec3(0.70, 0.50, 0.18); lg = 0.6; ks = 0.28; }
	else if (k == 5) { alb = vec3(0.6); em = vec3(1.0, 0.64, 0.28) * 5.0; }
	else if (k == 6) { alb = vec3(0.018, 0.019, 0.022); ks = 0.75; }
	else if (k == 7) {                                                  // panel radiator: pipa halus sejajar dan pelat putih
		float g = abs(fract(q.y / 0.24) - 0.5) * 2.0, f = clamp(1.4 - px / 0.12, 0.0, 1.0); vec2 e = abs(fract(q / vec2(4.0, 3.0)) - 0.5); float s = smoothstep(0.485, 0.495, max(e.x, e.y)) * clamp(1.4 - px / 0.05, 0.0, 1.0);
		alb = vec3(0.74, 0.75, 0.76) * (1.0 - 0.22 * f * smoothstep(0.7, 1.0, g)) * (1.0 - 0.6 * s) * (0.92 + 0.12 * h21(floor(q / vec2(4.0, 3.0)))); n = normalize(n + b * (fract(q.y / 0.24) - 0.5) * 0.7 * f); ks = 0.38;
	}
	else if (k == 8) { float g = step(fract((q.x + q.y) / 0.5), 0.5) * clamp(1.4 - px / 0.25, 0.0, 1.0); alb = mix(vec3(0.80, 0.27, 0.03), vec3(0.80, 0.27, 0.03) * 0.92, g); ks = 0.5; }
	else if (k == 9) { alb = vec3(0.12, 0.01, 0.01); em = vec3(1.0, 0.10, 0.045) * (mod(TIME + v_i * 0.13, 1.7) < 0.16 ? 14.0 : 0.25); }
	else if (k == 10) {                                                 // sel surya
		vec2 e = abs(fract(q / 0.6) - 0.5), e2 = abs(fract(q / vec2(3.0, 2.4)) - 0.5); float f = clamp(1.4 - px / 0.06, 0.0, 1.0), g = smoothstep(0.47, 0.49, max(e.x, e.y)) * f, g2 = smoothstep(0.485, 0.492, max(e2.x, e2.y)) * clamp(1.4 - px / 0.2, 0.0, 1.0);
		alb = mix(mix(vec3(0.010, 0.016, 0.050) * (0.8 + 0.5 * h21(floor(q / 0.6))), vec3(0.20, 0.21, 0.24), g * 0.6), vec3(0.45), g2); ks = 0.16; lg = 0.3;
	}
	else if (k == 13) { alb = vec3(0.7); em = vec3(1.0, 0.95, 0.88) * 9.0; }
	else if (k == 14) { alb = vec3(0.03); em = semburan_w * semburan * 4.0; }
	else if (k == 15) { alb = vec3(0.010, 0.016, 0.022); ks = 0.05; em = vec3(0.35, 0.55, 0.50) * 0.02; }          // kaca kanopi
	ao = mix(1.0, m.r, kuat);
	if (kuat > 0.0) { vec2 nn = texture(panel_n, uv).xy * 2.0 - 1.0; n = normalize(n + (t * nn.x - b * nn.y) * kuat * 0.9); }
	alb *= mix(1.0, ao, 0.55);
	ALBEDO = alb; ROUGHNESS = ks; METALLIC = lg; SPECULAR = 0.35; EMISSION = em; AO = ao; AO_LIGHT_AFFECT = 0.4;
	vec3 nw = normalize(MODEL_NORMAL_MATRIX * n); NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	IRRADIANCE = vec4(ambien_luar(nw), 1.0); vec3 V = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz; RADIANCE = vec4(pantul_luar(reflect(-V, nw)), 1.0);
	FOG = vec4(0.0);
}
