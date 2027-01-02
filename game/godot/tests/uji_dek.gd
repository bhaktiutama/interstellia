extends Node
## Uji ruang di bawah Skyway (tanpa layar): masuk dari tepi Skyway, naik lift, menjelajahi empat dek sampai galeri dan rumahnya, menyeberangi jembatan, kolam, dan kembali ke permukaan.
##   godot --headless --path game/godot res://tests/uji_dek.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


## Petak 20 cm yang terjangkau di dek i dari (x, z) di lantai bawah: Vector3i(x, z, galeri?) -> true.
func jelajah(dk: DekSkyway, i: int, a: Vector2) -> Dictionary:
	var lihat := {}
	var antre := [[roundi(a.x * 5.0), roundi(a.y * 5.0), 0.0]]
	while not antre.is_empty():
		var q: Array = antre.pop_back()
		for e in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
			var x: int = q[0] + e[0]
			var z: int = q[1] + e[1]
			var y := dk._tinggi(i, x * 0.2, z * 0.2, q[2])
			if y < -90.0 or z < 2:
				continue
			var k := Vector3i(x, z, roundi(y * 2.0))
			if not lihat.has(k):
				lihat[k] = true
				antre.append([x, z, y])
	return lihat


func jalan(main: Node, arah: Vector3, langkah: int, henti: Callable) -> void:
	var p: CharacterBody3D = main.player
	var up := Stasiun.atas(p.global_position)
	p.arah = atan2(arah.dot(Vector3(up.y, -up.x, 0.0)), arah.z)
	p._tegakkan()
	p.gerak_uji = Vector2(0, -1)
	for f in range(langkah):
		await get_tree().physics_frame
		if henti.call():
			break
	p.gerak_uji = Vector2.ZERO


func lift(main: Node, dk: DekSkyway) -> void:
	dk.lakukan()
	while not dk._naik.is_empty():
		await get_tree().process_frame


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	GameState.station_hours += fposmod(12.0 - GameState.jam(), 24.0)
	var dk: DekSkyway = main.dek
	var pl: CharacterBody3D = main.player
	var lf := Stasiun.koord(dk._L * Vector3(0, 0, -1.5))
	print("lift di s %.1f dari sumbu Skyway, za %.1f; pusat lift %s; henti %s" % [Stasiun.bungkus(lf.x - DekSkyway.SK), lf.y, dk._pusat, dk._henti])
	# pemain datang dari taman di tepi Skyway
	pl.pindah(lf.x - 7.0, lf.y, 90.0)
	main.peta.perbarui(pl.global_position, true)
	for f in range(240):
		await get_tree().process_frame
		if dk._siap:
			break
	cek("aula terpasang saat pemain mendekat", dk._siap and dk._simpul[0].visible)
	var rg: Vector2 = main.peta.bahan_lubang.get_shader_parameter("ruang")
	cek("gambar dinding dibuka tepat selebar aula", is_equal_approx(rg.y - rg.x, 72.0))
	for i in range(4):
		var j: Array = dk.DEK[i]["ruas"]
		var jl := jelajah(dk, i, Vector2(DekSkyway.X_LIFT, 1.6))
		var buntu := []
		for n in range(8):
			var c := (n - 3.5) * 9.0
			var ada := {"lorong": false, "dalam": false, "galeri": false, "rumah": false}
			for k in jl:
				if absf(k.x * 0.2 - c) < 4.3:
					ada["lorong"] = ada["lorong"] or (k.z == 0 and k.y * 0.2 < 2.6)
					ada["dalam"] = ada["dalam"] or (k.z == 0 and k.y * 0.2 > 6.6)
					ada["rumah"] = ada["rumah"] or (k.z == 15 and k.y * 0.2 > 8.8)
					ada["galeri"] = ada["galeri"] or (k.z == 15)
			if not ada["lorong"] or (not ada["galeri"] and j[n] != "panjat") or (not ada["dalam"] and j[n] != "kolam") or (j[n].begins_with("rumah") and not ada["rumah"]):
				buntu.append("%d %s %s" % [n, j[n], ada])
		cek("dek %s terjelajahi sampai galeri" % dk.DEK[i]["nama"], buntu.is_empty(), "%d petak; %s" % [jl.size(), buntu])
		if not buntu.is_empty():
			for lt in [0, 15]:
				print("lantai ", lt)
				for z in range(0, 54, 2):
					var b := ""
					for x in range(-180, 181, 2):
						b += "." if jl.has(Vector3i(x, z, lt)) else "#"
					print(b)
		var tabrak := 0
		for o in dk._tetap[i]:
			if o[0] == "berdiri" and not dk._lega(i, 1 if o[4] > 3.0 else 0, o[1], o[2]):
				tabrak += 1
				print("  orang di dalam benda: ", o)
		cek("orang berdiri tidak di dalam perabot", tabrak == 0, str(tabrak))
	# jalan kaki ke dalam anjungan, turun ke dek 1, keluar ke aula
	pl.pindah(lf.x - 5.0, lf.y, 90.0)
	for f in range(20):
		await get_tree().physics_frame
	await jalan(main, dk._L.basis.z, 200, func() -> bool: return not dk.aksi().is_empty())
	cek("berjalan masuk ke lift", not dk.aksi().is_empty(), "%s %s" % [dk.kini, dk.aksi()])
	for i in range(3):
		await lift(main, dk)
		var h: float = Stasiun.koord(pl.global_position).z
		cek("lift sampai di dek %d" % (i + 1), absf(-h - dk.DEK[i]["d"]) < 0.5, "h %.2f, di %d" % [h, dk._di])
		var ps: Vector3 = pl.global_position
		await jalan(main, -dk._L.basis.z, 700, func() -> bool: return (dk._T[i].affine_inverse() * pl.global_position).z < -1.4)
		cek("berjalan dari lift ke aula dek %d" % (i + 1), dk.kini.get("dek", -9) == i, "%s z %.1f" % [dk.kini, (dk._T[i].affine_inverse() * pl.global_position).z])
		var og := dk.orang(1.0, 1.0)
		cek("ada orang di dek itu", og.filter(func(o) -> bool: return absf(Stasiun.koord(Stasiun.pos(o[0], o[1], main.peta.tinggi(o[0], o[1]) + o[8])).z + dk.DEK[i]["d"]) < 9.0).size() > 8, str(og.size()))
		if i == 2:
			break
		pl.global_position = ps
		dk.kini["dek"] = -1
		await get_tree().physics_frame
	# jembatan bintang ke terminal
	dk.taruh(2, DekSkyway.X_BINTANG, 1.6)
	await jalan(main, dk._T[2].basis.z, 2400, func() -> bool: return dk.kini.get("dek", -9) == 3 and (dk._T[3].affine_inverse() * pl.global_position).z < -1.4)
	cek("menyeberangi jembatan ke terminal kapal", dk.kini.get("dek", -9) == 3, str(Stasiun.koord(pl.global_position)))
	# tangga ke galeri
	dk.taruh(3, -4.5 - 3.7, 3.8)
	await jalan(main, dk._T[3].basis.x, 400, func() -> bool: return (dk._T[3].affine_inverse() * pl.global_position).x > -4.5 + 3.3)
	await jalan(main, -dk._T[3].basis.z, 100, func() -> bool: return (dk._T[3].affine_inverse() * pl.global_position).z < -5.2)
	await jalan(main, -dk._T[3].basis.x, 400, func() -> bool: return (dk._T[3].affine_inverse() * pl.global_position).x < -4.5 - 3.6)
	await jalan(main, -dk._T[3].basis.z, 200, func() -> bool: return (dk._T[3].affine_inverse() * pl.global_position).z < -7.5)
	var g: Vector3 = dk._T[3].affine_inverse() * pl.global_position
	cek("naik tangga ke galeri", absf(g.y - DekSkyway.MZ) < 0.1 and g.z < -7.0, str(g))
	# kolam
	dk.taruh(0, dk._kolam[0], 2.5)
	await get_tree().physics_frame
	cek("ajakan masuk kolam", str(dk.aksi()).contains("renang"), str(dk.aksi()))
	dk.lakukan()
	await jalan(main, -dk._T[0].basis.z, 260, func() -> bool: return false)
	g = dk._T[0].affine_inverse() * pl.global_position
	cek("berenang menyeberangi kolam", g.y < -0.8 and g.z < -7.5, str(g))
	dk.lakukan()
	cek("naik dari kolam", absf((dk._T[0].affine_inverse() * pl.global_position).y) < 0.1)
	# panggil lift ke dek 1, naik ke permukaan, keluar
	dk.taruh(0, DekSkyway.X_LIFT, 0.2)
	pl.global_position = dk._T[0] * Vector3(DekSkyway.X_LIFT, 0, dk._pusat[0] - 2.2)
	cek("lift bisa dipanggil", str(dk.aksi()).contains("lift"), str(dk.aksi()))
	await lift(main, dk)
	cek("lift datang", dk._di == 1)
	pl.global_position = dk._kabin.transform * Vector3(0, 0, -1.5)
	for i in range(3):
		await lift(main, dk)
	cek("lift kembali ke permukaan", dk._di == 0 and absf(Stasiun.koord(pl.global_position).z) < 1.0, str(Stasiun.koord(pl.global_position)))
	await jalan(main, -dk._L.basis.z, 300, func() -> bool: return dk.kini.is_empty())
	for f in range(30):
		await get_tree().physics_frame
	cek("keluar ke tepi Skyway", dk.kini.is_empty() and pl.berpijak, str(Stasiun.koord(pl.global_position)))
	# pindah lewat peta saat di bawah
	dk.taruh(1, 0.0, 1.6)
	main.ke_titik(40.0, 700.0)
	await get_tree().process_frame
	await get_tree().process_frame
	cek("pindah lewat peta melepas pemain dari dek", dk.kini.is_empty() and not dk._simpul[0].visible)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
