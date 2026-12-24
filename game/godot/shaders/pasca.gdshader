shader_type canvas_item;
// Rona warna menurut jam dan cuaca, vinyet, dan butiran halus (versi web copper5.md 2.8). Nilainya dari waktu_cahaya.gd.
uniform sampler2D layar : hint_screen_texture, filter_nearest;
uniform vec3 angkat = vec3(0.0); uniform vec3 kuat = vec3(1.0); uniform vec3 bayang = vec3(0.0); uniform vec3 terang = vec3(0.0);
uniform float jenuh = 1.0; uniform float kontras = 1.0; uniform float vinyet = 0.22; uniform float butir = 0.008;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec3 c = texture(layar, SCREEN_UV).rgb; vec3 v = max(c * kuat + angkat * (1.0 - c), vec3(0.0)); float l = dot(v, vec3(0.2126, 0.7152, 0.0722));
	v = l + (v - l) * jenuh; v = (v - 0.45) * kontras + 0.45; v += bayang * (1.0 - l) * (1.0 - l) + terang * l * l;
	vec2 q = SCREEN_UV - 0.5; v *= 1.0 - vinyet * smoothstep(0.10, 0.75, dot(q, q) * 2.0);
	v += (h(floor(FRAGCOORD.xy) + fract(TIME) * 91.7) - 0.5) * butir;
	COLOR = vec4(clamp(v, 0.0, 1.0), 1.0);
}
