extends Node
## Uji scripts/rahasia.gd (tanpa layar). SPOILER.

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func _ready() -> void:
	Setelan.uji = true
	if "--letak" in OS.get_cmdline_user_args():
		GameState.benih_rahasia = 77
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	GameState.tas = {}
	var pl = main.player
	var r: Rahasia = main.rahasia
	r.pulihkan({})
	var hitung := []
	for j in Rahasia.JUMLAH:
		hitung.append("%s %d/%d" % [j, r.titik[j].size(), Rahasia.JUMLAH[j]])
		if "--letak" in OS.get_cmdline_user_args():
			for q in r.titik[j].slice(0, 6):
				print("LETAK %s %d %.1f:%.1f:0:%.0f" % [j, q["no"], q["s"] + sin(q["arah"]) * 4.0, q["za"] + cos(q["arah"]) * 4.0, rad_to_deg(q["arah"]) + 180.0])
	var penuh := true
	for j in Rahasia.JUMLAH:
		penuh = penuh and r.titik[j].size() >= Rahasia.JUMLAH[j] * 0.7
	cek("semua jenis punya letak", penuh, ", ".join(hitung))
	var tutup := 0
	var t0 := Time.get_ticks_msec()
	for b in range(6):                                        # enam permainan berbeda
		GameState.benih_rahasia = 1000 + b
		r._susun()
		for j in ["telepon", "mesin"]:
			for q in r.titik[j]:
				tutup += int(r._depan_pintu(q["s"], q["za"]))
	cek("tidak menghalangi pintu toko atau lobi", tutup == 0, "%d, %d ms per susunan" % [tutup, (Time.get_ticks_msec() - t0) / 6])
	for j in ["telepon", "mesin", "astronot", "peti", "robot", "bebek", "pintu"]:
		var q: Dictionary = r.titik[j][0]
		var a: float = q["arah"]
		var jr := 7.0 if j == "bebek" else 1.3
		var p0 := Vector3.ZERO
		pl.pindah(q["s"] + sin(a) * jr, q["za"] + cos(a) * jr, rad_to_deg(a) + 180.0)
		main.peta.perbarui(pl.global_position, true)
		r._segarkan()
		await get_tree().process_frame
		var ak := r.aksi()
		cek("ajakan " + j, not ak.is_empty() and ak[0] == j, str(ak))
		p0 = pl.global_position
		var ok := r.lakukan()
		for i in range(100):
			await get_tree().process_frame
		cek("aksi " + j, ok)
		if j == "pintu":
			cek("pintu memindahkan pemain ke tempat lain", pl.global_position.distance_to(p0) > 20.0, "%.0f m" % pl.global_position.distance_to(p0))
		if j == "robot":
			for i in range(200):
				await get_tree().physics_frame
			cek("robot ikut", (r._kucing["p"] as Vector3).distance_to(pl.global_position) < 3.5, "%.1f m" % (r._kucing["p"] as Vector3).distance_to(pl.global_position))
	cek("barang masuk tas", GameState.tas.get("astronot", 0) == 1 and GameState.tas.get("apel_emas", 0) == 1, Belanja.isi_tas())
	for i in range(1, 7):
		r.temu["astronot %d" % i] = true
	r.pulihkan(r.data_simpan())
	cek("ketujuhnya memberi hadiah", pl.lompat_kali > 2.0)
	GameState.station_hours = 21.5
	r.malam = 1.0
	r._jeda_kunang = 0.0
	pl.pindah(r.titik["robot"][1]["s"], r.titik["robot"][1]["za"], 0.0)
	main.peta.perbarui(pl.global_position, true)
	main.cahaya.jam = 21.5
	for i in range(30):
		r.malam = 1.0
		r._cahaya_kecil(0.3)
	cek("cahaya kecil muncul di malam hari", r._kunang_t > 0.0)
	r._jeda_kertas = -1.0
	pl.berpijak = true
	for i in range(60):
		r._terbang(0.2)
	cek("pesawat kertas mendarat", r._kertas.is_empty() or r._kertas["t"] >= 1.0)
	# benang cerita: tiap jenis memberi satu halaman, lengkap membuka ruang kerja
	cek("halaman tercatat dari temuan", r.jumlah_halaman() >= 6, "%d: %s" % [r.jumlah_halaman(), r.temu.keys().filter(func(k): return k.begins_with("hal "))])
	r.temu = {}
	pl.pindah(r.titik["pintu"][0]["s"], r.titik["pintu"][0]["za"], 0.0)
	for j in Rahasia.HALAMAN:
		cek("belum lengkap sebelum " + j, not r.lengkap())
		r._catat(j)
	cek("semua halaman lengkap", r.lengkap() and r.buku().size() == Rahasia.HALAMAN.size())
	main.layar.buka("buku")
	await get_tree().process_frame
	cek("buku biru terbuka", main.layar._halaman.has("buku"))
	main.layar.buka("")
	var q0: Dictionary = r.titik["pintu"][0]
	pl.pindah(q0["s"] + sin(q0["arah"]) * 1.3, q0["za"] + cos(q0["arah"]) * 1.3, rad_to_deg(q0["arah"]) + 180.0)
	main.peta.perbarui(pl.global_position, true)
	r._segarkan()
	cek("pintu siap", r.lakukan())
	for i in range(120):
		await get_tree().process_frame
	cek("pintu berikutnya menuju ruang kerja", r.di_ruang)
	var luas := {}
	var antre := [Vector2i(0, 5)]
	while not antre.is_empty():
		var v: Vector2i = antre.pop_back()
		for e in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if not luas.has(v + e) and r._lega_ruang(Vector2(v + e) * 0.2):
				luas[v + e] = true
				antre.append(v + e)
	cek("ruangannya bisa dijelajahi", luas.size() > 250 and luas.has(Vector2i(0, 23)), str(luas.size()))
	pl.gerak_uji = Vector2(0, -1)
	for i in range(60):
		await get_tree().physics_frame
	pl.gerak_uji = Vector2.ZERO
	var qr: Vector3 = Rahasia.kerangka_ruang().affine_inverse() * pl.global_position
	cek("berjalan di dalamnya", -qr.z > 1.8 and absf(qr.y) < 0.05, str(qr))
	pl.global_position = Rahasia.kerangka_ruang() * Vector3(1.2, 0, -1.4)
	cek("perekam", str(r.aksi()).contains("rekam"), str(r.aksi()))
	r.lakukan()
	for i in range(40):
		r._putar_rekaman(3.0)
	cek("rekaman habis, foto bisa dibalik", r.temu.has("rekaman") and r.aksi()[0] == "foto", str(r.aksi()))
	r.lakukan()
	cek("foto masuk tas", r.temu.has("foto") and GameState.tas.get("foto_lama", 0) == 1)
	pl.global_position = Rahasia.kerangka_ruang() * Vector3(0, 0, -0.6)
	cek("keluar", r.lakukan() and not r.di_ruang and Stasiun.koord(pl.global_position).z > -5.0)
	var tanpa := []
	Setelan.isi["bahasa"] = "en"
	for k in Rahasia.HALAMAN.values() + Rahasia.REKAMAN:
		if Bahasa.t(k) == k:
			tanpa.append(k.left(30))
	cek("semua halaman punya versi Inggris", tanpa.is_empty(), str(tanpa))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
