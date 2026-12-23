shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;
#include "stasiun.gdshaderinc"
// Sorot lampu depan mobil di aspal (rumus versi web, copper5.md 2.6). COLOR.r instans = setengah panjang mobil.
global uniform float st_lalu;
varying vec2 v_p; varying vec3 v_dunia;
void vertex() { v_p = vec2(VERTEX.x, VERTEX.z); VERTEX.z += COLOR.r + INSTANCE_CUSTOM.x * st_lalu + INSTANCE_CUSTOM.w * st_lalu * st_lalu; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float a = atan(v_dunia.y, v_dunia.x); float r = length(v_dunia.xy); if (r < R_ST - 0.05) VERTEX.y -= (R_ST - 0.05 - r) * step(R_ST - 6.0, r) * 0.0; }
void fragment() {
	float z = v_p.y; float w = 0.35 + 0.07 * z; float l = exp(-pow(abs(v_p.x - 0.65) / w, 2.0)) + exp(-pow(abs(v_p.x + 0.65) / w, 2.0));
	float al = smoothstep(1.6, 4.5, z) * (1.0 - smoothstep(6.0, 15.0, z)) * 3.0 / (2.0 + 0.25 * z); float tepi = 1.0 - smoothstep(0.5, 1.0, abs(v_p.x) / (1.6 + 0.2414 * (max(z, 1.6) - 1.6)));
	ALBEDO = vec3(1.0, 0.86, 0.64) * st_malam * 0.20 * min(l, 1.0) * al * tepi; FOG = vec4(0.0);
}
