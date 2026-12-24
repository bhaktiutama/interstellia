// Rona warna menurut jam dan cuaca, vinyet, dan butiran halus (versi web copper5.md 2.8). Nilainya dari waktu_cahaya.gd.
uniform sampler2D layar : hint_screen_texture, filter_nearest;
uniform vec3 angkat = vec3(0.0); uniform vec3 kuat = vec3(1.0); uniform vec3 bayang = vec3(0.0); uniform vec3 terang = vec3(0.0);
uniform float jenuh = 1.0; uniform float kontras = 1.0; uniform float vinyet = 0.22; uniform float butir = 0.008;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

#ifdef NODA_LENSA
uniform sampler2D layar_kabur : hint_screen_texture, filter_linear_mipmap;
float noda_lensa(vec2 p) {
	float d = 0.0;
	for (int k = 0; k < 3; k++) {                                       // bulatan debu tiga ukuran dan usapan jari tipis
		float s = float(3 + k * 5); vec2 g = floor(p * s), f = fract(p * s);
		for (int i = 0; i < 4; i++) { vec2 c = g + vec2(float(i & 1), float(i >> 1)) - step(f, vec2(0.5)); vec2 o = vec2(h(c + float(k) * 7.0), h(c + 3.3 + float(k) * 5.0)); float r = 0.06 + 0.20 * h(c + 9.1); float l = length(c + o - p * s); d += (smoothstep(r, r * 0.86, l) * 0.35 + 0.4 * smoothstep(r * 0.16, 0.0, abs(l - r * 0.93))) * step(0.45, h(c + 5.7)); }
	}
	float u = sin((p.x * 0.8 + p.y * 1.7) * 90.0 + 6.0 * sin(p.x * 5.0)) * 0.5 + 0.5; return d + 0.18 * u * smoothstep(0.35, 0.0, length(p - vec2(0.72, 0.35)));
}
#endif

void fragment() {
	vec3 c = texture(layar, SCREEN_UV).rgb; vec3 v = max(c * kuat + angkat * (1.0 - c), vec3(0.0)); float l = dot(v, vec3(0.2126, 0.7152, 0.0722));
	v = l + (v - l) * jenuh; v = (v - 0.45) * kontras + 0.45; v += bayang * (1.0 - l) * (1.0 - l) + terang * l * l;
	vec2 q = SCREEN_UV - 0.5; v *= 1.0 - vinyet * smoothstep(0.10, 0.75, dot(q, q) * 2.0);
	v += (h(floor(FRAGCOORD.xy) + fract(TIME) * 91.7) - 0.5) * butir;
#ifdef NODA_LENSA
	vec3 lb = textureLod(layar_kabur, SCREEN_UV, 4.5).rgb, ls = textureLod(layar_kabur, SCREEN_UV, 7.0).rgb;       // noda lensa: hanya menyala di sekitar sumber yang jauh lebih terang dari sekitarnya
	float w1 = dot(lb, vec3(0.2126, 0.7152, 0.0722)), w2 = dot(ls, vec3(0.2126, 0.7152, 0.0722)); float ny = smoothstep(2.0, 5.0, w1 / max(w2, 0.02)) * smoothstep(0.25, 0.7, w1);
	if (ny > 0.0) v += lb * noda_lensa(vec2((SCREEN_UV.x - 0.5) * SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x + 0.5, SCREEN_UV.y)) * ny * 0.10;
#endif
	COLOR = vec4(clamp(v, 0.0, 1.0), 1.0);
}
