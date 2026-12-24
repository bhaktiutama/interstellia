extends Node3D
## Foto awan saja, tanpa kota: cepat untuk mengatur bentuk dan cahayanya.
##   godot --path game/godot res://tests/foto_awan.tscn -- --out <folder> [--mutu 1] [--cuaca 0.5]


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(k: String, d: String) -> String:
		var i := a.find(k)
		return a[i + 1] if i >= 0 else d
	var c := Camera3D.new()
	add_child(c)
	c.fov = 70
	c.far = 9000
	c.make_current()
	var cahaya = load("res://scripts/waktu_cahaya.gd").new()
	add_child(cahaya)
	var w := Awan.new()
	add_child(w)
	w.tutup = float(ambil.call("--cuaca", "0.5"))
	w.hitung(0.0)
	w._perbarui_peta()
	w.atur(int(ambil.call("--mutu", "1")))
	add_child(GarisSumbu.new())
	var m := CylinderMesh.new()
	m.top_radius = 1000
	m.bottom_radius = 1000
	m.height = 8000
	m.radial_segments = 96
	m.cap_top = false
	m.cap_bottom = false
	var b := ShaderMaterial.new()
	b.shader = Shader.new()
	b.shader.code = "shader_type spatial;\nrender_mode cull_disabled, unshaded;\n#include \"res://shaders/stasiun.gdshaderinc\"\nvarying vec3 d;\nvoid vertex(){ d = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }\nvoid fragment(){ vec2 P = vec2(atan(d.y, d.x) * 1000.0, d.z); float r = step(0.94, fract(P.x / 241.66)) + step(0.94, fract(P.y / 250.0)); vec3 c = mix(vec3(0.10, 0.16, 0.06), vec3(0.07), min(r, 1.0)); ALBEDO = mix(c * (st_garis + st_ambien), st_kabut, kabut_di(length(d - CAMERA_POSITION_WORLD))); }"
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = b
	n.rotation.x = PI / 2
	add_child(n)
	for q in String(ambil.call("--titik", "u:3724:1861:2:0:38:15,s:3724:1861:2:90:30:15,udara:400:250:650:0:-2:15,um:3724:1861:2:0:38:21,sj:3724:1861:2:150:25:18.3")).split(","):
		var k: PackedStringArray = q.split(":")
		var p := Stasiun.pos(float(k[1]), float(k[2]), float(k[3]))
		c.global_transform = Transform3D(Stasiun.basis(float(k[1]), deg_to_rad(float(k[4]))), p)
		c.rotate_object_local(Vector3.RIGHT, deg_to_rad(float(k[5])))
		for i in range(3):
			cahaya.perbarui(float(k[6]), p, 30.0, w.tutup, w.pekat)
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(String(ambil.call("--out", "/tmp")).path_join(k[0] + ".png"))
		print(k[0])
	get_tree().quit()
