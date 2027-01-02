#include "stasiun.gdshaderinc"
// Isi gedung (Gedung.bin dari game/blender/scripts/kota/gedung_dalam.py, disusun gedung_dalam.gd). Tiap petak 6 x 6 m dipasang di sel yang lebarnya bisa berbeda:
// lantai, plafon, dan dinding ditarik, perabot digeser utuh. CUSTOM0 = warna x cahaya lampu (akar(x / 4)), CUSTOM1 = kilap, nyala, pusat benda x dan z.
// INSTANCE_CUSTOM = skala sel x dan z, tengah sel x, dan dalamnya sisi depan sel, di kerangka gedung (x kanan, z ke dalam dari muka depan).
uniform sampler2D lembar : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float tinggi = 4.1;                 // tinggi model
uniform float tambah = 0.0;                 // plafon dinaikkan sekian meter
uniform vec3 lengkung = vec3(0.0);          // arah keliling stasiun di kerangka gedung (x, z) dan 1 / (2 R): lantai dasar mengikuti tanah yang melengkung
uniform vec4 ukuran = vec4(6.0, 6.0, 1.0, 1.0);      // setengah lebar, dalam
uniform vec4 terbuka = vec4(1.0);           // bagian muka yang berkaca: depan, belakang, kiri, kanan
uniform vec4 jendela = vec4(0.1, 3.7, 0.0, 0.0);     // tinggi bawah dan atas kaca
uniform vec3 warna_lampu = vec3(1.0, 0.86, 0.66); uniform vec2 lampu = vec2(0.73, 0.055);
varying vec3 v_lampu; varying vec4 v_k; varying vec3 v_g; varying vec3 v_dunia; varying vec2 v_sel; varying vec2 v_sk;

vec3 tata_letak(vec3 v, vec4 c1, vec4 ic, out vec2 sel_, out vec3 g_) {
	vec2 c = vec2(c1.b * 6.0 - 3.0, c1.a * 6.0);
	vec2 q = vec2(v.x, -v.z) + c * (ic.xy - 1.0);
	float y = v.y + (v.y > 3.0 || tinggi < 3.5 ? tambah * clamp((v.y - min(3.0, tinggi - 0.3)) / (tinggi - min(3.0, tinggi - 0.3)), 0.0, 1.0) : 0.0);
	sel_ = q; vec2 b = vec2(ic.z + q.x, ic.w + q.y); float s = dot(b - vec2(0.0, ukuran.y * 0.5), lengkung.xy);
	g_ = vec3(b.x, y, b.y); y += s * s * lengkung.z * (1.0 - 0.9 * clamp(v.y / tinggi, 0.0, 1.0));
	return vec3(q.x, y, -q.y);
}

// cahaya siang yang masuk lewat kaca tiap muka
vec3 siang_di(vec3 g, vec3 n, vec3 siang) {
	vec4 d = vec4(g.z, ukuran.y - g.z, g.x + ukuran.x, ukuran.x - g.x); vec4 h = vec4(-n.z, n.z, -n.x, n.x);
	vec4 e = terbuka * exp(-max(d, 0.0) / 3.4) * (0.42 + 0.58 * clamp(h * 0.8 + 0.35 * n.y + 0.2, 0.0, 1.0));
	return siang * (e.x + e.y + e.z + e.w);
}
