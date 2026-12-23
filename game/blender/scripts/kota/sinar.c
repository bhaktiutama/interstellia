// Pelacak sinar kecil untuk memanggang cahaya: BVH belah tengah, banyak sinar sekaligus. Dipakai sinar.py lewat ctypes.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float lo[3], hi[3]; int kiri, n; } Simpul;
typedef struct { Simpul *s; int ns, *urut; float *t; } Bvh;
static float *C;
static int SB;
static int banding(const void *a, const void *b) { float x = C[*(int *)a * 3 + SB], y = C[*(int *)b * 3 + SB]; return x < y ? -1 : x > y; }
static void susun(Bvh *b, int no, int aw, int n) {
	Simpul *s = &b->s[no]; float cl[3] = {1e30f, 1e30f, 1e30f}, ch[3] = {-1e30f, -1e30f, -1e30f};
	for (int k = 0; k < 3; k++) { s->lo[k] = 1e30f; s->hi[k] = -1e30f; }
	for (int i = aw; i < aw + n; i++) for (int k = 0; k < 3; k++) {
		int f = b->urut[i]; for (int v = 0; v < 3; v++) { float x = b->t[f * 9 + v * 3 + k]; if (x < s->lo[k]) s->lo[k] = x; if (x > s->hi[k]) s->hi[k] = x; }
		float c = C[f * 3 + k]; if (c < cl[k]) cl[k] = c; if (c > ch[k]) ch[k] = c;
	}
	if (n <= 4) { s->n = n; s->kiri = aw; return; }
	SB = 0; for (int k = 1; k < 3; k++) if (ch[k] - cl[k] > ch[SB] - cl[SB]) SB = k;
	float tg = 0.5f * (cl[SB] + ch[SB]); int m = aw;
	for (int i = aw; i < aw + n; i++) if (C[b->urut[i] * 3 + SB] < tg) { int q = b->urut[i]; b->urut[i] = b->urut[m]; b->urut[m++] = q; }
	if (m == aw || m == aw + n) { qsort(b->urut + aw, n, sizeof(int), banding); m = aw + n / 2; }
	int ki = b->ns; b->ns += 2; s->n = 0; s->kiri = ki;
	susun(b, ki, aw, m - aw); susun(b, ki + 1, m, aw + n - m);
}
void *bvh_buat(const float *tri, int nt) {
	Bvh *b = malloc(sizeof(Bvh)); b->t = malloc(nt * 36); memcpy(b->t, tri, nt * 36); b->urut = malloc(nt * 4); b->s = malloc(sizeof(Simpul) * (2 * nt + 2)); C = malloc(nt * 12);
	for (int i = 0; i < nt; i++) { b->urut[i] = i; for (int k = 0; k < 3; k++) C[i * 3 + k] = (tri[i * 9 + k] + tri[i * 9 + 3 + k] + tri[i * 9 + 6 + k]) / 3; }
	b->ns = 1; susun(b, 0, 0, nt); free(C); return b;
}
void bvh_buang(Bvh *b) { free(b->t); free(b->urut); free(b->s); free(b); }
void bvh_lacak(const Bvh *b, const float *o, const float *d, const float *tm, int n, int apa_saja, int *hf, float *ht) {
	for (int r = 0; r < n; r++) {
		const float *O = o + r * 3, *D = d + r * 3; float iv[3], best = tm[r]; int hit = -1, tum[96], p = 0; tum[p++] = 0;
		for (int k = 0; k < 3; k++) iv[k] = 1.0f / (fabsf(D[k]) < 1e-9f ? 1e-9f : D[k]);
		while (p) {
			const Simpul *s = &b->s[tum[--p]]; float a = 0, z = best;
			for (int k = 0; k < 3; k++) { float x = (s->lo[k] - O[k]) * iv[k], y = (s->hi[k] - O[k]) * iv[k]; if (x > y) { float q = x; x = y; y = q; } if (x > a) a = x; if (y < z) z = y; }
			if (a > z * 1.0001f + 1e-6f) continue;
			if (!s->n) { int jauh = D[0] * (b->s[s->kiri].lo[0] - b->s[s->kiri + 1].lo[0]) + D[1] * (b->s[s->kiri].lo[1] - b->s[s->kiri + 1].lo[1]) + D[2] * (b->s[s->kiri].lo[2] - b->s[s->kiri + 1].lo[2]) > 0; tum[p++] = s->kiri + (jauh ? 0 : 1); tum[p++] = s->kiri + (jauh ? 1 : 0); continue; }
			for (int i = 0; i < s->n; i++) {
				int f = b->urut[s->kiri + i]; const float *T = b->t + f * 9; float e1[3], e2[3], q[3], t0[3], pv[3];
				for (int k = 0; k < 3; k++) { e1[k] = T[3 + k] - T[k]; e2[k] = T[6 + k] - T[k]; t0[k] = O[k] - T[k]; }
				pv[0] = D[1] * e2[2] - D[2] * e2[1]; pv[1] = D[2] * e2[0] - D[0] * e2[2]; pv[2] = D[0] * e2[1] - D[1] * e2[0];
				float dt = e1[0] * pv[0] + e1[1] * pv[1] + e1[2] * pv[2]; if (fabsf(dt) < 1e-12f) continue; float id = 1 / dt;
				float u = (t0[0] * pv[0] + t0[1] * pv[1] + t0[2] * pv[2]) * id; if (u < -1e-5f || u > 1.00001f) continue;
				q[0] = t0[1] * e1[2] - t0[2] * e1[1]; q[1] = t0[2] * e1[0] - t0[0] * e1[2]; q[2] = t0[0] * e1[1] - t0[1] * e1[0];
				float v = (D[0] * q[0] + D[1] * q[1] + D[2] * q[2]) * id; if (v < -1e-5f || u + v > 1.00001f) continue;
				float t = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) * id; if (t > 1e-5f && t < best) { best = t; hit = f; if (apa_saja) { p = 0; break; } }
			}
		}
		hf[r] = hit; ht[r] = best;
	}
}
