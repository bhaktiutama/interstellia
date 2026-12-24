class_name Bendera
extends Node3D
## 6 bendera distrik di depan terminal dan umbul-umbul di tiang lampu pusat kota. Letaknya dari versi web (data/bendera.bin, game/ekspor/bendera.js).

const JARAK := 420.0
const ARAH_ANGIN := Vector2(0.8, 0.6)                       # s, za; sama dengan angin tumbuhan

var _kain: ShaderMaterial
var _t := 0.0


func pasang(p: Peta) -> void:
	var d := FileAccess.get_file_as_bytes("res://data/bendera.bin").to_float32_array()
	_kain = ShaderMaterial.new()
	_kain.shader = load("res://shaders/bendera.gdshader")
	_kain.set_shader_parameter("gambar", load("res://assets/kota/T_Bendera.webp"))
	var kain := PlaneMesh.new()
	kain.size = Vector2.ONE
	kain.subdivide_width = 13
	kain.subdivide_depth = 7
	kain.orientation = PlaneMesh.FACE_Z
	kain.center_offset = Vector3(0.5, 0.5, 0.0)
	var baja := StandardMaterial3D.new()
	baja.albedo_color = Color(0.62, 0.63, 0.64)
	baja.metallic = 0.6
	baja.roughness = 0.35
	var sel := {}                                            # sel 300 m -> [transform, custom]
	var batang := {}
	var tiang: Array[Transform3D] = []
	for i in range(0, d.size(), 8):
		var s := d[i]
		var za := d[i + 1]
		var h := d[i + 2] + p.tinggi(s, za)
		var umbul := d[i + 7] > 0.5
		var yaw := d[i + 3] if umbul else atan2(ARAH_ANGIN.x, ARAH_ANGIN.y)
		var t := Stasiun.di(s, za, h, yaw)
		var k := Vector2i(int(s / 300.0), int(za / 300.0))
		if not sel.has(k):
			sel[k] = []
			batang[k] = []
		sel[k].append([t, Color(d[i + 6], d[i + 7], d[i + 4], d[i + 5])])
		if umbul:
			for y in [0.0, -d[i + 5]]:
				batang[k].append(t * Transform3D(Basis(Vector3.FORWARD, PI * 0.5), Vector3(0, y, 0)))
		else:
			tiang.append(Stasiun.di(s, za, p.tinggi(s, za)))
	for k in sel:
		var o: Vector3 = sel[k][0][0].origin
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = kain
		mm.instance_count = sel[k].size()
		for i in range(sel[k].size()):
			var t: Transform3D = sel[k][i][0]
			t.origin -= o
			mm.set_instance_transform(i, t)
			mm.set_instance_custom_data(i, sel[k][i][1])
		_simpul(mm, _kain, o, JARAK + 200.0).extra_cull_margin = 3.0
		if batang[k].size() > 0:
			var c := CylinderMesh.new()
			c.top_radius = 0.014
			c.bottom_radius = 0.014
			c.height = 0.86
			c.radial_segments = 6
			c.rings = 0
			_banyak(c, batang[k], baja, o, 160.0)
	var c := CylinderMesh.new()
	c.top_radius = 0.045
	c.bottom_radius = 0.085
	c.height = 9.2
	c.radial_segments = 14
	c.rings = 0
	var b := SphereMesh.new()
	b.radius = 0.10
	b.height = 0.20
	b.radial_segments = 16
	b.rings = 8
	var kaki := CylinderMesh.new()
	kaki.top_radius = 0.16
	kaki.bottom_radius = 0.24
	kaki.height = 0.24
	kaki.radial_segments = 20
	var o := tiang[0].origin
	_banyak(c, tiang.map(func(t: Transform3D) -> Transform3D: return t.translated_local(Vector3(0, 4.6, 0))), baja, o, 900.0)
	_banyak(b, tiang.map(func(t: Transform3D) -> Transform3D: return t.translated_local(Vector3(0, 9.27, 0))), baja, o, 300.0)
	_banyak(kaki, tiang.map(func(t: Transform3D) -> Transform3D: return t.translated_local(Vector3(0, 0.12, 0))), baja, o, 200.0)


func _banyak(m: Mesh, t: Array, b: Material, o: Vector3, r: float) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = t.size()
	for i in range(t.size()):
		mm.set_instance_transform(i, Transform3D(t[i].basis, t[i].origin - o))
	_simpul(mm, b, o, r)


func _simpul(mm: MultiMesh, b: Material, o: Vector3, r: float) -> MultiMeshInstance3D:
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = b
	n.position = o
	n.visibility_range_end = r
	add_child(n)
	return n


## Angin bertambah saat mendung dan berembus naik turun.
func perbarui(dt: float, mendung: float) -> void:
	_t += dt
	_kain.set_shader_parameter("angin", clampf(0.35 + 0.35 * mendung + 0.22 * sin(_t * 0.23) + 0.12 * sin(_t * 0.61 + 1.3), 0.08, 1.0))
