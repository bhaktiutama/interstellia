shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#define TANPA_V_DUNIA
#include "tanaman.gdshaderinc"
#include "daun_jagung.gdshaderinc"
// Jagung ladang di dekat pemain dengan model rinci (tahap berbunga). Letak sama dengan jagung.gdshader: baris 0,76 m, tanaman tiap 0,25 m.
uniform float ragam = 0.0;                 // 0 atau 1: dua model berselang-seling supaya baris tidak seragam

void vertex() {
	vec2 id = pusat + INSTANCE_CUSTOM.xy;
	float h1 = acak(id); float h2 = acak(id + vec2(71.0, 13.0)); float h3 = acak(id + vec2(5.0, 97.0));
	vec2 P = vec2(id.x * 0.76 + (h1 - 0.5) * 0.08, (id.y + 0.5) * 0.25 + (h2 - 0.5) * 0.10);
	float d = distance(P, mata);
	float k = smoothstep(pudar.x, pudar.y, d) * (1.0 - smoothstep(pudar.z, pudar.w, d));
	P.x = mod(P.x, KEL);
	vec4 kd = kode_ladang(P); float ada = 1.0 - step(0.035, abs(kd.b - 0.784)); ada *= step(0.4, jarak_kosong(P)); vec3 sb = sibak(P); ada *= sb.z;
	bool masuk = k > (pudar.x < d && d < pudar.y ? 1.0 - h3 : h3) * 0.98 + 0.01;
	if (ada < 0.5 || !masuk || abs(step(0.5, acak(id + vec2(3.0, 3.0))) - ragam) > 0.5) { VERTEX = vec3(0.0); v_dunia = vec3(0.0); }
	else {
		float h = tinggi_halus(P); float sk = (2.2 + 0.45 * h3) * (0.88 + 0.22 * textureLod(derau, P / 90.0, 0.0).r) / 2.42 * tumbuh_lahan(kd);
		float a = (h3 - 0.5) * 1.2 + (h1 > 0.5 ? 3.14159 : 0.0); float c = cos(a); float s = sin(a); mat2 m = mat2(vec2(c, s), vec2(-s, c));
		vec2 xz = m * VERTEX.xz * sk; float y = VERTEX.y * sk; vec3 nm = NORMAL; nm.xz = m * nm.xz;
		float t = clamp(y / 2.4, 0.0, 1.0); vec2 wd = vec2(0.8, 0.6); float gu = textureLod(derau, P / 80.0 - wd * TIME * 0.03, 0.0).r;
		float gy = (smoothstep(0.3, 0.8, gu) * 0.20 + 0.035 * sin(TIME * 1.9 + 6.28 * h1 + P.y * 0.6)) * t * t;
		float gt = (0.016 + 0.03 * gu) * UV2.x * sin(TIME * (2.6 + UV2.y * 1.8) + UV2.y * 40.0 + h2 * 9.0);
		xz += wd * gy + vec2(0.5, 0.35) * gt; y += gt;
		vec2 dp = P - mata; float dl = length(dp); if (dl < 0.8) xz += dp / max(dl, 0.05) * (1.0 - dl / 0.8) * 0.45 * min(t * 1.5, 1.0);
		xz += sb.xy * t;
		vec3 o = titik_dunia(P, h); vec3 up = atas_di(o); vec3 T = vec3(up.y, -up.x, 0.0);
		VERTEX = o + T * xz.x + vec3(0.0, 0.0, 1.0) * xz.y + up * (y - 0.01);
		NORMAL = normalize(T * nm.x + vec3(0.0, 0.0, 1.0) * nm.z + up * nm.y);
		v_rona = (0.86 + 0.26 * h2) * mix(vec3(1.0), vec3(1.10, 1.02, 0.82), textureLod(derau, P / 45.0, 0.0).g * 0.6);
		v_ao = COLOR.r * mix(0.72, 1.0, t); v_organ = COLOR.b; v_dunia = VERTEX;
	}
}

void fragment() {
	if (texture(warna, UV).a < 0.42) discard;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia);
	vec3 col; float ks; float tb; daun_jagung(UV, v_rona, 0.0, n, V, FRONT_FACING, col, ks, tb);
	v_tembus = tb;
	ALBEDO = clamp(col * mix(0.72, 1.0, v_ao), 0.0, 0.85); ROUGHNESS = clamp(ks, 0.1, 1.0); SPECULAR = 0.4;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * v_ao + st_garis * vec3(0.10, 0.12, 0.03) * tb * v_ao, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35) * v_ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
