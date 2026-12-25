shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
#include "orang.gdshaderinc"
// Badan tokoh: kulit, busana, sepatu. UV.y >= 0 = atlas (A: 0 warna jadi, 0,5 warna atas, 1 warna bawah; kulit muka dan tangan di u < 0,416); UV.y < 0 = warna titik, UV.x = topeng warna.
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_disable;       // normal ruang benda, A kasar
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform sampler2D palet : source_color, filter_nearest, repeat_disable;             // baris 0 atas, 1 bawah; 16 kolom
varying float v_buka;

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
	if (atl) { vec4 w = texture(warna, u); vec4 r = texture(rinci, u); col = w.rgb; t = w.a; kasar = r.a; n = normalize((MODEL_MATRIX * vec4(v_kulit * normalize(r.rgb * 2.0 - 1.0 + vec3(0.0, 0.0, 1e-4)), 0.0)).xyz); vec3 ng = normalize((INV_VIEW_MATRIX * vec4(NORMAL + vec3(1e-5), 0.0)).xyz); if (dot(ng, n) < 0.0) ng = -ng; n = normalize(n + (n - ng) * 0.55); }      // lekuk muka dan lipatan kain sedikit ditegaskan
	else { col = pow(max(v_c.rgb, vec3(0.0)), vec3(2.2)); t = UV.x; kasar = v_c.a; n = normalize((INV_VIEW_MATRIX * vec4(NORMAL + vec3(1e-5), 0.0)).xyz); kasar = max(kasar, 0.1); }
	bool kulit = atl && u.x < 0.416 && t < 0.18; float kain = smoothstep(0.12, 0.24, t); if (kulit) col = mix(col, vec3(dot(col, vec3(0.3, 0.6, 0.1))), 0.05) * vec3(1.13, 1.08, 1.04); vec3 tn = mix(v_atas_w, v_bawah_w, smoothstep(0.70, 0.80, t)); col = mix(col, col * tn, kain);
	float dkt = 1.0 - smoothstep(1.5, 5.0, jarak); { float g0 = texture(derau, u * 6.0).r; if (kulit) kasar = clamp(kasar * 0.86 + 0.16 * (g0 - 0.5), 0.34, 0.62); else if (kain > 0.5) kasar = max(kasar, 0.72) + 0.14 * (g0 - 0.5); }
	if (dkt > 0.0 && atl) {                                  // anyaman kain dan pori kulit dari dekat
		vec3 g = texture(derau, u * (kulit ? 22.0 : 46.0)).rgb - 0.5; n = normalize(n + (MODEL_MATRIX * vec4(v_kulit * g, 0.0)).xyz * (kulit ? 0.10 : 0.30) * dkt); if (kain > 0.5) col *= 1.0 + 0.16 * (texture(derau, u * vec2(70.0, 30.0)).g - 0.5) * dkt;
	}
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 up = atas_di(v_dunia); float fr = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 4.0);
	ALBEDO = col; ROUGHNESS = clamp(kasar, 0.08, 1.0); METALLIC = 0.0; SPECULAR = kulit ? 0.50 : mix(0.30, 0.14, kain); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_buka = 1.0;
	EMISSION = kulit ? col * vec3(0.24, 0.06, 0.03) * (st_garis * 0.35 + st_ambien * 0.4) * (0.25 + 0.75 * fr) : col * (st_garis * 0.12 + st_ambien * 0.35) * fr * kain * 0.45;   // tembus cahaya kulit, bulu halus kain
	float bwh = 0.46 + 0.62 * smoothstep(0.05, 0.95, dot(n, up) * 0.5 + 0.5);      // bawah dagu, hidung, dan ketiak lebih gelap: cahaya stasiun datang dari atas
	 IRRADIANCE = vec4((cahaya_rata(v_dunia, n) + cahaya_aula(v_dunia, n)) * bwh, 1.0); vec3 r = reflect(-V, n); RADIANCE = vec4(cahaya_rata(v_dunia, r) * 0.8, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_garis.gdshaderinc"
