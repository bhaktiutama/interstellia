// Cahaya di luar stasiun: Matahari dari DirectionalLight3D "SuryaLuar" (berbayangan), pantulan Saturnus, dan ambien bintang.
global uniform vec3 st_saturnus;   // arah Saturnus (kerangka inersia)
global uniform float st_putar;     // sudut putaran stasiun
uniform sampler2D panel_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D panel_m : filter_linear_mipmap_anisotropic, repeat_enable;

vec3 arah_saturnus() { float c = cos(st_putar), s = sin(st_putar); vec3 d = st_saturnus; return vec3(d.x * c + d.y * s, -d.x * s + d.y * c, d.z); }
vec3 ambien_luar(vec3 n) { return vec3(0.016, 0.018, 0.024) + vec3(0.09, 0.068, 0.04) * max(dot(n, arah_saturnus()), 0.0); }
vec3 pantul_luar(vec3 r) { return vec3(0.010, 0.011, 0.014) + vec3(0.55, 0.43, 0.27) * smoothstep(0.90, 0.99, dot(r, arah_saturnus())); }
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float h31(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
