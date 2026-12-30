shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
#include "awan_lapis.gdshaderinc"
// Menempelkan awan bervolume ke layar menurut arah pandang, jadi benar juga untuk dua mata headset. Benda yang lebih dekat dari awan menutupinya.
uniform sampler2D kedalaman : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D awan : filter_linear, repeat_disable;
uniform mat3 arah; uniform vec2 bidang = vec2(1.0); uniform vec2 ukuran = vec2(640.0, 400.0);

void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }

vec4 ambil(vec2 uv, float sisi) {              // rata 9 cuplikan bertenda: menghilangkan butir langkah penelusuran; gumpal yang hanya satu titik di gambar kecil dibuang, bukan jadi kotak
	vec2 px = 1.0 / ukuran; vec4 v = vec4(0.0);
	for (int i = 0; i < 9; i++) { vec2 o = vec2(float(i % 3), float(i / 3)) - 1.0; vec2 q = clamp(uv + px * o * 1.15, px, 1.0 - px); v += textureLod(awan, vec2((q.x + sisi) * 0.5, q.y), 0.0) * (2.0 - abs(o.x)) * (2.0 - abs(o.y)); }
	v /= 16.0; return v * smoothstep(0.03, 0.26, v.a);
}

void fragment() {
	float z = texture(kedalaman, SCREEN_UV).r; vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); vec4 pd = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 0.5, 1.0);
	vec3 d = normalize((INV_VIEW_MATRIX * vec4(pd.xyz / pd.w, 0.0)).xyz); float D = min(length(p.xyz) / max(abs(p.w), 1e-7), 1e6);
	vec4 s = potongan_awan(CAMERA_POSITION_WORLD, d); vec3 k = transpose(arah) * d; vec2 uv = vec2(k.x, k.y) / max(-k.z, 1e-3) / bidang; vec4 a = vec4(0.0);
	if (-k.z > 0.0 && max(abs(uv.x), abs(uv.y)) < 1.0) {
		uv = vec2(uv.x * 0.5 + 0.5, 0.5 - uv.y * 0.5);
		if (s.y > s.x && D > s.x) a = ambil(uv, 0.0) * smoothstep(s.x, mix(s.x, s.y, 0.35) + 1.0, D);
		if (s.w > s.z && D > s.z && a.a < 0.985) a += ambil(uv, 1.0) * smoothstep(s.z, mix(s.z, s.w, 0.5) + 1.0, D) * (1.0 - a.a);
	}
	ALBEDO = a.rgb; ALPHA = a.a;
}
