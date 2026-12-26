extends Node
## Uji kendali wahana seperti pemain sungguhan: tombol, mouse, dan stik lewat jalur masukan yang sebenarnya, untuk ketiga wahana, dari lepas sandar,
## menikung, ngebut, rem, menuju titik, sampai sandar otomatis dan merapat manual.
var main
var pb: Pelabuhan
var gagal := 0


func cek(n: String, ya: bool, ket := "") -> void:
	print("%s %s  %s" % ["LULUS" if ya else "GAGAL", n, ket])
	if not ya:
		gagal += 1


func langkah(n: int) -> void:
	for i in range(n):
		await get_tree().physics_frame


func tombol(k: int, ya: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = ya
	Input.parse_input_event(e)


func tekan(k: int) -> void:
	tombol(k, true)
	await langkah(3)
	tombol(k, false)
	await langkah(3)


func mouse(x: float, y: float) -> void:
	pb.tengok(-x * 0.0022, -y * 0.0022)                    # tanpa layar mouse tidak bisa dikunci; ini fungsi yang dipanggil player.gd


func hidung() -> Vector3:
	return pb.q * Vector3(0, 0, -1)


## Pilot sederhana: menggeser mouse supaya lingkar bidik menuju titik, seperti orang mengejar tanda di layar.
func menuju(t: Vector3) -> float:
	var l := pb.arah.inverse() * (t - pb.p)
	var x := atan2(l.x, -l.z)
	var y := atan2(l.y, Vector2(l.x, l.z).length())
	mouse(clampf(x, -0.05, 0.05) / 0.0022, -clampf(y, -0.05, 0.05) / 0.0022)
	return hidung().angle_to(t - pb.p)


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	while not main.siap:
		await get_tree().process_frame
	await langkah(5)
	pb = main.pelabuhan
	var s1: Vector3 = Pelabuhan.sandaran(0)[0]
	pb.ke_dermaga()
	await langkah(5)
	for id in Pelabuhan.URUT:
		var sf: Dictionary = Pelabuhan.SIFAT[id]
		pb.mode = "pilih"
		pb.pilih_kapal(id)
		await tekan(KEY_E)
		await langkah(60 * 6)
		await tekan(KEY_E)
		await langkah(60 * 5 + 30)
		cek("%s: lepas sandar dan diam" % id, pb.mode == "terbang" and pb.v.length() < 0.2, "%s %.2f m/s" % [pb.mode, pb.v.length()])
		await langkah(120)
		cek("%s: tidak ditarik kembali ke sandaran" % id, pb.mode == "terbang" and pb.p.distance_to(s1) < 16.0, pb.mode)
		if id == "pr11":
			await tekan(KEY_V)
		tombol(KEY_W, true)
		await langkah(60 * 4)
		tombol(KEY_W, false)
		await langkah(60 * 5)
		cek("%s: W ditahan 4 detik, laju penuh lalu bertahan tanpa ditekan" % id, absf(pb.v.length() - sf["laju"]) < 3.0, "%.0f m/s" % pb.v.length())
		var h0 := hidung()
		for i in range(20):                                   # mouse ke kanan 45 derajat dalam sepertiga detik
			mouse(PI / 4.0 / 20.0 / 0.0022, 0.0)
			await langkah(1)
		var t := 0
		while hidung().angle_to(pb.arah * Vector3(0, 0, -1)) > 0.02 and t < 600:
			await langkah(1)
			t += 1
		var belok := h0.signed_angle_to(hidung(), -(pb.sandaran(0)[1] as Quaternion * Vector3.UP))
		cek("%s: mouse ke kanan, hidung ke kanan" % id, belok > 0.45, "%.0f derajat, %.1f detik" % [rad_to_deg(belok), t / 60.0])
		await langkah(75)
		cek("%s: arah gerak ikut hidung, tidak hanyut" % id, pb.v.normalized().angle_to(hidung()) < 0.03, "%.1f derajat" % rad_to_deg(pb.v.normalized().angle_to(hidung())))
		cek("%s: badan kembali tegak setelah belok" % id, (pb.q * Vector3.UP).angle_to(pb.arah * Vector3.UP) < 0.05)
		h0 = hidung()
		var at := pb.q * Vector3.UP
		tombol(KEY_UP, true)
		await langkah(60)
		tombol(KEY_UP, false)
		await langkah(60)
		cek("%s: panah atas menaikkan hidung" % id, hidung().dot(at) > 0.3, "%.2f" % hidung().dot(at))
		at = pb.q * Vector3.UP
		tombol(KEY_D, true)
		await langkah(45)
		tombol(KEY_D, false)
		await langkah(60)
		cek("%s: D guling ke kanan" % id, (pb.q * Vector3.UP).dot((h0).cross(at)) != 0.0 and (pb.q * Vector3.UP).angle_to(at) > 0.4 and pb.w.length() < 0.05, "%.0f derajat" % rad_to_deg((pb.q * Vector3.UP).angle_to(at)))
		tombol(KEY_SHIFT, true)
		await langkah(60 * 7)
		var vc := pb.v.length()
		tombol(KEY_SHIFT, false)
		await langkah(60 * 6)
		cek("%s: Shift ngebut, dilepas kembali ke laju gas" % id, vc > sf["cepat"] * 0.95 and absf(pb.v.length() - sf["laju"]) < 5.0, "%.0f lalu %.0f m/s" % [vc, pb.v.length()])
		tombol(KEY_SPACE, true)
		await langkah(60 * 5)
		tombol(KEY_SPACE, false)
		await langkah(30)
		cek("%s: Spasi mengerem sampai berhenti" % id, pb.v.length() < 0.5 and pb.gas == 0.0, "%.2f m/s" % pb.v.length())
		# ---- terbang pulang dengan tangan sampai 1,5 km, lalu E ----
		var jauh := pb.p.distance_to(s1)
		var u := Vector3(cos(Pelabuhan.SUDUT[0]), sin(Pelabuhan.SUDUT[0]), 0)
		var tj := s1 + u * 900.0 + Vector3(0, 0, -500)
		tombol(KEY_W, true)
		t = 0
		while pb.p.distance_to(tj) > 250.0 and t < 60 * 120:
			var a := menuju(tj)
			if t == 240:
				tombol(KEY_W, false)
			if t == 300 and a < 0.2:
				tombol(KEY_SHIFT, true)
			if pb.p.distance_to(tj) < 2500.0:
				tombol(KEY_SHIFT, false)
			await langkah(1)
			t += 1
		tombol(KEY_SHIFT, false)
		tombol(KEY_W, false)
		cek("%s: terbang pulang dengan mouse" % id, t < 60 * 120, "%s dalam %d detik" % [Pelabuhan._m(jauh), t / 60])
		await langkah(60 * 3)
		cek("%s: E tersedia" % id, pb.boleh_sandar(), "%s, %.0f m/s" % [Pelabuhan._m(pb.p.distance_to(s1)), pb.v.length()])
		if id == "gx01":                                       # merapat manual: arahkan ke sandaran dengan gas kecil
			t = 0
			tombol(KEY_W, true)
			while pb.mode == "terbang" and t < 60 * 150:
				menuju(s1)
				if pb.gas > 0.6:
					tombol(KEY_W, false)
				await langkah(1)
				t += 1
			tombol(KEY_W, false)
			cek("%s: gas penuh ke sandaran melambat sendiri lalu merapat" % id, pb.mode == "auto", "%d detik, %.1f m/s" % [t / 60, pb.v.length()])
		else:
			await tekan(KEY_E)
			cek("%s: E sandar otomatis" % id, pb.mode == "auto", pb.mode)
		var r_min := 1e9
		var v_maks := 0.0
		t = 0
		while pb.mode == "auto" and t < 60 * 70:
			await langkah(1)
			t += 1
			if pb.p.z > -4900.0:
				r_min = minf(r_min, Vector2(pb.p.x, pb.p.y).length())
			v_maks = maxf(v_maks, pb.v.length())
		cek("%s: tersandar" % id, pb.mode == "sandar" and pb.p.distance_to(s1) < 0.01, "%d detik, paling dekat sumbu %.0f m, laju tertinggi %.0f m/s" % [t / 60, r_min, v_maks])
		cek("%s: jalur tidak menembus dermaga" % id, r_min > 80.0, "%.0f m" % r_min)
	# ---- sandar otomatis dari sisi yang sulit: seberang dermaga, samping lambung ----
	for q in [["seberang dermaga", Vector3(-600, -700, -4900)], ["samping lambung", Vector3(-900, 900, -3600)], ["belakang dermaga", Vector3(10, -5, -6200)], ["tepat di sisi", s1 + Vector3(-300, 200, 30)]]:
		pb.mode = "terbang"
		pb.p = q[1]
		pb.v = Vector3(40, 0, 0)
		pb.q = Quaternion.IDENTITY
		pb.arah = pb.q
		pb._mulai_sandar()
		var r_min := 1e9
		var tembus := false
		var t := 0
		while pb.mode == "auto" and t < 60 * 70:
			await langkah(1)
			t += 1
			var r := Vector2(pb.p.x, pb.p.y).length()
			if pb.p.z > -4830.0 and pb.p.distance_to(s1) > 70.0:
				r_min = minf(r_min, r)
			if absf(pb.p.z) < 4040.0 and r < 1105.0:
				tembus = true
		cek("sandar dari %s" % q[0], pb.mode == "sandar" and not tembus and r_min > 95.0, "%d detik, sumbu %.0f m, tembus lambung %s" % [t / 60, r_min, tembus])
	# ---- gamepad ----
	pb.lakukan("lepas")
	await langkah(60 * 5 + 30)
	pb.pad = {"f": 1.0, "kx": 1.0, "ky": 0.0}
	await langkah(120)
	pb.pad = {"f": 0.0, "kx": 0.0, "ky": 0.0}
	await langkah(90)
	cek("stik analog: gas dan belok", pb.v.length() > 30.0 and pb.q.angle_to(Pelabuhan.sandaran(0)[1]) > 0.8, "%.0f m/s, %.0f derajat" % [pb.v.length(), rad_to_deg(pb.q.angle_to(Pelabuhan.sandaran(0)[1]))])
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
