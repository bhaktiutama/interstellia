extends Node3D
## Foto cepat bagian dalam rumah pemain tanpa peta kota (sekitar 10 detik):
##   godot --path game/godot res://tests/foto_rumah.tscn -- --out <folder> --titik tamu:tapak:0:-4.5:-2:115:-6[,...] [--jam 21] [--tv 1]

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
	var tn := MeshInstance3D.new()                          # halaman datar pengganti kota
	var pemain := CharacterBody3D.new()
	pemain.set_script(load("res://scripts/player.gd"))
	add_child(pemain)
	pemain.set_physics_process(false)
	var r := RumahPemain.new()
	add_child(r)
	r.pasang(peta, pemain)
	pemain.rumah = r
	var bs := BoxMesh.new()
	bs.size = Vector3(120, 0.1, 120)
	tn.mesh = bs
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.32, 0.42, 0.2)
	tn.material_override = m
	add_child(tn)
	for k in String(ambil.call("--titik", "tamu:tapak:0:-4.5:-2:115:-6")).split(","):
		var q := k.split(":")
		for H in r.daftar:
			if H.id == q[1]:
				tn.transform = Stasiun.di(H.s, H.za, -0.06)
				if q[2] == "luar":                          # nama:id:luar:x:z:arah:angguk
					pemain.global_position = H.akar.global_transform * Vector3(float(q[3]), 0.0, float(q[4]))
				else:
					r.masuk_ke(H, int(q[2]), float(q[3]), float(q[4]))
				H.tv = int(ambil.call("--tv", "1"))
				H.tirai_buka = not a.has("--tirai")
				H.lampu = not a.has("--gelap")
		pemain.arah = deg_to_rad(float(q[5]))
		pemain._tegakkan()
		pemain.angguk(deg_to_rad(float(q[6])))
		cahaya.perbarui(jam, pemain.global_position, 0.0)
		for i in range(6):
			r.perbarui(0.3)
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(String(ambil.call("--out", "/tmp")).path_join("r-%s.png" % q[0]))
	get_tree().quit()
