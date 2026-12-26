shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "tanaman.gdshaderinc"
uniform sampler2D baseball : source_color, filter_linear_mipmap, repeat_disable;     // denah lapangan baseball 150 x 180 m di (4364,9, 1535)
global uniform sampler2D st_isian : filter_nearest;
#include "halaman.gdshaderinc"
global uniform sampler2D st_lahan : source_color, filter_linear_mipmap, repeat_enable;
// Rumput helai demi helai: pendek di halaman dan taman, tinggi di bukit. Mesh: tinggi 1, jari-jari 1; COLOR = (acak, kering, 0, tinggi).
varying vec3 v_warna; varying float v_t; varying float v_ao;

void vertex() {
	vec2 id = pusat + INSTANCE_CUSTOM.xy;
	float h1 = acak(id); float h2 = acak(id + vec2(71.0, 13.0)); float h3 = acak(id + vec2(5.0, 97.0));
	vec2 P = (id + vec2(h1, h2)) * sel;
	float d = distance(P, mata);
	float k = smoothstep(pudar.x, pudar.y, d) * (1.0 - smoothstep(pudar.z, pudar.w, d));
	if (k < 0.03) { VERTEX = vec3(0.0); }                        // di luar jarak lapisnya: 20 lebih pembacaan peta di bawah dilewati
	else {
	P.x = mod(P.x, KEL);
	vec2 uv = vec2(P.x / KEL, 1.0 - P.y / 8000.0);
	vec3 lahan = textureLod(st_lahan, uv, 0.0).rgb;
	vec2 ub = (P - vec2(4364.8975, 1535.0)) / vec2(150.0, 180.0); bool main_bola = ub.x > 0.0 && ub.x < 1.0 && ub.y > 0.0 && ub.y < 1.0; if (main_bola) { lahan = textureLod(baseball, ub, 0.0).rgb; }
	float mx = max(lahan.r, max(lahan.g, lahan.b)); float mn = min(lahan.r, min(lahan.g, lahan.b));
	float veg = smoothstep(0.15, 0.3, (mx - mn) / max(mx, 1e-3)) * max(step(lahan.r, 1.06 * lahan.g), 0.8 * step(lahan.r, 1.36 * lahan.g) * step(lahan.b, 0.34 * lahan.g)) * (1.0 - smoothstep(0.7, 0.9, lahan.b / max(lahan.g, 1e-3)));
	vec2 jl = textureLod(st_jalan, uv, 0.0).rg; veg *= 1.0 - smoothstep(0.22, 0.34, max(jl.r, jl.g));
	{ float pd = jalur_d(P); if (pd < 1.1) { veg *= smoothstep(0.15, 1.1, pd + (textureLod(derau, P / 2.1, 0.0).g - 0.5) * 0.6); } { float tt = trotoar_tepi(P); if (tt < 0.02 && trotoar_d(P) >= 0.0) veg = 0.0; } }
	if (abs(P.x - 3163.2) < 4.2 && (abs(P.y - 405.0) < 3.6 || abs(P.y - 3905.0) < 3.6 || abs(P.y - 7655.0) < 3.6)) veg = 0.0;      // kaki lift Ekspres Skyway: tidak ada rumput yang menembus lantai kabin
	if (di_halaman(P)) { vec2 hl = textureLod(st_halaman, uv_halaman(P), 0.0).rg; if (max(hl.r, hl.g) > 0.35) veg = 0.0; }
	if (texelFetch(st_isian, ivec2(P), 0).r > 0.0) veg = 0.0;                  // alas taman, parkir, dan kebun (isian_kota.gd)
	// jalan tanah ladang: rumput pendek di punggung tengah dan di tepinya yang tidak rata
	float kt = round(P.x / ART); float dt = abs(P.x - kt * ART); float pendek = 1.0;
	if (P.y > 3200.0 && P.y < 7850.0 && !(P.y > 6400.0 && P.y < 6900.0) && mod(kt, 2.0) < 0.5 && mod(kt, 26.0) > 0.5 && dt < 3.6) {
		float g = textureLod(derau, P / 6.5, 0.0).g; float r = acak(id + vec2(31.0, 7.0));
		float tengah = (1.0 - smoothstep(0.12, 0.46, dt)) * smoothstep(0.36, 0.62, g);
		float pinggir = smoothstep(2.35, 3.05, dt - (g - 0.5) * 1.3);
		veg = step(r, max(tengah * 0.75, pinggir)); pendek = mix(0.5, 1.0, smoothstep(2.4, 3.6, dt));
		lahan = mix(vec3(0.24, 0.30, 0.10), lahan, smoothstep(3.0, 3.6, dt) * step(lahan.r, 1.02 * lahan.g));
	}
	veg *= step(kode_ladang(P).b, 0.2) * step(16.5, KEL * 0.5 - abs(bungkus(P.x)));
	float jk = jarak_kosong(P); veg *= step(0.02, jk);
	if (main_bola) pendek = 0.70;
	float kcs = floor(P.y / 1000.0 + 0.5); if (kcs >= 1.0 && kcs <= 7.0 && abs(P.y - kcs * 1000.0) < 10.5) veg = 0.0;      // cincin struktur
	float h = tinggi_halus(P) + (main_bola ? 0.032 : 0.0); veg *= step(-0.4, h);
	float kering = step(1.06 * lahan.g, lahan.r); lahan = mix(lahan, mix(vec3(0.30, 0.27, 0.13), vec3(0.24, 0.27, 0.10), smoothstep(0.4, 0.7, textureLod(derau, P / 9.0, 0.0).b)), kering * 0.85);
	if (abs(bungkus(P.x - 2658.2)) < 234.0 && abs(P.y - 4600.0) < 340.0) { float gr = textureLod(derau, P / 9.0, 0.0).b; veg *= step(acak(id + vec2(17.0, 53.0)), 0.04 + 0.60 * smoothstep(0.55, 0.75, gr)); pendek = 0.8; lahan = mix(lahan, vec3(0.20, 0.34, 0.09), 0.5); }   // di bawah tajuk rumput hanya tumbuh berkelompok
	k *= step(0.5, veg);
	if (k < 0.03) { VERTEX = vec3(0.0); }
	else {
		float t = COLOR.a;
		float g0 = textureLod(derau, P / 31.0, 0.0).r; float g1 = textureLod(derau, P / 6.5, 0.0).g;
		float padang = max(smoothstep(0.8, 2.5, h), 0.5 * kering);
		float tepi = 1.0 - smoothstep(0.05, 0.55, min(jk, max(trotoar_tepi(P), 0.0)));             // tidak terpotong di kaki dinding dan pagar
		float tg = mix(0.070 + 0.060 * smoothstep(0.35, 0.75, g1) + 0.035 * g0 + 0.10 * tepi, 0.34 + 0.34 * g0, padang) * (0.7 + 0.6 * h3) * pendek * mix(0.35, 1.0, k);
		float lb = mix(0.155, 0.22, padang) * (0.85 + 0.35 * h1) * sqrt(sel.x / 0.22);
		float c = cos(h3 * 40.0); float s = sin(h3 * 40.0);
		vec3 q = VERTEX; vec2 xz = q.xz * lb;
		xz = mat2(vec2(c, s), vec2(-s, c)) * xz;
		// angin: gelombang lebar berjalan, ditambah getar kecil
		vec2 wd = normalize(vec2(0.8, 0.6));
		float gu = textureLod(derau, P / 60.0 - wd * TIME * 0.035, 0.0).r;
		float gy = (smoothstep(0.35, 0.8, gu) * 0.55 + 0.10 * sin(TIME * 2.6 + dot(P, vec2(1.9, 1.3)) + COLOR.r * 6.0)) * t * t * tg * mix(0.5, 0.9, padang);
		vec2 dp = P - mata; float dl = length(dp); vec2 dorong = dl < 0.9 ? dp / max(dl, 0.05) * (1.0 - dl / 0.9) * 0.6 * t * max(tg, 0.08) : vec2(0.0);
		vec2 ofs = xz + wd * gy + dorong;
		vec2 Q = P + ofs;
		vec3 up = atas_di(titik_dunia(P, h)); vec3 T = vec3(up.y, -up.x, 0.0);
		VERTEX = titik_dunia(P, h) + T * ofs.x + vec3(0.0, 0.0, 1.0) * ofs.y + up * (q.y * tg - 0.01);
		vec3 nm = NORMAL; nm.xz = mat2(vec2(c, s), vec2(-s, c)) * nm.xz;
		NORMAL = normalize(up * 1.5 + (T * nm.x + vec3(0.0, 0.0, 1.0) * nm.z + up * nm.y) * 0.75);
		if (main_bola) lahan = mix(lahan, vec3(dot(lahan, vec3(0.3, 0.6, 0.1))) * vec3(0.95, 1.12, 0.42), 0.45);
		vec3 dasar = lahan * vec3(0.50, 0.63, 0.30);
		vec3 ujung = mix(lahan * vec3(0.84, 1.08, 0.50), lahan * vec3(1.06, 1.16, 0.60), smoothstep(0.35, 0.8, g0) * 0.7 + 0.3 * h2);
		ujung = mix(ujung, lahan * vec3(1.9, 1.45, 0.95), max(COLOR.g * 0.45 * (1.0 - 0.85 * smoothstep(3.0, 14.0, d)), padang * 0.35 * h2));
		v_warna = mix(dasar, ujung, smoothstep(0.0, 0.9, t)) * (0.82 + 0.36 * COLOR.r);
		v_warna = mix(v_warna, lahan * vec3(0.60, 0.74, 0.34), 0.75 * smoothstep(6.0, 26.0, d) * (1.0 - padang));      // dari jauh helai menyatu dengan tanahnya, bukan bintik terang
		v_warna = mix(v_warna, lahan * vec3(0.70, 0.80, 0.42), 0.30 * (1.0 - padang)); v_warna = mix(v_warna, vec3(dot(v_warna, vec3(0.3, 0.6, 0.1))) * vec3(1.02, 1.05, 0.72), 0.24);      // hijau rumput asli lebih kusam dan tidak sekontras itu dengan tanahnya
		v_warna *= mix(vec3(1.0), mix(vec3(0.46, 0.62, 0.38), vec3(0.86, 0.84, 0.62), smoothstep(0.25, 0.75, g0 * 0.6 + g1 * 0.5)) * (0.78 + 0.44 * h2), padang);      // padang: rumpun hijau tua dan jerami bergantian, tidak satu warna
		if (main_bola) v_warna = mix(v_warna, lahan * vec3(0.86, 0.98, 0.56), 0.45);      // rumput potong: helainya hampir sewarna hamparannya
		v_t = t; v_ao = mix(main_bola ? 0.70 : 0.50, 1.0, smoothstep(0.0, 0.7, t));
	}
	}
	v_dunia = VERTEX;
}

void fragment() {
	ALBEDO = clamp(v_warna * v_ao, 0.0, 0.8); ROUGHNESS = 0.62; SPECULAR = 0.25;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 up = atas_di(v_dunia); if (dot(n, up) < 0.0) { n = -n; NORMAL = -NORMAL; }
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * v_ao, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * v_ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}

#include "cahaya_garis.gdshaderinc"
