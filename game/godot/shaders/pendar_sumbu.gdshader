shader_type spatial;
render_mode unshaded, blend_add, cull_front, depth_draw_never, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
// Pendar garis matahari di udara stasiun: dari jarak terdekat garis pandang ke sumbu (rumus versi web), ditambah lingkar lebar yang sangat tipis.
// Digambar pada sisi dalam tabung jari-jari JARI, jadi sama dari tanah, dari menara, dan dari dalam hub.
const float JARI = 190.0;
varying vec3 v_dunia;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec3 mt = CAMERA_POSITION_WORLD; vec3 D = v_dunia - mt; float t = clamp(-dot(mt.xy, D.xy) / max(dot(D.xy, D.xy), 1e-6), 0.0, 1.0);
	float d = length(mt.xy + t * D.xy); float z = mt.z + t * D.z; float ujung = smoothstep(-3980.0, -3920.0, z) * (1.0 - smoothstep(3920.0, 3980.0, z));
	float g = 0.95 * exp(-d * d / 150.0) + 0.30 * exp(-d / 26.0) + 0.055 * exp(-d / 75.0) * (1.0 - smoothstep(0.6, 1.0, d / JARI));
	float jarak = length(mt + D * t - mt); float kb = kabut_di(jarak);
	ALBEDO = (st_garis + vec3(0.020, 0.022, 0.030)) * g * ujung * 1.35 * (1.0 - 0.35 * kb);
}
