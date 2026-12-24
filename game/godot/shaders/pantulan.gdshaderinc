// Pantulan daratan stasiun: sinar pantul dipotongkan ke silinder radius 1 km, lalu diambil warnanya dari peta lahan.
global uniform sampler2D st_lahan : source_color, filter_linear_mipmap, repeat_enable;
vec3 pantulan(vec3 p, vec3 r, float kasar) {
	float a = max(dot(r.xy, r.xy), 1e-5); float b = dot(p.xy, r.xy); float c = dot(p.xy, p.xy) - R_ST * R_ST;
	float t = (-b + sqrt(max(b * b - a * c, 0.0))) / a;
	float tz = (sign(r.z) * 4000.0 - p.z) / (abs(r.z) > 1e-4 ? r.z : 1e-4);
	vec3 terang = st_garis + st_ambien;
	vec3 q = p + r * min(t, tz);
	vec3 w;
	if (tz < t) {                                          // end cap: gelap dengan cincin lampu
		float rr = length(q.xy); w = st_kabut * 0.25 + vec3(1.0, 0.7, 0.36) * st_cap * 1.5 * exp(-pow(abs(rr - 700.0) / (20.0 + 200.0 * kasar), 2.0));
	} else {
		w = textureLod(st_lahan, vec2(atan(q.y, q.x) * R_ST / KEL, 1.0 - (q.z + 4000.0) / 8000.0), 1.0 + kasar * 7.0).rgb * terang * 0.9;
	}
	w = mix(w, st_kabut, kabut_di(min(t, tz)));
	// garis cahaya di sumbu
	vec2 n2 = normalize(r.xy); float d = abs(p.x * n2.y - p.y * n2.x) * (dot(p.xy, r.xy) < 0.0 ? 1.0 : 0.0) + (dot(p.xy, r.xy) < 0.0 ? 0.0 : 1e4);
	float lb = 6.0 + 260.0 * kasar * kasar;
	return w + st_garis * min(30.0 / lb * 6.0, 14.0) * exp(-d * d / (lb * lb));
}


// Cermin datar kaca yang dilihat berhadapan (cermin_kaca.gd): p di bidang kaca, goyang = kemiringan lembar kaca, w = pantulan hitungan.
global uniform sampler2D st_cermin : filter_linear, repeat_disable;
global uniform float st_cermin_k; global uniform vec4 st_cermin_c; global uniform vec4 st_cermin_n; global uniform vec4 st_cermin_x; global uniform vec4 st_cermin_y;
vec3 cermin_kaca(vec3 p, vec3 N, vec3 mata, vec3 goyang, vec3 w) {
	if (st_cermin_k < 0.002 || abs(dot(p, st_cermin_n.xyz) - st_cermin_n.w) > 0.9 || dot(N, st_cermin_n.xyz) < 0.95 || dot(mata, st_cermin_n.xyz) < st_cermin_n.w) return w;
	float d = distance(p, mata); float jk = clamp(9.0 * st_cermin_c.w + 8.0, 16.0, 60.0); if (d > jk) return w;
	vec3 q = p - st_cermin_c.xyz; q *= st_cermin_c.w / max(dot(q, st_cermin_n.xyz), 0.05); q += goyang * 14.0 * st_cermin_c.w / (st_cermin_c.w + 14.0);
	vec2 uv = vec2(dot(q, st_cermin_x.xyz) - st_cermin_x.w + 0.5, 0.5 - dot(q, st_cermin_y.xyz) + st_cermin_y.w);
	vec2 t = min(uv, 1.0 - uv); float m = min(t.x, t.y); if (m <= 0.0) return w;
	vec2 tx = 0.75 / vec2(textureSize(st_cermin, 0));      // empat titik berputar: tepi benda di pantulan halus walau gambarnya kecil
	vec4 c = 0.25 * (textureLod(st_cermin, uv + tx * vec2(0.4, 1.0), 0.0) + textureLod(st_cermin, uv + tx * vec2(-1.0, 0.4), 0.0) + textureLod(st_cermin, uv + tx * vec2(-0.4, -1.0), 0.0) + textureLod(st_cermin, uv + tx * vec2(1.0, -0.4), 0.0));
	return mix(w, min(c.rgb, vec3(16.0)), clamp(c.a, 0.0, 1.0) * smoothstep(0.0, 0.02, m) * (1.0 - smoothstep(jk * 0.72, jk, d)) * st_cermin_k);
}
