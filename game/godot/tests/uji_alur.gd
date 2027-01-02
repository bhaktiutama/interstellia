extends Node
## Uji alur vertical slice 1 tanpa layar:
##   godot --headless --path game/godot res://tests/uji_alur.tscn
## Keluar dengan kode 0 bila semua lolos, 1 bila ada yang gagal.

var fails := 0
var main: Node


func check(name: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + name + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		fails += 1


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	await get_tree().process_frame
	GameState.speed = 0.0                      # jam stasiun hanya maju lewat simulate() di uji ini
	var p = main.plots[0]
	var q = main.plots[1]
	var r = main.plots[2]
	check("tiga petak dibuat", main.plots.size() == 3)
	check("pemain punya target()", main.player.has_method("target"))

	# tanam dan siram
	var s0 := GameState.seeds
	p.interact()
	check("tanam: petak tumbuh, benih berkurang", p.state == 1 and GameState.seeds == s0 - 1)
	var t0 := GameState.water_tank
	p.interact()
	check("siram: air penuh, tangki berkurang", is_equal_approx(p.water, 1.0) and GameState.water_tank < t0)

	# tumbuh sampai siap panen dengan disiram tiap 24 jam
	for i in range(3):
		check("belum siap sebelum pagi ke-%d" % (i + 1), p.state == 1)
		GameState.tidur()
		if p.state == 1:
			p.interact()
	check("tumbuh: siap panen setelah 3 pagi disiram", p.state == 2, "tahap %d" % p.stage())
	p._refresh_visual()
	check("tahap 4 tampil 12 tanaman", p._plants.size() == 12)

	# panen
	var h0 := GameState.harvested
	var s1 := GameState.seeds
	p.interact()
	check("panen: 12 tongkol ke peti, benih tidak bertambah", GameState.harvested == h0 + 12 and GameState.seeds == s1)
	check("panen: petak kosong lagi", p.state == 0)

	# dibiarkan kering
	q.interact()
	q.simulate(120.0, GameState.station_hours)
	check("tanpa siram: mati kering", q.state == 3 and q.death_reason == "kering", q.death_reason)
	q.interact()
	check("petak mati bisa dibersihkan", q.state == 0)

	# matang tapi tidak dipetik
	r.interact()
	r.auto_irrigation = true
	GameState.water_tank = 1000.0
	r.simulate(72.0 + 120.0, GameState.station_hours)
	check("tidak dipetik: busuk", r.state == 3 and r.death_reason == "busuk", r.death_reason)
	r.interact()

	# upgrade butuh bahan
	GameState.materials = 0
	var msg: String = main.find_child("Terminal", true, false).interact()
	check("upgrade ditolak tanpa bahan", not GameState.has_robot, msg)

	# ekspedisi orbit tinggi: 5 menit = 83,3 jam
	var hrs0 := GameState.station_hours
	GameState.expedition(0)
	check("ekspedisi orbit tinggi: +83,3 jam, +1 bahan",
		is_equal_approx(GameState.station_hours - hrs0, 5.0 / 60.0 * 1000.0) and GameState.materials == 1)
	GameState.expedition(1)
	check("ekspedisi orbit rendah: +3 bahan", GameState.materials == 4)
	msg = main.find_child("Terminal", true, false).interact()
	check("beli robot panen", GameState.has_robot and GameState.materials == 1, msg)

	# robot panen selama ekspedisi orbit rendah (34,7 hari)
	GameState.tank_cap = 1000.0
	GameState.water_tank = 1000.0
	GameState.seeds = 20
	GameState.harvested = 0
	for x in main.plots:
		x.state = 0
		x.auto_irrigation = true
		x.interact()
	var tick := Time.get_ticks_msec()
	GameState.expedition(1)
	await get_tree().process_frame
	var reps := []
	for x in main.plots:
		reps.append(x.take_report())
	check("robot memanen saat ekspedisi", GameState.harvested > 0, "gudang %d/%d" % [GameState.harvested, GameState.storage_cap])
	check("gudang tidak melebihi kapasitas", GameState.harvested <= GameState.storage_cap)

	# turun ke Millar: 213 hari
	tick = Time.get_ticks_msec()
	var hrs1 := GameState.station_hours
	GameState.expedition(2)
	var dt := Time.get_ticks_msec() - tick
	check("ekspedisi Millar: +213 hari", absf((GameState.station_hours - hrs1) / 24.0 - 213.06) < 0.01, "%.2f hari" % ((GameState.station_hours - hrs1) / 24.0))
	check("simulasi lompatan 213 hari cepat", dt < 2000, "%d ms" % dt)
	var states := []
	for x in main.plots:
		states.append(x.state)
	print("       keadaan petak setelah Millar: ", states, ", gudang ", GameState.harvested, ", air ", int(GameState.water_tank))

	# simpan dan muat
	GameState.seeds = 7
	main.plots[0].state = 1
	main.plots[0].growth_h = 50.0
	GameState.save_game(main.plots)
	GameState.seeds = 99
	main.plots[0].growth_h = 0.0
	GameState.load_game(main.plots)
	check("simpan / muat", GameState.seeds == 7 and is_equal_approx(main.plots[0].growth_h, 50.0))

	# robot panen: berwujud setelah dibeli, menghampiri petak yang baru dipanennya, lalu pulang; lampu kerja menyala malam
	var ro: RobotPanen = main.ladang.robot
	main.player.pindah(236.0, 7290.0, 0.0)
	main.plots[1]._robot_harvests += 1
	var sampai := false
	var pulang := false
	for i in range(60 * 90):
		main.ladang.perbarui(1.0 / 60.0, 1.0, main.player.global_position)
		if ro.kerja == "petik" and absf(ro.letak.x - RobotPanen.DEPAN) < 0.05 and absf(ro.letak.y - LadangTani.PUSAT.y - LadangTani.PETAK_Z[1]) < 0.1:
			sampai = true
		if sampai and ro.letak.distance_to(RobotPanen.KANDANG) < 0.1:
			pulang = true
			break
	check("robot terlihat dan memetik di petaknya", ro.visible and sampai)
	check("robot kembali ke samping peti", pulang)
	check("lampu kerja menyala malam", main.ladang._lampu_kerja.size() > 0 and main.ladang._lampu_kerja[0].light_energy > 1.0)
	# kunang-kunang dan kupu-kupu hanya di dekat tumbuhan, tidak saat hujan
	var kp := Stasiun.koord(main.player.global_position)
	for i in range(300):
		main.serangga.perbarui(1.0 / 60.0, kp, kp.z, 0.0, true)
	check("serangga muncul di padang", main.serangga.visible)
	for i in range(300):
		main.serangga.perbarui(1.0 / 60.0, kp, kp.z, 1.0, true)
	check("serangga hilang saat hujan", not main.serangga.visible)
	# memilih mendung mendatangkan awan hujan ke atas pemain; di tempat tanpa awan tetap kering; petanya bergerak tiap bingkai, bukan sekali sedetik
	main.awan.mode = "cerah"
	main.awan.pemain = Vector2(kp.x, kp.y)
	main.awan.perbarui(1.0, 0.0)
	main.awan.mode = "mendung"
	main.awan.perbarui(1.0, 0.0)
	main.awan.percepat(60.0)
	for i in range(90):
		main.awan.perbarui(0.5, 0.0)
		main.hujan.perbarui(0.5, main.awan, main.player, 13.0)
	check("mendung: hujan turun di atas pemain dan ada awannya (%.2f)" % main.hujan.k, main.hujan.k > 0.9 and main.awan.lebat(kp.x, kp.y) > 0.5)
	var asal: Vector3 = main.player.global_position
	var kering := -1.0
	for i in range(60):
		if main.awan.lebat(i * 103.0, 3000.0) < 0.05:
			kering = i * 103.0
			break
	main.player.global_position = Stasiun.pos(kering, 3000.0, 2.0)
	for i in range(30):
		main.hujan.perbarui(0.5, main.awan, main.player, 13.0)
	check("tidak hujan di tempat tanpa awan (%.2f)" % main.hujan.k, kering >= 0.0 and main.hujan.k < 0.05 and main.hujan.kuat > 0.9)
	main.player.global_position = asal
	var geser := []
	for i in range(30):
		main.awan.perbarui(0.1, 0.0)
		geser.append(main.awan._bv.get_shader_parameter("waktu"))
	var langkah := range(1, 30).map(func(i): return geser[i] - geser[i - 1])
	check("awan maju rata tiap bingkai (%.3f sampai %.3f dt)" % [langkah.min(), langkah.max()], langkah.min() > 0.05 and langkah.max() < 0.15)

	print("SELESAI: %d gagal" % fails)
	get_tree().quit(1 if fails > 0 else 0)
