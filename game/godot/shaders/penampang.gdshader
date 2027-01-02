shader_type spatial;
render_mode cull_disabled;
// Penampang lambung setebal 80 m: tanah 5 m, tiga dek utilitas 17,66 m, perisai 18 m, kulit 4 m. Ruang dek digambar dengan
// kedalaman (sinar pandang diteruskan ke lantai, langit-langit, sekat, dan dinding belakang), bukan gambar datar.
#include "luar.gdshaderinc"
uniform bool cincin = false;       // true cincin end cap, false dinding lubang Skyway
uniform vec2 ruang = vec2(0.0);    // rentang u yang diisi aula sungguhan (dek_skyway.gd): kiri tiga dek, kanan dek terbawah
global uniform vec3 st_garis;
varying vec3 v_p;
varying vec3 v_n;
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
void vertex() { v_p = VERTEX; v_n = NORMAL; }

void fragment() {
	float r = length(v_p.xy), d = r - 1000.0, u = cincin ? atan(v_p.y, v_p.x) * r : v_p.z; vec3 rad = vec3(v_p.xy / r, 0.0);
	vec3 n = normalize(v_n), V = normalize(CAMERA_POSITION_WORLD - v_p); if (dot(n, V) < 0.0) n = -n;
	vec3 U = cincin ? vec3(-rad.y, rad.x, 0.0) : vec3(0.0, 0.0, 1.0), D = normalize(rad - n * dot(rad, n));
	vec3 rd = vec3(dot(-V, U), dot(-V, D), dot(-V, -n)); rd.z = max(rd.z, 0.02);
	float px = max(length(vec2(dFdx(u), dFdy(u))), 1e-3); if (px > 500.0) px = 1.0;
	vec3 alb = vec3(0.1), em = vec3(0.0); float ks = 0.85; vec2 nn = vec2(0.0);
	vec4 m = texture(panel_m, vec2(u, d) / 16.0); vec2 tn = texture(panel_n, vec2(u, d) / 16.0).xy * 2.0 - 1.0;
	if (d < 5.0) { float g = vn(vec2(u, d)); alb = mix(vec3(0.20, 0.13, 0.08), vec3(0.34, 0.27, 0.20), g) * mix(0.6, 1.0, smoothstep(0.0, 0.8, d)); if (d > 4.2) alb = vec3(0.10); }
	else if (d > 76.0) { alb = vec3(0.10, 0.105, 0.115) * (0.8 + 0.4 * m.b); nn = tn; ks = 0.5; }
	else if (d > 58.0) {                                                // perisai: bata regolit 6 x 3 m, selang-seling
		float br = floor(d / 3.0); vec2 c = vec2(u / 6.0 + 0.5 * mod(br, 2.0), d / 3.0), f = abs(fract(c) - 0.5) * vec2(6.0, 3.0); float ln = max(smoothstep(2.88, 2.95, f.x), smoothstep(1.38, 1.45, f.y)) * clamp(1.5 - px / 0.3, 0.0, 1.0);
		alb = vec3(0.23, 0.24, 0.25) * (0.85 + 0.3 * h21(floor(c))) * (1.0 - 0.6 * ln) * (0.8 + 0.4 * m.b); nn = tn * 0.6;
	} else {
		float dk = floor((d - 5.0) / 17.66), fl = d - 5.0 - dk * 17.66;
		if (!cincin && u > ruang.x && u < ruang.y && fl >= 2.0 && (v_p.y > 0.0 || dk > 1.5)) discard;
		if (fl < 2.0) { alb = vec3(0.26, 0.27, 0.29) * (0.8 + 0.4 * m.b); nn = tn; float g = abs(fract(u / 4.5) - 0.5); alb *= 1.0 - 0.6 * smoothstep(0.47, 0.485, g); em = vec3(1.0, 0.75, 0.45) * step(1.75, fl) * step(fract(u / 9.0), 0.35) * 1.2; }
		else {                                                          // ruang dek 9 x 15,66 x 11 m
			float lb = 9.0, tg = 15.66, dl = dk > 1.5 ? 16.0 : 11.0; vec2 c = vec2(floor(u / lb), dk); float h = h21(c * 0.73 + (cincin ? 4.0 : 0.0));
			vec3 o = vec3(u - c.x * lb, fl - 2.0, 0.0), id = 1.0 / max(abs(rd), vec3(1e-3)) * sign(rd + 1e-6);
			float tx = ((rd.x > 0.0 ? lb : 0.0) - o.x) * id.x, ty = ((rd.y > 0.0 ? tg : 0.0) - o.y) * id.y, tz = dl * id.z, t = min(min(tx, ty), tz); vec3 h3 = o + rd * t;
			float ny = step(0.30, h); vec3 lw = mix(vec3(1.0, 0.76, 0.48), vec3(0.72, 0.86, 1.0), step(0.80, h)) * ny; vec3 w;
			if (t == tz) {                                              // dinding belakang: panel, pintu, layar, pipa
				vec4 mm = texture(panel_m, h3.xy / 7.0 + h * 3.0); w = mix(vec3(0.42, 0.43, 0.44), vec3(0.30, 0.33, 0.36), step(0.5, h21(c + 2.0))) * (0.7 + 0.6 * mm.b) * mm.r;
				float pp = step(0.72, fract(h3.x / 1.5 + h)) * step(1.5, dk); w = mix(w, vec3(0.45, 0.30, 0.16), pp * 0.8);
				vec2 pt = abs(h3.xy - vec2(4.5, tg - 2.0)); if (max(pt.x / 1.1, pt.y / 2.0) < 1.0) w = vec3(0.12, 0.10, 0.08);
			} else if (t == ty) { w = rd.y > 0.0 ? vec3(0.16, 0.17, 0.18) : vec3(0.30); if (rd.y < 0.0) { float s = step(abs(h3.x - 4.5), 1.6) * step(abs(h3.z - 3.0), 0.35) + step(abs(h3.x - 4.5), 1.6) * step(abs(h3.z - 7.5), 0.35); em += lw * s * 3.5; } }   // "bawah" ada di sisi jauh dari sumbu
			else w = vec3(0.34, 0.35, 0.36) * (0.8 + 0.3 * step(0.5, fract(h3.y / 5.0)));
			float mz = abs(h3.y - tg * 0.52); w = mix(w, vec3(0.08), step(mz, 0.18) * step(t, tz + 1.0) * step(0.4, h21(c + 5.0)));    // lantai antara
			em += w * lw * (0.32 + 0.4 * exp(-h3.y * 0.12)) * (0.6 + 0.4 * h21(c + 3.0)) + w * 0.012;
			alb = vec3(0.01); ks = 0.12; float bk = max(max(step(o.x, 0.25), step(lb - 0.25, o.x)), max(step(o.y, 0.3), step(tg - 0.3, o.y))); alb = mix(alb, vec3(0.15), bk); em *= 1.0 - bk; ks = mix(ks, 0.6, bk);
		}
	}
	vec3 nw = normalize(n + (U * nn.x - D * nn.y) * 0.8); alb *= mix(1.0, m.r, 0.4);
	ALBEDO = alb; ROUGHNESS = ks; SPECULAR = 0.5; EMISSION = em; NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	vec3 tumpah = cincin ? st_garis * 0.02 : st_garis * mix(0.34, 0.09, clamp(d / 80.0, 0.0, 1.0)) + vec3(0.018, 0.019, 0.021);   // cahaya stasiun yang turun lewat kaca Skyway
	IRRADIANCE = vec4(ambien_luar(nw) * 1.6 + tumpah, 1.0); RADIANCE = vec4(pantul_luar(reflect(-V, nw)), 1.0); FOG = vec4(0.0);
}
