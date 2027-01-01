shader_type spatial;
render_mode cull_back;
#include "stasiun.gdshaderinc"
#include "cahaya_nora.gdshaderinc"
// Bola mata Nora: iris di belakang kornea (dibiaskan), serat iris hazel, putih mata berpembuluh halus, bayangan kelopak, dan selaput air yang mengilap.
uniform sampler2D derau : filter_linear_mipmap, repeat_enable;
uniform mat3 kepala = mat3(1.0);              // sumbu kepala di dunia, diisi nora.gd
uniform vec2 tatap = vec2(0.0);               // arah pandang: ke kiri tokoh, ke atas (radian)
uniform float pupil = 0.46;                   // bagian jari-jari iris
uniform float buka = 1.0;                     // 1 terbuka, 0 terpejam

void vertex() { v_dunia = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 p = UV * 2.0 - 1.0; p.y = p.y; float z = sqrt(max(1.0 - dot(p, p), 0.0)); vec3 d = vec3(p, z); vec3 V = normalize(CAMERA_POSITION_WORLD - v_dunia); vec3 vk = V * kepala;      // arah pandang di ruang kepala
	float cx = cos(tatap.x); float sx = sin(tatap.x); float cy = cos(tatap.y); float sy = sin(tatap.y); mat3 ry = mat3(vec3(cx, 0.0, sx), vec3(0.0, 1.0, 0.0), vec3(-sx, 0.0, cx)); mat3 rx = mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, cy, sy), vec3(0.0, -sy, cy));
	vec3 l = rx * (ry * d); vec3 vl = rx * (ry * vk); float jr = 0.470; float rad = length(l.xy);                                    // l: bola mata dengan iris di +z
	vec3 rf = refract(-vl, normalize(mix(l, vec3(0.0, 0.0, 1.0), 0.35)), 0.75); float tb = smoothstep(jr + 0.03, jr - 0.06, rad); vec2 q = l.xy + rf.xy / max(-rf.z, 0.25) * 0.150 * tb * (1.0 - 0.6 * rad / jr); float ri = length(q) / jr; float th = atan(q.y, q.x);
	float s1 = texture(derau, vec2(th * 0.95, ri * 0.10 + 0.3)).r; float s2 = texture(derau, vec2(th * 2.6 + 0.4, ri * 0.22)).g; float s3 = texture(derau, vec2(th * 0.32, ri * 0.5)).b; float serat = 0.45 + 0.75 * smoothstep(0.30, 0.72, s1) * (0.6 + 0.8 * s2);
	vec3 dl = vec3(0.330, 0.165, 0.045); vec3 lu = vec3(0.150, 0.150, 0.070); float cincin = smoothstep(0.42, 0.66, ri + (s3 - 0.5) * 0.30); vec3 iris = mix(dl, lu, cincin) * serat * 1.25; iris *= 1.0 + 0.7 * exp(-pow(abs(ri - 0.47 - 0.05 * (s3 - 0.5)) / 0.06, 2.0)); iris *= mix(1.0, 0.16, smoothstep(0.78, 1.0, ri));
	float pu = pupil * (1.0 + 0.02 * sin(th * 9.0)); iris *= smoothstep(pu - 0.03, pu + 0.05, ri); iris *= 0.75 + 0.65 * smoothstep(0.7, -0.7, q.y / jr);                       // cahaya dari atas mengumpul di iris bawah
	float ex = abs(p.x); vec3 putih = vec3(0.70, 0.665, 0.645) * mix(vec3(1.0), vec3(0.86, 0.66, 0.60), smoothstep(0.55, 0.92, ex)); vec2 uv = p * vec2(0.9, 1.4); float ur = abs(texture(derau, uv * 0.35 + 0.1).r + 0.5 * texture(derau, uv * 0.9).g - 0.75); putih *= mix(vec3(1.0), vec3(0.92, 0.55, 0.50), smoothstep(0.035, 0.0, ur) * smoothstep(0.40, 0.85, ex) * 0.55);
	float tp = smoothstep(jr + 0.035, jr - 0.030, rad); vec3 c = mix(putih, iris, tp);
	float ao = mix(1.0, 0.30, smoothstep(0.05, 0.46, p.y)) * mix(1.0, 0.72, smoothstep(-0.22, -0.46, p.y)) * mix(1.0, 0.45, smoothstep(0.62, 0.92, ex)); c *= mix(vec3(1.0), pow(vec3(ao), vec3(0.75, 1.0, 1.1)), 0.92);
	vec3 nk = normalize(d + vec3(0.0)); vec3 kor = l; kor.xy *= 1.0 + 0.42 * smoothstep(jr + 0.06, jr - 0.12, rad); kor = normalize(kor); vec3 kk = transpose(rx * ry) * kor; vec3 n = normalize(kepala * kk); vec3 nb = normalize(kepala * nk);
	ALBEDO = c; ROUGHNESS = 0.055; SPECULAR = 0.5; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); v_ng = normalize((VIEW_MATRIX * vec4(nb, 0.0)).xyz); v_tembus = 1.0 - tp; v_lapis = 0.0; vec3 up = atas_di(v_dunia); vec3 R = reflect(-V, n); vec3 sb = normalize(cross(up, V)); vec3 lk = normalize(up * 0.62 + V * 0.70 + sb * 0.34); EMISSION = (st_ambien * 1.6 + st_garis * 0.30 * luar_ruang + cahaya_ruang * 1.2) * smoothstep(0.9955, 0.9985, dot(R, lk)) * 1.4;      // titik cahaya kecil di kornea, seperti di foto potret
	
	IRRADIANCE = vec4(rata_nora(v_dunia, normalize(nb + up * 0.35)) * (0.55 + 0.45 * ao), 1.0); float lg = smoothstep(-0.15, 0.55, dot(R, up)) * smoothstep(0.995, 0.75, dot(R, up)); RADIANCE = vec4((rata_nora(v_dunia, R) * 0.45 + (st_seberang * 1.3 + st_garis * 0.16) * lg * luar_ruang + cahaya_ruang * lg * 0.7) * mix(0.35, 1.0, ao), 1.0); FOG = vec4(st_kabut, kabut_di(length(CAMERA_POSITION_WORLD - v_dunia)));
}

void light() {
	vec3 L = LIGHT; vec3 cw = LIGHT_COLOR / 3.14159; float at = min(ATTENUATION, 0.9);
	if (LIGHT_IS_DIRECTIONAL) { L = normalize((VIEW_MATRIX * vec4(atas_di(v_dunia), 0.0)).xyz); cw = st_garis * luar_ruang * (1.0 - 0.92 * textureLod(st_awan, vec2(atan(v_dunia.y, v_dunia.x) * R_ST / KEL, 0.5 - v_dunia.z / 8000.0), 0.0).r); at = max(ATTENUATION, 0.55); }
	DIFFUSE_LIGHT += cw * (0.18 + 0.82 * clamp((dot(v_ng, L) + 0.3) / 1.3, 0.0, 1.0)) * at * 0.80;
	vec3 H = normalize(L + VIEW); float nh = max(dot(NORMAL, H), 0.0); float D = dist_ggx(nh, 0.045) * 0.25; SPECULAR_LIGHT += cw * min(D, 38.0) * (0.03 + 0.97 * pow(1.0 - clamp(dot(VIEW, H), 0.0, 1.0), 5.0)) * at;
}
