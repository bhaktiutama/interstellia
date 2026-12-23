extends Node3D
## Foto studio tokoh: godot res://tests/foto_orang.tscn -- --out <folder> --titik nama:tokoh+tokoh:klip:fase:tingkat:x:y:z:arah:angguk,... [--jam 21]
## Tokoh berjajar tiap 0,9 m sepanjang +x; tokoh "semua" = seluruh daftar.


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
	bs.size = Vector3(60, 0.1, 60)
	tn.mesh = bs
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.42, 0.40, 0.37)
	m.roughness = 0.9
	tn.material_override = m
	tn.transform = dasar.translated_local(Vector3(0, -0.05, 0))
	add_child(tn)
	var kam := Camera3D.new()
	kam.fov = float(ambil.call("--fov", "45"))
	kam.near = 0.05
	add_child(kam)
	var info := Tokoh.muat()
	for k in String(ambil.call("--titik", "")).split(","):
		var q := k.split(":")
		var simpul: Array = []
		var j := 0
		for i in range(info["tokoh"].size()):
			var nm: String = info["tokoh"][i]["nama"]
			if q[1] != "semua" and not nm in q[1].split("+"):
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = Tokoh.jaring(i, int(q[4]))
			for sf in range(mm.mesh.get_surface_count()):
				(mm.mesh.surface_get_material(sf) as ShaderMaterial).set_shader_parameter("derau", peta.derau)
			mm.instance_count = 1
			mm.set_instance_transform(0, Transform3D(Basis(), Vector3.ZERO))
			var klip: int = int(q[2]) if q[2].is_valid_int() else i % 8
			mm.set_instance_custom_data(0, Color(klip + 16 * (i * 37 % 256), fmod(float(q[3]) + i * 0.13, 1.0), 0.0, 0.0))
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.transform = dasar.translated_local(Vector3(j * 0.9, 0.0, 0.0))
			add_child(n)
			simpul.append(n)
			if klip in [3, 7]:
				var kt := MeshInstance3D.new()
				var bx := BoxMesh.new()
				bx.size = Vector3(0.7, 0.45, 0.4)
				kt.mesh = bx
				kt.material_override = m
				kt.transform = dasar.translated_local(Vector3(j * 0.9, 0.225, -0.05))
				add_child(kt)
				simpul.append(kt)
			j += 1
		kam.transform = dasar * Transform3D(Basis(Vector3.UP, deg_to_rad(float(q[8])) + PI) * Basis(Vector3.RIGHT, deg_to_rad(float(q[9]))), Vector3(float(q[5]), float(q[6]), float(q[7])))
		kam.make_current()
		cahaya.perbarui(jam, kam.global_position, 0.0)
		for i in range(14):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(String(ambil.call("--out", "/tmp")).path_join("o-%s.png" % q[0]))
		for n in simpul:
			n.free()
	get_tree().quit()
