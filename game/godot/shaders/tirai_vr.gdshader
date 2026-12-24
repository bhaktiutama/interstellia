shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// Kenyamanan di headset: tepi pandangan menggelap saat bergerak (kuat) dan layar gelap sekejap saat berpindah (gelap).
// Dihitung dari sudut terhadap arah kepala, jadi lingkarannya sama di kedua mata.
uniform float kuat = 0.0;
uniform float gelap = 0.0;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 0.5, 1.0);
	vec3 a = normalize(p.xyz / p.w - EYE_OFFSET);
	float t = length(a.xy) / max(-a.z, 0.001);
	float v = kuat * smoothstep(mix(1.5, 0.45, kuat), mix(1.9, 0.95, kuat), t);
	ALBEDO = vec3(0.0);
	ALPHA = clamp(max(v, gelap), 0.0, 1.0);
	if (ALPHA < 0.004) discard;
}
