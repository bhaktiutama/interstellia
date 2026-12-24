extends Node
## Uji fitur susulan: terminal, bendera, pilihan planet, Lab fisika, papan skor, layar kedatangan bus, bahasa Inggris, suasana daun.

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


func _uji() -> void:
	await _t(20)
	var pl = main.player
	# terminal
	main.ke_titik(110.0, 215.0)
	await _t(60)
	var T: TerminalDalam = main.terminal
	var k := Stasiun.koord(pl.global_position)
	cek("berdiri di dalam terminal", TerminalDalam.dalam(k), "tinggi %.2f m" % k.z)
	cek("papan keberangkatan hidup", T.papan[0][0].text == "KS-07S" and T.jam_lbl.text != "", T.papan[1][3].text)
	cek("180 bangku ruang tunggu", TerminalDalam.kursi.size() == 180 * 16, str(TerminalDalam.kursi.size() / 16))
	var sisa := 0
	for n in main.peta.get_node("Dasar").get_children():
		if n is MeshInstance3D and n.mesh and n.mesh.get_surface_count() > 0 and String(n.name).begins_with("d_padat"):
			var a: Array = n.mesh.surface_get_arrays(0)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			for i in range(0, ix.size(), 3):
				var q := Stasiun.koord((v[ix[i]] + v[ix[i + 1]] + v[ix[i + 2]]) / 3.0)
				if TerminalDalam.dalam(q) and q.z > 0.3:
					sisa += 1
	cek("bagian dalam polos sudah dibuang", sisa == 0, "%d segitiga" % sisa)
	var bk: Dictionary = {}
	for x in [-10.6, -14.8, 8.8]:
		main.ke_titik(110.0 + x, 196.0 - 24.95)
		await _t(30)
		bk = main.aksi.bangku(Stasiun.koord(pl.global_position))
		if not bk.is_empty():
			break
	cek("bangku terminal bisa diduduki", not bk.is_empty(), str(bk))
	# bendera
	cek("bendera terpasang", main.bendera != null and main.bendera.get_child_count() > 6)
	# planet
	var A: Angkasa = main.cahaya.angkasa
	main.ganti_planet("jupiter")
	await _t(5)
	cek("Jupiter: orbit 3,68 jam", absf(A.T / 3600.0 - 3.68) < 0.03, "%.2f jam" % (A.T / 3600.0))
	cek("Jupiter: 5 bulan, Io terdekat setelah Amalthea", A.BULAN.size() == 5 and A.BULAN[0][0] == "Io")
	var lama := 0.0
	var tt := A.t
	A.laju_i = 0
	A.ke_gerhana()
	for i in range(1200):
		A.perbarui(10.0)
		if A.k < 0.5:
			lama += 10.0
	cek("gerhana Jupiter sekitar 1,23 jam", absf(lama / 3600.0 - 1.23) < 0.12, "%.2f jam" % (lama / 3600.0))
	cek("papan terminal ikut planet", main.pelabuhan.papan()[0][1].contains("Jupiter"))
	A.t = tt
	main.ganti_planet("saturnus")
	cek("kembali ke Saturnus 37,6 jam", absf(A.T / 3600.0 - 37.57) < 0.1 and A.BULAN.size() == 8)
	# lab fisika
	main.layar.buka("fisika")
	await _t(3)
	cek("halaman Lab fisika", main.layar.layar == "fisika")
	main.layar.buka("")
	main.ke_titik(300.0, 7200.0)
	await _t(30)
	main.bola.tinggi_jatuh = 100.0
	var b: Dictionary = main.bola.lepas(true)
	for i in range(900):
		await get_tree().process_frame
		if b["pantul"] > 0 or b["selesai"]:
			break
	cek("bola 100 m melenceng oleh Coriolis", b["pantul"] > 0 or b["selesai"], "pantul %d" % b["pantul"])
	main.bola.tinggi_jatuh = 10.0
	# baseball
	var L: LapanganMain = main.lapangan
	cek("papan skor awal sama dengan web", L._papan.size() == 3 and L._papan[0][9].text == "4" and L._papan[1][9].text == "4", "%s : %s" % [L._papan[0][9].text, L._papan[1][9].text])
	var g0 := L.giliran
	for i in range(3):
		L._out()
	cek("tiga out berganti sisi", L.giliran != g0 and L.mati_ == 0)
	# halte bus
	var h: Array = []
	for l in main.lalu.lajur:
		if not l.halte.is_empty():
			h = l.halte[0]
			break
	main.ke_titik(h[2] + 1.0, h[3] + 1.0)
	await _t(90)
	cek("layar kedatangan di halte", main.papan_halte.hud != "" and main.papan_halte._kotak.visible, main.papan_halte.hud)
	var o := Stasiun.koord(main.papan_halte._kotak.global_position)
	cek("layar menempel di halte", Vector2(Stasiun.bungkus(o.x - h[2]), o.y - h[3]).length() < 3.0 and o.z > 1.8 and o.z < 2.8, "tinggi %.2f m" % o.z)
	# sekolah dan rumah sakit
	cek("9 sekolah dan 2 rumah sakit dirinci", main.sipil.sekolah.size() == 9 and main.sipil.rumah_sakit.size() == 2, str(main.sipil.rumah_sakit.map(func(x): return x[2])))
	# bahasa
	Setelan.isi["bahasa"] = "en"
	cek("bahasa Inggris untuk tulisan berisi angka", Bahasa.t("Gerhana Saturnus dalam 9 menit. Lihat ke end cap B atau kamera luar (V).") == "Saturn eclipse in 9 minutes. Look at end cap B or use the outside camera (V).")
	Setelan.isi["bahasa"] = "id"
	# daun
	for m in ["gugur", "hijau", "campur"]:
		main.tumbuhan.musim(m)
		await _t(2)
	cek("suasana daun berganti", main.tumbuhan.daun == "campur")
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(gagal)
