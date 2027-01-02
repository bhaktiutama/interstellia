// Dipakai garis hujan dan percik: hujan hanya di bawah awan (peta hujan.gd) dan tidak menembus atap gedung.
global uniform sampler2D st_basah_peta : filter_linear, repeat_enable; global uniform sampler2D st_pantul : filter_linear, repeat_enable;
float hujan_di(vec2 P) { return textureLod(st_basah_peta, vec2(P.x / KEL, 1.0 - P.y / 8000.0), 0.0).g; }
bool bawah_atap(vec2 P, float h) {
	if (P.y < 226.0 || P.y > 2520.0) return false;
	float a = texelFetch(st_pantul, ivec2(int(mod(P.x, 6284.0) * 0.5), clamp(int((P.y - 225.0) * 0.5), 0, 1149)), 0).a * 255.0; return a > 63.5 && h < (a - 63.0) / 1.3;
}
// Terang butir air: menangkap langit di atas dan seberang, sinar garis sumbu, kolam lampu jalan, dan papan neon di dekatnya.
vec3 terang_air(vec2 P, float h, float d) {
	vec3 c = st_kabut * 0.85 + st_ambien * 0.55 + st_garis * 0.10 + 0.012;
	if (st_malam > 0.02) c += vec3(1.0, 0.74, 0.46) * 0.55 * st_malam * kolam_lampu(P) * (1.0 - smoothstep(4.0, 9.0, h));
	return d < 45.0 ? c + neon_kw(P, h * 0.5) * 0.45 : c;
}
