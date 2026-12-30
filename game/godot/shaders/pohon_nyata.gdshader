shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "daun.gdshaderinc"
// Pohon berdaun satu per satu (assets/pohon). tingkat 0: ranting berdaun ukuran asli di dekat kamera (MultiMesh per sel tajuk),
// 1: pohon dengan kartu ranting, 2: pohon dengan kartu dahan. Kartu dipanggang dari ranting yang sama, jadi pergantiannya di tempat yang sama.
// CUSTOM0 = pangkal ranting (ruang pohon) dan 1 daun / 0 kayu. UV2 = (keterbukaan, fase). COLOR = (lapis kulit, lentur, mulus, 1).
uniform int tingkat = 1;
uniform sampler2D daun : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D daun_r : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray kulit : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray kulit_r : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 pudar = vec4(-2.0, -1.0, 1000.0, 1001.0);   // masuk dan keluar menurut jarak pohon
uniform vec2 ganti = vec2(4.2, 5.2);                     // jarak ranting tempat daun satu per satu bertukar dengan kartu
uniform vec3 mata;                                       // letak kamera
uniform vec3 bawah = vec3(1.35, 1.25, 1.9);              // warna muka bawah daun terhadap muka atas
uniform vec3 kayu : source_color = vec3(0.4, 0.33, 0.27);
uniform float kilap = 0.45;
uniform float tinggi = 10.0;
uniform float panjang = 0.35;
uniform vec3 hijau_tua = vec3(0.060, 0.104, 0.032);
uniform vec3 hijau_muda = vec3(0.105, 0.158, 0.040);
uniform vec4 dalam = vec4(0.0);                          // warna musim helai di dalam tajuk dan kuatnya
uniform vec4 sifat = vec4(0.105, 0.30, 1.0, 1.0);        // terang rata-rata gambar helai, renggang tajuk, tembus cahaya, 1 daun lebar / 0 jarum
uniform vec2 titik_helai = vec2(45.0, 25.0);             // lebar satu helai di gambar kartu ranting dan kartu dahan (titik gambar)
uniform float garis = 0.0;                               // 1 = pohon yang hanya menjatuhkan bayangan: memanjang searah sumbu, karena cahayanya garis 8 km, bukan titik
uniform float mekar = 0.0;                               // 1 = pohon berbunga
instance uniform vec4 pohon = vec4(0.0);                 // tingkat 0: akar pohon dan skalanya
instance uniform vec4 musim4 = vec4(0.0);
varying vec3 v_dunia; varying flat vec4 v_musim; varying vec2 v_ao; varying float v_jenis; varying flat vec4 v_ac; varying vec2 v_kulit; varying vec4 v_letak; varying float v_umur; varying vec3 v_penuh; varying flat vec2 v_pd;

void vertex() {
	vec3 akar; vec3 pv; float sk; float jr; float lentur; v_jenis = CUSTOM0.w; float goyangdaun = CUSTOM0.w;
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	if (tingkat == 0) {
		akar = pohon.xyz; sk = pohon.w; pv = MODEL_MATRIX[3].xyz; v_musim = musim4;
		float y = clamp(dot(pv - akar, atas_di(akar)) / (sk * tinggi), 0.0, 1.0);
		lentur = min(1.0, 0.25 + 0.75 * pow(y, 1.4)) * (0.6 + 0.4 * clamp(VERTEX.y / panjang, 0.0, 1.0)); goyangdaun *= 1.0 + 1.6 * COLOR.b;
		v_ao = vec2(INSTANCE_CUSTOM.w, fract(UV2.y + INSTANCE_CUSTOM.x * 7.0)); v_ac = vec4(fract(INSTANCE_CUSTOM.xy * 31.7), 0.0, 1.0);
	} else {
		akar = MODEL_MATRIX[3].xyz; sk = length(MODEL_MATRIX[1].xyz); pv = (MODEL_MATRIX * vec4(CUSTOM0.xyz, 1.0)).xyz; v_musim = INSTANCE_CUSTOM;
		lentur = COLOR.g; v_ao = vec2(UV2.x, UV2.y); v_ac = vec4(fract(UV2.y * 13.7), fract(UV2.y * 5.3), 0.0, 1.0); v_kulit = vec2(floor(COLOR.r * 255.0 / 8.0 + 0.5), COLOR.b);
	}
	jr = distance(akar, mata);
	float dr = distance(pv, mata);
	// v_ac.z = tampak ranting (0..1)
	v_ac.w = tingkat == 0 ? 1.0 - smoothstep(ganti.x, ganti.y, dr) : 1.0;
	v_ac.z = (tingkat == 1 && CUSTOM0.w > 0.5) ? smoothstep(ganti.x, ganti.y, dr) : 1.0;
	float msk = smoothstep(pudar.x, pudar.y, jr); float kel = 1.0 - smoothstep(pudar.z, pudar.w, jr);
	v_pd = tingkat == 0 ? vec2(1.0) : vec2(msk, kel);
	vec3 up = atas_di(akar); vec3 T = vec3(up.y, -up.x, 0.0);
	vec3 lokal = tingkat == 0 ? (w.xyz - akar) / sk : VERTEX;
	vec3 a = goyang(akar, lokal * 0.6, lentur * sk, v_ao.y, goyangdaun);
	w.xyz += T * a.x + up * a.y + vec3(0.0, 0.0, 1.0) * a.z;
	if (v_ac.z <= 0.0 || v_ac.w <= 0.0) w.xyz = pv;
	{ vec3 q = (pv - akar) / sk; float h = dot(q, up); vec2 m = vec2(dot(q, T), q.z);      // letak ranting di tajuk: tinggi, ragam dahan, jauh dari batang
		v_letak = vec4(clamp(h / tinggi, 0.0, 1.0), 0.5 + 0.28 * sin(m.x * 1.7 + h * 1.1 + akar.x) + 0.22 * sin(m.y * 2.3 - h * 0.7 + akar.z * 1.3), clamp(length(m) / (tinggi * 0.22), 0.0, 1.0), fract(sin(dot(akar.xz, vec2(12.9898, 78.233))) * 43758.5453)); }
	if (garis > 0.5) {                                        // penumbra garis cahaya: setengah lebar 0,75 x tinggi penghalang searah sumbu, tetap tajam ke arah keliling
		float h = max(dot(w.xyz - akar, up), 0.0); float ac = fract(v_ao.y * 57.31 + v_ac.x * 3.7) + fract(v_ao.y * 91.7 + v_ac.y * 5.3) - 1.0;
		w.z += 0.75 * h * ac * v_jenis;
	}
	v_dunia = w.xyz;
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

float kisi(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }

void fragment() {
	float ig = kisi(FRAGCOORD.xy);
	if ((v_pd.y < 0.995 && v_pd.y <= ig) || (v_pd.x < 0.995 && v_pd.x <= 1.0 - ig)) discard;
	if (v_ac.w < 0.995 && v_ac.w <= ig) discard;
	if (v_ac.z < 0.995 && v_ac.z <= 1.0 - ig) discard;
	vec3 up = atas_di(v_dunia); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 px = dFdx(v_dunia); vec3 py = dFdy(v_dunia); vec2 ux = dFdx(UV); vec2 uy = dFdy(UV);
	float det = ux.x * uy.y - ux.y * uy.x; float sg = det < 0.0 ? -1.0 : 1.0;
	vec3 Tu = normalize((px * uy.y - py * ux.y) * sg + vec3(1e-7)); vec3 Bv = normalize((px * uy.x - py * ux.x) * sg + vec3(1e-7));   // Bv = -dP/dv: ke atas gambar
	vec3 col; float ao = v_ao.x; if (tingkat > 0 && v_jenis > 0.5) ao = mix(ao, ao * ao, 0.45) * 1.05; float tembus = 0.0;      // dalam dan bawah tajuk lebih gelap, dahan yang menonjol tetap terang
	if (v_jenis > 0.5) {
		vec4 c = texture(daun, UV); vec4 m = texture(daun_r, UV);
		float ld = textureQueryLod(daun, UV).x;
		// Selama satu helai masih lebih besar dari beberapa titik layar, gambarnya sendiri yang bercerita. Begitu lebih kecil, tiap petak seukuran helai jadi helai acak: bukan gumpalan rata, bukan pula bintik sehalus piksel.
		vec2 acd = vec2(0.5); float jh_ = 0.0;
		if (tingkat > 0) {
			float lh = log2(tingkat == 1 ? titik_helai.x : titik_helai.y); jh_ = clamp((ld - lh + 1.8) * 0.8, 0.0, 1.0);
			vec2 kt = floor(UV * vec2(textureSize(daun, 0)) / exp2(max(floor(ld + 0.35), floor(lh - 0.4)))) + floor(v_ao.y * 97.0);
			acd = fract(sin(vec2(dot(kt, vec2(12.9898, 78.233)), dot(kt, vec2(39.346, 11.135)))) * vec2(43758.5453, 24634.6345));
			float isi = 1.0 + (tingkat == 2 ? 0.30 : 0.16) * max(ld - 0.5, 0.0) * (1.0 - jh_);
			if (c.a * isi * (1.0 - sifat.y * jh_ * smoothstep(0.55, 1.0, acd.y)) < mix(0.45, 0.20 + 0.58 * acd.x, jh_)) discard;
		} else if (c.a < 0.45) discard;
		vec3 g = normalize(cross(Tu, Bv)); if (tingkat == 0) g = n;                            // helai: normal jalanya sendiri (muka atas)
		vec2 nt = m.rg * 2.0 - 1.0;
		vec3 nd = normalize(Tu * nt.x + Bv * nt.y + g * sqrt(max(1.0 - dot(nt, nt), 0.05)));
		float blk = dot(g, V) < 0.0 ? 1.0 : 0.0;                              // muka bawah daun terlihat
		// tiap helai punya nomor acak: di kartu tersimpan di saluran biru (0,3..1, kayu 0), di helai sungguhan dari fasenya
		float hijau = smoothstep(0.02, 0.10, m.b); float id = tingkat == 0 ? v_ao.y : clamp((m.b - 0.30) / 0.70, 0.0, 1.0); tembus = tingkat == 0 ? m.b : hijau * (0.42 + 0.30 * fract(id * 7.3));
		id = mix(id, acd.y, jh_ * 0.75);
		float jh = tingkat == 0 ? 0.0 : smoothstep(9.0, 40.0, length(CAMERA_POSITION_WORLD - v_dunia)); float id2 = fract(id * 13.7 + v_ac.x);
		tembus *= sifat.z; float bintik = mix(1.0, 0.72 + 0.56 * acd.x, jh_ * 0.8);
		float um = umur_daun(v_musim.a, v_letak.x, v_letak.y, v_letak.z, id, v_letak.w); vec3 penuh = penuh_daun(v_musim.rgb, dalam, v_letak.x, v_letak.y, v_letak.z, id2);
		if (mekar > 0.5) {                                                                              // mahkota bunga: putih merah muda di gambar, tiap kuntum sedikit lain
			col = c.rgb * mix(vec3(1.0), v_musim.rgb * 1.25, 0.45 * step(0.01, v_musim.r)) * (0.84 + 0.30 * id2) * bintik; col = mix(col, vec3(dot(col, vec3(0.3, 0.6, 0.1))), 0.10 + 0.16 * v_ac.y); um = 0.0;
		} else {
			float lm = clamp(dot(c.rgb, vec3(0.3, 0.6, 0.1)) / sifat.x, 0.45, 1.75);                   // urat, bercak, dan lipatan dari gambar helai
			float urat = tingkat == 0 ? 1.0 - smoothstep(0.25, 0.75, m.b) : 0.0;                       // hijau bertahan paling lama di sepanjang tulang daun
			vec3 w = pantul_daun(um - 0.10 * urat, hijau_tua, hijau_muda, penuh) * mix(1.0, lm, 0.75) * (0.86 + 0.28 * id2) * bintik;
			w = mix(w, vec3(dot(w, vec3(0.3, 0.6, 0.1))), 0.02 + 0.07 * v_ac.y);                       // debu dan lilin tipis
			if (blk > 0.5) w = w * mix(bawah, vec3(1.08, 1.06, 1.45), smoothstep(0.3, 0.6, um)) + 0.008;      // muka bawah lebih pucat dan buram
			col = mix(c.rgb, w, hijau);
		}
		v_umur = um; v_penuh = penuh;
		if (dot(nd, V) < 0.0) nd = -nd;
		if (tingkat > 0) { vec3 nb = dot(n, V) < 0.0 ? -n * 0.25 : n; nd = normalize(nd * mix(0.46, 0.28, jh) + nb * mix(0.72, 0.90, jh)); }
		if (jh_ > 0.0) nd = normalize(nd + (vec3(acd, fract(acd.x * 7.7 + acd.y)) - 0.5) * 0.65 * jh_);      // arah tiap helai acak, jadi terangnya beragam seperti tajuk asli
		n = nd; ao *= mix(0.55, 1.0, m.a);
		ROUGHNESS = mix(kilap + 0.04, 0.80, blk) + 0.18 * smoothstep(0.5, 0.9, um) + 0.05 * min(ld, 4.0); SPECULAR = mix(0.42, 0.22, jh) * mix(1.0, 0.4, mekar);
	} else if (tingkat == 0) {
		col = kayu; ROUGHNESS = 0.7; SPECULAR = 0.3;
	} else {
		vec3 q = vec3(UV, v_kulit.x); vec4 c = texture(kulit, q); vec4 r = texture(kulit_r, q); vec2 nt = r.rg * 2.0 - 1.0;
		// cabang muda lebih mulus daripada batang tua
		nt *= mix(1.0, 0.45, v_kulit.y); col = c.rgb * mix(vec3(1.0), vec3(1.05, 1.0, 0.92), v_kulit.y);
		n = normalize(n + (Tu * nt.x + Bv * nt.y) * 1.25); ROUGHNESS = r.a; SPECULAR = 0.3; ao *= mix(0.65, 1.0, smoothstep(0.05, 0.5, r.b));
	}
	col = mix(col, vec3(dot(col, vec3(0.3, 0.6, 0.1))) * vec3(1.06, 1.02, 0.80), 0.42 * st_malam);      // di bawah lampu malam mata melihat daun lebih kusam
	ALBEDO = col; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec3 cr = cahaya_rata(v_dunia, n);
	if (v_jenis > 0.5) cr = cr * 0.92 + cahaya_rata(v_dunia, -n) * tembus * 0.85 * (mekar > 0.5 ? vec3(0.95, 0.80, 0.84) : tembus_daun(v_umur, v_penuh));
	IRRADIANCE = vec4(cr * ao, 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao * (v_jenis > 0.5 ? 0.35 : 0.8), 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
	AO = 1.0; BACKLIGHT = vec3(tembus);
}

// Muka daun yang menghadap garis cahaya memantulkan, muka sebaliknya bersinar tembus (hijau kekuningan, tulang daun gelap).
void light() {
	float tb = v_jenis > 0.5 ? BACKLIGHT.g : 0.0; float bk = clamp(v_ao.x, 0.0, 1.0); if (tingkat > 0 && v_jenis > 0.5) bk = min(mix(bk, bk * bk, 0.45) * 1.05, 1.0);
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); float d = dot(NORMAL, L);
		float at = mix(ATTENUATION, 1.0, 0.12) * (0.4 + 0.6 * bk);
		if (v_jenis > 0.5) {                                      // helai: gelap di bayang, muka yang membelakangi cahaya menyala dari dalam, kilap lilin tipis di muka atas
			at = max(ATTENUATION, 0.08 + 0.30 * bk) * (0.50 + 0.50 * bk);
			vec3 lw = mekar > 0.5 ? vec3(1.0, 0.86, 0.90) : mix(vec3(0.88, 1.0, 0.70), tembus_daun(v_umur, v_penuh), sifat.w);
			DIFFUSE_LIGHT += st_garis * at * (0.92 * max(d, 0.0) + 0.05 + max(-d * 0.95 + 0.10, 0.0) * tb * 1.65 * lw);
			DIFFUSE_LIGHT += st_garis * (0.21 - 0.15 * bk) * (0.65 - 0.35 * d) * mix(0.85, tb, sifat.w) * lw;      // cahaya yang sudah menembus helai di atasnya: bagian dalam tajuk ikut menyala, bukan cokelat gelap
		} else DIFFUSE_LIGHT += st_garis * at * max(0.25 + 0.75 * d, 0.05);
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.02); float nh = max(dot(NORMAL, H), 0.0); float q = nh * nh * (a * a - 1.0) + 1.0;
		SPECULAR_LIGHT += st_garis * min(a * a / (3.14159 * q * q) * 0.25, 5.0) * 0.04 * max(d, 0.0) * at;
	} else {
		float d = dot(NORMAL, LIGHT); DIFFUSE_LIGHT += (max(d, 0.0) * 0.85 + 0.15 + max(-d, 0.0) * tb * mix(vec3(1.1, 1.25, 0.3), vec3(0.9), mekar)) * ATTENUATION * LIGHT_COLOR / 3.14159;
	}
}
