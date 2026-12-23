extends Node3D
## Foto langit luar tanpa stasiun: godot res://tests/foto_langit.tscn -- --out <folder> --titik nama:fase orbit(0..1):fov[:gerhana],...


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(k: String, d: String) -> String:
		var i := a.find(k)
		return a[i + 1] if i >= 0 else d
	var c := Node3D.new()
	c.set_script(load("res://scripts/waktu_cahaya.gd"))
	add_child(c)
	var kam := Camera3D.new()
	add_child(kam)
	kam.make_current()
	for q in String(ambil.call("--titik", "")).split(","):
		var p := q.split(":")
		c.angkasa.t = float(p[1]) * c.angkasa.T
		if p.size() > 3:
			c.angkasa.ke_gerhana()
			c.angkasa.t += float(p[3])
		c.perbarui(22.0, Vector3(1000, 0, 0), 0.0)
		kam.fov = float(p[2])
		kam.look_at_from_position(Vector3.ZERO, c.angkasa.arah, Vector3(0, 0, 1))
		for i in range(8):
			await get_tree().process_frame
			c.env.tonemap_exposure = 1.0
		get_viewport().get_texture().get_image().save_png(String(ambil.call("--out", "/tmp")).path_join("l-%s.png" % p[0]))
	get_tree().quit()
