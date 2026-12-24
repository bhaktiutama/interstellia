// light() bersama. DirectionalLight3D hanya pembawa bayangan: arahnya diganti arah ke sumbu di titik ini, jadi daratan di atas
// kepala dan di samping ikut terang dengan benar. Butuh varying v_dunia (posisi dunia).
global uniform sampler2D st_awan : filter_linear, repeat_enable;
void light() {
	vec3 garis_awan = st_garis * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r);   // bayangan awan (awan.gd)
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz);
		float d = dot(NORMAL, L);
		// garis cahaya sepanjang 8 km tetap menyinari dinding tegak yang sejajar arah bayangan
		float at = mix(max(ATTENUATION, 0.65), ATTENUATION, smoothstep(0.05, 0.4, d));
		DIFFUSE_LIGHT += garis_awan * max(garis_di(d, dot(NORMAL, (VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz)), 0.05) * at;
		vec3 H = normalize(L + VIEW); float a = max(ROUGHNESS * ROUGHNESS, 0.002); float nh = max(dot(NORMAL, H), 0.0);
		float q = nh * nh * (a * a - 1.0) + 1.0; float D = a * a / (3.14159 * q * q);
		SPECULAR_LIGHT += garis_awan * min(D * 0.25, 30.0) * mix(0.04, 0.6, METALLIC) * max(d, 0.0) * ATTENUATION;
	} else {
		DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / 3.14159;
	}
}
