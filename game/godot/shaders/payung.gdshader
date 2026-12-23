shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Payung di tangan kanan tokoh. INSTANCE_CUSTOM = (bukaan 0..1, duduk, warna 0..7, laju maju).
global uniform float st_lalu;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
varying vec3 v_dunia; varying float v_bagian; varying vec3 v_warna; varying float v_garis;
const vec3 WARNA[8] = {vec3(0.010, 0.011, 0.014), vec3(0.015, 0.03, 0.09), vec3(0.22, 0.02, 0.02), vec3(0.03, 0.10, 0.06), vec3(0.30, 0.22, 0.05), vec3(0.10, 0.10, 0.11), vec3(0.30, 0.05, 0.12), vec3(0.03, 0.12, 0.20)};
void vertex() {
	vec4 c = INSTANCE_CUSTOM; float k = smoothstep(0.0, 1.0, c.x); v_bagian = COLOR.r; int w = int(c.z) % 8; v_warna = WARNA[w]; v_garis = float(w == 4 || w == 7);
	if (v_bagian < 0.4 || length(VERTEX.xz) > 0.03) { float r = length(VERTEX.xz) / 0.52; VERTEX.xz *= mix(0.10, 1.0, k); VERTEX.y = mix(-0.62 * r, VERTEX.y, k); }
	vec3 tangan = c.y > 0.5 ? vec3(-0.22, 0.68, 0.30) : vec3(-0.215, 1.14, 0.35); vec3 puncak = tangan + vec3(0.13, 0.95, -0.22); vec3 a = normalize(puncak - tangan); vec3 x = normalize(cross(a, vec3(0.0, 0.0, 1.0))); vec3 z = cross(x, a); mat3 m = mat3(x, a, z);
	VERTEX = puncak + m * VERTEX - a * 0.02; NORMAL = m * NORMAL; VERTEX.z += c.w * st_lalu; v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(FRONT_FACING ? NORMAL : -NORMAL, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); float jarak = length(CAMERA_POSITION_WORLD - v_dunia); vec3 col; float kasar;
	if (v_bagian < 0.25) { col = mix(v_warna, vec3(0.55, 0.53, 0.48), v_garis * step(0.5, fract(UV.x * 0.5))) * (0.9 + 0.2 * texture(derau, UV * 3.0).r); kasar = 0.42; vec3 t = st_garis * max(dot(atas_di(v_dunia), FRONT_FACING ? -n : n), 0.0); EMISSION = FRONT_FACING ? vec3(0.0) : col * st_garis * 0.35; }
	else if (v_bagian < 0.75) { col = vec3(0.35); kasar = 0.32; METALLIC = 0.8; } else { col = vec3(0.09, 0.045, 0.02); kasar = 0.4; }
	ALBEDO = col; ROUGHNESS = kasar; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); IRRADIANCE = vec4(cahaya_rata(v_dunia, n), 1.0); RADIANCE = vec4(cahaya_rata(v_dunia, reflect(-V, n)) * 0.8, 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}
#include "cahaya_garis.gdshaderinc"
