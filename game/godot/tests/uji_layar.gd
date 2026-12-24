extends Node
## Uji tampilan layar: menu, setelan, peta M, paspor, simpan dan muat.
##   godot --headless --path game/godot res://tests/uji_layar.tscn

var gagal := 0


func periksa(ok: bool, s: String) -> void:
	print(("  ok     " if ok else "  GAGAL  ") + s)
	if not ok:
		gagal += 1


func _ready() -> void:
	var simpanan := {}                                      # berkas pemain dikembalikan setelah uji
	for f in [GameState.SAVE_PATH, Setelan.BERKAS, Paspor.BERKAS]:
		simpanan[f] = FileAccess.get_file_as_bytes(f) if FileAccess.file_exists(f) else null
		if simpanan[f] != null:
			DirAccess.remove_absolute(f)
	Setelan.uji = true
	Setelan.isi["bahasa"] = "id"
	var m = load("res://scenes/main.tscn").instantiate()
	add_child(m)
	GameState.speed = 0.0
	await get_tree().process_frame
	periksa(m.siap and m.layar.layar == "", "adegan tersusun, layar bersih")
	for q in ["jeda", "setelan", "bantuan", "peta"]:
		m.layar.buka(q)
		await get_tree().process_frame
		periksa(m.layar._halaman.has(q) and get_tree().paused == (q != "peta") and m.player.kunci, "layar %s terbuka%s" % [q, ", permainan berhenti" if q != "peta" else ", permainan tetap jalan"])
	var P: PetaM = m.layar.peta_m
	P.size = Vector2(1100, 760)
	var sal := 0.0
	for z in [1.0, 3.0, 9.0]:
		P.zoom = z
		P.pusat = Vector2(3000.0, 6200.0)
		for w in [Vector2(6100.0, 2900.0), Vector2(40.0, 3100.0)]:
			var b := P.ke_dunia(P.ke_layar(w.x, w.y))
			sal = maxf(sal, Vector2(Stasiun.bungkus(b.x - w.x), b.y - w.y).length())
	periksa(sal < 0.01, "titik peta bolak-balik tepat, juga melewati garis s = 0 (selisih %.4f m)" % sal)
	P.perbesar(2.0, Vector2(200, 200))
	var s0 := P.ke_dunia(Vector2(200, 200))
	P.perbesar(1.3, Vector2(200, 200))
	periksa(s0.distance_to(P.ke_dunia(Vector2(200, 200))) < 0.6, "roda mouse: titik di bawah kursor tetap di tempat")
	for t in ["tempat", "fisika", "distrik", "legenda", "paspor"]:
		m.layar._isi_kolom(t)
		await get_tree().process_frame
		periksa(m.layar._kolom.get_child_count() >= 7, "kolom %s: %d baris" % [t, m.layar._kolom.get_child_count()])
	P.zoom = 1.0
	P.pusat = Vector2(4000.0, 0.0)
	P._klik(P.ke_layar(1500.0, 6000.0))
	await get_tree().process_frame
	var k := Stasiun.koord(m.player.global_position)
	periksa(m.layar.layar == "" and Vector2(k.x - 1500.0, k.y - 6000.0).length() < 1.0 and not m.player.kunci, "klik peta memindahkan pemain")
	var hilang := []
	for q in PetaM.TANDA:
		if q[4] != "" and not String(q[4]).begins_with("@"):
			var ada := false
			for x in m.peta.h["spots"]:
				ada = ada or x["k"] == q[4]
			if not ada:
				hilang.append(q[1])
	periksa(hilang.is_empty(), "semua penanda peta punya tujuan %s" % str(hilang))
	m.ke_tempat("@dek")
	for i in range(4):
		await get_tree().physics_frame
	k = Stasiun.koord(m.player.global_position)
	periksa(m.hub.di_dek and absf(k.z - 175.0) < 1.0, "penanda dek: pemain di dek 175 m (%.1f m)" % k.z)
	Paspor.dapat = {}
	m.ke_tempat("cooper")
	for i in range(3):
		Paspor._t = 1.0
		await get_tree().process_frame
	periksa(Paspor.dapat.has("cooper") and not Paspor.dapat.has("nyc") and m.layar._kartu.visible, "cap Rumah Cooper didapat, kartunya tampil")
	Paspor.dapat = {}
	Paspor.muat()
	periksa(Paspor.dapat.has("cooper"), "paspor tersimpan")
	for i in range(5):
		Setelan.isi["mutu"] = i
		Setelan.terapkan(m)
		if i == 4:
			periksa(is_equal_approx(m.get_viewport().scaling_3d_scale, 0.6) and not m.cahaya.env.ssao_enabled and m.lalu.pengali < 0.3, "kualitas Hemat mengecilkan beban")
	Setelan.isi["mutu"] = 1
	Setelan.terapkan(m)
	m.ke_titik(900.0, 5200.0)
	m.awan.mode = "mendung"
	GameState.seeds = 3
	m.simpan()
	m.awan.mode = "cerah"
	GameState.seeds = 6
	m.ke_tempat("nyc")
	m.muat()
	k = Stasiun.koord(m.player.global_position)
	periksa(GameState.seeds == 3 and m.awan.mode == "mendung" and Vector2(k.x - 900.0, k.y - 5200.0).length() < 1.0, "simpan dan muat: tempat, cuaca, dan isi gudang kembali")
	m.buka_menu()
	await get_tree().process_frame
	periksa(m.di_menu and m.layar._halaman.has("mulai") and not get_tree().paused, "menu mulai di atas stasiun yang hidup")
	m.mulai(false)
	await get_tree().process_frame
	periksa(not m.di_menu and m.player.camera.current and m.player.is_physics_processing(), "mulai: pemain memegang kendali")
	for f in simpanan:
		if simpanan[f] != null:
			var b := FileAccess.open(f, FileAccess.WRITE)
			b.store_buffer(simpanan[f])
		elif FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
