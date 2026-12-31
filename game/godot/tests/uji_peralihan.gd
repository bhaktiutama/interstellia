extends Node
## Uji peralihan antarjenis bangunan (scripts/peralihan.gd, docs/app/peralihan-kota.md):
##   godot --headless --path game/godot res://tests/uji_peralihan.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


## [s, za, naik, w, t, d, g] tiap bangunan
func baca(d: PackedFloat32Array) -> Array:
	var a := []
	for i in range(0, d.size(), 20):
		var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
		a.append([Stasiun.bungkus(k.x), k.y, k.z, Vector3(d[i], d[i + 4], d[i + 8]).length(), Vector3(d[i + 1], d[i + 5], d[i + 9]).length(), Vector3(d[i + 2], d[i + 6], d[i + 10]).length(), int(d[i + 16] + 0.5)])
	return a


func _ready() -> void:
	Setelan.uji = true
	var p := Peta.new()
	add_child(p)
	p.muat()
	var c := Peralihan.catatan
	print(c)
	cek("ada bangunan yang disesuaikan", c["sedang"] > 400 and c["menara"] > 20 and c["warna"] > 500)
	cek("rumah tidak berubah tinggi", c["rumah"] == 0)
	var geser := 0
	var tengara := 0
	var ekstrem := 0
	var lama := []
	var baru := []
	for nm in ["gedung_flat", "gedung_gable", "gedung_gablez", "gedung_hip"]:
		var a := baca(p.blok(nm + ".b").to_float32_array())
		var b := baca(p._set[nm]["data"])
		for i in range(a.size()):
			if b[i][3] <= 0.0 or a[i][3] <= 0.0:                # disaring mahkota gedung
				continue
			var x: Array = a[i]
			var y: Array = b[i]
			if absf(Stasiun.bungkus(x[0] - y[0])) > 0.05 or absf(x[1] - y[1]) > 0.05 or absf(x[3] - y[3]) > 0.05 or absf(x[5] - y[5]) > 0.05 or x[6] != y[6]:
				geser += 1
			if absf(x[4] - y[4]) > 0.05 and x[6] != 14:
				if maxf(Kawasan.kadar(0, x[0], x[1]), Kawasan.kadar(1, x[0], x[1])) > 0.0 or Peralihan.TETAP.any(func(q) -> bool: return absf(Stasiun.bungkus(x[0] - q[0])) < q[2] and absf(x[1] - q[1]) < q[2]):
					tengara += 1
				if y[4] < 8.0 or y[4] / x[4] > 3.2 or y[4] / x[4] < 0.4:
					ekstrem += 1
					print("janggal ", x, " -> ", y)
			if x[6] in [0, 1, 2, 3, 11, 12, 13] and x[1] > 0.0:
				lama.append([x[0], x[1], x[2] + x[4]])
				baru.append([y[0], y[1], y[2] + y[4]])
	cek("letak, lebar, dan jenis bangunan sama dengan versi web", geser == 0, "%d berbeda" % geser)
	cek("tempat yang dikenal dan kedua kawasan tidak tersentuh", tengara == 0, "%d tersentuh" % tengara)
	cek("tidak ada tinggi yang janggal", ekstrem == 0, "%d janggal" % ekstrem)
	# loncatan tinggi ke tetangga terdekat harus lebih kecil daripada versi web
	var pt := {}
	for i in range(lama.size()):
		var k := Vector2i(int(floor(lama[i][0] / 40.0)), int(floor(lama[i][1] / 40.0)))
		if not pt.has(k):
			pt[k] = []
		pt[k].append(i)
	var jl := [0, 0]
	var psg := 0
	for k in pt:
		for i: int in pt[k]:
			for a in range(-1, 2):
				for b in range(-1, 2):
					for j: int in pt.get(k + Vector2i(a, b), []):
						if j <= i or Vector2(lama[i][0] - lama[j][0], lama[i][1] - lama[j][1]).length() > 40.0:
							continue
						psg += 1
						for q in range(2):
							var h: Array = [lama, baru][q]
							var r: float = maxf(h[i][2], h[j][2]) / maxf(minf(h[i][2], h[j][2]), 1.0)
							if r > 2.4:
								jl[q] += 1
	cek("tetangga dengan beda tinggi mencolok berkurang", jl[1] < jl[0] * 0.90, "%d menjadi %d dari %d pasangan" % [jl[0], jl[1], psg])
	# kotak tabrakan ikut berubah
	var kol := p._kol_data
	var ada := {}
	for i in range(0, kol.size() - 4, 5):
		ada["%d %d %d" % [roundi(Stasiun.bungkus(kol[i])), roundi(kol[i + 1]), roundi(kol[i + 4])]] = true
	var dulu := {}
	var kl := p.blok("kolisi").to_float32_array()
	for i in range(0, kl.size() - 4, 5):
		dulu["%d %d %d" % [roundi(Stasiun.bungkus(kl[i])), roundi(kl[i + 1]), roundi(kl[i + 4])]] = true
	var tanpa := 0
	for q in Peralihan.ubahan:
		var ok := true                                          # bagian atas menara yang sejak semula tidak punya kotak sendiri dilewati
		for h in range(-3, 4):
			for a in range(-1, 2):
				for b in range(-1, 2):
					ok = ok and not dulu.has("%d %d %d" % [roundi(Stasiun.bungkus(q[0])) + a, roundi(q[1]) + b, roundi(q[4]) + h])
		if ok:
			continue
		for a in range(-1, 2):
			for b in range(-1, 2):
				for h in range(-4, 5):
					ok = ok or ada.has("%d %d %d" % [roundi(Stasiun.bungkus(q[0])) + a, roundi(q[1]) + b, roundi(q[5]) + h])
		if not ok:
			tanpa += 1
			if tanpa < 5:
				print("tanpa kotak ", q)
	cek("kotak tabrakan mengikuti tinggi baru", tanpa < Peralihan.ubahan.size() * 0.03, "%d dari %d tidak ketemu" % [tanpa, Peralihan.ubahan.size()])
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
