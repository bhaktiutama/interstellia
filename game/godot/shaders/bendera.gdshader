shader_type spatial;
render_mode cull_disabled;
#include "stasiun.gdshaderinc"
// Bendera di depan terminal dan umbul-umbul tiang lampu (rumus kibar versi web, copper6.md 2.8), ditambah lipatan halus. VERTEX = (0..1, 0..1, 0).
// INSTANCE_CUSTOM = (desain, jenis: 0 bendera 1 umbul, lebar, tinggi kain). Asal instans = tepi atas kain; +Z = arah kain, +Y = atas.
uniform sampler2D gambar : source_color, filter_linear_mipmap_anisotropic;
uniform float angin = 0.5;
varying vec3 v_dunia; varying flat float v_desain;

vec3 letak(vec2 q, vec4 c, float ph) {
	float g = angin;
	if (c.y < 0.5) {
		float a = (0.06 + 0.22 * g) * q.x * c.z; float w = sin(q.x * 9.0 - TIME * (4.0 + 6.0 * g) + ph + q.y * 0.8) * a + sin(q.x * 21.0 - TIME * 11.0 + q.y * 3.0 + ph) * a * 0.22;
		return vec3(w, (q.y - 1.0) * c.w - (0.12 + 0.35 * (1.0 - g)) * q.x * q.x, q.x * c.z * (1.0 - 0.05 * g));
	}
	float b = 1.0 - q.y; float w = sin(q.y * 3.0 - TIME * (2.5 + 3.0 * g) + ph) * (0.04 + 0.12 * g) * 4.0 * b * q.y + sin(TIME * 1.7 + ph) * 0.015 * b;   // batang bawah menahan ujungnya
	return vec3((q.x - 0.5) * c.z, (q.y - 1.0) * c.w, w);
}

void vertex() {
	vec4 c = INSTANCE_CUSTOM; v_desain = c.x; float ph = MODEL_MATRIX[3].x * 0.37 + MODEL_MATRIX[3].z * 0.11; vec2 q = VERTEX.xy;
	vec3 p = letak(q, c, ph); vec3 dx = letak(q + vec2(0.02, 0.0), c, ph) - p; vec3 dy = letak(q + vec2(0.0, 0.02), c, ph) - p;
	VERTEX = p; NORMAL = normalize(cross(dx, dy)); UV = vec2(q.x, 1.0 - q.y); v_dunia = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(FRONT_FACING ? NORMAL : -NORMAL, 0.0)).xyz); vec3 up = atas_di(v_dunia);
	vec3 col = texture(gambar, vec2(UV.x, (v_desain + UV.y) * 0.25)).rgb; float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	ALBEDO = col; ROUGHNESS = 0.72; SPECULAR = 0.25; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	EMISSION = col * (0.30 * st_garis * (0.35 + 0.65 * abs(dot(n, up))) + vec3(0.9, 0.7, 0.45) * 0.10 * st_malam);    // cahaya tembus kain dan lampu tiang
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n), 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.35), 1.0); FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
