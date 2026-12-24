shader_type canvas_item;
// Bayangan satu tajuk di peta rindang (pohon_nyata.gd): bulatan tak beraturan, pinggirnya lembut dan berlekuk.
varying flat vec2 v_acak;
void vertex() { v_acak = INSTANCE_CUSTOM.xy; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float a = atan(p.y, p.x); float r = length(p) * (1.0 + 0.10 * sin(a * 3.0 + v_acak.x * 40.0) + 0.07 * sin(a * 5.0 + v_acak.y * 40.0));
	COLOR = vec4(vec3(1.0), 0.80 * (1.0 - smoothstep(0.55, 0.98, r)));
}
