extends Node
## Waktu CPU per bingkai (tanpa layar), dan bagian tiap simpul skrip: simpul dimatikan satu per satu lalu dihitung selisihnya.
##   godot --headless --path game/godot res://tests/ukur_cpu.tscn -- --titik nyc,forest


func _rata(n: int) -> Vector2:
	var a := 0.0
	var b := 0.0
	for i in range(6):
		await get_tree().process_frame
	for i in range(n):
		await get_tree().process_frame
		a += Performance.get_monitor(Performance.TIME_PROCESS)
		b += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
	return Vector2(a, b) / n * 1000.0


func _ready() -> void:
	Setelan.uji = true
	var ar := OS.get_cmdline_user_args()
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	Setelan.isi["mutu"] = 2
	GameState.station_hours = 13.0
	for k in (ar[ar.find("--titik") + 1] if ar.has("--titik") else "nyc,forest,t4").split(","):
		main.ke_tempat(k)
		main.peta.perbarui(main.player.global_position, true)
		for i in range(120):
			await get_tree().process_frame
		main.player.gerak_uji = Vector2(0, -1)
		var d: Vector2 = await _rata(180)
		print("CPU %s bingkai %.2f ms, fisika %.2f ms" % [k, d.x, d.y])
		await _rinci(main, k)
		if ar.has("--matikan"):
			var semua: Array = [self.get_tree().root] 
			var calon: Array = []
			for n: Node in get_tree().root.find_children("*", "", true, false):
				if n.is_processing() or n.is_physics_processing() or n.is_processing_internal() or n.is_physics_processing_internal():
					calon.append(n)
			print("   yang berproses: ", calon.size())
			for n: Node in calon:
				if n == self or n == main.player:
					continue
				var a0 := [n.is_processing(), n.is_physics_processing(), n.is_processing_internal()]
				n.set_process(false)
				n.set_physics_process(false)
				n.set_process_internal(false)
				var e: Vector2 = await _rata(40)
				if e.x < d.x * 0.8:
					print("   tanpa %s %s: %.2f ms" % [n.name, n.get_class(), e.x])
				n.set_process(a0[0])
				n.set_physics_process(a0[1])
				n.set_process_internal(a0[2])
		main.player.gerak_uji = Vector2.ZERO
	get_tree().quit()


## Tiap perbarui() yang dipanggil main.gd, rata-rata 40 kali, dengan pemain bergeser 8 cm tiap kali.
func _rinci(main: Node, k: String) -> void:
	var c: Node = main.cahaya
	var pl: Node = main.player
	var kp := Stasiun.koord(pl.global_position)
	var dt := 1.0 / 60.0
	var d := {
		"awan": func(_p): main.awan.perbarui(dt, 0.04), "cahaya": func(p): c.perbarui(13.0, p, dt, main.awan.tutup, main.awan.pekat), "hujan": func(_p): main.hujan.perbarui(dt, main.awan, pl, 13.0),
		"trem": func(_p): main.trem.perbarui(dt), "hub": func(_p): main.hub.perbarui(dt), "rel": func(_p): main.rel.perbarui(dt), "burung": func(_p): main.burung.perbarui(dt, 0.0), "mesin": func(_p): main.mesin.perbarui(dt, 0.0, 0.0),
		"ladang": func(p): main.ladang.perbarui(dt, 0.0, p), "lapangan": func(_p): main.lapangan.perbarui(dt, 0.0, 0.0), "luar": func(_p): main.luar.perbarui(dt), "suara": func(_p): main.suara.perbarui(dt), "pelabuhan": func(_p): main.pelabuhan.perbarui(dt),
		"lalu (orang dan mobil)": func(_p): main.lalu.perbarui(dt), "penumpang": func(_p): main.penumpang.perbarui(dt), "alun_orang": func(_p): main.alun_orang.perbarui(dt, kp, 13.0, 0.0), "serangga": func(_p): main.serangga.perbarui(dt, kp, 0.0, 0.0, true),
		"lampu_lapak": func(p): main.lampu_lapak.perbarui(dt, p, 0.0, 2), "peta": func(p): main.peta.perbarui(p), "tumbuhan": func(p): main.tumbuhan.perbarui(p), "rumah": func(_p): main.rumah.perbarui(dt), "belanja": func(_p): main.belanja.perbarui(dt), "rahasia": func(_p): main.rahasia.perbarui(dt),
		"cermin": func(_p): main.cermin.perbarui(pl.camera, true, dt), "aksi": func(_p): main.aksi.aksi(), "layar": func(_p): main.layar.perbarui(dt, []), "paspor": func(_p): Paspor.periksa(main, dt), "layar_proses": func(_p): main.layar._process(dt),
	}
	var h := []
	var n := int(OS.get_cmdline_user_args()[OS.get_cmdline_user_args().find("--langkah") + 1]) if OS.get_cmdline_user_args().has("--langkah") else 40
	var jumlah := {}
	var puncak := {}
	var tempat := pl.global_transform as Transform3D
	for i in range(n):                                    # berjalan menyusuri silinder 0,42 m tiap bingkai (90 km/jam), tiap bagian dihitung waktunya
		var kj := Vector2(kp.x, kp.y + i * 0.42)
		pl.global_position = Stasiun.pos(kj.x, kj.y, main.peta.tinggi(kj.x, kj.y) + 0.05)
		for nm in d:
			var t1 := Time.get_ticks_usec()
			d[nm].call(pl.global_position)
			var u := Time.get_ticks_usec() - t1
			jumlah[nm] = jumlah.get(nm, 0) + u
			puncak[nm] = maxi(puncak.get(nm, 0), u)
		if i % 4 == 0:
			await get_tree().process_frame
	pl.global_transform = tempat
	for nm in d:
		h.append([jumlah[nm] / 1000.0 / n, nm, puncak[nm] / 1000.0])
	h.sort_custom(func(a, b): return a[2] > b[2])
	for q in h.slice(0, 9):
		print("   %-24s %.2f ms, terburuk %.2f ms" % [q[1], q[0], q[2]])
