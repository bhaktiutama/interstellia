extends Node
## Foto bintang saat kamera menoleh, hanya langit (cepat). Tiap keadaan: diam dan menoleh 90 derajat per detik pada 30 bingkai per detik.
##   godot --path . res://tests/foto_bintang.tscn -- --out folder --shader res://shaders/langit.gdshader --skala 0.85,0.51
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(n: String, d: String) -> String: return a[a.find(n) + 1] if a.has(n) else d
	var c: Node = preload("res://scripts/waktu_cahaya.gd").new()
	add_child(c)
	var sh: String = ambil.call("--shader", "")
	if sh != "":
		var s := Shader.new()
		s.code = FileAccess.get_file_as_string(sh).replace("#include \"", "#include \"res://shaders/")
		(c.env.sky.sky_material as ShaderMaterial).shader = s
	c.perbarui(22.0, Stasiun.pos(0.0, 2000.0, 0.0), 0.0)
	var k := Camera3D.new()
	add_child(k)
	k.fov = 70.0
	k.global_position = Vector3(0, 0, 9000)
	k.current = true
	var vp := get_viewport()
	for sk in String(ambil.call("--skala", "0.85,0.51")).split(","):
		vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR
		vp.scaling_3d_scale = float(sk)
		vp.fsr_sharpness = 1.1
		vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
		k.rotation = Vector3(0.2, 2.2, 0)
		for i in range(4):
			await get_tree().process_frame
		vp.get_texture().get_image().save_png("%s/diam-%s.png" % [ambil.call("--out", "/tmp"), sk])
		for i in range(4):
			k.rotation.y += deg_to_rad(3.0)
			k.rotation.x += deg_to_rad(0.6)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png("%s/gerak-%s-%d.png" % [ambil.call("--out", "/tmp"), sk, i])
	get_tree().quit()
