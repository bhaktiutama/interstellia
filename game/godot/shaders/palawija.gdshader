shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "tanaman.gdshaderinc"
// Gandum (0), kedelai (1), sorgum (2): letak dan jenisnya dari peta ladang versi web (kanal B = jenis, kanal G = fase petak).
// Gandum mengikuti siklus tanam 96 jam: hijau, menguning, masak, lalu tunggul. kartu = petak bergambar samping dan atas untuk jauh.
uniform int jenis = 0;
uniform bool kartu = false;
uniform float tinggi_t = 0.95;
global uniform float st_siklus;
uniform vec4 panen_a[4];                  // petak yang sedang dipanen: s0, s1, za0, za1
uniform vec4 panen_b[4];                  // lajur mesin, jarak di lajur, arah, 1 = lintasan balik (mesin_ladang.gd)
uniform sampler2D gambar : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gambar_n : filter_linear_mipmap, repeat_enable;
varying vec3 v_warna; varying float v_t; varying float v_tembus; varying float v_pudar; varying flat vec2 v_id; varying float v_bag; varying flat vec3 v_tahap; varying vec2 v_g;
const float KODE[3] = float[3](0.627, 0.690, 0.878);

void vertex() {
	vec2 id = pusat + INSTANCE_CUSTOM.xy;
	float h1 = acak(id); float h2 = acak(id + vec2(71.0, 13.0)); float h3 = acak(id + vec2(5.0, 97.0));
	vec2 P = kartu ? vec2(id.x * sel.x, (id.y + acak(vec2(id.x, 7.0))) * sel.y) : jenis == 0 ? (id + 0.5 + (vec2(h1, h2) - 0.5) * vec2(0.55, 0.9)) * sel : vec2(id.x * sel.x + (h1 - 0.5) * 0.06, (id.y + 0.5 + (h2 - 0.5) * 0.35) * sel.y);
	float d = distance(P, mata);
	float k = smoothstep(pudar.x, pudar.y, d) * (1.0 - smoothstep(pudar.z, pudar.w, d));
	P.x = mod(P.x, KEL);
	vec4 kd = kode_ladang(P); float ada = 1.0 - step(0.03, abs(kd.b - KODE[jenis]));
	if (kartu) ada *= 1.0 - step(0.03, abs(kode_ladang(P + vec2(0.0, 1.0)).b - KODE[jenis]));
	ada *= step(0.4, jarak_kosong(P)); vec3 sb = kartu ? vec3(0.0, 0.0, 1.0) : sibak(P); ada *= sb.z;
	v_dunia = vec3(0.0);
	if (k < 0.02 || ada < 0.5 || (!kartu && k < h3 * 0.98)) { VERTEX = vec3(0.0); }
	else {
		float bag = kartu ? 9.0 : floor(UV2.y + 0.5);
		float ph = kd.a > 0.5 ? 0.80 * kd.g : fract(st_siklus + kd.g); float masak = smoothstep(0.45, 0.72, ph); float tunggul = step(0.82, ph);
		if (jenis == 0 && tunggul < 0.5) for (int i = 0; i < 4; i++) {          // bekas potongan di belakang mesin panen
			vec4 q = panen_a[i]; if (P.x < q.x || P.x > q.y || P.y < q.z || P.y > q.w) continue;
			vec4 b = panen_b[i]; float l = floor((P.y - q.z) / 8.0); float u = b.z > 0.0 ? P.x - q.x - 6.0 : q.y - 6.0 - P.x;
			bool sudah = l < b.x || (l == b.x && u < b.y + 4.3); if (b.w > 0.5) sudah = l > b.x || (l == b.x && u > b.y - 4.3); if (sudah) tunggul = 1.0;
		}
		float tb = tunggul > 0.5 ? 0.14 : ph < 0.82 ? mix(0.3, 1.0, clamp(ph / 0.45, 0.0, 1.0)) : 0.14;
		float bulir = smoothstep(0.30, 0.45, ph) * (1.0 - tunggul);
		if (jenis != 0) { tb = tumbuh_lahan(kd); masak = jenis == 2 ? 0.0 : smoothstep(0.75, 1.0, kd.g) * (kd.a > 0.5 ? 0.9 : 0.55); tunggul = 0.0; bulir = 1.0; }
		vec3 pv = VERTEX; float a = kartu ? 0.0 : h3 * 6.2832; if (!kartu && jenis > 0) a = (h3 - 0.5) * 1.0 + (h1 > 0.5 ? 0.0 : 3.14159);
		float c = cos(a); float s = sin(a); mat2 m = mat2(vec2(c, s), vec2(-s, c));
		float H = tinggi_t * (0.88 + 0.16 * h2) * (0.90 + 0.18 * textureLod(derau, P / 70.0, 0.0).r);
		vec2 xz; float y; float t = clamp(pv.y, 0.0, 1.05);
		if (kartu) { xz = vec2(pv.x + (h2 - 0.5) * 0.06, pv.z * sel.y + sel.y * 0.5); if (jenis == 0) xz.x += (h1 - 0.5) * 0.15; y = pv.y * tinggi_t * 1.04 * tb * (0.94 + 0.12 * h2); }
		else {
			if (tunggul > 0.5) { y = min(pv.y, 0.16) * tinggi_t; if (bag > 0.5) pv = vec3(0.0); if (pv.y > 0.16) pv.xz *= 0.0; }
			else y = pv.y * H * tb;
			if (bag > 1.5 && bulir < 0.5) y = min(y, H * tb * 0.80);
			xz = m * pv.xz * (jenis == 0 ? 1.0 : H); NORMAL.xz = m * NORMAL.xz;
		}
		vec2 wd = normalize(vec2(0.8, 0.6));
		float gu = textureLod(derau, P / 80.0 - wd * TIME * 0.03, 0.0).r;
		float am = jenis == 0 ? 0.24 : jenis == 1 ? 0.06 : 0.13;
		float gy = (smoothstep(0.30, 0.80, gu) * am + am * 0.18 * sin(TIME * (jenis == 0 ? 2.3 : 1.9) + 6.28 * h1 + dot(wd, P) * 1.3)) * t * t * tb;
		xz += wd * gy; y -= gy * gy * 0.6;
		if (!kartu && jenis > 0 && bag == 1.0) y += 0.006 * sin(TIME * 5.0 + h1 * 20.0 + pv.x * 60.0) * smoothstep(0.3, 0.8, gu);
		vec2 dp = P - mata; float dl = length(dp); if (!kartu && dl < 0.8) xz += dp / max(dl, 0.05) * (1.0 - dl / 0.8) * 0.40 * min(t * 1.5, 1.0);
		xz += sb.xy * t; vec3 o = titik_dunia(P, tinggi_halus(P)); vec3 up = atas_di(o); vec3 T = vec3(up.y, -up.x, 0.0);
		VERTEX = o + T * xz.x + vec3(0.0, 0.0, 1.0) * xz.y + up * (y - 0.02);
		NORMAL = normalize(T * NORMAL.x + vec3(0.0, 0.0, 1.0) * NORMAL.z + up * (NORMAL.y + 0.30));
		// warna: gandum muda hijau, masak kuning jerami; kedelai menguning di sebagian petak
		vec3 hj = bag == 2.0 || bag == 3.0 ? vec3(0.20, 0.30, 0.08) : vec3(0.085, 0.19, 0.040);
		vec3 w = kartu ? vec3(1.0) : COLOR.rgb;
		if (jenis == 0) w *= kartu ? vec3(1.0) : vec3(0.93, 0.94, 1.10);
		if (jenis == 0 && !kartu) w = tunggul > 0.5 ? vec3(0.50, 0.38, 0.19) : mix(hj * (0.8 + 0.5 * h1), w, masak);
		if (jenis == 1 && !kartu && bag == 1.0) w = mix(w, vec3(0.42, 0.36, 0.06) * (0.7 + 0.6 * h2), masak * step(0.35, h1));
		v_warna = w * (0.86 + 0.26 * h2) * mix(vec3(1.0), vec3(1.10, 1.02, 0.80), textureLod(derau, P / 45.0, 0.0).g * 0.6);
		v_tahap = vec3(masak, tunggul, tb);
		v_t = kartu ? (pv.x == 0.0 && UV.y < 0.5 ? 1.0 - UV.y * 2.0 : 0.80) : t; v_tembus = kartu ? 0.5 : UV2.x; v_pudar = k; v_id = id; v_bag = bag; v_g = UV;
	}
	v_dunia = VERTEX;
}

void fragment() {
	vec3 col = v_warna; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 up = atas_di(v_dunia); float kasar = 0.62; float sp = 0.30;
	if (kartu) {
		if (v_tahap.y > 0.5 && v_g.y > 0.5) discard;
		vec2 uv = vec2(v_g.x + floor(acak(v_id) * 8.0) * 0.125, v_g.y); vec4 g = texture(gambar, uv); if (jenis == 0) g.rgb *= vec3(0.93, 0.94, 1.10); vec4 m = texture(gambar_n, uv);
		float ig = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		if (g.a < 0.42 || v_pudar < ig) discard;
		vec3 q = m.rgb * 2.0 - 1.0; vec3 T = vec3(up.y, -up.x, 0.0);
		n = normalize(vec3(0.0, 0.0, 1.0) * q.z + T * q.x + up * (abs(q.y) + 0.45));
		vec3 w = g.rgb; if (jenis == 0) { float l = dot(w, vec3(0.4, 0.5, 0.1)); w = v_tahap.y > 0.5 ? vec3(0.50, 0.38, 0.19) * l * 2.2 : mix(mix(vec3(0.075, 0.17, 0.035), vec3(0.15, 0.24, 0.06), m.a) * (0.35 + l * 1.3), w, v_tahap.x); }
		if (jenis == 1) w = mix(w, vec3(0.42, 0.36, 0.06) * (0.6 + 0.8 * acak(floor(uv * vec2(180.0, 90.0)))), v_tahap.x * 0.7);
		col *= w;
	} else {
		if (v_bag == 1.0) {                                    // tulang daun: menyirip di kedelai, sejajar di gandum dan sorgum
			float x = v_g.x * 2.0 - 1.0; float hl = 1.0 - smoothstep(0.02, 0.10, abs(x)); float jr;
			if (jenis == 1) { float u = v_g.y * 7.0 - abs(x) * 1.6; jr = 1.0 - smoothstep(0.03, 0.16, abs(fract(u) - 0.5) * 1.0 / max(fwidth(u) * 0.5 + 1.0, 1.0)); jr *= smoothstep(1.0, 0.4, abs(x)); }
			else { float u = x * (jenis == 0 ? 7.0 : 14.0); float fw = fwidth(u); jr = (0.5 + 0.5 * cos(u * 6.2832)) * (1.0 - smoothstep(0.3, 0.8, fw)); }
			col *= 1.0 + 0.40 * hl + 0.16 * jr; float bt = textureLod(derau, v_g * vec2(0.9, 2.3) + v_id * 0.137, 0.0).r; col *= 0.82 + 0.36 * bt;
			if (jenis != 0) { float tep = smoothstep(0.80, 1.0, max(v_g.y, abs(x))); col = mix(col, vec3(0.30, 0.22, 0.07), tep * step(0.62, bt) * 0.7); }
			kasar = jenis == 1 ? 0.52 : 0.46; sp = 0.40;
		} else if (v_bag >= 2.0) { kasar = 0.72; col *= 0.80 + 0.35 * v_g.y; }
	}
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); if (dot(n, V) < 0.0 && !kartu) n = reflect(n, V);
	float ao = mix(jenis == 1 ? 0.18 : 0.26, 1.0, pow(clamp(v_t, 0.0, 1.0), jenis == 1 ? 1.1 : 0.75));
	float tb = v_tembus * pow(clamp(1.0 - abs(dot(n, up)), 0.0, 1.0), 1.5) * 0.7;
	if (jenis == 2) { float mr = smoothstep(1.3, 2.0, col.r / max(col.g, 0.001)); col = mix(col, vec3(dot(col, vec3(0.35))) * vec3(1.25, 0.62, 0.36), mr); }   // malai cokelat karat
	ALBEDO = clamp(col * ao * 1.30 * (1.0 + tb * vec3(0.9, 1.0, 0.4)), 0.0, 0.85); ROUGHNESS = kasar; SPECULAR = sp;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); float d = dot(NORMAL, L);
		float at = max(ATTENUATION, 0.62 * clamp(v_t, 0.0, 1.0));
		DIFFUSE_LIGHT += st_garis * max(0.58 + 0.42 * d, 0.12) * at;
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.01); float nh = max(dot(NORMAL, H), 0.0); float q = nh * nh * (a * a - 1.0) + 1.0;
		SPECULAR_LIGHT += st_garis * min(a * a / (3.14159 * q * q) * 0.25, 6.0) * 0.04 * max(d, 0.0) * ATTENUATION;
	} else {
		DIFFUSE_LIGHT += (0.35 + 0.65 * clamp(dot(NORMAL, LIGHT), 0.0, 1.0)) * ATTENUATION * LIGHT_COLOR / 3.14159;
	}
}
