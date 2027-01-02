shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Peta hujan dan basah stasiun, dilukis sekali sedetik (hujan.gd): G = hujan yang sedang turun (hanya di bawah awan yang lebat), R = basahnya tanah, yang
// menumpuk selama awan hujan lewat dan mengering sesudahnya. Jadi jalan basah mengikuti daerah hujan dan tepinya landai.
uniform sampler2D lalu : filter_linear, repeat_enable; uniform sampler2D awan : filter_linear, repeat_enable;
uniform float kuat = 0.0; uniform float naik = 0.0; uniform float turun = 0.0; uniform float paksa = -1.0;      // paksa 0..1 = basah di mana-mana (foto dan uji)
void fragment() {
	float h = kuat * smoothstep(0.28, 0.62, textureLod(awan, UV, 0.0).r); float b = textureLod(lalu, UV, 0.0).r;
	b = h > 0.05 ? b + (h - b) * (h > b ? naik : turun) : b * (1.0 - turun); COLOR = vec4(paksa >= 0.0 ? paksa : clamp(b, 0.0, 1.0), h, 0.0, 1.0);
}
