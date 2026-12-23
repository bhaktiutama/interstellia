shader_type canvas_item;
// Latar peta M: denah lahan stasiun yang dibuka, za ke kanan dan +s ke bawah (sama dengan versi web), dengan garis tinggi dan kisi 1 km.
global uniform sampler2D st_lahan : source_color, filter_linear_mipmap, repeat_enable;
global uniform sampler2D st_tinggi : filter_linear, repeat_enable;
uniform vec2 pusat = vec2(4000.0, 0.0);      // za, s di tengah layar
uniform float k = 0.2;                         // piksel per meter
uniform vec2 ukuran = vec2(1000.0, 600.0);
void fragment() {
	vec2 q = (UV - 0.5) * ukuran / k; float za = pusat.x + q.x; float s = pusat.y + q.y; vec3 w = texture(st_lahan, vec2(s / 6283.185, 1.0 - za / 8000.0)).rgb;
	float t = dot(w, vec3(0.3, 0.6, 0.1)); w = mix(vec3(t), w, 0.78) * 0.82 + vec3(0.010, 0.014, 0.020);
	float g = abs(fract(za / 1000.0 + 0.5) - 0.5) * 1000.0 * k; w = mix(w, vec3(0.75, 0.80, 0.86), 0.16 * (1.0 - smoothstep(0.4, 1.4, g)));
	if (za < 0.0 || za > 8000.0) w = vec3(0.012, 0.016, 0.022); vec2 v = UV - 0.5; w *= 1.0 - 0.45 * dot(v, v);
	COLOR = vec4(w, 1.0);
}
