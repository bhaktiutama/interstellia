shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "stasiun.gdshaderinc"
// Inti garis matahari: tabung jari-jari 6 m di sumbu silinder (versi web tahap 5). Tabung tidak pernah lebih tipis dari 1,3 piksel supaya tidak berkedip di kejauhan;
// yang ditebalkan diredupkan sebanding, jadi jumlah cahayanya tetap.
varying float v_tipis; varying float v_z;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 mt = INV_VIEW_MATRIX[3].xyz; v_z = w.z;
	float px = 2.0 * length(vec3(0.0, 0.0, w.z) - mt) / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y); float r = max(6.0, px * 0.65); v_tipis = 6.0 / r;
	w.xy = normalize(VERTEX.xy + vec2(1e-6)) * r * clamp(length(VERTEX.xy), 0.0, 1.0); VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

void fragment() {
	float kuat = dot(st_garis, vec3(0.33)); vec3 rona = st_garis / max(max(st_garis.r, st_garis.g), 1e-3);
	float ruas = smoothstep(0.0, 1.5, abs(mod(v_z + 3920.0, 98.0) - 49.0) - 0.0);                      // sambungan tabung tiap 98 m, hanya terbaca dari dekat
	float redup = mix(1.0, mix(0.55, 1.0, ruas), 1.0 - smoothstep(60.0, 500.0, length(CAMERA_POSITION_WORLD - vec3(0.0, 0.0, v_z))));
	ALBEDO = rona * (0.10 + 11.0 * kuat) * v_tipis * redup;
}
