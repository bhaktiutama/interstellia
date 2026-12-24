// Lapisan awan: ruang antara dua silinder (tinggi 215 sampai 545 m). Dipakai bersama oleh awan_volume (menghitung) dan awan_tempel (menggambar ke layar).
const float AW_LUAR = 785.0; const float AW_DALAM = 455.0; const float AW_Z = 3800.0;

// Potongan sinar di dalam lapisan: xy = dekat (awal, akhir), zw = seberang. Akhir < awal = tidak ada.
vec4 potongan_awan(vec3 o, vec3 d) {
	vec4 k = vec4(1.0, 0.0, 1.0, 0.0); float a = dot(d.xy, d.xy); float b = dot(o.xy, d.xy); float c = dot(o.xy, o.xy);
	float z0 = 0.0; float z1 = 1e5; if (abs(d.z) > 1e-5) { float p = (-AW_Z - o.z) / d.z; float q = (AW_Z - o.z) / d.z; z0 = max(min(p, q), 0.0); z1 = max(p, q); } else if (abs(o.z) > AW_Z) return k;
	if (a < 1e-8) { if (c < AW_LUAR * AW_LUAR && c > AW_DALAM * AW_DALAM) k.xy = vec2(z0, z1); return k; }
	float e = b * b - a * (c - AW_LUAR * AW_LUAR); if (e <= 0.0) return k; e = sqrt(e); vec2 L = vec2(-b - e, -b + e) / a;
	float f = b * b - a * (c - AW_DALAM * AW_DALAM);
	if (f <= 0.0) { k.xy = vec2(max(L.x, z0), min(L.y, z1)); return k; }
	f = sqrt(f); vec2 M = vec2(-b - f, -b + f) / a;
	k.xy = vec2(max(L.x, z0), min(M.x, z1)); k.zw = vec2(max(M.y, z0), min(L.y, z1)); return k;
}
