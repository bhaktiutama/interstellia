shader_type spatial;
render_mode unshaded, cull_back;
#include "stasiun.gdshaderinc"
// Isi toko sungguhan (Toko.bin, dari game/blender/scripts/kota/toko_nyata.py). Cahayanya sudah dipanggang Cycles di tiap titik:
// CUSTOM0 = lampu toko x warna benda, CUSTOM1 = cahaya siang dari kaca x warna benda, disimpan sebagai akar(x / 4).
uniform sampler2D lembar : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float buka = 1.0;                    // 1 = lampu menyala di malam hari, 0,06 = tutup
uniform vec4 ceruk = vec4(9.0, 9.0, 0.0, 0.0);      // x0, x1, z: bagian yang dipakai pintu menjorok
uniform vec4 ceruk2 = vec4(9.0, 9.0, -9.0, 0.0);    // z0, z1, x: pintu di sisi samping toko sudut
varying vec3 v_lampu; varying vec3 v_siang; varying vec3 v_lok; varying vec3 v_dunia;
void vertex() {
	v_lampu = CUSTOM0.rgb * CUSTOM0.rgb * 4.0; v_lampu *= 1.0 + 3.0 / (1.0 + 16.0 * dot(v_lampu, vec3(0.3, 0.55, 0.15)));      // kayu dan rak gelap tetap terbaca dari dalam, yang terang tidak berubah
	 v_siang = CUSTOM1.rgb * CUSTOM1.rgb * 4.0; v_lok = VERTEX; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	if (v_lok.x > ceruk.x && v_lok.x < ceruk.y && v_lok.z > -ceruk.z) discard;
	if (-v_lok.z > ceruk2.x && -v_lok.z < ceruk2.y && v_lok.x < ceruk2.z) discard;
	vec3 siang = (st_garis * 0.55 + st_ambien) * 0.6; float terang = mix(0.36, 1.0, st_malam) * mix(1.0, buka, st_malam);
	vec3 c = texture(lembar, UV).rgb * (v_lampu * (vec3(1.0, 0.86, 0.66) * terang + siang * 0.10) + v_siang * siang * 0.75);
	c *= 1.0 + 1.5 / (1.0 + 45.0 * dot(c, vec3(0.3, 0.55, 0.15)));                 // mata pembeli menyesuaikan: yang hampir hitam terangkat, kertas dan lampu tetap
	ALBEDO = c; FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}
