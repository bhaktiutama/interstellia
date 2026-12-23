shader_type spatial;
#include "stasiun.gdshaderinc"
// Tanah olahan petak pemain. air 0..1 = lembap; basah menyebar dari pita tetes di sisi tiap baris, celah lebih dulu gelap.
uniform sampler2D warna : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rinci : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
instance uniform float air = 0.0;
instance uniform float siram = 0.0;        // 1 sesaat setelah disiram: genangan tipis di celah
varying vec3 v_dunia; varying vec2 v_l;

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_l = VERTEX.xz; }

void fragment() {
	vec4 a = texture(warna, UV); vec4 r = texture(rinci, UV);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 up = atas_di(v_dunia); vec3 T = vec3(up.y, -up.x, 0.0); vec2 nt = r.rg * 2.0 - 1.0;
	float jarak = length(v_dunia - CAMERA_POSITION_WORLD);
	vec2 P = vec2(mod(atan(v_dunia.y, v_dunia.x) * R_ST, KEL), v_dunia.z + 4000.0);
	float d1 = texture(derau, P / 1.9).g; float d2 = texture(derau, P / 0.5).b;
	// jarak ke pita tetes; penetes tiap 30 cm
	float x = v_l.x - 0.085; float bx = min(min(abs(x + 0.76), abs(x)), abs(x - 0.76));
	float bz = abs(fract(v_l.y / 0.30) - 0.5) * 0.30; float jt = length(vec2(bx, bz * 0.55)) + (d1 - 0.5) * 0.14 + (d2 - 0.5) * 0.03;
	jt += max(abs(v_l.y) - 0.60, 0.0) * 0.8;                        // di luar baris tanam pita tidak berlubang
	float jr = mix(-0.08, 0.34, sqrt(clamp(air, 0.0, 1.0)));
	float basah = 1.0 - smoothstep(jr - 0.05, jr + 0.05, jt - (0.5 - a.a) * 0.05);
	vec3 col = a.rgb * mix(vec3(1.0), vec3(0.44, 0.41, 0.38), basah);
	float kasar = mix(r.b, 0.62, basah);
	float genang = basah * siram * (1.0 - smoothstep(0.24, 0.36, a.a + (d2 - 0.5) * 0.06));
	col = mix(col, vec3(0.030, 0.024, 0.018), genang); kasar = mix(kasar, 0.07, genang);
	n = normalize(n + (T * nt.x - vec3(0.0, 0.0, 1.0) * nt.y) * mix(1.0, 0.05, genang) / max(sqrt(max(1.0 - dot(nt, nt), 0.0)), 0.35));
	float ro = mix(r.a, 1.0, genang);
	ALBEDO = col * mix(1.0, ro, 0.8); ROUGHNESS = kasar; SPECULAR = 0.4;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	IRRADIANCE = vec4(cahaya_rata(v_dunia, n) * ro, 1.0);
	RADIANCE = vec4(mix(st_seberang, st_kabut, 0.45) * ro, 1.0);
	FOG = vec4(st_kabut, kabut_di(jarak));
}

#include "cahaya_garis.gdshaderinc"
