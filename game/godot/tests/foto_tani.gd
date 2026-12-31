extends Node
## Foto putaran bertani dengan keterangan layar: foto_tani.tscn -- --out DIR --mutu 2 --hal mulai,peti,bawa,toko,kasir,ranjang,pagi,peta,mobil [--jam 13]

var main: Node
var a: PackedStringArray


func ambil(k: String, b: String) -> String:
	var i := a.find(k)
	return a[i + 1] if i >= 0 else b


func _ready() -> void:
	a = OS.get_cmdline_user_args()
	Setelan.uji = true
	Setelan.isi["mutu"] = int(ambil("--mutu", "2"))
	Setelan.isi["otomatis"] = false
	Setelan.isi["skala_dinamis"] = false
	Setelan.isi["bahasa"] = ambil("--bahasa", "id")
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	GameState.benih_rahasia = 1
	var jam0 := float(ambil("--jam", "13"))
	for h in ambil("--hal", "mulai").split(","):
		GameState.station_hours = 24.0 * 3 + jam0
		main.layar.buka("")
		main.tani.tidur = -1.0
		main.rumah.gelap_luar = false
		main.rumah._layar_tidur.color.a = 0.0
		var sk: Node = main.motor._badan.get_node_or_null("Samping")
		if sk and h != "motor":
			sk.free()
			main.motor.turun(true)
			main.player.camera.make_current()
		main.player.set_physics_process(false)
		await call("_" + h)
		main.peta.perbarui(main.player.global_position, true)
		for i in range(int(ambil("--bingkai", "10"))):
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/gd-%s.png" % [ambil("--out", "user://"), h])
		print("foto ", h)
	get_tree().quit()


func _ke(s: float, za: float, arah: float, angguk: float) -> void:
	main.player.pindah(s, za, arah, angguk)


func _lihat(dari: Vector3, ke: Vector3) -> void:
	var k := Stasiun.koord(dari)
	var up := Stasiun.atas(dari)
	var d := ke - (dari + up * 1.7)
	main.player.arah = atan2(d.dot(Vector3(up.y, -up.x, 0.0)), d.z)
	main.player.global_position = dari
	main.player._tegakkan()
	main.player.angguk(asin(d.normalized().dot(up)))
	main.player.camera.transform = Transform3D(Basis(Vector3.RIGHT, asin(d.normalized().dot(up))), Vector3(0, 1.7, 0))


func _petak(st: Array, tumbuh: Array, air: float) -> void:
	for i in range(3):
		main.plots[i].state = st[i]
		main.plots[i].growth_h = tumbuh[i]
		main.plots[i].water = air


func _mulai() -> void:
	_ke(231.3, 7280.2, 270.0, -12.0)


func _siram() -> void:
	_petak([1, 1, 2], [24, 48, 72], 0.0)
	GameState.seeds = 0
	_ke(227.2, 7281.0, 270.0, -22.0)


func _peti() -> void:
	_petak([0, 0, 0], [0, 0, 0], 0.0)
	GameState.seeds = 0
	GameState.harvested = 36
	_lihat(Stasiun.pos(230.1, 7286.6, main.peta.tinggi(230.1, 7286.6)), main.tani.tempat_peti())


func _bawa() -> void:
	GameState.harvested = 0
	GameState.muatan = 36
	_ke(232.0, 7288.0, 180.0, -10.0)


func _motor() -> void:
	GameState.muatan = 36
	_ke(6.0, 1300.0, 180.0, 0.0)
	main.player.set_physics_process(true)
	main.player.berpijak = true
	main.motor.naik()
	main.motor.v = 12.0
	var c := Camera3D.new()                                 # dari samping belakang, untuk memeriksa letak peti
	c.name = "Samping"
	c.fov = 45.0
	c.near = 0.1
	c.far = 9000.0
	c.cull_mask = 0xFFFFF & ~CerminKaca.LAPIS_RINGAN
	main.motor._badan.add_child(c)
	c.transform = Transform3D(Basis.looking_at(Vector3(-2.3, -0.75, 1.9)), Vector3(2.4, 1.55, -2.3))
	c.make_current()


func _mobil() -> void:
	if main.motor.dikendarai:
		main.motor._badan.get_node("Samping").free()
		main.motor.turun(true)
	main.player.camera.make_current()
	GameState.muatan = 36
	main.player.set_physics_process(true)
	var pk = main.peta.perabot
	var b_ := {}
	var dekat := 1e9
	for nm in pk.MOBIL:                                     # mobil parkir terdekat dari toko
		for id in pk._isi[nm]:
			for u in pk._isi[nm][id]:
				for p in pk._isi[nm][id][u][1]:
					var d := Vector2(p.x - 34.0, p.y - 855.0).length()
					if d < dekat:
						dekat = d
						b_ = {"p": p}
	if not b_.is_empty():
		_ke(b_["p"].x, b_["p"].y, 0.0, 0.0)
		var m: Dictionary = pk.mobil_dekat(b_["p"].x, b_["p"].y, 0.0)
		print("parkir ", b_, " ", m.is_empty())
		if not m.is_empty():
			main.player.berpijak = true
			main.mobil.masuk(m)
			main.mobil.toleh = 0.62
			main.mobil.lihat = -0.32
	print("mobil ", main.mobil.dikendarai)


func _toko() -> void:
	if main.motor.dikendarai:
		main.motor.turun(true)
	GameState.muatan = 36
	GameState.harvested = 0
	main.player.set_physics_process(false)
	var t = main.tani
	_lihat(t._di(Vector2(-2.4, -6.5)), t._di(Vector2(0.2, 0.0), 1.7))


## Toko yang sudah terpasang di sekitar pemain, supaya kaca dan sisi dalamnya ikut.
func _masuk_toko() -> void:
	var t = main.tani
	main.player.global_position = t._di(Vector2(0.0, -2.0))
	main.peta.perbarui(main.player.global_position, true)
	for i in range(6):
		await get_tree().process_frame
	for T in main.peta.kota.isi.terpasang():
		if (T["o"] as Vector3).distance_to(t.toko["o"]) < 0.5:
			main.belanja.taruh(T, Vector2(0.2, 1.3))


func _kasir() -> void:
	var t = main.tani
	GameState.terjual = maxi(GameState.terjual, 60)
	await _masuk_toko()
	_lihat(t._di(Vector2(1.2, 1.5), 0.012), t._di(Vector2(0.0, 3.1), 1.25))


func _kasir2() -> void:
	var t = main.tani
	GameState.muatan = 0
	GameState.uang = 108
	await _masuk_toko()
	_lihat(t._di(Vector2(1.2, 2.35), 0.012), t._di(Vector2(0.2, 3.1), 1.18))


func _ranjang() -> void:
	main.belanja.keluar()
	GameState.muatan = 0
	GameState.seeds = 0
	_petak([1, 1, 1], [0, 0, 0], 1.0)
	var o := Stasiun.di(300.0, 7300.0, main.peta.tinggi(300.0, 7300.0))
	_lihat(o * Vector3(-3.3, 0.25, -0.5), main.tani.tempat_ranjang() - Stasiun.atas(o.origin) * 0.5)


func _kamar() -> void:
	_ranjang()
	var o := Stasiun.di(300.0, 7300.0, main.peta.tinggi(300.0, 7300.0))
	_lihat(o * Vector3(-0.8, 0.25, 1.6), o * Vector3(-5.2, 0.9, -2.0))


func _pagi() -> void:
	_ranjang()
	GameState.station_hours = 24.0 * 3 + 21.5
	main.player.set_physics_process(true)
	main.tani.mulai_tidur()
	for i in range(400):
		await get_tree().process_frame
		if main.tani._t_kartu > 1.2:
			break


func _rebah() -> void:
	_ranjang()
	main.player.set_physics_process(true)
	main.tani.mulai_tidur()
	for i in range(400):
		await get_tree().process_frame
		if main.tani.tidur > 0.95:
			break


func _peta() -> void:
	GameState.muatan = 36
	_ke(231.3, 7280.2, 270.0, 0.0)
	main.layar.buka("peta")


# ---------- usaha antar panen ----------
func _lahan_uji(tb: Array) -> void:                     # tumbuh tiap lahan: -1 kosong, 0..3; 3 = siap
	GameState.lahan_milik = tb.size()
	main.ladang.atur_lahan()
	for i in range(tb.size()):
		var h: Lahan = main.ladang.lahan[i]
		h.state = 0 if tb[i] < 0 else 2 if tb[i] >= 3 else 1
		h.tumbuh = maxf(tb[i], 0.0)
		h.tanam_n = Usaha.tanaman_lahan(i)
		h.sisa = h.tanam_n
		h.isi_dari = 0.0
		h.isi_sampai = 1.0
		h.berubah = true


func _bersih() -> void:
	main.belanja.keluar()
	GameState.stok = {}
	GameState.muatan = 0
	if main.motor.dikendarai:
		main.motor.turun(true)
	if main.mobil.dikendarai:
		main.mobil.turun(true)


func _lahan() -> void:
	_bersih()
	_petak([2, 2, 2], [72, 72, 72], 1.0)
	_lahan_uji([3, 1, 2, -1])
	GameState.kotak = 24
	GameState.stok = {"jagung": 620}
	main.ladang.lahan[2].isi_dari = 0.35
	_lihat(Stasiun.pos(233.5, 7285.0, main.peta.tinggi(233.5, 7285.0) + 2.6), Stasiun.pos(222.0, 7302.0, 0.8))


func _lahan2() -> void:
	_lahan()
	_lihat(Stasiun.pos(228.6, 7292.6, main.peta.tinggi(228.6, 7292.6)), Stasiun.pos(222.0, 7298.0, 0.6))


func _tumpuk() -> void:
	_lahan()
	_lihat(Stasiun.pos(231.4, 7285.6, main.peta.tinggi(231.4, 7285.6)), Stasiun.pos(228.8, 7288.2, 0.6))


func _pikap() -> void:
	_lahan()
	GameState.pikap = 1
	if GameState.pikap_pos.is_empty():
		main.tani.muatan.pasang_pikap()
	GameState.muat["pikap"] = {"jagung": 16 * 48 - 20}
	_lihat(Stasiun.pos(237.6, 7296.2, main.peta.tinggi(237.6, 7296.2)), Stasiun.pos(234.0, 7292.5, 0.9))


func _kemudi() -> void:
	_pikap()
	main.player.set_physics_process(true)
	main.player.berpijak = true
	_ke(234.0, 7291.5, 0.0, 0.0)
	var m: Dictionary = {}
	for i in range(12):
		if m.is_empty():
			m = main.peta.perabot.mobil_dekat(236.0, 7291.5, i * PI / 6.0)
	main.mobil.masuk(m)
	print("milik ", main.mobil.milik)
	main.mobil.belakang = true
	main.mobil.s = 7.0
	main.mobil.za = 1300.0
	main.mobil.arah = PI


func _buku() -> void:
	_bersih()
	_ke(231.3, 7284.2, 330.0, 0.0)
	GameState.uang = 412
	GameState.buku = [[4, "jual_toko", 36, 144], [4, "benih_jagung", 3, -30], [4, "lahan", 1, -60], [4, "kotak", 1, -8], [7, "jual_toko", 96, 384], [7, "rak", 1, -60], [7, "kotak", 6, -42]]
	main.layar.buka("usaha")


func _muka() -> void:                                     # penjaga toko dari dekat
	await _kasir2()
	var t = main.tani
	_lihat(t._di(Vector2(0.15, 2.35), 0.012), t._di(HariTani.PENJAGA, 1.62))
	main.player.camera.fov = 26.0


func _motor3() -> void:
	_bersih()
	GameState.kotak = 24
	GameState.rak_motor = true
	await _motor()
	GameState.muat["motor"] = {"jagung": 144}


func _mobil2() -> void:
	_bersih()
	main.player.camera.fov = 70.0
	if GameState.mobil_pos.is_empty():
		main.mobil.taruh_di("p_r22carP", 233.0, 7287.0, 0.0, PackedFloat32Array([0.45, 0.06, 0.05, 0.0]))
	GameState.kotak = 24
	GameState.muat["mobil"] = {"jagung": 192}
	GameState.muat["motor"] = {"jagung": 144}
	GameState.rak_motor = true
	GameState.mobil_pos = [233.0, 7287.0, 0.0]
	_ke(236.0, 7292.0, 200.0, 0.0)
	main.player.berpijak = true
	main.motor.naik()
	main.motor.v = 0.0
	main.motor.turun(true)
	_lihat(Stasiun.pos(236.4, 7288.6, main.peta.tinggi(236.4, 7288.6)), Stasiun.pos(233.4, 7287.6, 0.9))


func _ke_jual(id: String, dari: Vector3, ke: Vector3) -> void:
	_bersih()
	main.player.camera.fov = 70.0
	GameState.jual_hari = {"pasar:jagung": 8 * 48, "tani:jagung": 5 * 48, "pabrik:jagung": 9 * 48}
	GameState._pagi_jual = GameState.nomor_pagi(GameState.station_hours)
	var o: Transform3D = main.tani.titik.titik[id]["o"]
	_lihat(o * dari, o * ke)


func _pasar() -> void:
	_ke_jual("pasar", Vector3(-0.8, 0.02, 4.6), Vector3(0.4, 1.0, 0))


func _pasar2() -> void:
	_ke_jual("pasar", Vector3(3.0, 0.02, 12.0), Vector3(0, 1.6, 0))


func _tani() -> void:
	_ke_jual("tani", Vector3(-0.8, 0.02, 5.0), Vector3(0.4, 1.0, 0))


func _pabrik() -> void:
	_ke_jual("pabrik", Vector3(3.0, 0.02, 14.0), Vector3(3.0, 3.4, 0))


func _pabrik2() -> void:
	_ke_jual("pabrik", Vector3(-0.8, 0.02, 4.4), Vector3(0.4, 1.0, 0))


func _tanaman_campur() -> void:
	GameState.terjual = 40 * 48
	GameState.lahan_milik = 4
	main.ladang.atur_lahan()
	for i in range(4):
		var h: Lahan = main.ladang.lahan[i]
		h.state = 2
		h.tumbuh = 3.0
		h.tanaman = Usaha.URUT[i]
		h.pilihan = h.tanaman
		h.isi_dari = 0.0
		h.isi_sampai = 1.0
		h.tanam_n = Usaha.tanaman_lahan(i)
		h.sisa = h.tanam_n
		h.berubah = true
	GameState.kotak = 24
	GameState.stok = {"jagung": 4 * 48, "gandum": 4 * 48, "kedelai": 4 * 48, "sorgum": 4 * 48}


func _tanaman4() -> void:
	_bersih()
	main.player.camera.fov = 70.0
	_tanaman_campur()
	_lihat(_di(231.4, 7289.0, 0.0), _di(222.0, 7306.0, 0.6))


func _isi4() -> void:
	_bersih()
	main.player.camera.fov = 70.0
	_tanaman_campur()
	GameState.stok = {"jagung": 1 * 48, "gandum": 5 * 48, "kedelai": 4 * 48, "sorgum": 4 * 48}
	_lihat(_di(230.3, 7286.2, 0.0), _di(228.6, 7287.5, 0.6))


func _isi5() -> void:
	_isi4()
	main.player.camera.fov = 30.0


func _buku4() -> void:
	_isi4()
	main.layar.buka("usaha")


func _di(s: float, za: float, y: float) -> Vector3:
	return Stasiun.pos(s, za, main.peta.tinggi(s, za) + y)


## Armada dibekukan di langkah tertentu, lalu difoto.
func _pasang_armada(fase: Array, u: Array, ke := "pabrik") -> void:
	_bersih()
	main.player.camera.fov = 70.0
	_tanaman_campur()
	GameState.kotak = 70
	GameState.pikap = 1
	main.tani.muatan.pasang_pikap()
	GameState.armada = []
	for i in range(2):
		GameState.armada.append({"muat": {"jagung": 5 * 48, "gandum": 4 * 48, "kedelai": 4 * 48, "sorgum": 3 * 48} if fase[i] < 5 else {}, "tujuan": "", "ke": ke, "fase": fase[i], "u": u[i], "tunggu": 9.0})
	main.armada.pulihkan()


func _armada1() -> void:
	_pasang_armada([0, 0], [0.0, 0.0])
	_lihat(_di(247.0, 7281.5, 0.0), _di(238.0, 7290.0, 0.7))


func _armada2() -> void:
	_pasang_armada([3, 3], [1120.0, 1100.0])
	_lihat(_di(-19.5, 6717.0, 0.0), _di(-14.6, 6727.0, 0.9))


func _armada3() -> void:
	_pasang_armada([5, 5], [0.0, 0.0])
	var z: float = main.armada._za_tepi(0, "pabrik")
	_lihat(_di(9.0, z - 9.0, 0.0), _di(20.0, z + 1.0, 1.4))


func _armada4() -> void:
	_pasang_armada([5, 3], [0.0, 3000.0])
	GameState.uang = 6240
	GameState.buku = [[4, "jual_pabrik", 768, 2072], [4, "sopir", 1, -40], [4, "armada", 1, -1000], [5, "benih_gandum", 24, -192], [5, "jual_pasar", 384, 1152], [5, "sopir", 1, -40]]
	GameState.armada[0]["tujuan"] = "pabrik"
	GameState.armada[1]["tujuan"] = "pasar"
	main.layar.buka("usaha")
