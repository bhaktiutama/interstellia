shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray kota_dasar : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2DArray kota_rinci : filter_linear_mipmap, repeat_enable;
varying vec4 v_w;
varying vec3 v_dunia;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_w = COLOR;
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	ALBEDO = v_w.rgb * (1.0 - v_w.a);
	ROUGHNESS = UV.x; METALLIC = UV.y;
	vec3 nd = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	EMISSION = v_w.rgb * v_w.a * (1.0 + mix(max(v_w.r, max(v_w.g, v_w.b)) - min(v_w.r, min(v_w.g, v_w.b)) < 0.03 ? 3.0 : 16.0, 1.2, smoothstep(60.0, 500.0, jarak)) * st_malam);      // lensa lampu lebih terang dari layar putih, jadi bersinar (bloom); yang di seberang cukup titik terang; panel putih yang lebar (atap halte) lebih redup
	// benda polos dari peta: beton bila kelabu dan kasar, cat bila berwarna, masing-masing dengan warna, kekasaran, dan relief dari tekstur kota
	float dk = 1.0 - smoothstep(20.0, 90.0, jarak); if (dk > 0.0) {
		vec3 up = atas_di(v_dunia); vec3 T = vec3(up.y, -up.x, 0.0); vec3 q = vec3(atan(v_dunia.y, v_dunia.x) * R_ST, R_ST - length(v_dunia.xy), v_dunia.z); vec3 m = vec3(abs(dot(nd, T)), abs(dot(nd, up)), abs(nd.z));
		vec2 uv = m.y >= m.x && m.y >= m.z ? q.xz : m.x >= m.z ? q.zy : q.xy; vec3 a = texture(derau, uv / 3.1).rgb, b = texture(derau, uv / 0.63).rgb, c = texture(derau, uv / 0.11).rgb;
		float kt = 0.62 * a.r + 0.38 * b.g; ALBEDO *= mix(1.0, (0.78 + 0.44 * kt) * (0.93 + 0.14 * c.r), dk); ROUGHNESS = clamp(ROUGHNESS + dk * ((kt - 0.5) * 0.45 + (c.g - 0.5) * 0.12), 0.05, 1.0);
		float hi = max(v_w.r, max(v_w.g, v_w.b)); float jenuh = (hi - min(v_w.r, min(v_w.g, v_w.b))) / max(hi, 1e-3); float btn = (1.0 - smoothstep(0.18, 0.40, jenuh)) * smoothstep(0.45, 0.7, UV.x) * step(UV.y, 0.3) * step(0.06, hi) * step(v_w.a, 0.01) * (1.0 - smoothstep(12.0, 40.0, jarak));
		if (btn > 0.01) {
			vec4 t = texture(kota_dasar, vec3(uv * 0.55, 2.0)); vec4 g = texture(kota_rinci, vec3(uv * 0.55, 2.0)); ALBEDO *= mix(vec3(1.0), t.rgb * 1.99 * mix(1.0, g.a, 0.6), btn * 0.85); ROUGHNESS = mix(ROUGHNESS, clamp(g.b, 0.4, 1.0), btn * 0.7);
			vec2 r = (g.rg * 2.0 - 1.0) * btn; vec3 t1 = normalize(cross(nd, vec3(0.0, 0.0, 1.0) + nd.yzx * 0.3)); nd = normalize(nd + t1 * r.x + cross(nd, t1) * r.y); NORMAL = normalize((VIEW_MATRIX * vec4(nd, 0.0)).xyz);
		}
	}
	IRRADIANCE = vec4(cahaya_rata(v_dunia, nd), 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
