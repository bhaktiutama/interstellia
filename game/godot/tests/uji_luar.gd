extends Node
## Uji luar stasiun: kamera luar, kapsul, naik KS-07S, lepas sandar, terbang, tabrak lambung, sandar otomatis, kembali.
var gagal := 0


func cek(n: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("  (" + ket + ")" if ket != "" else ""))
	if not ok:
		gagal += 1


func langkah(n: int) -> void:
	for i in range(n):
		await get_tree().physics_frame


func _ready() -> void:
	Setelan.uji = true
	var main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await langkah(6)
	var pl = main.player
	var pb: Pelabuhan = main.pelabuhan
	var l: Luar = main.luar
	cek("bagian luar belum dibuat saat di dalam", not l.siap and not pb.siap)
	l.buka()
	await langkah(4)
	cek("kamera luar", l.aktif and l.kamera.current and l.visible and l.jumlah == 9089, "%d benda" % l.jumlah)
	var y0 := l.yaw
	await langkah(60)
	cek("orbit otomatis 0,035 rad per detik", absf(l.yaw - y0 - 0.035) < 0.012, "%.4f" % (l.yaw - y0))
	l.tombol(KEY_2)
	await langkah(240)
	cek("titik lihat 2 = end cap A", absf(l.sasaran.z + 4000.0) < 60.0 and l.jarak < 3000.0, "z %.0f jarak %.0f" % [l.sasaran.z, l.jarak])
	l.tutup()
	await langkah(2)
	cek("kembali ke dalam", pl.camera.current and not l.visible and not main.cahaya.luar)
	# gerbang B1
	main.ke_titik(Pelabuhan.GERBANG.x, Pelabuhan.GERBANG.y + 1.5)
	await langkah(4)
	cek("gerbang B1 menawarkan perjalanan", main.aksi.aksi().size() > 0 and main.aksi.aksi()[0] == "gerbang", str(main.aksi.aksi()))
	main.aksi.lakukan()
	await langkah(3)
	cek("lift berangkat 5x", main.hub.di_kabin and pb.perjalanan)
	var i := 0
	while pb.mode == "" and i < 60 * 25:
		await langkah(5)
		i += 5
	cek("pindah ke kapsul sendiri", pb.mode == "kapsul", "%.1f detik" % (i / 60.0))
	i = 0
	while pb.mode == "kapsul" and i < 60 * 12:
		await langkah(2)
		i += 2
	cek("kapsul 766 m sekitar 5,5 detik", pb.mode == "pilih" and i / 60.0 > 4.5 and i / 60.0 < 7.0, "%.1f detik" % (i / 60.0))
	pb.tombol(KEY_RIGHT)
	await langkah(4)
	cek("panah memilih PR-11", pb.pilihan == "pr11" and pb.kapal.get_meta("id") == "pr11" and pb.papan()[1][0] == "KS-07S")
	pb.tombol(KEY_3)
	await langkah(4)
	cek("angka 3 memilih GX-01, kabin ikut pindah", pb.pilihan == "gx01" and pb._kabin.get_parent() == pb.kapal and pb.mata().z < -6.0)
	pb.tombol(KEY_1)
	await langkah(4)
	cek("kembali ke KS-07S", pb.pilihan == "ks07" and pb.mata() == Pelabuhan.MATA)
	main.aksi.lakukan()
	await langkah(60 * 6)
	cek("duduk di kokpit", pb.mode == "sandar", pb.mode)
	var mata: Vector3 = pb.dok.transform.affine_inverse() * pl.camera.global_position
	cek("mata di kursi pilot", mata.distance_to(pb.p + pb.q * Pelabuhan.MATA) < 0.15, "%.2f m" % mata.distance_to(pb.p + pb.q * Pelabuhan.MATA))
	main.aksi.lakukan()
	await langkah(60 * 6)
	var s1: Vector3 = Pelabuhan.sandaran(0)[0]
	cek("lepas sandar 15 m", pb.mode == "terbang" and absf(pb.p.distance_to(s1) - 15.0) < 0.5, "%.1f m" % pb.p.distance_to(s1))
	pb.uji = {"f": 1.0}
	await langkah(60 * 5)
	cek("gas menambah laju ke arah hidung", pb.v.z < -20.0 and absf(pb.v.x) < 1.0, "%.0f m/s" % pb.v.length())
	pb.uji = {"kx": 1.0}
	await langkah(120)
	pb.uji = {"f": 0.0}
	await langkah(30)
	cek("panah memutar hidung", (pb.q * Vector3(0, 0, -1)).x < 0.9 and pb.q.angle_to(Pelabuhan.sandaran(0)[1]) > 0.5, "%.0f derajat" % rad_to_deg(pb.q.angle_to(Pelabuhan.sandaran(0)[1])))
	pb.tombol(KEY_X)
	await langkah(60 * 8)
	cek("rem sampai berhenti", pb.v.length() < 0.1, "%.2f m/s" % pb.v.length())
	pb.p = Vector3(0, 1500, 0)
	pb.v = Vector3(0, -60, 0)
	await langkah(60 * 9)
	cek("lambung tidak bisa ditembus", Vector2(pb.p.x, pb.p.y).length() >= 1109.9, "r %.0f" % Vector2(pb.p.x, pb.p.y).length())
	pb.p = s1 + Vector3(60, 60, -120)
	pb.v = Vector3(0, 0, 4)
	pb.gas = 0.0
	pb.mesin = 0.0
	cek("boleh sandar di bawah 400 m", pb.boleh_sandar())
	main.aksi.lakukan()
	await langkah(60 * 26)
	cek("sandar otomatis", pb.mode == "sandar" and pb.p.distance_to(s1) < 0.01, pb.mode)
	pb.tombol(KEY_L)
	await langkah(30)
	cek("keluar lewat kapsul", pb.mode == "kapsul" and pb.karah == 1)
	pb.kz = Pelabuhan.Z_HUB - 25.0
	await langkah(60 * 5)
	cek("tiba di hub", main.hub.melayang and pb.mode == "" and not l.visible, pb.mode)
	main.ke_tempat("cooper")
	await langkah(10)
	cek("kembali jadi pejalan kaki", pl.kendaraan == null and pl.camera.current and absf(pl.camera.far - 9500.0) < 1.0)
	cek("paspor terisi", main.syarat_paspor("luar") and main.syarat_paspor("terbang"))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
