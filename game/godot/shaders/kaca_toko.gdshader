shader_type spatial;
render_mode cull_back, blend_premul_alpha, depth_draw_never;
// Kaca toko yang isinya sungguhan (toko_isi.gd): pantulan ditambahkan di atas isi toko yang terlihat menembus kaca.
#define KACA_TOKO
#include "modul.gdshaderinc"
