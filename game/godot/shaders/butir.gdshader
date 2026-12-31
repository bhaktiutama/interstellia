shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Isi kotak biji-bijian (butir.py): karung goni pelapis kotak (UV2.x = 0) dan permukaan biji (UV2.x = 1, UV2.y = tinggi gundukan).
// INSTANCE_CUSTOM: x acak, y isi 0..1, z 1 = ada kotak lain di atasnya.
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float jenuh = 1.0;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 v_dunia; varying vec3 v_t; varying vec3 v_b; varying float v_biji; varying float v_ac; varying vec3 v_l; varying float v_isi;

void vertex() {
	v_biji = UV2.x; v_ac = INSTANCE_CUSTOM.x; v_isi = 0.026 + 0.156 * INSTANCE_CUSTOM.y;
	if (v_biji > 0.5) {
		float g = mix(0.040, 0.010, INSTANCE_CUSTOM.z) * smoothstep(0.0, 0.5, INSTANCE_CUSTOM.y);
		VERTEX.y = v_isi + UV2.y * g;
		vec2 p = VERTEX.xz / vec2(0.290, 0.190); float r = max(length(p), 0.001);
		NORMAL = normalize(vec3(p.x * g * 7.0, 1.0, p.y * g * 10.0));      // gundukan landai
		UV += vec2(v_ac * 3.7, v_ac * 7.1);
	}
	v_l = VERTEX; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_t = normalize((MODEL_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz); v_b = normalize((MODEL_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 up = atas_di(v_dunia); vec3 col; float ao; float kasar;
	if (v_biji > 0.5) {
		if (!FRONT_FACING) n = -n;
		vec2 uv = UV / 0.10; vec4 r = texture(rinci, uv); vec2 nt = r.rg * 2.0 - 1.0;
		vec2 uv2 = mat2(vec2(0.77, 0.64), vec2(-0.64, 0.77)) * UV / 0.137;      // ubin kedua yang diputar menghapus pengulangan
		float c = smoothstep(0.42, 0.58, 0.5 + 0.28 * sin(UV.x * 31.0 + 1.3) + 0.28 * sin(UV.y * 37.0 + UV.x * 13.0));
		vec4 r2 = texture(rinci, uv2); vec2 n2 = r2.rg * 2.0 - 1.0; n2 = vec2(0.77 * n2.x + 0.64 * n2.y, -0.64 * n2.x + 0.77 * n2.y);
		nt = mix(nt, n2, c); ao = mix(r.b, r2.b, c);
		n = normalize(n + (v_t * nt.x - v_b * nt.y) * 0.95);
		col = mix(texture(warna, uv).rgb, texture(warna, uv2).rgb, c) * (0.90 + 0.18 * v_ac); col = mix(vec3(dot(col, vec3(0.3, 0.6, 0.1))), col, jenuh); kasar = 0.52;
		vec2 tp = smoothstep(vec2(0.292, 0.192), vec2(0.250, 0.150), abs(v_l.xz)); ao *= mix(0.55, 1.0, tp.x * tp.y);
	} else {
		if (dot(n, normalize(CAMERA_POSITION_WORLD - v_dunia)) < 0.0) n = -n;
		// goni: anyaman benang 1,9 mm, tebal tipis tidak rata
		vec2 q = UV / 0.0019; vec2 id = floor(q); vec2 f = fract(q) - 0.5; float se = mod(id.x + id.y, 2.0);
		float lar = max(fwidth(q.x), fwidth(q.y)); float dk = 1.0 - smoothstep(0.35, 1.1, lar);
		float bx = fract(sin(dot(vec2(id.x, v_ac * 9.0), vec2(12.9898, 78.233))) * 43758.5453); float by = fract(sin(dot(vec2(id.y, v_ac * 5.0 + 3.0), vec2(39.346, 11.135))) * 24634.6345);
		float t = se > 0.5 ? 1.0 - 3.2 * f.x * f.x : 1.0 - 3.2 * f.y * f.y; float ce = max(abs(f.x), abs(f.y));
		float pola = mix(0.72, clamp(t, 0.0, 1.0) * (1.0 - 0.55 * smoothstep(0.36, 0.5, ce)), dk);
		vec2 dn = se > 0.5 ? vec2(f.x, 0.0) : vec2(0.0, f.y);
		vec3 T = normalize(cross(up, n) + 0.001); vec3 B = cross(n, T); n = normalize(n + (T * dn.x + B * dn.y) * 0.9 * dk);
		float lb = se > 0.5 ? bx : by; float noda = 0.5 + 0.5 * sin(UV.x * 23.0 + sin(UV.y * 41.0) * 1.7 + v_ac * 20.0);
		col = vec3(0.335, 0.235, 0.130) * (0.72 + 0.42 * lb) * (0.45 + 0.70 * pola) * mix(0.90, 1.06, noda); kasar = 0.93;
		float dalam = step(abs(v_l.x), 0.303) * step(abs(v_l.z), 0.203); ao = mix(0.92, clamp(0.35 + (v_l.y - v_isi) * 9.0, 0.35, 0.95), dalam);
	}
	ALBEDO = col * mix(0.42, 1.0, ao); ROUGHNESS = kasar; SPECULAR = v_biji > 0.5 ? 0.42 : 0.18;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao, 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.5) * ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}

#include "cahaya_garis.gdshaderinc"
