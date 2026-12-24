// light() untuk fasad kota: garis cahaya 8 km di sumbu, diredam keterbukaan terpanggang (v_buka) di dinding dan bayangan di bidang datar.
global uniform sampler2D st_awan : filter_linear, repeat_enable;
void light() {
	vec3 garis_awan = st_garis * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r);   // bayangan awan (awan.gd)
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz);
		float d = dot(NORMAL, L); float bk = v_buka;
		float at = mix(bk * mix(0.72, 1.0, ATTENUATION), min(ATTENUATION, 0.25 + bk), smoothstep(0.05, 0.5, d));
		DIFFUSE_LIGHT += garis_awan * max(garis_di(d, dot(NORMAL, (VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz)), 0.04) * at;
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.004); float nh = max(dot(NORMAL, H), 0.0);
		float q = nh * nh * (a * a - 1.0) + 1.0; float D = a * a / (3.14159 * q * q);
		SPECULAR_LIGHT += garis_awan * min(D * 0.25, 6.0) * mix(0.04, 0.6, METALLIC) * max(d, 0.0) * ATTENUATION * bk;
	} else {
		DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / 3.14159;
	}
}
