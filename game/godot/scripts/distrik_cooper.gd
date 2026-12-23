class_name DistrikCooper
extends Node3D
## Aset Blender rinci di distrik Museum Cooper. Letaknya sama dengan versi web (docs/app/inventaris/copper3.md);
## bentuk sederhananya sudah dibuang dari data/peta.bin (GANTI di game/ekspor/olah_peta.py).

const FOLDER := "res://assets/distrik_cooper/"
## Batas jarak LOD0, LOD1, LOD2 dalam meter.
const JARAK := [0.0, 32.0, 150.0, 0.0]

var peta: Peta
var cahaya: Node3D
## Persegi tanpa rumput (s0, s1, za0, za1).
var kosong: Array[Vector4] = [Vector4(292.8, 307.2, 7294.8, 7305.2), Vector4(292.4, 309.7, 7292.38, 7294.9), Vector4(307.1, 309.7, 7294.8, 7303.5), Vector4(298.7, 301.3, 7291.9, 7292.5),
	Vector4(259.9, 276.1, 7317.7, 7330.1), Vector4(302.2, 303.8, 7290.7, 7291.3)]
var _lampu: Array[OmniLight3D] = []


func pasang(p: Peta, c: Node3D) -> void:
	peta = p
	cahaya = c
	var rumah := aset("RumahCooper", 300.0, 7300.0)
	aset("Lumbung", 268.0, 7324.0)
	aset("Truk", 285.0, 7288.0)
	_tulisan(aset("Plakat", 303.0, 7291.0))
	for i in range(5):
		kosong.append(Vector4(330.9 + 8.0 * i, 337.1 + 8.0 * i, 7322.9, 7329.1))
		aset("Silo", 334.0 + 8.0 * i, 7326.0, [0.0, 0.5, -0.35, 1.1, 0.2][i])
	# lantai dan beranda setinggi 25 cm, dengan bidang miring halus di anak tangga (web: kaki menembus lantai)
	_lantai(rumah, Vector3(0, 0.0, 0), Vector3(14.3, 0.5, 10.3))
	_lantai(rumah, Vector3(1.225, 0.0, -6.375), Vector3(16.75, 0.5, 2.45))
	_lantai(rumah, Vector3(8.375, 0.0, -0.85), Vector3(2.45, 0.5, 8.6))
	_miring(rumah, Vector3(0, 0.0, -7.60), 2.6, 0.25, 0.62)
	_miring(rumah, Vector3(8.375, 0.0, 3.45), 2.45, 0.25, -0.40)
	_omni(rumah, Vector3(-1.2, 2.2, 0.2), 2.6, 9.0, true)
	_omni(rumah, Vector3(-1.2, 0.75, 0.2), 0.75, 7.5, false)            # pantulan lantai kayu ke langit-langit
	_omni(rumah, Vector3(2.72, 1.32, 1.22), 0.5, 3.0, false)
	_omni(rumah, Vector3(1.18, 1.98, -5.36), 1.1, 7.0, false)


func bahan(nama: String, folder := FOLDER) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/bangunan.gdshader")
	m.set_shader_parameter("dasar", load(FOLDER + "T_Bahan_Dasar.webp"))
	m.set_shader_parameter("rinci", load(FOLDER + "T_Bahan_Rinci.webp"))
	m.set_shader_parameter("topeng", load(folder + "T_%s_Topeng.png" % nama))
	m.set_shader_parameter("derau", peta.derau)
	return m


func aset(nama: String, s: float, za: float, yaw := 0.0, folder := FOLDER) -> Node3D:
	var n: Node3D = load(folder + nama + ".glb").instantiate()
	n.name = nama
	add_child(n)
	n.global_transform = Stasiun.di(s, za, peta.tinggi(s, za), yaw)
	var m := bahan(nama, folder)
	n.set_meta("bahan", m)
	for g: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if String(g.name).ends_with("Kaca"):
			var k := ShaderMaterial.new()
			k.shader = load("res://shaders/kaca_jendela.gdshader")
			k.set_shader_parameter("derau", peta.derau)
			g.material_override = k
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.visibility_range_end = 900.0
			continue
		var l := int(String(g.name).right(1))
		g.material_override = m
		g.visibility_range_begin = JARAK[l]
		g.visibility_range_end = JARAK[l + 1]
		g.lod_bias = 100.0                                # tingkat detail diatur sendiri, bukan oleh Godot
	return n


## Huruf timbul di pelat perunggu plakat.
func _tulisan(n: Node3D) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[0, 1], [0, 0], [1, 1], [1, 1], [0, 0], [1, 0]]:
		st.set_color(Color(1, 1, 1, 0))
		st.set_uv(Vector2(q[0], q[1]))
		st.set_normal(Vector3(0, 0, -1))
		st.add_vertex(Vector3(0.46 - 0.92 * q[0], 0.84 + 0.39 - 0.78 * q[1], -0.1185))
	var g := MeshInstance3D.new()
	g.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/tekstur.gdshader")
	m.set_shader_parameter("gambar", load(FOLDER + "T_Plakat_Tulisan.png"))
	g.material_override = m
	g.visibility_range_end = 60.0
	n.add_child(g)


func _badan(n: Node3D, sh: Shape3D, t: Transform3D) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = Peta.LAPIS
	var c := CollisionShape3D.new()
	c.shape = sh
	b.add_child(c)
	n.add_child(b)
	b.transform = t


func _lantai(n: Node3D, c: Vector3, u: Vector3) -> void:
	var s := BoxShape3D.new()
	s.size = u
	_badan(n, s, Transform3D(Basis.IDENTITY, c))


## Bidang miring dari tanah ke tinggi t, di tepi z = c.z, memanjang ke luar sejauh p (tanda = arah -z / +z).
func _miring(n: Node3D, c: Vector3, l: float, t: float, p: float) -> void:
	var s := ConvexPolygonShape3D.new()
	s.points = PackedVector3Array([Vector3(-l / 2, 0, 0), Vector3(l / 2, 0, 0), Vector3(-l / 2, t, 0), Vector3(l / 2, t, 0), Vector3(-l / 2, 0, -p), Vector3(l / 2, 0, -p)])
	_badan(n, s, Transform3D(Basis.IDENTITY, c))


func _omni(n: Node3D, p: Vector3, energi: float, jauh: float, bayang: bool) -> void:
	var o := OmniLight3D.new()
	o.position = p
	o.light_color = Color(1.0, 0.76, 0.48)
	o.omni_range = jauh
	o.omni_attenuation = 1.4
	o.shadow_enabled = bayang
	o.shadow_bias = 0.05
	if bayang:                                          # tepi bayangan tudung lampu lembut
		o.light_size = 0.16
		o.shadow_blur = 2.0
		o.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	o.distance_fade_enabled = true
	o.distance_fade_begin = 90.0
	o.distance_fade_shadow = 40.0
	o.set_meta("energi", energi)
	n.add_child(o)
	_lampu.append(o)


func _process(_d: float) -> void:
	for o in _lampu:
		o.light_energy = o.get_meta("energi") * cahaya.malam
		o.visible = cahaya.malam > 0.02
