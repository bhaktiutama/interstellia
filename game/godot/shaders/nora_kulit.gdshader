shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "cahaya_nora.gdshaderinc"
// Kulit Nora: atlas 2048, pori halus dari dekat, kerut yang muncul bersama ekspresi, dan cahaya yang merambat di bawah kulit.
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;      // RG normal singgung, B kasar
uniform sampler2D kerut : filter_linear_mipmap, repeat_disable;                                    // RG kerut senyum, BA kerut dahi (atas) dan antara alis (bawah)
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform vec3 kerut_kuat = vec3(0.0);          // senyum, alis naik, alis turun
uniform float ubin = 42.0;                    // pori kecil berulang
uniform float basah = 0.0;
varying float v_basah;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 u = UV; vec4 w = texture(warna, u); vec4 r = texture(rinci, u); float jarak = length(CAMERA_POSITION_WORLD - v_dunia); float dkt = 1.0 - smoothstep(0.5, 2.2, jarak);
	vec2 q = r.rg * 2.0 - 1.0; vec4 k = texture(kerut, u) * 2.0 - 1.0; float atas_ = step(u.x, 486.0 / 1024.0); q += k.rg * kerut_kuat.x + k.ba * mix(kerut_kuat.z, kerut_kuat.y, atas_);
	vec2 e = vec2(1.0 / 512.0, 0.0); vec2 ud = u * ubin; float a = texture(derau, ud).r; q += vec2(a - texture(derau, ud + e.xy).r, a - texture(derau, ud + e.yx).r) * 0.55 * dkt * (0.4 + 0.6 * w.a);
	vec3 n0 = normalize(NORMAL); vec3 nv = normalize(TANGENT * q.x + BINORMAL * q.y + n0 * sqrt(max(1.0 - dot(q, q), 0.05))); float tb = smoothstep(0.16, 0.7, w.a);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(nv, 0.0)).xyz); vec3 ng = normalize((INV_VIEW_MATRIX * vec4(n0, 0.0)).xyz); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 up = atas_di(v_dunia); float fr = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 4.0);
	ALBEDO = w.rgb; ROUGHNESS = clamp(r.b + 0.05 * (a - 0.5) * dkt, 0.14, 1.0); SPECULAR = 0.42; NORMAL = nv; v_ng = n0; v_tembus = tb; v_lapis = 0.30;
	float bwh = 0.50 + 0.58 * smoothstep(0.05, 0.95, dot(ng, up) * 0.5 + 0.5);
	vec3 ir = mix(rata_nora(v_dunia, n), rata_nora(v_dunia, normalize(mix(n, ng, 0.7))) * vec3(1.05, 1.0, 0.97), tb * vec3(0.8, 0.4, 0.2)); IRRADIANCE = vec4(ir * mix(bwh, 1.0, 0.35 * tb), 1.0);
	RADIANCE = vec4((rata_nora(v_dunia, reflect(-V, n)) * 0.55 + st_seberang * 0.10 * luar_ruang) * (0.5 + 0.5 * bwh), 1.0);
	EMISSION = w.rgb * tb * vec3(0.16, 0.045, 0.02) * (st_garis * 0.35 * luar_ruang + st_ambien * 0.4 + cahaya_ruang * 0.4) * (0.15 + 0.85 * fr); FOG = vec4(st_kabut, kabut_di(jarak));
}

void light() {
	vec3 bagi = v_tembus * vec3(0.75, 0.34, 0.14); vec3 lilit = v_tembus * vec3(0.24, 0.10, 0.05); vec3 L = LIGHT; vec3 cw = LIGHT_COLOR / 3.14159; vec3 at; vec3 dd;
	if (LIGHT_IS_DIRECTIONAL) {
		cw = st_garis * luar_ruang * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r); L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); vec3 Z = (VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz; float d = dot(NORMAL, L); float nz = dot(NORMAL, Z);
		vec3 q = (mix(vec3(d), vec3(dot(v_ng, L)), bagi) + lilit) / (1.0 + lilit); dd = max(vec3(garis_di(q.r, nz), garis_di(q.g, nz), garis_di(q.b, nz)), vec3(0.05)); at = pow(vec3(mix(max(ATTENUATION, 0.62), ATTENUATION, smoothstep(0.05, 0.4, d))), 1.0 - v_tembus * vec3(0.25, 0.0, -0.06));
	} else { float d = dot(NORMAL, LIGHT); dd = clamp((mix(vec3(d), vec3(dot(v_ng, LIGHT)), bagi) + lilit) / (1.0 + lilit), vec3(0.0), vec3(1.0)); at = vec3(min(ATTENUATION, 0.9)); }
	DIFFUSE_LIGHT += cw * dd * at;
	vec3 H = normalize(L + VIEW); float nh = max(dot(NORMAL, H), 0.0); float fk = 0.032 + 0.968 * pow(1.0 - clamp(dot(VIEW, H), 0.0, 1.0), 5.0); float a = max(ROUGHNESS * ROUGHNESS, 0.01); float D = mix(dist_ggx(nh, a), dist_ggx(nh, a * 0.38), v_lapis * v_tembus);
	SPECULAR_LIGHT += cw * min(D * 0.25, 24.0) * fk * max(dot(NORMAL, L), 0.0) * at.g;
}
