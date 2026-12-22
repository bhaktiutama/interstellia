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
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	var pl = main.player
	var pt: Peta = main.peta
	var j: Dictionary = pt.h["jumlah"]
	cek("jumlah bangunan sama dengan web", int(j["gedung"]) == 22288, str(j["gedung"]))
	cek("jumlah pohon sama dengan web", int(j["pohon"]) == 21910, str(j["pohon"]))
	cek("jumlah perabot sama dengan web", int(j["perabot"]) == 252915, str(j["perabot"]))
	# tinggi tanah di 24 lokasi SPOTS dibanding groundH() versi web
	var maks := 0.0
	for q in pt.h["spots"]:
		maks = maxf(maks, absf(pt.tinggi(q["s"], q["za"]) - q["h"]))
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
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
