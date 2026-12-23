shader_type spatial;
render_mode unshaded;
#include "stasiun.gdshaderinc"
// Lampu merah bergantian di perlintasan trem: hidup 1 = kiri, 2 = kanan.
uniform float hidup = 0.0;
varying float v_x; varying vec3 v_dunia;
void vertex() { v_x = VERTEX.x; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() { float n = (hidup > 1.5 ? step(0.0, v_x) : step(v_x, 0.0)) * step(0.5, hidup); ALBEDO = vec3(1.0, 0.04, 0.025) * mix(0.06, 2.6 + 3.0 * st_malam, n); FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia))); }
