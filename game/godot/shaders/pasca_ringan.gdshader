shader_type canvas_item;
render_mode unshaded, blend_mul;
// Vinyet dan butiran halus tanpa menyalin layar. Rona warnanya sendiri dipasang sebagai tabel warna 3D di tahap akhir gambar (waktu_cahaya.gd), jadi satu
// salinan dan satu baca layar penuh dihemat, dan headset mendapat rona yang sama.
uniform float vinyet = 0.22; uniform float butir = 0.016;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() { vec2 q = SCREEN_UV - 0.5; COLOR = vec4(vec3((1.0 - vinyet * smoothstep(0.10, 0.75, dot(q, q) * 2.0)) * (1.0 - butir * h(floor(FRAGCOORD.xy) + fract(TIME) * 91.7))), 1.0); }
