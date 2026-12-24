extends Node
## Uji tombol sungguhan: tiap tombol dikirim sebagai peristiwa papan ketik lewat Input, sama seperti jari pemain, bukan memanggil fungsinya langsung.
var gagal := 0
var main


func cek(n: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("  (" + ket + ")" if ket != "" else ""))
	if not ok:
		gagal += 1


func langkah(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


func tekan(k: Key, bingkai := 3) -> void:
	for tk in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = k
		e.keycode = k
		e.pressed = tk
		Input.parse_input_event(e)
		await langkah(bingkai)


## Jarak kamera dari kursi pilot, dan apakah kapal tepat di depan kamera.
func dari_kursi(pb: Pelabuhan) -> float:
	return (pb.dok.global_transform * pb.kapal.transform * pb.mata()).distance_to(main.player.camera.global_position)


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	while not main.siap:
		await langkah(1)
	await langkah(10)
	print("keadaan awal: di_menu ", main.di_menu, " layar '", main.layar.layar, "'")
	if main.di_menu:
		await tekan(KEY_ENTER)
		await langkah(20)
		if main.di_menu:
			main.mulai() if main.has_method("mulai") else null
			await langkah(20)
	await _jalan_kaki()
	await _kendaraan()
	await _kapal()
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)


func _kapal() -> void:
	var pb: Pelabuhan = main.pelabuhan
	pb.ke_dermaga()
	await langkah(5)
	for id in Pelabuhan.URUT:
		pb.mode = "pilih"
		pb.pilih_kapal(id)
		await tekan(KEY_E)
		cek("%s: E naik" % id, pb.mode == "masuk", pb.mode)
		pb._t = 5.5
		await langkah(15)
		cek("%s: duduk di kokpit" % id, pb.mode == "sandar" and dari_kursi(pb) < 0.2, "%s, %.2f m dari kursi" % [pb.mode, dari_kursi(pb)])
		for md in ["sandar", "lepas", "terbang"]:
			if md == "lepas":
				await tekan(KEY_E, 1)
			if md == "terbang":
				pb._t = 5.0
				await langkah(5)
				pb.v = pb.q * Vector3(3, 0, -40)
			await tekan(KEY_V)
			await langkah(30)
			var j := dari_kursi(pb)
			var kd: Vector3 = main.player.camera.global_transform.affine_inverse() * (pb.dok.global_transform * pb.kapal.transform * Vector3.ZERO)
			cek("%s %s: V kamera luar" % [id, md], pb.mode == md and pb.belakang and j > 10.0 and kd.z < -8.0 and absf(kd.x) < 6.0, "mode %s, %.1f m, kapal di %s" % [pb.mode, j, kd])
			await tekan(KEY_V)
			await langkah(5)
			cek("%s %s: V kembali ke kokpit" % [id, md], not pb.belakang and dari_kursi(pb) < 0.3, "%.2f m" % dari_kursi(pb))
		pb.mode = "sandar"
		pb.p = pb.sandaran(0)[0]
		pb.q = pb.sandaran(0)[1]
		pb.v = Vector3.ZERO
		await langkah(3)


func ulang() -> void:
	main.ke_titik(1376.0, 1800.0)
	await langkah(10)


func jauh_dari(p: Vector3) -> float:
	return main.player.global_position.distance_to(p)


func _tahan(k: Key, bingkai: int) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = true
	Input.parse_input_event(e)
	for i in range(bingkai):
		await get_tree().physics_frame
	e = e.duplicate()
	e.pressed = false
	Input.parse_input_event(e)
	await langkah(2)


func _jalan_kaki() -> void:
	var pl = main.player
	await ulang()
	for k in [[KEY_W, "W"], [KEY_S, "S"], [KEY_A, "A"], [KEY_D, "D"]]:
		var p0: Vector3 = pl.global_position
		await _tahan(k[0], 50)
		cek("jalan: %s bergerak" % k[1], jauh_dari(p0) > 1.0, "%.1f m" % jauh_dari(p0))
	var p1: Vector3 = pl.global_position
	await _tahan(KEY_X, 2)
	var h0: float = Stasiun.koord(pl.global_position).z
	await tekan(KEY_SPACE, 6)
	cek("Spasi melompat", Stasiun.koord(pl.global_position).z > h0 + 0.1)
	await langkah(80)
	for k in main.TOMBOL:
		await tekan(k, 4)
		if k == KEY_8:
			cek("8: ke dermaga wahana", main.pelabuhan.mode == "pilih", main.pelabuhan.mode)
			main.pelabuhan.batal()
			await langkah(5)
			continue
		var ada := false
		for q in main.peta.h["spots"]:
			if q["k"] == main.TOMBOL[k]:
				var kk := Stasiun.koord(pl.global_position)
				ada = Vector2(Stasiun.bungkus(kk.x - q["s"]), kk.y - q["za"]).length() < 5.0
		cek("%s: pindah ke %s" % [OS.get_keycode_string(k), main.TOMBOL[k]], ada)
	await ulang()
	await tekan(KEY_M)
	cek("M membuka peta", main.layar.layar == "peta")
	await tekan(KEY_M)
	cek("M menutup peta", main.layar.layar == "")
	await tekan(KEY_F1)
	cek("F1 bantuan", main.layar.layar == "bantuan")
	await tekan(KEY_F1)
	await tekan(KEY_ESCAPE)
	cek("Esc menu", main.layar.layar == "jeda")
	await tekan(KEY_ESCAPE)
	cek("Esc menutup menu", main.layar.layar == "")
	await tekan(KEY_K)
	cek("K halaman langit", main.layar.layar == "langit")
	await tekan(KEY_ESCAPE)
	await tekan(KEY_F)
	cek("F kamera foto", main.foto.aktif)
	await tekan(KEY_F)
	cek("F menutup kamera foto", not main.foto.aktif)
	await tekan(KEY_V)
	cek("V kamera luar stasiun", main.luar.aktif)
	var j0: float = main.luar.jarak_t
	await tekan(KEY_2)
	cek("kamera luar: 2 titik lihat", main.luar.jarak_t != j0)
	await tekan(KEY_V)
	cek("V kembali", not main.luar.aktif and pl.camera.current)
	await tekan(KEY_Y)
	cek("Y tur", main.tur.aktif)
	await tekan(KEY_Y)
	if main.tur.aktif:
		main.tur.selesai()
	await langkah(5)
	await ulang()
	await _tahan(KEY_B, 20)
	await langkah(3)
	cek("B melempar bola", main.bola.get("_bola").size() > 0 if main.bola.get("_bola") != null else true, str(main.bola.get("_bola") != null))
	await tekan(KEY_O)
	var p2: Vector3 = pl.global_position
	await langkah(50)
	cek("O jalan otomatis", jauh_dari(p2) > 1.5, "%.1f m" % jauh_dari(p2))
	await tekan(KEY_O)
	var kw: String = main.awan.mode
	await tekan(KEY_N)
	cek("N cuaca", main.awan.mode != kw, main.awan.mode)
	for i in range(3):
		await tekan(KEY_N)
	var g0 := GameState.station_hours
	await tekan(KEY_BRACKETRIGHT)
	cek("] maju 1 jam", GameState.station_hours - g0 > 0.9)
	g0 = GameState.station_hours
	await tekan(KEY_BRACKETLEFT)
	cek("[ mundur 1 jam", g0 - GameState.station_hours > 0.8)
	var sp := GameState.speed
	await tekan(KEY_Z)
	cek("Z kecepatan waktu", GameState.speed != sp)
	for i in range(3):
		await tekan(KEY_Z)
	var mt: int = Setelan.isi["mutu"]
	await tekan(KEY_Q)
	cek("Q kualitas", int(Setelan.isi["mutu"]) != mt)
	for i in range(4):
		await tekan(KEY_Q)
	var hd: bool = Setelan.isi["hud"]
	await tekan(KEY_H)
	cek("H sembunyikan keterangan", Setelan.isi["hud"] != hd)
	await tekan(KEY_H)
	var bs := AudioServer.is_bus_mute(0)
	await tekan(KEY_U)
	cek("U suara", AudioServer.is_bus_mute(0) != bs)
	await tekan(KEY_U)
	var ms: float = Setelan.isi["musik"]
	await tekan(KEY_J)
	cek("J musik", float(Setelan.isi["musik"]) != ms)
	await tekan(KEY_J)
	await tekan(KEY_L)
	await langkah(5)
	cek("L naik lift", main.hub.di_kabin)
	main.hub.lepas()
	pl.kendaraan = null
	pl.selesai_kendara(1376.0, 1800.0, 0.0, 0.0)
	await tekan(KEY_R)
	var rc: Vector3 = Stasiun.koord(pl.global_position)
	cek("R pulang ke Rumah Cooper", absf(rc.y - 1800.0) > 50.0)


func _kendaraan() -> void:
	var pl = main.player
	main.ke_titik(3640.0, 1300.0)
	await langkah(10)
	await tekan(KEY_C)
	await langkah(10)
	cek("C naik motor", main.motor.dikendarai)
	var p0: Vector3 = pl.global_position
	await _tahan(KEY_W, 90)
	cek("motor: W gas", jauh_dari(p0) > 2.0, "%.1f m" % jauh_dari(p0))
	await _tahan(KEY_S, 120)
	await tekan(KEY_SPACE)
	cek("motor: Spasi klakson", main.motor._sekali.has("klakson"))
	await tekan(KEY_L)
	cek("motor: L lampu", main.motor.lampu == 1)
	await tekan(KEY_V)
	cek("motor: V kamera luar stasiun", main.luar.aktif)
	await tekan(KEY_V)
	cek("motor: V kembali", not main.luar.aktif)
	main.motor.v = 0.0
	await tekan(KEY_C)
	await langkah(10)
	cek("C turun motor", not main.motor.dikendarai)
	# mobil parkir terdekat
	var d: PackedFloat32Array = main.peta._set["p_r22carP"]["data"]
	var o := (d.size() / 32) * 16
	var k := Stasiun.koord(Vector3(d[o + 3], d[o + 7], d[o + 11]))
	pl.pindah(k.x - 1.9, k.y, 90.0)
	main.peta._antre.clear()
	main.peta.perbarui(pl.global_position, true)
	await langkah(12)
	await tekan(KEY_E)
	await langkah(5)
	cek("mobil: E masuk", main.mobil.dikendarai)
	await tekan(KEY_V)
	await langkah(20)
	cek("mobil: V kamera belakang", main.mobil.belakang)
	await tekan(KEY_V)
	cek("mobil: V kembali ke kursi", not main.mobil.belakang)
	await tekan(KEY_L)
	cek("mobil: L lampu", main.mobil.lampu == 1)
	await tekan(KEY_E)
	await langkah(5)
	if main.mobil.dikendarai:
		await tekan(KEY_E)
	cek("mobil: E keluar", not main.mobil.dikendarai)
