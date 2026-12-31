extends Node
## Uji gerak di lantai melengkung dan kesamaan peta dengan versi web (tanpa layar):
##   godot --headless --path game/godot res://tests/uji_jalan.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func langkah(n: int) -> void:
	for i in range(n):
		await get_tree().physics_frame


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	var pl = main.player
	var pt: Peta = main.peta
	var j: Dictionary = pt.h["jumlah"]
	# 6 bangunan distrik Rumah Cooper (lumbung dan 5 silo) memakai aset Blender, jadi tidak lagi ada di data peta
	var aset := 0
	for n in main.find_children("*", "Node3D", true, false):
		if n.scene_file_path.get_file() in ["Lumbung.glb", "Silo.glb"]:
			aset += 1
	cek("jumlah bangunan sama dengan web", int(j["gedung"]) + aset == 22288, "%d data + %d aset Blender" % [j["gedung"], aset])
	cek("jumlah pohon sama dengan web", int(j["pohon"]) == 21910, str(j["pohon"]))
	cek("jumlah perabot sama dengan web", int(j["perabot"]) == 252915, str(j["perabot"]))
	# tinggi tanah di 24 lokasi SPOTS dibanding groundH() versi web
	var maks := 0.0
	for q in pt.h["spots"]:
		maks = maxf(maks, absf(pt.tinggi(q["s"], q["za"]) - KotaDekat.naik(q["s"], q["za"]) - q["h"]))      # trotoar kota sengaja 15 cm lebih tinggi
	cek("tinggi tanah 24 lokasi sama dengan web", maks < 0.02, "selisih terbesar %.4f m" % maks)
	# posisi bangunan pertama di data: bolak-balik koordinat
	var k := Stasiun.koord(Stasiun.pos(5123.4, 777.7, 12.5))
	cek("koordinat bolak-balik", (k - Vector3(5123.4, 777.7, 12.5)).length() < 0.02, str(k))
	# berjalan 6 detik di empat sisi silinder: tetap berpijak dan tegak
	for s in [600.0, 2200.0, 3900.0, 5500.0]:
		pl.pindah(s, 5000.0, 90.0)
		await langkah(20)
		var a := Stasiun.koord(pl.global_position)
		pl.gerak_uji = Vector2(0, -1)
		await langkah(360)
		pl.gerak_uji = Vector2.ZERO
		var b := Stasiun.koord(pl.global_position)
		var tegak: float = pl.global_basis.y.dot(Stasiun.atas(pl.global_position))
		cek("jalan searah putaran di s %d" % int(s), pl.berpijak and tegak > 0.9999 and absf(Stasiun.bungkus(b.x - a.x) - 30.0) < 1.5, "maju %.1f m, berat %.2f g" % [Stasiun.bungkus(b.x - a.x), pl.berat()])
	# berat saat lari 5 m/s: 1,10 g searah putaran, 0,90 g melawan (nilai web)
	pl.pindah(600.0, 5000.0, 90.0)
	pl.gerak_uji = Vector2(0, -1)
	await langkah(60)
	var g1: float = pl.berat()
	pl.arah += PI
	await langkah(60)
	var g2: float = pl.berat()
	pl.gerak_uji = Vector2.ZERO
	cek("berat lari 1,10 g dan 0,90 g", absf(g1 - 1.10) < 0.01 and absf(g2 - 0.90) < 0.01, "%.3f / %.3f" % [g1, g2])
	# lompat 3 m/s: jatuh kembali, melenceng melawan putaran karena Coriolis
	pl.pindah(600.0, 5000.0, 0.0)
	await langkah(40)
	var s0 := Stasiun.koord(pl.global_position).x
	pl.lompat_uji = true
	var puncak := 0.0
	for i in range(120):
		await get_tree().physics_frame
		puncak = maxf(puncak, Stasiun.koord(pl.global_position).z)
	var geser := (Stasiun.koord(pl.global_position).x - s0) * 100.0
	cek("lompat 0,46 m lalu berpijak lagi", pl.berpijak and absf(puncak - 0.46) < 0.05, "puncak %.2f m, melenceng %.1f cm" % [puncak, geser])
	# menabrak dinding Rumah Cooper (muka -za di za 7.295)
	pl.pindah(296.0, 7288.0, 0.0)
	pl.gerak_uji = Vector2(0, -1)
	await langkah(360)
	pl.gerak_uji = Vector2.ZERO
	var c := Stasiun.koord(pl.global_position)
	cek("dinding rumah menahan pemain", c.y < 7295.2, "za %.2f" % c.y)
	# tangga beranda, pintu depan, lalu lantai ruang tamu
	pl.pindah(300.0, 7288.0, 0.0)
	pl.gerak_uji = Vector2(0, -1)
	var beranda := 0.0
	for i in range(170):
		await get_tree().physics_frame
		var q := Stasiun.koord(pl.global_position)
		if q.y > 7293.2 and q.y < 7294.6:
			beranda = q.z
	pl.gerak_uji = Vector2.ZERO
	await langkah(30)
	c = Stasiun.koord(pl.global_position)
	cek("naik beranda dan masuk lewat pintu depan", c.y > 7296.0 and pl.berpijak and absf(beranda - 0.25) < 0.04 and absf(c.z - 0.25) < 0.04, "za %.2f, beranda %.2f m, lantai %.2f m" % [c.y, beranda, c.z])
	# truk, lumbung, dan silo padat
	for q in [["truk", 285.0, 7281.0, 0.0, 7288.0], ["lumbung", 264.0, 7312.0, 0.0, 7321.0], ["silo", 334.0, 7317.0, 0.0, 7324.0]]:
		pl.pindah(q[1], q[2], q[3])
		pl.gerak_uji = Vector2(0, -1)
		await langkah(200)
		pl.gerak_uji = Vector2.ZERO
		c = Stasiun.koord(pl.global_position)
		cek(q[0] + " menahan pemain", c.y < q[4], "za %.2f" % c.y)
	# ladang pemain: berjalan di sela baris menembus ketiga petak, sasaran pandang tetap kena, alat padat, isi peti mengikuti gudang
	var p0: Node3D = main.plots[0]
	for p in main.plots:
		p.growth_h = 144.0
		p.state = 2
	await langkah(3)
	pl.pindah(LadangTani.PUSAT.x + 0.38, 7277.2, 0.0)
	pl.gerak_uji = Vector2(0, -1)
	await langkah(110)
	pl.gerak_uji = Vector2.ZERO
	c = Stasiun.koord(pl.global_position)
	cek("berjalan di sela baris petak", c.y > 7284.5 and pl.berpijak, "za %.2f" % c.y)
	pl.pindah(LadangTani.PUSAT.x + 3.2, LadangTani.PUSAT.y + LadangTani.PETAK_Z[0], 270.0, -8.0)
	await langkah(5)
	cek("petak bisa dibidik dari luar baris", pl.target() == p0, str(pl.target()))
	pl.pindah(LadangTani.TANGKI.x + 3.0, LadangTani.TANGKI.y, 270.0)
	pl.gerak_uji = Vector2(0, -1)
	await langkah(120)
	pl.gerak_uji = Vector2.ZERO
	c = Stasiun.koord(pl.global_position)
	cek("tangki menahan pemain", c.x > LadangTani.TANGKI.x + 0.85, "s %.2f" % c.x)
	GameState.harvested = 0
	p0.interact()
	await langkah(4)
	await get_tree().process_frame
	cek("tongkol panen tampil di peti", main.ladang.tumpukan._mi["jagung"][0].instance_count == 12, str(main.ladang.tumpukan._mi["jagung"][0].instance_count))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
