extends Node
## Uji motor pribadi: gerak, gigi, tabrakan, kamera, naik dan turun (tanpa layar):
##   godot --headless --path game/godot res://tests/uji_motor.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func langkah(n: int) -> void:
	for i in range(n):
		await get_tree().physics_frame


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	var pl = main.player
	var m: Motor = main.motor
	Engine.time_scale = 1.0
	main.lalu.pengali = 0.0                                # jalan dikosongkan: yang diuji motornya, tabrakan dengan lalu lintas diuji sendiri
	main.lalu.orang.pengali = 0.0
	await langkah(3)
	for l in main.lalu.lajur:
		l.ada.fill(0)
	# jalan aspal lurus: arteri di s = 2 x ART, za 5.300 ke atas
	var sj := Stasiun.ART * 0.0 + 4.0
	pl.pindah(sj, 1100.0, 0.0)
	await langkah(10)
	m.naik()
	cek("motor datang dan dinaiki", m.dikendarai and pl.kendaraan == m and m.visible)
	cek("aspal terbaca sebagai permukaan keras", main.peta.jenis_tanah(sj, 1100.0) == "keras", main.peta.jenis_tanah(sj, 1100.0))
	m.gas_uji = 1.0
	var t0 := 0.0
	var t50 := 0.0
	for i in range(60 * 14):
		await get_tree().physics_frame
		t0 += 1.0 / 60.0
		if t50 == 0.0 and m.v >= 50.0 / 3.6:
			t50 = t0
	cek("laju biasa mendekati 16,9 m/s", m.v > 15.4 and m.v <= 16.9, "%.1f m/s, 0 ke 50 km/jam %.1f s, gigi %d" % [m.v, t50, m.gigi])
	var k := Stasiun.koord(pl.global_position)
	cek("jalan lurus tetap lurus", absf(Stasiun.bungkus(k.x - sj)) < 0.3 and k.y > 1250.0, "s %.2f, za %.0f" % [Stasiun.bungkus(k.x), k.y])
	# rem penuh: jarak henti dibanding hitungan rem 0,9 x 0,85 x 1 g ditambah hambatan
	var za0 := m.za
	var v0 := m.v
	m.gas_uji = -1.0
	var n := 0
	while m.v > 0.0 and n < 300:
		await get_tree().physics_frame
		n += 1
	var d := m.za - za0
	cek("rem penuh berhenti wajar", d > v0 * v0 / (2.0 * 8.4) and d < v0 * v0 / (2.0 * 7.0) and absf(m.v) < 0.1, "%.1f m dari %.0f km/jam" % [d, v0 * 3.6])
	await langkah(90)
	cek("mundur pelan paling cepat 1,6 m/s", m.v < -1.2 and m.v >= -1.6, "%.2f m/s" % m.v)
	m.gas_uji = 0.0
	await langkah(120)
	# belok kanan: arah berkurang, motor miring ke kanan
	m.arah = 0.0
	m.gas_uji = 1.0
	await langkah(200)
	m.belok_uji = 1.0
	await langkah(40)
	var up := Stasiun.atas(m.global_position)
	var kanan := Vector3(0, 0, 1).rotated(up, m.arah).rotated(up, -PI / 2.0)
	var atas_motor := m.global_basis.y
	cek("belok kanan dan miring ke kanan", m.yaw < -0.1 and m.miring > 0.1 and atas_motor.dot(kanan) > 0.1, "laju belok %.2f rad/s, miring %.0f derajat" % [m.yaw, rad_to_deg(m.miring)])
	var cm: Transform3D = pl.camera.global_transform
	cek("kamera di mata pengendara, menghadap ke depan", cm.origin.distance_to(m.global_position) > 1.2 and cm.origin.distance_to(m.global_position) < 1.6 and (-cm.basis.z).dot(m.global_basis.z) > 0.9, "tinggi %.2f m" % cm.origin.distance_to(m.global_position))
	m.belok_uji = 0.0
	m.gas_uji = -1.0
	while m.v > 0.05:
		await get_tree().physics_frame
	m.gas_uji = 0.0
	# berat terasa saat melaju searah dan melawan putaran (150 km/jam: 2,02 dan 0,34 g di web)
	m.v = 41.67
	m.arah = PI / 2.0
	var g1 := m.berat()
	m.arah = -PI / 2.0
	var g2 := m.berat()
	m.v = 0.0
	cek("berat terasa 2,02 g dan 0,34 g", absf(g1 - 2.02) < 0.02 and absf(g2 - 0.34) < 0.02, "%.2f / %.2f" % [g1, g2])
	# tabrakan dengan rumah
	m.turun(true)
	pl.pindah(296.0, 7272.0, 0.0)
	main.peta.perbarui(pl.global_position, true)
	m.terparkir = false
	await langkah(5)
	m.naik()
	m.gas_uji = 1.0
	var tb := 0.0
	for i in range(420):
		await get_tree().physics_frame
		tb = maxf(tb, m.guncang)
	m.gas_uji = 0.0
	cek("dinding atau beranda rumah menghentikan motor", m.za < 7294.0 and tb > 0.2 and absf(m.v) < 1.0, "za %.2f, guncang %.2f" % [m.za, tb])
	# tidak bisa turun saat melaju, bisa saat berhenti, lalu naik lagi motor yang sama
	m.v = 6.0
	cek("tidak bisa turun saat melaju", not m.turun() and m.dikendarai)
	m.v = 0.0
	var za_m := m.za
	m.turun()
	await langkah(20)
	k = Stasiun.koord(pl.global_position)
	var jr := Vector2(Stasiun.bungkus(k.x - m.s), k.y - m.za).length()
	cek("turun di samping motor", not m.dikendarai and pl.kendaraan == null and jr > 0.6 and jr < 1.3 and m.visible, "jarak %.2f m" % jr)
	m.naik()
	cek("naik lagi motor yang sama", absf(m.za - za_m) < 0.01)
	m.turun()
	# air: sungai atau danau menahan motor
	var air := Vector2(-1, 0)
	for i in range(0, 6283, 40):
		for j in range(200, 7800, 40):
			if main.peta.jenis_tanah(i, j) == "air" and main.peta.jenis_tanah(i, j - 30) != "air" and air.x < 0.0:
				air = Vector2(i, j)
	cek("ada air yang terbaca di peta", air.x >= 0.0, str(air))
	if air.x >= 0.0:
		pl.pindah(air.x, air.y - 34.0, 0.0)
		main.peta.perbarui(pl.global_position, true)
		await langkah(5)
		m.terparkir = false
		m.naik()
		m.gas_uji = 1.0
		await langkah(600)
		m.gas_uji = 0.0
		cek("motor berhenti di tepi air", main.peta.jenis_tanah(m.s, m.za) != "air", "za %.1f, air di %.0f" % [m.za, air.y])
	m.turun(true)
	# menyeberang jembatan di atas sungai
	pl.pindah(Stasiun.ART * 2.0 + 4.0, 2380.0, 0.0)
	main.peta.perbarui(pl.global_position, true)
	await langkah(5)
	m.terparkir = false
	m.naik()
	m.gas_uji = 1.0
	m.sport_uji = true
	await langkah(600)
	cek("menyeberang jembatan sungai", m.za > 2560.0 and m.v > 25.0, "za %.0f, laju %.0f km/jam" % [m.za, m.v * 3.6])
	m.gas_uji = 0.0
	m.sport_uji = false
	var tinggal := Vector2(m.s, m.za)
	main.ke_tempat("cooper")
	await langkah(5)
	cek("pindah tempat meninggalkan motor", not m.dikendarai and m.terparkir and Vector2(m.s, m.za).distance_to(tinggal) < 2.0)
	m.ganti()
	cek("tombol C memanggil motor yang jauh", m.dikendarai and absf(m.za - 7281.0) < 1.0, "za %.0f" % m.za)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
