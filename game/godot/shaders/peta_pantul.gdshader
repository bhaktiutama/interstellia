shader_type canvas_item;
render_mode blend_disabled, unshaded;
// Tapak satu bangunan atau tajuk di peta pantulan (peta_pantul.gd): INSTANCE_CUSTOM = warna dan tinggi.
uniform float bulat = 0.0;
varying flat vec4 v_c;
void vertex() { v_c = INSTANCE_CUSTOM; }
void fragment() {
	float r = length(UV - 0.5) * 2.0; if (bulat > 0.5 && r > 1.0) discard;
	if (bulat > 1.5) { float a = v_c.a * 255.0 / 60.0 * sqrt(max(1.0 - r * r * 0.92, 0.0)); COLOR = vec4(sqrt(clamp(v_c.rgb, 0.0, 1.0)) * a, a); }      // kubah tajuk: warna dikali tinggi, jadi boleh dikaburkan dan dicampur
	else COLOR = vec4(sqrt(clamp(v_c.rgb, 0.0, 1.0)), v_c.a);
}
