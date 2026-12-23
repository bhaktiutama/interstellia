shader_type spatial;
render_mode unshaded, cull_disabled;
// Hologram silinder di layar peta: sisi dekat tembus pandang, sisi jauh menampilkan lahan, tepi menyala.
global uniform sampler2D st_lahan : source_color, filter_linear_mipmap, repeat_enable;
void fragment() {
	vec3 w = texture(st_lahan, vec2(UV.x, 1.0 - UV.y)).rgb; float luar = FRONT_FACING ? 0.0 : 1.0; if (dot(NORMAL, VIEW) < 0.0) luar = 1.0;
	float g = smoothstep(0.94, 1.0, abs(fract(UV.y * 8.0) - 0.5) * 2.0) + smoothstep(0.97, 1.0, abs(fract(UV.x * 12.0) - 0.5) * 2.0);
	float tepi = smoothstep(0.004, 0.0, min(UV.y, 1.0 - UV.y)); vec3 n = vec3(0.28, 0.72, 0.95);
	ALBEDO = mix(w * 0.95 + n * 0.06, n, clamp(g * 0.25 + tepi, 0.0, 1.0)); ALPHA = mix(0.92, 0.10 + 0.25 * g + tepi, luar);
}
