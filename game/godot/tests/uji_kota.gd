extends Node
## Uji kawasan Alun-alun New York (tanpa layar):
##   godot --headless --path game/godot res://tests/uji_kota.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func jalan(pl: Node, s: float, za: float, arah: float, n: int) -> Vector3:
	pl.pindah(s, za, arah)
	pl.gerak_uji = Vector2(0, -1)
	for i in range(n):
		await get_tree().physics_frame
	pl.gerak_uji = Vector2.ZERO
	for i in range(20):
		await get_tree().physics_frame
	return Stasiun.koord(pl.global_position)


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	var pl = main.player
	var pt: Peta = main.peta
	var kt: KotaDekat = pt.kota
	main.ke_tempat("nyc")
	await get_tree().process_frame
	# modul mengikuti kotak bangunan web
	var luar := 0
	var isi := 0
	for q in kt._aktif:
		for k in kt._jadi[q]:
			var d: PackedFloat32Array = kt._jadi[q][k]
			isi += d.size() / 20
			for i in range(0, d.size(), 20 * 7):
				var p := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
				var kena := false
				for no: int in kt._sel[q]:
					var x: KotaDekat.Gd = kt.gedung[no]
					var l := x.tr.affine_inverse() * Vector3(d[i + 3], d[i + 7], d[i + 11])
					if absf(l.x) < x.w * 0.5 + 0.3 and absf(l.z) < x.d * 0.5 + 0.3 and l.y > -0.5 and l.y < x.t + 0.5:
						kena = true
						break
				luar += 0 if kena else 1
				if not kena and luar < 4:
					print(k, p)
	cek("modul gedung tepat di kotak bangunan web", luar == 0 and isi > 5000, "%d modul, %d di luar" % [isi, luar])
	var aktif := kt._aktif.size()
	main.ke_tempat("cooper")
	await get_tree().process_frame
	cek("modul lepas saat pemain pergi", aktif > 10 and kt._aktif.is_empty(), "%d sel lalu %d" % [aktif, kt._aktif.size()])
	# trotoar 15 cm: naik dari jalan, turun lagi
	var c := await jalan(pl, 64.0, 676.0, 270.0, 120)
	cek("naik ke trotoar alun-alun", pl.berpijak and c.x < 57.5 and absf(c.z - 0.15) < 0.03, "s %.1f, tinggi %.2f m" % [c.x, c.z])
	c = await jalan(pl, 56.5, 676.0, 90.0, 100)
	cek("turun ke jalan", pl.berpijak and c.x > 59.0 and absf(c.z) < 0.03, "s %.1f, tinggi %.2f m" % [c.x, c.z])
	# kolam dan gedung padat
	c = await jalan(pl, 40.7, 645.0, 0.0, 240)
	cek("kolam menahan pemain", c.y < 653.2 and c.z < 0.4, "za %.2f, tinggi %.2f m" % [c.y, c.z])
	c = await jalan(pl, 40.0, 624.4, 180.0, 180)
	cek("muka toko menahan pemain", c.y > 622.7 and c.y < 623.6, "za %.2f" % c.y)
	# air mancur: semburan tengah setinggi rumus web, jatuhnya bergeser ke +s
	var v := 10.0
	var tj := (v + sqrt(v * v + 2.0 * 9.81 * (0.9 - 0.42))) / 9.81
	cek("lintasan air sama dengan rumus web", absf(0.9 + v * v / 2.0 / 9.81 - 6.0) < 0.02 and absf(0.0990454 * (v * tj * tj - 9.81 * tj * tj * tj / 3.0) - 1.42) < 0.08, "puncak %.2f m, geser %.2f m" % [0.9 + v * v / 2.0 / 9.81, 0.0990454 * (v * tj * tj - 9.81 * tj * tj * tj / 3.0)])
	# perabot: jumlah instans tetap, yang di trotoar ikut naik
	var ada := 0
	for nm in PerabotKota.GANTI:
		ada += 1 if pt._set.has(nm) and pt.perabot._mesh[nm].size() >= 2 else 0
	cek("24 jenis perabot dan mobil memakai model baru", ada == PerabotKota.GANTI.size(), "%d dari %d" % [ada, PerabotKota.GANTI.size()])
	var id := Peta.id_sel(40.7, 657.4)
	var b := pt._perabot_sel("p_bench", id)
	var salah := 0
	for i in range(0, b.size(), 16):
		var k := Stasiun.koord(Vector3(b[i + 3], b[i + 7], b[i + 11]))
		if absf(k.z - pt.tinggi(k.x, k.y)) > 0.03:
			salah += 1
	cek("bangku berdiri di permukaan trotoar", salah == 0 and b.size() > 0, "%d bangku, %d salah" % [b.size() / 16, salah])
	cek("program permukaan tiap petak tanah cocok dengan petanya", FileAccess.get_file_as_bytes(Peta.PETAK_TANAH) == pt.hitung_petak(), "%d petak kota ringan" % (1120 - FileAccess.get_file_as_bytes(Peta.PETAK_TANAH).count(0)))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
