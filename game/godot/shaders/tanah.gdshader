shader_type spatial;
#include "stasiun.gdshaderinc"
// Permukaan silinder: titik diangkat dari peta tinggi 1.568 x 2.001 (4 m), warna dari peta lahan versi web (3,07 m per piksel),
// tepi jalan dari peta jalan (kontur 0,5), baris tanam dari peta ladang. petak = (s awal, za awal, lebar s, panjang za).
instance uniform vec4 petak;
uniform sampler2D tinggi : filter_nearest, repeat_enable;
uniform sampler2D lahan : source_color, filter_linear, repeat_enable;
uniform sampler2D jalan : filter_linear, repeat_enable;
uniform sampler2D ladang : filter_nearest, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia; varying vec3 v_sz;

float tinggi_di(ivec2 q) { return texelFetch(tinggi, ivec2(((q.x % 1568) + 1568) % 1568, clamp(q.y, 0, 2000)), 0).r; }

void vertex() {
	vec2 P = petak.xy + UV * petak.zw;
	ivec2 q = ivec2(round(vec2(P.x / KEL * 1568.0, P.y / 4.0)));
	float h = tinggi_di(q) - VERTEX.y;                    // VERTEX.y = rok penutup celah antar tingkat detail
	float th = P.x / R_ST; float c = cos(th); float s = sin(th);
	VERTEX = vec3((R_ST - h) * c, (R_ST - h) * s, P.y - 4000.0);
	float gs = (tinggi_di(q + ivec2(1, 0)) - tinggi_di(q - ivec2(1, 0))) / 8.014;
	float gz = (tinggi_di(q + ivec2(0, 1)) - tinggi_di(q - ivec2(0, 1))) / 8.0;
	NORMAL = normalize(vec3(-c, -s, 0.0) - gs * vec3(-s, c, 0.0) - gz * vec3(0.0, 0.0, 1.0));
	v_dunia = VERTEX; v_sz = vec3(P, h);
}

float garis(float x, float w, float fw) { return 1.0 - smoothstep(w - fw, w + fw, abs(x)); }

void fragment() {
	vec2 P = v_sz.xy;
	if (abs(bungkus(P.x) ) > KEL * 0.5 - 15.0) discard;    // jendela Skyway
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec2 uv = vec2(P.x / KEL, 1.0 - P.y / 8000.0);
	vec3 col = texture(lahan, uv).rgb;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 T = vec3(-sin(P.x / R_ST), cos(P.x / R_ST), 0.0);
	float d0 = texture(derau, P / 97.0).r; float d1 = texture(derau, P / 11.0).g; float d2 = texture(derau, P / 1.7).b;
	float dekat = 1.0 - smoothstep(60.0, 400.0, jarak);
	float mx = max(col.r, max(col.g, col.b)); float mn = min(col.r, min(col.g, col.b));
	float jenuh = (mx - mn) / max(mx, 1e-3);
	float hijau = smoothstep(0.12, 0.3, jenuh);
	float kasar = 0.95;
	bool air = v_sz.z < -3.2 || (col.b > col.r * 1.6 && col.b > col.g * 1.12);
	vec2 rm = texture(jalan, uv).rg;
	float fw = clamp(fwidth(P.x) + fwidth(P.y), 0.02, 3.0) / 3.07;
	float aspal = smoothstep(0.5 - 0.5 * fw, 0.5 + 0.5 * fw, max(rm.r, rm.g));
	if (air) {
		col = mix(vec3(0.030, 0.085, 0.085), vec3(0.012, 0.045, 0.07), smoothstep(-0.5, 1.0, d0));
		vec2 w1 = texture(derau, P / 23.0 + vec2(TIME * 0.012, 0.0)).rg - texture(derau, P / 23.0 + vec2(TIME * 0.012 + 0.01, 0.0)).rg;
		vec2 w2 = texture(derau, P / 5.3 - vec2(TIME * 0.05, TIME * 0.02)).gb - texture(derau, P / 5.3 - vec2(TIME * 0.05 + 0.02, TIME * 0.02)).gb;
		n = normalize(n + (T * (w1.x + w2.x * 0.4 * dekat) + vec3(0.0, 0.0, 1.0) * (w1.y + w2.y * 0.4 * dekat)) * 0.6);
		kasar = 0.08; SPECULAR = 0.5;
	} else {
		// ladang: arah dan jenis baris dari peta ladang
		vec3 tani = vec3(0.0);
		if (P.y > 3200.0 && P.y < 7850.0 && aspal < 0.5) {
			tani = texture(ladang, vec2(uv.x, 1.0 - (P.y - 3200.0) / 4650.0)).rgb;
			if (tani.b > 0.4) {
				float a = tani.r * 3.14159; float x = dot(P, vec2(sin(a), cos(a)));
				float jr = tani.b < 0.56 ? 1.2 : 0.76; float lj = fwidth(x);
				float brs = 0.5 + 0.5 * cos(x / jr * 6.28318);
				float pd = 1.0 - smoothstep(jr * 0.25, jr * 0.6, lj);
				vec3 tnh = vec3(0.115, 0.075, 0.045) * (0.75 + 0.6 * d1);
				col = mix(col, mix(tnh, col * 1.15, smoothstep(0.25, 0.75, brs + (d1 - 0.5) * 0.5)), pd * 0.85);
				col *= 0.9 + 0.2 * step(0.5, fract(x / 24.0));  // jejak lajur mesin
			}
		}
		col *= mix(1.0, 0.72 + 0.56 * d0, 0.55 + 0.25 * hijau);
		col *= mix(1.0, 0.6 + 0.8 * d1, (0.25 + 0.10 * hijau) * dekat);
		col *= mix(1.0, 0.55 + 0.9 * d2, (0.2 + 0.4 * hijau) * (1.0 - smoothstep(8.0, 45.0, jarak)));
		// rumput dari dekat: lebih gelap dan lebih hijau dari warna peta, dengan rumpun dan helai
		if (hijau > 0.3) { float r3 = texture(derau, P / 0.45).b; float rp = 1.0 - smoothstep(4.0, 30.0, jarak); col = mix(col, col * vec3(0.52, 0.66, 0.36) * (0.86 + 0.28 * d1) * mix(1.0, 0.45 + 1.1 * r3, rp), hijau * (1.0 - 0.75 * smoothstep(100.0, 900.0, jarak))); }
		if (hijau > 0.3 && tani.b < 0.2 && v_sz.z > -0.4) col *= mix(0.60, 1.0, smoothstep(30.0, 78.0, jarak));   // tanah di sela helai rumput (tumbuhan.gd)
		if (hijau > 0.3 && tani.b < 0.4) col = mix(col, col * vec3(1.12, 0.97, 0.7), smoothstep(0.45, 0.8, d0) * 0.6);
		// jalan: aspal, garis tengah putus-putus, garis tepi
		vec3 asp = vec3(0.075, 0.078, 0.083) * (0.75 + 0.35 * d0 + 0.3 * d2 * dekat);
		if (aspal > 0.0) {
			float k = round(P.x / ART); float ds = P.x - k * ART; float kz = round(P.y / 250.0); float dz = P.y - kz * 250.0;
			float bl = mod(k, 26.0) == 0.0 ? 20.0 : 12.0;
			float simpang = max(step(abs(ds), bl + 2.0) * step(abs(dz), 14.0), 0.0);
			float fx = max(fwidth(P.x), 0.015); float fz = max(fwidth(P.y), 0.015);
			float mk = 0.0;
			if (rm.r > 0.5) {
				if (abs(ds) < bl) { mk = bl < 15.0 ? garis(ds, 0.08, fx) * step(0.5, fract(P.y / 12.0)) : 0.0; mk = max(mk, garis(abs(ds) - bl + 0.7, 0.07, fx)); }
				else if (kz <= 10.0) { mk = garis(dz, 0.08, fz) * step(0.5, fract(P.x / 12.0)); mk = max(mk, garis(abs(dz) - 11.3, 0.07, fz)); }
			}
			mk *= (1.0 - simpang) * (1.0 - smoothstep(150.0, 600.0, jarak)) * (0.6 + 0.4 * d1);
			asp = mix(asp, vec3(0.62, 0.62, 0.58), mk * 0.85);
			col = mix(col, asp, aspal); kasar = mix(kasar, 0.75, aspal);
		}
		// kerb di tepi jalan
		float tepi = smoothstep(0.30, 0.42, max(rm.r, rm.g)) * (1.0 - aspal) * step(P.y, 2700.0);
		col = mix(col, vec3(0.42, 0.42, 0.40) * (0.8 + 0.4 * d1), tepi * 0.8 * (1.0 - smoothstep(200.0, 700.0, jarak)));
		// tebing sungai
		
		col = mix(col, vec3(0.20, 0.185, 0.16) * (0.6 + 0.8 * d1), smoothstep(0.2, 1.2, -v_sz.z));
	}
	ALBEDO = col; ROUGHNESS = kasar;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec3 up = atas_di(v_dunia);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n), 1.0);
	vec3 Rr = reflect(normalize(v_dunia - CAMERA_POSITION_WORLD), n);
	float gl = max(dot(normalize(vec3(Rr.xy, 0.0) + 1e-5), up), 0.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) + (air ? st_garis * (6.0 * pow(gl, 900.0) + 0.25 * pow(gl, 40.0)) : vec3(0.0)), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
