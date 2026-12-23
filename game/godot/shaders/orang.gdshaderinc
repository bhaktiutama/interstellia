// Gerak tokoh dari tekstur matriks kulit (Gerak.bin): baris = bingkai, 22 tulang x 3 teksel. Dipakai badan, rambut, dan bayangannya.
// INSTANCE_CUSTOM = (klip + 16 x benih, fase, laju fase per detik, laju maju m/detik); st_lalu = detik sejak potret terakhir.
global uniform float st_lalu;
uniform sampler2D gerak : filter_nearest, repeat_disable;
uniform int baris_tokoh = 0;                  // baris pertama tokoh ini
const int AWAL[8] = {0, 32, 80, 128, 160, 192, 224, 256}; const int JUMLAH[8] = {32, 48, 48, 32, 32, 32, 32, 32};
varying mat3 v_kulit; varying vec3 v_dunia; varying vec4 v_c; varying vec3 v_atas_w; varying vec3 v_bawah_w; varying float v_benih;

mat4 satu(int b, int r) { return mat4(texelFetch(gerak, ivec2(b * 3, r), 0), texelFetch(gerak, ivec2(b * 3 + 1, r), 0), texelFetch(gerak, ivec2(b * 3 + 2, r), 0), vec4(0.0)); }   // kolom = baris matriks kulit
mat4 matriks(vec4 bi, vec4 bw, int r0, int r1, float f) {
	mat4 m = mat4(vec4(0.0), vec4(0.0), vec4(0.0), vec4(0.0));
	for (int i = 0; i < 4; i++) { if (bw[i] > 0.004) { int b = int(bi[i] * 255.0 + 0.5); m += (satu(b, r0) * (1.0 - f) + satu(b, r1) * f) * bw[i]; } }
	return m;
}
mat3 gerakkan(vec4 cust, vec4 bi, vec4 bw, inout vec3 v, inout vec3 n) {
	int k = int(cust.x) % 16; float fase = fract(cust.y + cust.z * st_lalu) * float(JUMLAH[k]); int a = int(fase); int r = baris_tokoh + AWAL[k];
	mat4 m = matriks(bi, bw, r + a, r + (a + 1) % JUMLAH[k], fract(fase)); v = (vec4(v, 1.0) * m).xyz; v.z += cust.w * st_lalu; mat3 ku = transpose(mat3(m[0].xyz, m[1].xyz, m[2].xyz)); n = normalize(ku * n + vec3(0.0, 1e-5, 0.0)); return ku;
}
