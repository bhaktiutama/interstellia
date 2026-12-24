extends Node
## Uji kamera foto, tur sinematik, halaman Langit, bulan, dan suara suasana.

var gagal := 0
var main


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	_uji.call_deferred()


func cek(n: String, ya: bool, ket := "") -> void:
	print(("LULUS " if ya else "GAGAL ") + n + ("" if ket == "" else " (" + ket + ")"))
	gagal += 0 if ya else 1


func _t(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


func _tekan(k: int) -> void:
	for a in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = k
		e.keycode = k
		e.pressed = a
		Input.parse_input_event(e)
		await _t(2)


func _uji() -> void:
	await _t(20)
	var pl = main.player
	# kamera foto
	await _tekan(KEY_F)
	var f: KameraFoto = main.foto
	cek("F membuka kamera foto", f.aktif and main.layar.sembunyi)
	await _tekan(KEY_1)
	cek("lensa 28 mm", is_equal_approx(f.fov(), rad_to_deg(2.0 * atan(12.0 / 28.0))) and absf(pl.camera.fov - f.fov()) < 0.1, "%.1f derajat" % f.fov())
	GameState.station_hours = 12.0
	await _t(3)
	f.bukaan = 5
	f.iso = 0
	f.komp = 0.0
	cek("rana otomatis siang f/8 ISO 100 sekitar 1/125", absf(f.t_rana() - 64.0 / 8192.0) < 0.0005, KameraFoto.teks_rana(f.t_rana()))
	cek("paparan otomatis netral", absf(f.selisih()) < 0.05)
	f.manual = true
	f.rana = 9
	cek("manual 1/2000 menjadi gelap 4 langkah", absf(f.selisih() + 4.0) < 0.2, "%.2f" % f.selisih())
	f.manual = false
	pl.angguk(deg_to_rad(-20.0))
	await _t(3)
	f.fokus_tengah()
	cek("fokus tengah ke tanah", f.fokus > 2.0 and f.fokus < 12.0, "%.1f m" % f.fokus)
	await _tekan(KEY_F)
	cek("F menutup kamera foto", not f.aktif and not main.layar.sembunyi and pl.camera.attributes == null)
	# bulan dan gerhana
	var A: Angkasa = main.cahaya.angkasa
	print(main.luar.ke_bulan(5))
	cek("lompat ke Titan membuka kamera luar", main.luar.aktif)
	main.luar.perbarui(0.016)
	var tb: Vector2 = main.luar.titik_bulan()
	var u := get_viewport().get_visible_rect().size
	cek("Titan di dalam bingkai", tb != Vector2.INF and Rect2(Vector2.ZERO, u).has_point(tb), str(tb))
	main.luar.tutup()
	A.ke_gerhana()
	var g := A.gerhana_dalam()
	cek("lompat ke 2 menit sebelum gerhana", absf(g - 120.0) < 5.0, "%.0f s" % g)
	# halaman langit
	main.layar.buka("langit")
	await _t(2)
	cek("halaman Langit terbuka", main.layar.layar == "langit")
	main.layar.buka("")
	main.simpan()
	var o := A.t
	A.t += 5000.0
	main.muat()
	cek("waktu orbit ikut tersimpan", absf(A.t - o) < 2.0)
	# suara
	var S: Suara = main.suara
	cek("suara suasana berputar", S.get_child_count() > 5, "%d pemutar" % S.get_child_count())
	# tur
	main.ke_tempat("cooper")
	await _t(5)
	var jam := GameState.station_hours
	var k0 := Stasiun.koord(pl.global_position)
	await _tekan(KEY_Y)
	var T: Tur = main.tur
	cek("Y memulai tur", T.aktif and T.titik.size() == 22, "%d titik" % T.titik.size())
	var buruk := []
	var laju_maks := 0.0
	var pos := Vector3.ZERO
	var kini := -1
	var t := 0.0
	while T.aktif and t < 420.0:
		await get_tree().process_frame
		t += 1.0 / 60.0
		if not T.aktif:
			break
		var c := get_viewport().get_camera_3d()
		var p: Vector3 = c.global_position if c else Vector3.INF
		if not p.is_finite() or not c.global_basis.is_finite():
			buruk.append(T.i)
		elif not T.titik[T.i].has("luar"):
			var q := Stasiun.koord(p)
			if q.z < main.peta.tinggi(q.x, q.y) + 0.8 and not T.i in buruk:
				buruk.append(T.i)
				print("  titik %d kamera %.1f m dari tanah" % [T.i, q.z - main.peta.tinggi(q.x, q.y)])
		if T.i != kini:
			kini = T.i
			print("  %5.1f s  %s" % [t, T.titik[T.i]["j"]])
	cek("tur selesai sendiri", not T.aktif, "%.0f detik" % t)
	cek("kamera tur tidak pernah di bawah tanah", buruk.is_empty(), str(buruk))
	cek("jam stasiun tidak berubah karena tur", absf(GameState.station_hours - jam) < 0.2)
	var k1 := Stasiun.koord(pl.global_position)
	cek("pemain kembali ke tempat semula", Vector2(k1.x - k0.x, k1.y - k0.y).length() < 1.0)
	cek("cap paspor tur", main.syarat_paspor("tur"))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(gagal)
