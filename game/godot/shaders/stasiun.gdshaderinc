// Cahaya bersama stasiun silinder. Sumber: garis cahaya di sumbu (searah "atas" di tiap titik), pantulan daratan seberang,
// dua cincin lampu end cap (jari-jari 700 m), sinar Matahari lewat end cap, lampu jalan, dan kabut kuadrat.
// Rumus dan angka sama dengan versi web (docs/app/inventaris/copper1.md bagian 2, copper2.md 2.3).
global uniform vec3 st_garis;      // warna x kuat garis cahaya
global uniform vec3 st_ambien;     // pantulan daratan seberang
global uniform vec3 st_kabut;      // warna kabut (linear)
global uniform float st_kabut_k;   // kerapatan kabut
global uniform float st_cap;       // kuat cincin lampu end cap
global uniform float st_malam;     // 0 siang, 1 malam
global uniform vec3 st_surya;      // arah Matahari di kerangka stasiun
global uniform vec3 st_seberang;   // warna rata-rata daratan seberang (untuk pantulan)
global uniform vec2 st_pemain;     // s, za pemain

const float R_ST = 1000.0;
const float KEL = 6283.185307;
const float ART = 241.660973;

vec3 atas_di(vec3 p) { return vec3(-p.xy / max(length(p.xy), 0.01), 0.0); }
// Dipanggil di akhir vertex() bahan yang tersebar di seluruh stasiun. Cahaya datang dari sumbu, jadi di peta bayangan (proyeksi sejajar) benda di sisi
// seberang silinder dan di sumbu berada "di atas" pemain dan menjatuhkan kotak gelap yang ikut bergerak. Titik itu didorong ke bawah lantai pemain.
vec3 bayang_jauh(vec3 v, vec3 dunia, mat4 model, mat4 kam, mat4 proyeksi) {
	if (proyeksi[3][3] < 0.5) return v;
	vec3 l = kam[2].xyz; if (dot(atas_di(dunia), l) > 0.5 && length(dunia.xy) > 500.0) return v;
	return (inverse(model) * vec4(dunia - l * 6000.0, 1.0)).xyz;
}
float bungkus(float d) { return mod(d + KEL * 0.5, KEL) - KEL * 0.5; }

// Kolam lampu jalan: analitik dari aturan letak tiang (45 m, 13,5 m dari as; boulevard 21,5 m).
float kolam_lampu(vec2 P) {
	float pool = 0.0;
	float k = round(P.x / ART); float ks = mod(k, 26.0);
	if (ks != 13.0 && P.y > 110.0 && P.y < 2640.0) {
		float dS = P.x - k * ART; float off = ks == 0.0 ? 21.5 : 13.5; float lbr = ks == 0.0 ? 230.0 : 135.0;      // tiang boulevard lebih tinggi, kolamnya lebih lebar
		for (int i = 0; i < 2; i++) {
			float sg = i == 0 ? 1.0 : -1.0; float ph = i == 0 ? 0.0 : 22.5;
			float d = dS - sg * off; float zl = 150.0 + ph + round((P.y - 150.0 - ph) / 45.0) * 45.0;
			if (abs(zl - round(zl / 250.0) * 250.0) >= 16.0 && zl >= 150.0 && zl < 2600.0) { float jl2 = -(d * d + (P.y - zl) * (P.y - zl)); pool += exp(jl2 / lbr); }
		}
	}
	float kz = round(P.y / 250.0);
	if (kz >= 1.0 && kz <= 10.0 && kz != 4.0 && kz != 8.0) {
		float dZ = P.y - kz * 250.0;
		for (int i = 0; i < 2; i++) {
			float sg = i == 0 ? 1.0 : -1.0; float ph = i == 0 ? 0.0 : 22.5;
			float d = dZ - sg * 13.5; float sl = ph + round((P.x - ph) / 45.0) * 45.0;
			if (abs(sl - round(sl / ART) * ART) >= 16.0 && abs(sl - KEL * 0.5) >= 40.0) { float jl2 = -(d * d + (P.x - sl) * (P.x - sl)); pool += exp(jl2 / 135.0); }
		}
	}
	float km = round(P.y / 1000.0);
	if (km >= 1.0 && km <= 7.0) {
		float d = P.y - km * 1000.0 - 9.0; float sl = round(P.x / 40.0) * 40.0;
		pool += 0.8 * exp(-(d * d + (P.x - sl) * (P.x - sl)) / 81.0);
	}
	return pool;
}

// Cahaya tanpa bayangan (masuk IRRADIANCE): ambien, cincin end cap, sinar Matahari lewat end cap, lampu jalan.
vec3 cahaya_rata(vec3 p, vec3 n) {
	vec3 up = atas_di(p); float d = dot(n, up);
	vec3 c = st_ambien * (0.7 + 0.3 * d) + st_garis * vec3(0.26, 0.24, 0.19) * (0.5 - 0.5 * d) * (1.0 - smoothstep(20.0, 160.0, R_ST - length(p.xy)) * 0.6);      // cahaya yang dipantulkan tanah ke dinding dan sisi bawah
	float r = max(length(p.xy), 0.01);
	for (int i = 0; i < 2; i++) {
		float zc = i == 0 ? -4000.0 : 4000.0;
		vec3 v = vec3(p.xy / r * 700.0, zc) - p; float q = length(v);
		c += vec3(1.0, 0.7, 0.36) * st_cap / (1.0 + (q / 2200.0) * (q / 2200.0)) * max(dot(n, v / q), 0.0);
	}
	float t = (4000.0 - p.z) / max(st_surya.z, 0.05);
	c += vec3(1.0, 0.96, 0.9) * 0.12 * (1.0 - smoothstep(950.0, 1000.0, length(p.xy + st_surya.xy * t))) * max(dot(n, st_surya), 0.0);
	if (st_malam > 0.01) {
		vec2 P = vec2(mod(atan(p.y, p.x) * R_ST, KEL), p.z + 4000.0);
		c += vec3(1.0, 0.72, 0.42) * 1.5 * st_malam * kolam_lampu(P) * (0.45 + 0.55 * max(d, 0.0)) * (1.0 - smoothstep(6.0, 18.0, R_ST - r));
		c += vec3(1.0, 0.76, 0.50) * 0.075 * st_malam * (1.0 - smoothstep(2350.0, 2750.0, P.y)) * smoothstep(40.0, 160.0, P.y) * exp(-max(R_ST - r, 0.0) / 26.0) * (0.65 - 0.35 * d);      // sisa cahaya kota: etalase, jendela, dan lampu jalan yang saling memantul
	}
	return c;
}
// Terang garis cahaya 8 km di sumbu menurut arah muka: d = searah atas, z = searah sumbu. Garisnya memanjang searah sumbu, jadi dinding yang menghadap sumbu
// menerima sepertiga terang lantai, sedangkan dinding yang menghadap keliling hampir hanya cahaya pantulan. Beda itu yang memberi bentuk pada gedung.
float garis_di(float d, float z) { return d > 0.0 ? 0.25 + 0.75 * d + 0.25 * abs(z) * (1.0 - d) : (0.25 + 0.25 * abs(z)) * (1.0 + d); }
float kabut_di(float jarak) { float q = jarak * st_kabut_k; return 1.0 - exp(-q * q); }
