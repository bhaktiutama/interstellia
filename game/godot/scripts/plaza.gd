class_name Plaza
extends RefCounted
## Kegiatan di delapan alun-alun New York (tambahan di luar versi web, docs/app/gedung-bisa-dimasuki.md): truk makanan, panggung musik, meja catur, lapak buku,
## gerobak bunga, pelukis, lantai tari, tai chi, dan pasar malam di dekat kawasan cyberpunk. Tiap alun-alun punya susunan sendiri.
## Bendanya dari Plaza.glb (game/blender/scripts/kota/plaza.py); orangnya ditambahkan ke pengunjung alun-alun (alun_orang.gd).

## nama -> [batas tingkat rinci, batas tampil, rona, bayangan], bentuk yang sama dengan Kawasan.BENDA_*
const BENDA := {"pz_truk_a": [26.0, 420.0, 0.0, true], "pz_truk_b": [26.0, 420.0, 0.0, true], "pz_truk_c": [26.0, 420.0, 0.0, true], "pz_panggung": [24.0, 320.0, 0.0, true], "pz_gitar": [14.0, 60.0, 0.0, true],
	"pz_catur": [14.0, 110.0, 0.0, true], "pz_lukis": [16.0, 110.0, 0.0, true], "pz_buku": [18.0, 220.0, 0.0, true], "pz_bunga": [16.0, 160.0, 0.0, true], "pz_es": [16.0, 180.0, 0.0, true], "pz_meja": [14.0, 110.0, 0.0, true],
	"pz_lampion": [26.0, 320.0, 0.0, true], "pz_lantai": [18.0, 160.0, 0.0, false]}

## Kotak yang menahan pemain di kerangka benda: [x, z, setengah lebar, setengah dalam, tinggi]
const PADAT := {"pz_truk_a": [[-0.1, 0.0, 3.1, 1.06, 2.9], [0.45, 1.2, 1.5, 0.22, 1.2]], "pz_truk_b": [[-0.1, 0.0, 3.1, 1.06, 2.9], [0.45, 1.2, 1.5, 0.22, 1.2]], "pz_truk_c": [[-0.1, 0.0, 3.1, 1.06, 2.9], [0.45, 1.2, 1.5, 0.22, 1.2]],
	"pz_panggung": [[0.0, 0.0, 2.2, 1.5, 0.9]], "pz_catur": [[0.0, 0.0, 0.42, 0.42, 0.76], [-0.86, 0.0, 0.2, 0.2, 0.46], [0.86, 0.0, 0.2, 0.2, 0.46]], "pz_lukis": [[-0.06, 0.72, 0.4, 0.3, 1.6], [-0.75, 0.2, 0.24, 0.2, 0.72]],
	"pz_buku": [[0.0, 0.1, 1.47, 0.46, 1.1], [0.0, 1.08, 1.25, 0.2, 0.36]], "pz_bunga": [[0.0, 0.08, 0.96, 0.5, 1.1]], "pz_es": [[0.0, 0.0, 0.7, 0.44, 1.05]], "pz_meja": [[0.0, 0.0, 0.36, 0.36, 0.75]],
	"pz_lampion": [[-4.0, 0.0, 0.16, 0.16, 3.9], [4.0, 0.0, 0.16, 0.16, 3.9]], "pz_lantai": [[0.0, -2.45, 0.46, 0.16, 0.6]], "cy_lapak": [[0.0, 0.1, 1.6, 0.6, 1.0]], "md_pohon": [[0.0, 0.0, 0.4, 0.4, 2.0]], "md_bangku": [[0.0, 0.2, 1.4, 0.6, 0.55]]}

## Orang yang memakai benda itu: [x, z, arah derajat (0 = menghadap depan benda), sikap, naik, batas ramai, tokoh atau -1]
const PEMAKAI := {
	"pz_truk": [[0.0, 0.50, 0, Orang.LAYAN, 0.12, 0.02, -1], [1.15, -0.15, 200, 1, 0.12, 0.3, -1], [0.45, 2.05, 180, 3, 0.0, 0.2, -1], [0.62, 2.95, 184, 1, 0.0, 0.4, -1], [0.5, 3.85, 176, 1, 0.0, 0.55, -1], [1.35, 3.9, 262, 3, 0.0, 0.55, -1], [-1.1, 1.9, 150, 1, 0.0, 0.7, -1]],
	"pz_panggung": [[-0.55, 0.28, 0, Orang.GITAR, 0.24, 0.02, 1], [1.08, 0.04, -6, Orang.KETIK, 0.27, 0.02, 13], [0.35, -0.5, 12, Orang.GITAR, 0.24, 0.02, 5],
		[-1.9, 3.5, 160, Orang.TEPUK, 0.0, 0.3, -1], [-0.9, 3.2, 172, 1, 0.0, 0.15, -1], [0.1, 3.6, 182, Orang.TEPUK, 0.0, 0.2, -1], [1.0, 3.3, 190, 1, 0.0, 0.45, -1], [2.0, 3.7, 202, Orang.JOGET, 0.0, 0.5, -1],
		[-1.5, 4.7, 168, 1, 0.0, 0.5, -1], [-0.4, 4.6, 178, Orang.JOGET, 0.0, 0.35, 15], [0.5, 4.8, 184, Orang.TEPUK, 0.0, 0.6, -1], [1.5, 4.9, 194, 3, 0.0, 0.7, -1], [2.4, 4.9, 250, 1, 0.0, 0.7, -1]],
	"pz_catur": [[-0.84, 0.0, 90, Orang.MAKAN, 0.01, 0.25, -1], [0.84, 0.0, -90, Orang.MAKAN, 0.01, 0.25, -1], [0.25, 1.15, 186, 1, 0.0, 0.62, -1]],
	"pz_lukis": [[0.0, 0.0, 0, Orang.LUKIS, 0.0, 0.25, -1], [0.95, -0.85, -18, 1, 0.0, 0.5, -1]],
	"pz_buku": [[0.1, -0.78, 0, Orang.LAYAN, 0.0, 0.1, -1], [-0.1, 1.72, 176, 1, 0.0, 0.35, -1], [0.55, 1.75, 184, 3, 0.0, 0.6, -1], [-1.35, 1.75, 150, 1, 0.0, 0.5, -1]],
	"pz_bunga": [[1.35, 0.35, 30, 3, 0.0, 0.1, -1], [1.55, 1.30, 200, 1, 0.0, 0.5, -1], [-0.2, 1.35, 178, 1, 0.0, 0.6, -1]],
	"pz_es": [[0.0, -0.74, 0, Orang.LAYAN, 0.0, 0.1, -1], [-0.1, 1.0, 180, 1, 0.0, 0.3, 14], [0.55, 1.15, 188, 1, 0.0, 0.3, 15], [1.1, 1.5, 205, 3, 0.0, 0.3, 8]],
	"pz_meja": [[0.0, -0.66, 0, Orang.MAKAN, 0.0, 0.5, -1], [0.0, 0.66, 180, Orang.MAKAN, 0.0, 0.65, -1]],
	"pz_lantai": [[-1.3, -0.7, 20, Orang.JOGET, 0.03, 0.2, -1], [0.1, -1.0, -10, Orang.JOGET, 0.03, 0.25, -1], [1.4, -0.5, -40, Orang.JOGET, 0.03, 0.35, -1], [-0.7, 0.7, 160, Orang.JOGET, 0.03, 0.3, -1], [0.8, 0.9, 200, Orang.JOGET, 0.03, 0.5, -1], [1.9, 1.3, 230, Orang.JOGET, 0.03, 0.6, -1],
		[-3.1, 0.4, 85, Orang.TEPUK, 0.0, 0.35, -1], [-3.2, -0.7, 75, 1, 0.0, 0.5, -1], [3.15, 0.0, 270, 3, 0.0, 0.45, -1], [3.2, 1.0, 262, Orang.TEPUK, 0.0, 0.55, -1], [0.3, 2.7, 182, 1, 0.0, 0.6, -1], [1.2, 2.8, 190, Orang.TEPUK, 0.0, 0.7, -1]],
	"cy_lapak": [[0.0, -0.78, 0, Orang.LAYAN, 0.0, 0.1, -1], [-0.7, 1.25, 180, 1, 0.0, 0.35, -1], [0.1, 1.3, 176, 3, 0.0, 0.3, -1], [0.85, 1.25, 184, 1, 0.0, 0.5, -1]],
	"md_bangku": [[-0.62, 0.86, 0, 2, 0.0, 0.4, -1], [0.70, 0.86, 0, 2, 0.0, 0.55, -1]],
	"taichi": [[0.0, 2.6, 180, Orang.TAICHI, 0.0, 0.25, 5]],
	"pengamen": [[0.0, 0.0, 0, Orang.GITAR, 0.0, 0.15, 1], [-0.9, 2.3, 158, 1, 0.0, 0.3, -1], [0.1, 2.5, 182, Orang.TEPUK, 0.0, 0.35, -1], [1.0, 2.2, 204, 1, 0.0, 0.5, -1], [0.6, 3.2, 190, 3, 0.0, 0.6, -1]]}

## Susunan tiap alun-alun: pusatnya (s, za), lalu [benda, x, z, arah derajat]. Arah 0 = muka benda ke za yang membesar.
const SUSUNAN := [
	{"c": Vector2(156.4, 460.0), "isi": [["pz_truk_a", -10.5, -15.2, 0], ["pz_truk_b", -1.5, -15.2, 0], ["pz_truk_c", 15.4, -5.0, -90], ["pz_panggung", -2.0, 15.2, 180], ["pz_es", 14.5, 9.5, -90], ["pz_lampion", -5.0, -5.6, 0], ["pz_lampion", 5.0, -5.6, 0],
		["pz_meja", -13.0, -3.5, 20], ["pz_meja", -9.5, -2.0, 75], ["pz_meja", -6.0, -3.8, 130], ["pz_meja", -2.5, -2.2, 10], ["pz_meja", 1.2, -3.6, 95], ["pz_meja", 5.0, -2.2, 40], ["pz_meja", -12.0, 1.6, 110], ["pz_meja", 7.8, 2.0, 160], ["pz_bunga", -12.0, 8.4, 90]]},
	{"c": Vector2(40.7, 657.4), "isi": [["pz_lukis", -9.6, -12.5, 32], ["pz_bunga", 8.8, -14.5, 0], ["pengamen", -9.0, 11.8, 130], ["pz_es", 9.8, 12.5, 180]]},
	{"c": Vector2(95.6, 712.5), "isi": [["pz_catur", -17.0, -9.0, 0], ["pz_catur", -17.0, -5.0, 0], ["pz_catur", -13.2, -9.0, 0], ["pz_catur", -13.2, -5.0, 0], ["taichi", 7.0, -7.0, 0], ["pz_buku", -12.0, 12.5, 180], ["pz_truk_c", 1.5, 13.6, 180], ["pz_meja", -3.0, 6.0, 30],
		["pz_meja", 0.5, 7.0, 100], ["pz_meja", 4.0, 5.8, 65], ["pz_meja", 7.5, 7.4, 150], ["pz_lukis", 17.2, 4.0, -60], ["pz_es", 17.0, 11.5, -90], ["pz_lampion", 1.5, 3.4, 0]]},
	{"c": Vector2(279.8, 461.9), "isi": [["pz_truk_c", -6.0, -13.6, 0], ["md_pohon", -8.0, 0.0, 0], ["md_pohon", 0.0, 0.0, 0], ["md_pohon", 8.0, 0.0, 0], ["md_bangku", -4.0, -1.6, 180], ["md_bangku", 4.0, -1.6, 180], ["md_bangku", -4.0, 1.6, 0], ["md_bangku", 4.0, 1.6, 0],
		["taichi", 6.0, -9.0, 0], ["pz_meja", -12.5, -7.0, 15], ["pz_meja", -9.0, -6.4, 80], ["pz_meja", -5.2, -7.2, 140], ["pz_lukis", -12.0, 8.0, 60], ["pz_panggung", 6.5, 13.4, 180], ["pz_bunga", -7.0, 13.8, 180]]},
	{"c": Vector2(-332.1, 404.1), "isi": [["pz_lantai", 0.0, 0.0, 0], ["pz_truk_b", -8.5, -12.6, 0], ["pz_es", 7.5, -12.6, 0], ["pz_catur", -14.0, 2.0, 90], ["pz_catur", -14.0, 6.5, 90], ["pz_meja", -11.5, -6.0, 20], ["pz_meja", -7.0, -5.8, 95], ["pz_meja", -2.5, -7.0, 60], ["pz_buku", 9.5, 12.0, 180],
		["pz_lampion", 0.0, -3.9, 0], ["pz_lampion", 0.0, 4.4, 0]]},
	{"c": Vector2(-205.7, 534.8), "isi": [["pengamen", 5.0, -10.5, 0], ["pz_meja", -6.5, 0.5, 15], ["pz_meja", -3.0, 2.0, 85], ["pz_meja", 0.8, 0.8, 130], ["pz_meja", 4.5, 2.2, 50], ["pz_meja", -7.6, 4.6, 100], ["pz_meja", -8.4, 8.6, 0], ["pz_meja", 4.0, 6.8, 160],
		["pz_truk_c", -3.0, 11.6, 180], ["pz_bunga", 10.5, -9.0, -90], ["pz_lukis", -11.0, -8.0, 90], ["pz_lampion", 0.0, 3.8, 0]]},
	{"c": Vector2(-149.0, 534.8), "isi": [["cy_lapak", -14.0, -10.5, 0], ["cy_lapak", -9.5, -10.5, 0], ["cy_lapak", -5.0, -10.5, 0], ["cy_lapak", -0.4, -10.5, 0], ["cy_lapak", 9.6, -10.5, 0], ["cy_lapak", -14.0, 10.5, 180], ["cy_lapak", -9.5, 10.5, 180], ["pz_truk_b", 11.0, 11.2, 180],
		["pz_lampion", -12.0, -6.4, 0], ["pz_lampion", -4.0, -6.4, 0], ["pz_lampion", 4.0, -6.4, 0], ["pz_lampion", -8.0, 6.0, 0], ["pz_lampion", 0.0, 6.0, 0], ["pz_lantai", 9.5, 0.5, 0],
		["pz_meja", -14.0, -2.5, 30], ["pz_meja", -10.5, -1.0, 90], ["pz_meja", -7.0, -2.6, 145], ["pz_meja", -3.5, -0.8, 10], ["pz_meja", -12.0, 3.0, 70], ["pz_meja", -6.0, 3.2, 120], ["pz_meja", 0.4, -2.4, 55]]},
	{"c": Vector2(-40.3, 534.8), "isi": [["pz_buku", -7.5, -9.8, 0], ["pz_buku", -2.5, -9.8, 0], ["pz_buku", 2.5, -9.8, 0], ["pz_catur", -7.0, 1.0, 90], ["pz_catur", -3.0, 1.0, 90], ["pz_lukis", 6.5, -2.0, -30], ["pz_es", 6.5, 10.5, 180], ["pz_meja", 1.5, 4.0, 25], ["pz_meja", 5.0, 5.4, 110],
		["pz_bunga", -5.5, 11.2, 180], ["pz_lampion", -2.5, -5.0, 0]]}]

static var orang: Array = []                              # tiap alun-alun: [pusat, Array orang]; dibaca alun_orang.gd


static func _dunia(c: Vector2, a: float, x: float, z: float) -> Vector2:
	return c + Vector2(x * cos(a) + z * sin(a), -x * sin(a) + z * cos(a))


## Dipanggil kawasan.gd sebelum daftar bendanya ditutup.
static func susun(kw: Kawasan) -> void:
	orang = []
	for no in range(SUSUNAN.size()):
		var c: Vector2 = SUSUNAN[no]["c"]
		var rn := RandomNumberGenerator.new()
		rn.seed = 4401 + no * 97
		var isi := []
		for q in SUSUNAN[no]["isi"]:
			var nm: String = q[0]
			var a := deg_to_rad(float(q[3]))
			var p := c + Vector2(q[1], q[2])
			if BENDA.has(nm) or Kawasan.BENDA_CY.has(nm) or Kawasan.BENDA_MD.has(nm):
				kw._taruh(nm, p.x, p.y, kw.peta.tinggi(p.x, p.y), a)
			for k in PADAT.get(nm, []):
				var w := _dunia(p, a, k[0], k[1])
				var ca := absf(cos(a))
				var sa := absf(sin(a))
				kw._kol.append_array([fposmod(w.x, Stasiun.KEL), w.y, k[2] * ca + k[3] * sa, k[2] * sa + k[3] * ca, k[4]])
			var daftar: Array = PEMAKAI.get("pz_truk" if nm.begins_with("pz_truk") else nm, [])
			if nm == "taichi":                                  # pelatih di depan, tiga baris di hadapannya, bergerak serempak
				daftar = daftar.duplicate()
				for i in range(9):
					daftar.append([(i % 3 - 1) * 1.9, -(i / 3) * 1.8, 0, Orang.TAICHI, 0.0, 0.25 + 0.05 * i, -1])
			for o in daftar:
				var w := _dunia(p, a, o[0], o[1])
				if o[3] == Orang.GITAR:                             # gitar di tangan pemainnya, seukuran badannya
					kw._taruh("pz_gitar", w.x, w.y, kw.peta.tinggi(w.x, w.y) + o[4], a + deg_to_rad(float(o[2])), Vector3.ONE * (1.0 if o[6] == 1 else 1.018))
				isi.append({"s": w.x, "za": w.y, "hd": a + deg_to_rad(float(o[2])), "pose": o[3], "laju": 0.0, "fase": rn.randf() if o[3] != Orang.TAICHI else 0.5 if o[2] == 180 else 0.0, "tokoh": o[6] if o[6] >= 0 else rn.randi() % 14,
					"benih": rn.randi() % 256, "thr": o[5], "naik": o[4]})
		orang.append([c, isi])


## Orang yang memakai benda di alun-alun berpusat c.
static func di(c: Vector2) -> Array:
	for q in orang:
		if Vector2(Stasiun.bungkus(q[0].x - c.x), q[0].y - c.y).length() < 12.0:
			return q[1]
	return []
