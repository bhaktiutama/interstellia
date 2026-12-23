extends Node3D
## Foto cepat kendaraan umum tanpa peta kota: godot res://tests/foto_angkutan.tscn -- --out <folder> --titik nama:model:x:y:z:arah:angguk[:pintu],... [--jam 21]

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(k: String, d: String) -> String:
		var i := a.find(k)
		return a[i + 1] if i >= 0 else d
	var jam := float(ambil.call("--jam", "10"))
	GameState.speed = 0.0
	GameState.station_hours = jam
	var cahaya := Node3D.new()
	cahaya.set_script(load("res://scripts/waktu_cahaya.gd"))
	add_child(cahaya)
	var peta := Peta.new()
	peta.derau = peta._derau()
	var dasar := Stasiun.di(300.0, 4000.0)
	var tn := MeshInstance3D.new()
	var bs := BoxMesh.new()
	bs.size = Vector3(120, 0.1, 120)
	tn.mesh = bs
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.20, 0.20, 0.20)
	m.roughness = 0.9
	tn.material_override = m
	tn.transform = dasar.translated_local(Vector3(0, -0.05, 0))
	add_child(tn)
	var kam := Camera3D.new()
	kam.fov = 60.0
	kam.near = 0.05
	add_child(kam)
	for k in String(ambil.call("--titik", "")).split(","):
		var q := k.split(":")
		var x := AngkutanAset.new()
		add_child(x)
		match q[1]:
			"trem": x.pasang("trem", peta.derau, [-3.8, 3.8], 0.63, 1.336, [Vector3(0, 0.33, -6.6), Vector3(0, 0.33, -5.0), Vector3(0, 0.33, 5.0), Vector3(0, 0.33, 6.6)])
			"bus": x.pasang("bus", peta.derau, [-0.5, 4.75], 0.62, 1.281, [Vector3(1.06, 0.48, 3.3), Vector3(-1.06, 0.48, 3.3), Vector3(1.06, 0.48, -2.6), Vector3(-1.06, 0.48, -2.6)])
			"kereta": x.pasang("kereta", peta.derau, [-6.0, 6.0], 0.82, 1.50)
			"kapsul": x.pasang("kapsul", peta.derau, [0.0], 0.78, 1.612)
		x.transform = dasar.translated_local(Vector3(0, 0.45 if q[1] in ["kereta", "kapsul"] else 0.0, 0))
		x.buka(float(q[7]) if q.size() > 7 else 0.0)
		kam.transform = dasar * Transform3D(Basis(Vector3.UP, deg_to_rad(float(q[5])) + PI) * Basis(Vector3.RIGHT, deg_to_rad(float(q[6]))), Vector3(float(q[2]), float(q[3]), float(q[4])))
		kam.make_current()
		x.kaca.set_shader_parameter("dalam", 1.0 if absf(float(q[2])) < 1.2 else 0.0)
		cahaya.perbarui(jam, kam.global_position, 0.0)
		for i in range(5):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(String(ambil.call("--out", "/tmp")).path_join("a-%s.png" % q[0]))
		x.free()
	get_tree().quit()
