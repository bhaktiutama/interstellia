// Raster UV: segitiga (uv dalam piksel) dengan K atribut per titik ke penyangga lebar x tinggi; penyangga isi = nomor segitiga + 1.
#include <math.h>
void raster(int n, const float* uv, const float* at, int K, int W, int H, float* out, int* isi, float lebih) {
	for (int t = 0; t < n; t++) {
		const float* p = uv + t * 6; float ax = p[0], ay = p[1], bx = p[2], by = p[3], cx = p[4], cy = p[5];
		float d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (fabsf(d) < 1e-9f) continue;
		int x0 = (int)floorf(fminf(ax, fminf(bx, cx)) - 1), x1 = (int)ceilf(fmaxf(ax, fmaxf(bx, cx)) + 1), y0 = (int)floorf(fminf(ay, fminf(by, cy)) - 1), y1 = (int)ceilf(fmaxf(ay, fmaxf(by, cy)) + 1);
		if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > W - 1) x1 = W - 1; if (y1 > H - 1) y1 = H - 1;
		float e = lebih / sqrtf(fabsf(d));
		for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
			float px = x + 0.5f, py = y + 0.5f; float v = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / d, w = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / d, u = 1 - v - w;
			float m = fminf(u, fminf(v, w)); if (m < -e) continue; int k = y * W + x; if (m < 0 && isi[k]) continue;
			const float* a = at + t * 3 * K; float* o = out + k * K; for (int j = 0; j < K; j++) o[j] = u * a[j] + v * a[K + j] + w * a[2 * K + j]; isi[k] = t + 1;
		}
	}
}
