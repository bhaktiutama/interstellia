shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Burung dari Blender (scripts/langit/burung.py). COLOR = (akar warna, bagian x 32 / 255). INSTANCE_CUSTOM = (sudut kepak, ayun kaki, terbuka + 2 x corak, geser kepala x 100 + 50 lalu pecahan = matuk).
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform float bahu = 0.028; uniform float tinggi_bahu = 0.158; uniform float selalu = 0.0;
varying vec3 v_dunia; varying vec3 v_w; varying vec3 v_lok; varying flat int v_k; varying flat int v_corak; varying float v_ao;
void vertex() {
	int k = int(COLOR.a * 255.0 / 32.0 + 0.5); vec4 c = INSTANCE_CUSTOM; v_w = COLOR.rgb * COLOR.rgb; v_k = k; v_lok = VERTEX; v_corak = int(floor(c.z * 0.5 + 0.01)); float buka = selalu > 0.5 ? 1.0 : mod(c.z, 2.0); v_ao = UV.y;
	if (k >= 5 && k <= 6) {
		if (buka < 0.5) VERTEX = vec3(0.0); else { float s = k == 5 ? -1.0 : 1.0; float u = clamp(abs(VERTEX.x) / max(bahu, 0.001) * 0.05, 0.0, 1.0); float a = c.x * (1.0 + 0.35 * clamp(UV.x, 0.0, 1.0)); vec2 q = vec2(abs(VERTEX.x) - bahu, VERTEX.y - tinggi_bahu); float ca = cos(a); float sa = sin(a); q = vec2(ca * q.x - sa * q.y, sa * q.x + ca * q.y); VERTEX.x = s * (q.x + bahu); VERTEX.y = q.y + tinggi_bahu; vec2 n = vec2(NORMAL.x * s, NORMAL.y); NORMAL.x = s * (ca * n.x - sa * n.y); NORMAL.y = sa * n.x + ca * n.y; }
	}
	else if (k == 4 && buka > 0.5) VERTEX = vec3(0.0);
	else if ((k == 2 || k == 3) && selalu < 0.5) {
		if (buka > 0.5) { float t = clamp((0.10 - VERTEX.y) / 0.1, 0.0, 1.0); VERTEX.y += 0.055 * t; VERTEX.z -= 0.075 * t; }
		else { float a = c.y * (k == 2 ? 1.0 : -1.0) * 0.45; float t = 0.105 - VERTEX.y; if (t > 0.0) { VERTEX.z += sin(a) * t; VERTEX.y += (1.0 - cos(a)) * t + max(0.0, a) * 0.02; } }
	}
	else if (selalu < 0.5) {                                 // leher mematuk dan kepala bergerak maju mundur
		float m = fract(c.w); float g = (floor(c.w) - 50.0) / 1000.0; float t = smoothstep(0.155, 0.235, VERTEX.y) * step(0.03, VERTEX.z + 0.0); if (k == 1 || k == 7) t = 1.0; VERTEX.z += g * t;
		float a = m * 1.75 * t; vec2 q = VERTEX.zy - vec2(0.055, 0.165); float ca = cos(a); float sa = sin(a); VERTEX.zy = vec2(0.055, 0.165) + vec2(ca * q.x + sa * q.y, -sa * q.x + ca * q.y) + vec2(0.0, -0.045 * m * t);
	}
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX = bayang_jauh(VERTEX, v_dunia, MODEL_MATRIX, INV_VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL + vec3(1e-5), 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); if (dot(n, V) < 0.0) n = -n; float jarak = length(CAMERA_POSITION_WORLD - v_dunia); vec3 up = atas_di(v_dunia); vec3 col = v_w; float kasar = 0.62;
	if (v_corak == 1) { if (v_k != 2 && v_k != 3 && v_k != 7) col = mix(col, vec3(0.72, 0.71, 0.68), 0.88); } else if (v_corak == 2) { if (v_k != 2 && v_k != 3 && v_k != 7) col = mix(col, vec3(0.30, 0.155, 0.095), 0.62); }
	if (v_k == 7) { kasar = 0.05; }
	else if (v_k != 2 && v_k != 3) {
		vec2 q = vec2(v_lok.z * 130.0, v_lok.y * 110.0 + v_lok.x * 40.0); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q) - vec2(0.5, 0.0); float sisik = smoothstep(0.62, 0.40, length(f * vec2(1.0, 0.8))); float dkt = 1.0 - smoothstep(1.5, 5.0, jarak); col *= mix(1.0, 0.80 + 0.28 * sisik, dkt); col *= 0.92 + 0.16 * texture(derau, v_lok.zy * 9.0).r;
		if (selalu < 0.5 && v_corak == 0) { float leher = smoothstep(0.170, 0.190, v_lok.y) * (1.0 - smoothstep(0.222, 0.236, v_lok.y)) * step(0.03, v_lok.z); float c = dot(n, V); vec3 iris = 0.5 + 0.5 * cos(6.28 * (c * 1.3 + vec3(0.0, 0.33, 0.62)) + 2.2); col = mix(col, iris * vec3(0.10, 0.22, 0.17) + vec3(0.03), leher * 0.75); kasar = mix(kasar, 0.34, leher); }
	}
	vec3 e = vec3(0.0); if (v_k == 5 || v_k == 6) e = col * st_garis * 0.30 * clamp(-dot(n, up), 0.0, 1.0);
	ALBEDO = col; ROUGHNESS = kasar; SPECULAR = 0.35; EMISSION = e; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * v_ao, 1.0); RADIANCE = vec4(cahaya_rata(v_dunia, reflect(-V, n)) * 0.7, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_garis.gdshaderinc"
