shader_type spatial;
render_mode unshaded, cull_back;
#include "gedung_isi.gdshaderinc"
uniform vec3 kaki_langit = vec3(0.6, 0.66, 0.7);
void vertex() {
	v_lampu = CUSTOM0.rgb * CUSTOM0.rgb * 4.0; v_k = CUSTOM1;
	vec2 sl; vec3 gg; VERTEX = tata_letak(VERTEX, CUSTOM1, INSTANCE_CUSTOM, sl, gg); v_sel = sl; v_g = gg; v_sk = INSTANCE_CUSTOM.xy; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 dx = dFdx(v_g); vec3 dy = dFdy(v_g); vec3 n = normalize(cross(dx, dy)); vec3 V = normalize((transpose(mat3(MODEL_MATRIX)) * (CAMERA_POSITION_WORLD - v_dunia)) * vec3(1.0, 1.0, -1.0)); if (dot(n, V) < 0.0) n = -n;
	vec3 siang = (st_garis * 0.55 + st_ambien) * 0.6; float terang = mix(0.62, 0.92, st_malam); vec3 tx = texture(lembar, UV).rgb;
	float ny = v_k.g; vec3 hr = siang_di(v_g, n, siang);
	vec3 c = tx * v_lampu * (ny > 0.02 ? vec3(1.0) : vec3(terang) + hr * 1.15 / max(warna_lampu, vec3(0.3)));
	float gl = v_k.r;
	if (gl > 0.02) {                                                // lantai dan daun meja mengilap memantulkan lampu plafon dan kaca muka gedung
		vec3 r = reflect(-V, n); float F = 0.045 + 0.955 * pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 5.0); vec3 pn = vec3(0.0);
		if (r.y > 0.02) {
			float t = (tinggi + tambah - v_g.y) / r.y; vec2 h = v_sel + r.xz * t; vec2 sel = 6.0 * v_sk; h.x += sel.x * 0.5; vec2 f = fract(h / sel) * sel; f.x -= sel.x * 0.5; vec2 p = vec2(abs(f.x) - 1.5 * v_sk.x, abs(f.y - 3.0 * v_sk.y) - 1.5 * v_sk.y);
			float bl = 0.05 + 0.035 * t + length(fwidth(h)) * 0.5; vec2 m = smoothstep(lampu + bl, lampu - bl, abs(p)); pn += warna_lampu * 3.0 * m.x * m.y * min(1.0, 2.0 * lampu.y / bl) * terang + warna_lampu * 0.16 * terang;
		}
		vec2 rx = abs(r.xz) + 1e-4; float tx_ = ((r.x > 0.0 ? ukuran.x - v_g.x : ukuran.x + v_g.x)) / rx.x; float tz = (r.z > 0.0 ? ukuran.y - v_g.z : v_g.z) / rx.y; bool sx = tx_ < tz; float t2 = min(tx_, tz); float y2 = v_g.y + r.y * t2;
		float bk = sx ? (r.x > 0.0 ? terbuka.w : terbuka.z) : (r.z > 0.0 ? terbuka.y : terbuka.x); float b2 = 0.06 + 0.05 * t2; float kc = bk * smoothstep(jendela.x - b2, jendela.x + b2, y2) * (1.0 - smoothstep(jendela.y - b2, jendela.y + b2, y2));
		vec3 luar = mix(siang * 0.9, st_kabut, 0.35); pn = mix(pn, luar, kc);
		c += pn * F * gl * smoothstep(0.0, 0.1, r.y + 0.3);
	}
	c *= 1.0 + 1.1 / (1.0 + 45.0 * dot(c, vec3(0.3, 0.55, 0.15)));
	ALBEDO = c; FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
