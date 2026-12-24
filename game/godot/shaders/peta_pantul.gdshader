shader_type canvas_item;
render_mode blend_disabled, unshaded;
// Tapak satu bangunan atau tajuk di peta pantulan (peta_pantul.gd): INSTANCE_CUSTOM = warna dan tinggi.
uniform float bulat = 0.0;
varying flat vec4 v_c;
void vertex() { v_c = INSTANCE_CUSTOM; }
void fragment() { if (bulat > 0.5 && length(UV - 0.5) > 0.5) discard; COLOR = vec4(sqrt(clamp(v_c.rgb, 0.0, 1.0)), v_c.a); }
