shader_type spatial;
#include "stasiun.gdshaderinc"
// Tongkol panen terkupas: biji gigi kuda, sedikit mengilap.
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 v_dunia; varying float v_ac; varying float v_dalam;

void vertex() {
	v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_ac = INSTANCE_CUSTOM.x;
	v_dalam = INSTANCE_CUSTOM.y;
}

void fragment() {
	vec4 a = texture(warna, UV); vec4 r = texture(rinci, UV); vec2 nt = r.rg * 2.0 - 1.0;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 dp1 = dFdx(v_dunia); vec3 dp2 = dFdy(v_dunia); vec2 d1 = dFdx(UV); vec2 d2 = dFdy(UV);
	vec3 e2 = cross(dp2, n); vec3 e1 = cross(n, dp1); vec3 T = e2 * d1.x + e1 * d2.x; vec3 B = e2 * d1.y + e1 * d2.y;
	float sk = max(dot(T, T), dot(B, B));
	if (sk > 1e-26) { float iv = inversesqrt(sk) * sign(dot(n, cross(dp1, dp2))); n = normalize(n + (T * nt.x - B * nt.y) * iv); }
	float ao = mix(0.45, 1.0, clamp(v_dalam + 0.6 * dot(n, atas_di(v_dunia)), 0.0, 1.0));
	ALBEDO = a.rgb * mix(vec3(0.86, 0.80, 0.72), vec3(1.06, 1.03, 1.0), v_ac) * ao; ROUGHNESS = r.b; SPECULAR = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ao, 1.0); RADIANCE = vec4(mix(st_seberang, st_kabut, 0.5) * ao, 1.0);
	FOG = vec4(st_kabut, kabut_di(length(v_dunia - CAMERA_POSITION_WORLD)));
}

#include "cahaya_garis.gdshaderinc"
