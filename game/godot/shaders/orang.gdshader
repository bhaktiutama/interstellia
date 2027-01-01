shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "orang.gdshaderinc"
// Badan tokoh: kulit, busana, sepatu. UV.y >= 0 = atlas (A: 0 warna jadi, 0,5 warna atas, 1 warna bawah; kulit muka dan tangan di u < 0,416); UV.y < 0 = warna titik, UV.x = topeng warna.
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_disable;       // normal ruang benda, A kasar
uniform sampler2D muka_warna : source_color, filter_linear_mipmap_anisotropic, repeat_disable;      // kepala (UV.x >= 2): atlas sendiri 1024 (muka.py), A: 1 kulit, 0,3 bibir dan mata, 0,12 rambut
uniform sampler2D muka_rinci : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform sampler2D palet : source_color, filter_nearest, repeat_disable;             // baris 0 atas, 1 bawah; 16 kolom
varying float v_buka; varying vec3 v_ng; varying float v_tembus; varying float v_kilap;

void vertex() {
	vec4 c = INSTANCE_CUSTOM; v_c = COLOR; v_benih = floor(c.x / 16.0); v_kulit = gerakkan(c, CUSTOM0, CUSTOM1, VERTEX, NORMAL); v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	int b = int(v_benih); v_atas_w = texelFetch(palet, ivec2(b % 16, 0), 0).rgb; v_bawah_w = texelFetch(palet, ivec2((b / 16) % 16, 1), 0).rgb;
	if (b >= 256) {                                          // seragam baseball: tuan rumah krem, tamu biru tua, wasit hitam (lapangan_main.gd)
		int t = b - 256; v_atas_w = t == 0 ? vec3(0.76, 0.74, 0.68) : (t == 1 ? vec3(0.075, 0.125, 0.27) : vec3(0.035)); v_bawah_w = t == 0 ? vec3(0.72, 0.70, 0.64) : (t == 1 ? vec3(0.44, 0.45, 0.47) : vec3(0.16));
	}
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	bool atl = UV.y >= -0.001; vec3 col; float t; float kasar; vec3 n; vec2 u = vec2(UV.x, 1.0 - UV.y); float jarak = length(CAMERA_POSITION_WORLD - v_dunia);
	bool muka = UV.x > 1.5; float kl = 0.0; vec3 ng0 = vec3(0.0); if (muka) u.x -= 2.0;
	if (atl) { vec4 w = muka ? texture(muka_warna, u) : texture(warna, u); vec4 r = muka ? texture(muka_rinci, u) : texture(rinci, u); if (muka) { kl = smoothstep(0.30, 0.75, w.a); w.a = 0.10; } col = w.rgb; t = w.a; kasar = r.a; n = normalize((MODEL_MATRIX * vec4(v_kulit * normalize(r.rgb * 2.0 - 1.0 + vec3(0.0, 0.0, 1e-4)), 0.0)).xyz); vec3 ng = normalize((INV_VIEW_MATRIX * vec4(NORMAL + vec3(1e-5), 0.0)).xyz); if (dot(ng, n) < 0.0) ng = -ng; if (!muka) n = normalize(n + (n - ng) * 0.55); ng0 = ng; }      // lekuk muka dan lipatan kain sedikit ditegaskan
	else { col = pow(max(v_c.rgb, vec3(0.0)), vec3(2.2)); t = UV.x; kasar = v_c.a; n = normalize((INV_VIEW_MATRIX * vec4(NORMAL + vec3(1e-5), 0.0)).xyz); kasar = max(kasar, 0.1); }
	bool kulit = atl && (muka || (u.x < 0.416 && t < 0.18)); if (!muka && kulit) kl = 1.0; float kain = smoothstep(0.12, 0.24, t); if (kulit && !muka) col = mix(col, vec3(dot(col, vec3(0.3, 0.6, 0.1))), 0.05) * vec3(1.13, 1.08, 1.04); vec3 tn = mix(v_atas_w, v_bawah_w, smoothstep(0.70, 0.80, t)); col = mix(col, col * tn, kain);
	float dkt = 1.0 - smoothstep(1.5, 5.0, jarak); { float g0 = texture(derau, u * 6.0).r; if (muka) kasar = max(kasar, 0.05); else if (kulit) kasar = clamp(kasar * 0.86 + 0.16 * (g0 - 0.5), 0.34, 0.62); else if (kain > 0.5) kasar = max(kasar, 0.72) + 0.14 * (g0 - 0.5); }
	if (dkt > 0.0 && atl && !muka) {                                  // anyaman kain dan pori kulit dari dekat
		vec3 g = texture(derau, u * (kulit ? 22.0 : 46.0)).rgb - 0.5; n = normalize(n + (MODEL_MATRIX * vec4(v_kulit * g, 0.0)).xyz * (kulit ? 0.10 : 0.30) * dkt); if (kain > 0.5) col *= 1.0 + 0.16 * (texture(derau, u * vec2(70.0, 30.0)).g - 0.5) * dkt;
	}
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 up = atas_di(v_dunia); float fr = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 4.0);
	ALBEDO = col; ROUGHNESS = clamp(kasar, 0.08, 1.0); METALLIC = 0.0; SPECULAR = kulit ? 0.45 : mix(0.30, 0.14, kain); v_tembus = kulit ? kl : 0.0; v_kilap = muka && kasar < 0.12 ? 1.0 : 0.0; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_buka = 1.0;
	EMISSION = kulit ? col * kl * vec3(0.20, 0.05, 0.02) * (st_garis * 0.35 + st_ambien * 0.4) * (0.15 + 0.85 * fr) : col * (st_garis * 0.12 + st_ambien * 0.35) * fr * kain * 0.45;   // tembus cahaya kulit, bulu halus kain
	float bwh = 0.46 + 0.62 * smoothstep(0.05, 0.95, dot(n, up) * 0.5 + 0.5);      // bawah dagu, hidung, dan ketiak lebih gelap: cahaya stasiun datang dari atas
	vec3 nh = kulit ? normalize(mix(n, ng0, 0.6 * kl)) : n; v_ng = normalize((VIEW_MATRIX * vec4(nh, 0.0)).xyz);
	vec3 ir = cahaya_rata(v_dunia, n) + cahaya_aula(v_dunia, n); if (kl > 0.0 && jarak < 8.0) ir = mix(ir, (cahaya_rata(v_dunia, nh) + cahaya_aula(v_dunia, nh)) * vec3(1.03, 1.0, 0.98), kl * vec3(0.8, 0.35, 0.15)); IRRADIANCE = vec4(ir * mix(bwh, 1.0, 0.35 * kl), 1.0); vec3 r = reflect(-V, n); RADIANCE = vec4(cahaya_rata(v_dunia, r) * 0.8, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

// Cahaya orang: sama dengan cahaya_garis.gdshaderinc, ditambah kulit yang ditembus cahaya (merah merambat paling jauh, jadi pori lunak dan batas teduh hangat),
// kilap kulit dua lapis, dan titik cahaya di bola mata.
global uniform sampler2D st_awan : filter_linear, repeat_enable;
void light() {
	float k = v_tembus; vec3 bagi = k * vec3(0.80, 0.35, 0.12); vec3 bungkusan = k * vec3(0.20, 0.09, 0.05);
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 garis_awan = st_garis * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r);
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); vec3 Z = (VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz; float d = dot(NORMAL, L); float nz = dot(NORMAL, Z); float at = mix(max(ATTENUATION, 0.65), ATTENUATION, smoothstep(0.05, 0.4, d));
		if (k > 0.02) {
			vec3 dd = (mix(vec3(d), vec3(dot(v_ng, L)), bagi) + bungkusan) / (1.0 + bungkusan); vec3 g = max(vec3(garis_di(dd.r, nz), garis_di(dd.g, nz), garis_di(dd.b, nz)), vec3(0.05)); DIFFUSE_LIGHT += garis_awan * g * pow(vec3(at), 1.0 - k * vec3(0.22, 0.0, -0.06));
		} else DIFFUSE_LIGHT += garis_awan * max(garis_di(d, nz), 0.05) * at;
		vec3 H = normalize(L + VIEW); float nh = max(dot(NORMAL, H), 0.0); float fk = 0.04 + 0.96 * pow(1.0 - clamp(dot(VIEW, H), 0.0, 1.0), 5.0); float a = max(ROUGHNESS * ROUGHNESS, 0.002); float q = nh * nh * (a * a - 1.0) + 1.0; float D = a * a / (3.14159 * q * q);
		if (k > 0.02) { float a2 = a * 0.42; q = nh * nh * (a2 * a2 - 1.0) + 1.0; D = mix(D, a2 * a2 / (3.14159 * q * q), 0.28 * k); }
		SPECULAR_LIGHT += garis_awan * min(D * 0.25, mix(30.0, 60.0, v_kilap)) * fk * max(d, v_kilap * 0.6) * ATTENUATION;
	} else {
		float at = min(ATTENUATION, 0.8); float d = dot(NORMAL, LIGHT); vec3 dd = clamp((mix(vec3(d), vec3(dot(v_ng, LIGHT)), bagi) + bungkusan) / (1.0 + bungkusan), vec3(0.0), vec3(1.0)); DIFFUSE_LIGHT += dd * at * LIGHT_COLOR / 3.14159;
		vec3 H = normalize(LIGHT + VIEW); float nh = max(dot(NORMAL, H), 0.0); float a = max(ROUGHNESS * ROUGHNESS, 0.004); float q = nh * nh * (a * a - 1.0) + 1.0; SPECULAR_LIGHT += LIGHT_COLOR * at * min(a * a / (3.14159 * q * q) * 0.25, 40.0) * 0.04 * clamp(d + 0.4 * v_kilap, 0.0, 1.0);
	}
}
