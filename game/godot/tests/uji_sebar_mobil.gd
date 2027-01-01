extends Node
## Uji mobil parkir di perumahan: tersebar di semua distrik, tidak di jalan raya, tidak saling tindih, punya kotak tabrakan, dan bisa dikemudikan.
##   godot --headless --path game/godot res://tests/uji_sebar_mobil.tscn
var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	gagal += int(not ok)


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	var d := MobilRumah.data()
	var per := {}
	var raya := 0
	var tindih := 0
	var petak := {}
	for i in range(0, d.size(), 7):
		var s := d[i + 1]
		var za := d[i + 2]
		var nm: String = main.peta.distrik(s, za)
		per[nm] = per.get(nm, 0) + 1
		raya += int(absf(s - Stasiun.ART * roundf(s / Stasiun.ART)) < 10.0 or absf(za - 250.0 * roundf(za / 250.0)) < 10.0)
		var k := Vector2i(int(floor(s / 8.0)), int(floor(za / 8.0)))
		for a in range(-1, 2):
			for b in range(-1, 2):
				for m: Vector2 in petak.get(k + Vector2i(a, b), []):
					tindih += int(m.distance_to(Vector2(s, za)) < 6.0)
		if not petak.has(k):
			petak[k] = []
		petak[k].append(Vector2(s, za))
	cek("mobil parkir perumahan", d.size() / 7 > 2000, "%d mobil" % (d.size() / 7))
	per.erase("New York")
	var sedikit := 1e9
	for n in per:
		sedikit = minf(sedikit, per[n])
	cek("tersebar di semua distrik perumahan", per.size() >= 12 and sedikit >= 80, "%d distrik, paling sedikit %d" % [per.size(), sedikit])
	cek("tidak di jalan raya", raya == 0, str(raya))
	cek("tidak saling tindih", tindih == 0, str(tindih))
	var i := 700 * 7
	main.player.pindah(d[i + 1] - 1.9 * cos(d[i + 3]), d[i + 2] + 1.9 * sin(d[i + 3]), 0.0)
	main.peta._antre.clear()
	main.peta.perbarui(main.player.global_position, true)
	for q in range(6):
		await get_tree().physics_frame
	var g := Vector2(cos(d[i + 3]), -sin(d[i + 3]))
	var m: Dictionary = main.peta.perabot.mobil_dekat(Stasiun.koord(main.player.global_position).x, Stasiun.koord(main.player.global_position).y, atan2(g.x, g.y))
	cek("bisa didekati untuk dikemudikan", not m.is_empty() and Vector2(Stasiun.bungkus(m["s"] - d[i + 1]), m["za"] - d[i + 2]).length() < 0.6, str(m.get("jenis", "")))
	var q := PhysicsPointQueryParameters3D.new()
	q.position = Stasiun.pos(d[i + 1], d[i + 2], main.peta.tinggi(d[i + 1], d[i + 2]) + 0.8)
	cek("punya kotak tabrakan", not main.get_world_3d().direct_space_state.intersect_point(q).is_empty())
	print("SELESAI gagal ", gagal)
	get_tree().quit(gagal)
