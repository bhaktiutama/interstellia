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
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
