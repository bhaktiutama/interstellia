shader_type sky;
render_mode use_quarter_res_pass;
// Langit luar: bintang, Matahari, Saturnus dan cincinnya, dalam kerangka inersia yang berputar terhadap stasiun (omega t).
global uniform float st_putar;      // sudut putar stasiun (rad)
global uniform vec3 st_saturnus;    // arah Saturnus (inersia)
const vec3 KUTUB = vec3(0.25882, -0.87543, 0.40822);
const float RS = 60.268; const float JARAK = 260.0;

float h1(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float n1(float x) { float i = floor(x); float f = x - i; f = f * f * (3.0 - 2.0 * f); return mix(h1(vec3(i, 1.0, 2.0)), h1(vec3(i + 1.0, 1.0, 2.0)), f); }

void sky() {
	float c = cos(st_putar); float s = sin(st_putar);
	vec3 d = vec3(EYEDIR.x * c - EYEDIR.y * s, EYEDIR.x * s + EYEDIR.y * c, EYEDIR.z);
	vec3 matahari = vec3(0.0, 0.4226, 0.9063);
	vec3 col = vec3(0.0);
	vec3 g = floor(d * 190.0); float b = h1(g);
	if (b > 0.9965) { vec3 f = fract(d * 190.0) - 0.5; col += vec3(0.8, 0.85, 1.0) * exp(-dot(f, f) * 26.0) * (0.3 + 2.0 * fract(b * 7919.0)); }
	vec3 o = -st_saturnus * JARAK;                     // kamera relatif pusat Saturnus (ribu km)
	float bb = dot(o, d); float det = bb * bb - dot(o, o) + RS * RS;
	float tb = 1e9;
	if (det > 0.0 && -bb - sqrt(det) > 0.0) {
		tb = -bb - sqrt(det); vec3 n = (o + d * tb) / RS; float lt = dot(n, KUTUB);
		vec3 k = mix(vec3(0.62, 0.50, 0.32), vec3(0.80, 0.70, 0.49), 0.5 + 0.5 * sin(lt * 21.0)) * (0.85 + 0.3 * n1(lt * 40.0 + 60.0));
		col = k * (pow(max(dot(n, matahari), 0.0), 0.8) + 0.012);
	}
	float tr = -dot(o, KUTUB) / dot(d, KUTUB);
	if (tr > 0.0 && tr < tb) {
		vec3 q = o + d * tr; float r = length(q);
		if (r > 74.6 && r < 136.8) {
			float a = r < 92.0 ? 0.15 : r < 117.5 ? 0.85 : r < 122.3 ? 0.12 : 0.6; a *= 0.7 + 0.5 * n1(r * 6.0); a *= abs(r - 133.6) < 0.2 ? 0.1 : 1.0;
			float sb = dot(q, matahari); float bay = (sb < 0.0 && length(q - matahari * sb) < RS) ? 0.02 : 1.0;
			col = mix(col, vec3(0.62, 0.55, 0.45) * bay, clamp(a, 0.0, 1.0));
		}
	}
	float ms = dot(d, matahari); col += vec3(1.0, 0.96, 0.9) * (smoothstep(0.99995, 0.99999, ms) * 40.0 + 0.3 * pow(max(ms, 0.0), 900.0));
	COLOR = col;
}
