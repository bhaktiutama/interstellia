shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Garis lampu pemandu di balok rel: menyala berurutan di depan kendaraan. UV.x = meter lintasan.
uniform float letak = 0.0; uniform float arah = 1.0; uniform float laju = 0.0; uniform float waktu = 0.0; uniform float keliling = 0.0;
global uniform float st_malam;
varying float v_u;
void vertex() { v_u = UV.x; }
void fragment() {
	float d = (v_u - letak) * arah; if (keliling > 0.0) d = mod(d + 0.5 * keliling, keliling) - 0.5 * keliling;
	float w = fwidth(v_u / 5.0); float garis = mix(step(0.45, fract(v_u / 5.0)), 0.55, clamp(w * 2.0, 0.0, 1.0)); float depan = smoothstep(-25.0, 0.0, d) * (1.0 - smoothstep(80.0 + 5.0 * laju, 160.0 + 6.0 * laju, d));
	float gel = 0.5 + 0.5 * sin(v_u * arah * 0.3 - waktu * 11.0); float k = 0.06 * garis + depan * garis * (0.3 + 0.7 * gel) * clamp(0.2 + laju / 25.0, 0.0, 1.0);
	ALBEDO = vec3(0.07, 0.60, 1.0) * k * (0.6 + 1.6 * st_malam) * 2.2;
}
