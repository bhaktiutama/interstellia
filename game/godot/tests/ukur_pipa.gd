extends Node
## Berapa bahan versi cepat (pipeline khusus) yang harus disusun kartu grafis di tiap keadaan, dan berapa lama antreannya.
## Selama antrean belum habis Godot memakai versi serbabisa yang 2 sampai 3 kali lebih berat.

const J := ["KANVAS", "JARING", "PERMUKAAN", "GAMBAR", "KHUSUS"]
var _ada := false


func _ready() -> void:
	Setelan.uji = true
	Setelan.isi["mutu"] = 2
	Setelan.isi["otomatis"] = false
	var main: Node = load("res://scenes/main.tscn").instantiate()
	get_tree().root.add_child.call_deferred(main)
	for i in range(3):
		await get_tree().process_frame
	await _catat("mulai", 20)
	if OS.get_cmdline_user_args().has("--panas"):             # sesudah layar muat menyiapkan bahan: yang masih tersisa harus mendekati nol
		await PanasShader.jalankan(main, func(_k: float) -> void: pass)
		await _catat("panas", 2)
	if OS.get_cmdline_user_args().has("--satu"):              # sakelar mana yang memaksa semua bahan disusun ulang
		main.ke_tempat("nyc")
		await _catat("nyc", 12)
		var vp: Viewport = main.get_viewport()
		var env: Environment = main.cahaya.env
		for q: Array in [["saring_low", func() -> void: RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)],
				["atlas1024", func() -> void: RenderingServer.directional_shadow_atlas_set_size(1024, true)],
				["fxaa", func() -> void: vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA],
				["tanpaglow", func() -> void: env.glow_enabled = false],
				["bilinear", func() -> void: vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR],
				["skala05", func() -> void: vp.scaling_3d_scale = 0.5],
				["ssao", func() -> void: env.ssao_enabled = true],
				["ssao_mati", func() -> void: env.ssao_enabled = false],
				["jarakbayang", func() -> void: main.cahaya.matahari.directional_shadow_max_distance = 60.0],
				["tanpabayang", func() -> void: main.cahaya.matahari.shadow_enabled = false],
				["bayang", func() -> void: main.cahaya.matahari.shadow_enabled = true],
				["campur", func() -> void: main.cahaya.matahari.directional_shadow_blend_splits = true],
				["saring_med", func() -> void: RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)]]:
			q[1].call()
			await _catat(q[0], 4)
		for k in ["market", "cooper"]:
			main.ke_tempat(k)
			await _catat(k, 8)
		get_tree().quit()
		return
	for k in ["cooper", "nyc", "market", "forest", "corn", "spaceport", "skyway", "aerial", "nyc"]:
		main.ke_tempat(k)
		await _catat(k, 14)
	GameState.jam_semu = 21.0
	await _catat("malam", 8)
	for m in [3, 4, 2, 1]:
		Setelan.isi["mutu"] = m
		Setelan.terapkan(main)
		await _catat("mutu%d" % m, 6)
	get_tree().quit()


func _angka() -> PackedInt64Array:
	var r := PackedInt64Array()
	for i in [RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION]:
		r.append(RenderingServer.get_rendering_info(i))
	return r


var _lama := PackedInt64Array([0, 0, 0, 0, 0])
func _catat(nama: String, bingkai: int) -> void:
	var t0 := Time.get_ticks_msec()
	for i in range(bingkai):
		await get_tree().process_frame
	var t1 := Time.get_ticks_msec()
	_ada = false
	WorkerThreadPool.add_task(func() -> void: _ada = true, false, "penanda")
	while not _ada:
		await get_tree().process_frame
	var a := _angka()
	var s := ""
	for i in range(5):
		s += " %s +%d" % [J[i], a[i] - _lama[i]]
	_lama = a
	print("PIPA %-10s%s  gambar %.1f dtk, antre %.1f dtk" % [nama, s, (t1 - t0) / 1000.0, (Time.get_ticks_msec() - t1) / 1000.0])
