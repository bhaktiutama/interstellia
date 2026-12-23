// Permukaan tanaman jagung rinci (assets/ladang/Jagung.glb): tulang daun, lapisan lilin, dan cahaya yang menembus helai.
// Butuh varying: v_dunia, v_ao, v_organ. Lembar: T_Jagung_Warna (A = alfa), T_Jagung_Rinci (RG normal, B kasar, A tembus).
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 v_dunia; varying float v_ao; varying float v_organ; varying vec3 v_rona; varying float v_tembus;

void daun_jagung(vec2 uv, vec3 rona, float basah, inout vec3 n, vec3 V, bool depan, out vec3 col, out float kasar, out float tembus) {
	vec4 a = texture(warna, uv); vec4 r = texture(rinci, uv);
	col = a.rgb * rona; kasar = r.b; tembus = r.a;
	vec2 nt = r.rg * 2.0 - 1.0;
	vec3 dp1 = dFdx(v_dunia); vec3 dp2 = dFdy(v_dunia); vec2 d1 = dFdx(uv); vec2 d2 = dFdy(uv);
	vec3 e2 = cross(dp2, n); vec3 e1 = cross(n, dp1);
	vec3 T = e2 * d1.x + e1 * d2.x; vec3 B = e2 * d1.y + e1 * d2.y;
	float sk = max(dot(T, T), dot(B, B));
	if (sk > 1e-26) { float iv = inversesqrt(sk) * sign(dot(n, cross(dp1, dp2))); n = normalize(n + (T * nt.x - B * nt.y) * iv * 0.9); }
	if (!depan) { col = mix(col, vec3(dot(col, vec3(0.3, 0.6, 0.1))), 0.12) * vec3(1.08, 1.08, 1.12); kasar += 0.14; }   // sisi bawah lebih pucat dan kusam
	kasar = mix(kasar, 0.2, basah);
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); float d = dot(NORMAL, L);
		float at = max(ATTENUATION, 0.40 * v_ao);                                     // garis cahaya 8 km: bayangan tajuk tidak pernah pekat
		DIFFUSE_LIGHT += st_garis * max(0.42 + 0.58 * d, 0.05) * at;
		float bl = max(-dot(NORMAL, L) * 0.6 + 0.4, 0.0) * max(0.3 + 0.7 * dot(-VIEW, L) + 0.55, 0.0);
		DIFFUSE_LIGHT += st_garis * vec3(0.95, 1.0, 0.28) * v_tembus * bl * at * 0.75;
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.01); float nh = max(abs(dot(NORMAL, H)), 0.0); float q = nh * nh * (a * a - 1.0) + 1.0;
		SPECULAR_LIGHT += st_garis * min(a * a / (3.14159 * q * q) * 0.25, 6.0) * 0.045 * max(abs(d), 0.0) * ATTENUATION;
	} else {
		float d = dot(NORMAL, LIGHT);
		DIFFUSE_LIGHT += (clamp(d, 0.0, 1.0) + v_tembus * 0.5 * clamp(-d, 0.0, 1.0)) * ATTENUATION * LIGHT_COLOR / 3.14159;
	}
}
