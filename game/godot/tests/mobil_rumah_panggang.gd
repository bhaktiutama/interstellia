extends Node
## Hitung ulang data/mobil_rumah.bin: godot --headless --path game/godot res://tests/mobil_rumah_panggang.tscn
## Tiap rumah mencari jalan lokal terdekat di empat arah; sebagian mendapat mobil di tepi jalannya, searah lajur kanan, jauh dari simpang dan dari mobil lain.
func _ready() -> void:
	Setelan.uji = true
	MobilRumah.lewati = true
	var p := Peta.new()
	add_child(p)
	p.muat()
	var im := p._gambar("jalan").get_image()
	var W := im.get_width()
	var H := im.get_height()
	var jl := func(s: float, za: float) -> Color: return im.get_pixel(posmod(int(floor(s / Stasiun.KEL * W)), W), clampi(int(floor((1.0 - za / 8000.0) * H)), 0, H - 1))
	var ada := {}                                             # petak 8 m -> mobil
	var warna: Array = []
	for nm in MobilRumah.JENIS:
		var d: PackedFloat32Array = p._set[nm]["data"]
		for i in range(0, d.size(), 16):
			var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
			ada[Vector2i(int(floor(k.x / 8.0)), int(floor(k.y / 8.0)))] = [[k.x, k.y]]
			if i % 320 == 0 and not (d[i + 12] > 0.5 and d[i + 13] > 0.3 and d[i + 14] < 0.15):      # kuning taksi tidak dipakai di perumahan
				warna.append([d[i + 12], d[i + 13], d[i + 14]])
	var keluar := PackedFloat32Array()
	var hitung := {"rumah": 0, "jalan": 0, "mobil": 0}
	var lebar := {}
	var per := {}
	var rumah := []
	for nm in ["gedung_gable", "gedung_gablez", "gedung_hip", "gedung_gambrel"]:
		var d: PackedFloat32Array = p._set[nm]["data"]
		for i in range(0, d.size(), 20):
			if int(d[i + 16] + 0.5) == 3:
				rumah.append(Peralihan._baca(nm, d, i))
	for x in rumah:
		if x.w < 5.0 or x.naik > 1.0:
			continue
		hitung["rumah"] += 1
		var no := int(absf(x.s * 7.0 + x.za * 131.0))
		if KotaDekat.acak(no, 301) > 0.46:
			continue
		var terbaik := [99.0]
		for q in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
			var mula: float = (x.w if absf(q.x) > 0.5 else x.d) * 0.5 + 1.0
			var t := mula
			while t < 26.0 and t < terbaik[0]:
				var c: Color = jl.call(x.s + q.x * t, x.za + q.y * t)
				if maxf(c.r, c.g) > 0.5:
					var l := 0.0
					while l < 26.0:
						c = jl.call(x.s + q.x * (t + l), x.za + q.y * (t + l))
						if maxf(c.r, c.g) <= 0.5:
							break
						l += 0.25
					if jl.call(x.s + q.x * (t + 1.5), x.za + q.y * (t + 1.5)).r < 0.3:
						lebar[snappedf(l, 1.0)] = lebar.get(snappedf(l, 1.0), 0) + 1
						if l > 8.0 and l < 16.0 or l > 5.6 and q.x + q.y > 0.0 and l < 16.0:      # jalan 6 m: parkir di satu sisi saja
							terbaik = [t, q, l]
					break
				t += 0.25
		if terbaik.size() < 2:
			continue
		hitung["jalan"] += 1
		var q: Vector2 = terbaik[1]
		var sj := Vector2(q.y, -q.x)                            # searah jalan
		var geser := (KotaDekat.acak(no, 302) - 0.5) * 6.0
		var c0: Vector2 = Vector2(x.s, x.za) + q * (float(terbaik[0]) + 1.15) + sj * geser
		var ok := true
		for u in [-9.0, -5.0, -2.6, 2.6, 5.0, 9.0]:             # tepinya lurus dan tidak di simpang
			var luar: Color = jl.call(c0.x + sj.x * u - q.x * 2.2, c0.y + sj.y * u - q.y * 2.2)
			var dalam_: Color = jl.call(c0.x + sj.x * u + q.x * 0.9, c0.y + sj.y * u + q.y * 0.9)
			ok = ok and maxf(luar.r, luar.g) < 0.5 and dalam_.g > 0.5 and dalam_.r < 0.3
		if not ok:
			continue
		var pt := Vector2i(int(floor(Stasiun.bungkus(c0.x) / 8.0)), int(floor(c0.y / 8.0)))
		for a in range(-1, 2):
			for b in range(-1, 2):
				for m in ada.get(pt + Vector2i(a, b), []):
					ok = ok and Vector2(Stasiun.bungkus(m[0] - c0.x), m[1] - c0.y).length() > 6.6
		ok = ok and absf(c0.x - Stasiun.ART * roundf(c0.x / Stasiun.ART)) > 11.0 and absf(c0.y - LaluLintas.ART_Z * roundf(c0.y / LaluLintas.ART_Z)) > 11.0      # jalan raya bermobil berjalan
		if not ok or p.terlarang(c0.x, c0.y):
			continue
		if not ada.has(pt):
			ada[pt] = []
		ada[pt].append([c0.x, c0.y])
		# lajur kanan: badan jalan ada di kiri pengemudi
		var arah := atan2(-sj.x, -sj.y)
		var kiri := Vector2(cos(arah), -sin(arah))
		if kiri.dot(q) < 0.0:
			arah += PI
		var w: Array = warna[int(KotaDekat.acak(no, 303) * warna.size()) % warna.size()]
		var j := KotaDekat.acak(no, 304)
		keluar.append_array([0.0 if j < 0.30 else 1.0 if j < 0.55 else 2.0 if j < 0.80 else 3.0 if j < 0.88 else 4.0, Stasiun.bungkus(c0.x), c0.y, arah, w[0], w[1], w[2]])
		hitung["mobil"] += 1
		var nd := p.distrik(c0.x, c0.y)
		per[nd] = per.get(nd, 0) + 1
	FileAccess.open(MobilRumah.BERKAS, FileAccess.WRITE).store_buffer(keluar.to_byte_array())
	print("MOBIL ", hitung, " lebar ", lebar, " ", per)
	get_tree().quit()
