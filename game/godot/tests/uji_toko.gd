extends Node
## Uji toko yang bisa dimasuki (tanpa layar):
##   godot --headless --path game/godot res://tests/uji_toko.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	GameState.tas = {}
	var pl = main.player
	var kt: KotaDekat = main.peta.kota
	var bl: Belanja = main.belanja
	KotaDekat.jarak_toko = 26.0
	# seluruh kota: berapa muka toko yang punya ruangan
	var muka := 0
	var punya := 0
	var bentrok := 0
	for no in range(kt.gedung.size()):
		var x: KotaDekat.Gd = kt.gedung[no]
		if (x.g != 12 and x.g != 2) or x.naik > 1.0:
			continue
		var dn := TokoIsi.denah(kt, x, no)
		punya += dn.size()
		for q in TokoIsi._muka(x):
			var n := KotaDekat.jumlah_toko(x, q[4])
			for i in range(n):
				var u: float = -q[4] * 0.5 + (i + 0.5) * q[4] / n
				var h := 1e9
				for e in [-0.45, 0.45]:
					var p: Vector3 = q[1] * (q[2] + 0.5) + q[0] * (u + e * q[4] / n)
					h = minf(h, kt._tertutup(x.s + p.x, x.za + p.z, no) - x.naik)
				if h <= (4.2 if x.g == 12 else 3.6) * 0.6:
					muka += 1
	cek("hampir semua muka toko punya ruangan sungguhan", punya > muka * 0.985, "%d dari %d" % [punya, muka])
	# masuk lewat pintu, berputar, keluar lagi: tiap bentuk dan jenis
	var kena := {}
	var masuk := 0
	var coba := 0
	var gagal_di: Array = []
	for sp in [[229.0, 600.0], [24.0, 640.0], [60.0, 560.0], [-90.0, 650.0], [150.0, 700.0], [32.0, 866.0], [228.0, 664.0], [66.0, 655.0], [120.0, 560.0], [180.0, 640.0]]:
		pl.pindah(sp[0], sp[1], 0.0)
		main.peta.perbarui(pl.global_position, true)
		await get_tree().process_frame
		await get_tree().process_frame
		for T in kt.isi.terpasang():
			for k in T["kaca"]:
				var kunci := "%d %s %d" % [T["jenis"], k["modul"], k["sisi"]]
				if kena.has(kunci):
					continue
				var c: float = (k["pintu"][0] + k["pintu"][1]) * 0.5
				var sk := Belanja._skala(T)
				var z := -0.95
				var lok := Vector2(c, z / sk.y) if k["sisi"] == 0 else Vector2(-2.1 + z / sk.x, c)
				var g: Vector3 = T["tr"] * Vector3(lok.x, 0.0, -lok.y)
				var ks := Stasiun.koord(g)
				var sempit := false                         # gang selebar bahu di antara dua gedung
				for e in [Vector2(-0.4, -0.4), Vector2(0.4, -0.4), Vector2(-0.4, 0.4), Vector2(0.4, 0.4)]:
					sempit = sempit or kt._tertutup(Stasiun.bungkus(ks.x + e.x), ks.y + e.y, -1) > 0.4
				if sempit:
					continue
				kena[kunci] = true
				coba += 1
				var b: Basis = T["tr"].basis
				var arah := -b.z.normalized() if k["sisi"] == 0 else b.x.normalized()
				var up := Stasiun.atas(g)
				var hd := atan2(arah.dot(Vector3(up.y, -up.x, 0.0)), arah.z)
				bl.keluar()
				pl.pindah(ks.x, ks.y, rad_to_deg(hd))
				pl.gerak_uji = Vector2(0, -1)
				var ok := false
				for i in range(90):
					await get_tree().physics_frame
					ok = ok or not bl.kini.is_empty()
				if ok and bl.kini.get("o", Vector3.ZERO) != T["o"]:
					ok = false
				var dl := Belanja.lokal(T, pl.global_position)
				if ok and not bl.kini.is_empty() and maxi(bl.boleh(T, dl), maxi(bl.boleh(T, dl - Vector2(0.0, 0.02)), bl.boleh(T, dl - Vector2(0.02, 0.0)))) > 0 and (dl.y * sk.y if k["sisi"] == 0 else (dl.x + 2.1) * sk.x) > 0.5:
					masuk += 1
				else:
					var tb: KinematicCollision3D = pl.move_and_collide(arah * 0.4, true)
					gagal_di.append(kunci + " kini " + str(bl.kini.get("o", 0)) + " T " + str(T["o"]) + " masuk %s boleh %d tabrak %s |" % [ok, bl.boleh(T, dl), str(tb.get_collider_shape().shape.size) + str(Stasiun.koord(tb.get_position())) if tb and tb.get_collider_shape().shape is BoxShape3D else str(tb)] + " s %.1f za %.1f lokal %.2f %.2f" % [ks.x, ks.y, dl.x, dl.y])
				# mundur sampai keluar
				pl.gerak_uji = Vector2(0, 1)
				for i in range(150):
					await get_tree().physics_frame
					if bl.kini.is_empty():
						break
				if ok and not bl.kini.is_empty():
					gagal_di.append("tidak bisa keluar " + kunci)
				pl.gerak_uji = Vector2.ZERO
	cek("masuk dan keluar lewat tiap jenis pintu", gagal_di.is_empty(), "%d dari %d" % [masuk, coba])
	for q in gagal_di.slice(0, 14):
		print("   ", q)
	# mengembara acak tidak pernah menembus dinding
	var T0: Dictionary = {}
	for T in kt.isi.terpasang():
		if T["jenis"] < 11 or T["jenis"] > 21:
			T0 = T
	if not T0.is_empty():
		bl.taruh(T0, Vector2(0.6, 1.2) if T0["jenis"] > 21 else Vector2(1.2, 1.2))
		var luar := 0
		var rn := RandomNumberGenerator.new()
		rn.seed = 5
		for i in range(900):
			if i % 40 == 0:
				pl.arah = rn.randf() * TAU
				pl.gerak_uji = Vector2(0, -1)
			await get_tree().physics_frame
			if bl.kini.is_empty():
				bl.taruh(T0, Vector2(0.6, 1.2) if T0["jenis"] > 21 else Vector2(1.2, 1.2))
			elif bl.boleh(T0, Belanja.lokal(T0, pl.global_position)) == 0:
				luar += 1
		pl.gerak_uji = Vector2.ZERO
		cek("tidak menembus dinding dan perabot", luar == 0, str(luar))
		# melihat sekeliling: ada barang yang bisa diambil
		var dapat := {}
		for a in range(0, 360, 6):
			for t in [-0.5, -0.25, 0.0, 0.2]:
				pl.arah = deg_to_rad(a)
				pl.angguk(t)
				pl._tegakkan()
				pl.camera.transform = Transform3D(Basis(Vector3.RIGHT, t), Vector3(0, 1.7, 0))
				bl._sasar = bl._lihat()
				var ak := bl.aksi()
				if not ak.is_empty() and ak[0] == "ambil":
					dapat[ak[1]] = true
		cek("ada barang yang bisa diambil", dapat.size() > 0, ", ".join(dapat.keys()))
	var n0 := GameState.tas.size()
	cek("mengambil barang", bl.ambil("kopi") and GameState.tas["kopi"] == 1 and GameState.tas.size() == n0 + 1, Belanja.isi_tas())
	var kosong := []
	for id in Belanja.BARANG:
		if kt.isi.nomor_rupa(Belanja.BARANG[id][2]) < 0:
			kosong.append(id)
	cek("tiap barang punya model", kosong.is_empty(), str(kosong))
	bl.keluar()
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
