class_name AngkutanAset
extends Node3D
## Satu kendaraan umum dari assets/angkutan/Angkutan_<nama>.glb: badan rinci dan ringan (diganti menurut jarak), kaca, pintu geser, dan roda.
## Pintu di sisi +x lokal; daun a di sisi z kecil, daun b di sisi z besar.

const F := "res://assets/angkutan/Angkutan_%s.glb"
static var _simpan := {}

var bahan: ShaderMaterial
var kaca: ShaderMaterial
var pintu: Array = []                                     # [simpul, z pusat, arah geser, lebar daun]
var roda: Array = []
var _rinci: Array = []
var _jauh: Array = []
var _x_pintu := 0.0


static func mesh(nama: String) -> Dictionary:
	if not _simpan.has(nama):
		var a: Node = load(F % nama).instantiate()
		var r := {}
		for n in a.find_children("SM_*", "MeshInstance3D", true, false):
			r[String(n.name).trim_prefix("SM_")] = n.mesh
		a.free()
		_simpan[nama] = r
	return _simpan[nama]


## pintu_: z pusat tiap pintu; as_: z tiap poros roda; batas = jarak ganti ke model ringan.
func pasang(nama: String, derau: Texture2D, pintu_: Array, lebar: float, x_pintu: float, as_: Array = [], batas := 70.0, bahan_: ShaderMaterial = null) -> void:
	var k := mesh(nama)
	bahan = bahan_ if bahan_ else bahan_badan(derau)
	kaca = ShaderMaterial.new()
	kaca.shader = load("res://shaders/kaca_angkutan.gdshader")
	kaca.set_shader_parameter("derau", derau)
	kaca.render_priority = 1
	_x_pintu = x_pintu
	for q in [["badan", bahan, _rinci, 0.0, batas], ["kaca", kaca, _rinci, 0.0, batas], ["jauh", bahan, _jauh, batas, 0.0], ["kaca_jauh", kaca, _jauh, batas, 0.0]]:
		if k.has(q[0]):
			var n := _simpul(k[q[0]], q[1], self)
			n.visibility_range_begin = q[3]
			n.visibility_range_end = q[4]
			if String(q[0]).begins_with("kaca"):
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			q[2].append(n)
	for z in pintu_:
		for sg in [-1.0, 1.0]:
			var p := _simpul(k["pintu_a" if sg < 0.0 else "pintu_b"], bahan, self)
			_simpul(k["pintu_a_kaca" if sg < 0.0 else "pintu_b_kaca"], kaca, p).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			p.visibility_range_end = batas * 2.0
			pintu.append([p, z, sg, lebar])
	for z in as_:
		var r := _simpul(k["roda"], bahan, self)
		r.visibility_range_end = batas * 2.0
		roda.append(r)
		r.position = z
	buka(0.0)


static func bahan_badan(derau: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/angkutan.gdshader")
	m.set_shader_parameter("derau", derau)
	return m


func _simpul(m: Mesh, b: Material, induk: Node) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = b
	n.layers |= CerminKaca.LAPIS_RINGAN
	induk.add_child(n)
	return n


## k 0 sampai 1: daun keluar sedikit lalu bergeser.
func buka(k: float, hanya := -1) -> void:
	for i in range(pintu.size()):
		if hanya >= 0 and i / 2 != hanya:
			continue
		var p: Array = pintu[i]
		p[0].position = Vector3(_x_pintu + 0.075 * minf(1.0, k * 4.0), 0.0, p[1] + (0.0 if p[2] > 0.0 else -p[3]) + p[2] * maxf(0.0, (k - 0.15) / 0.85) * (p[3] - 0.04))


func putar(sudut: float) -> void:
	for r in roda:
		r.rotation.x = sudut


## Papan LED: tulisan di balik kaca.
func papan(teks: String, t: Transform3D, tinggi: float, warna := Color(1.0, 0.62, 0.12)) -> Label3D:
	var l := Label3D.new()
	l.text = Nama.t(teks)
	l.font_size = 64
	l.pixel_size = tinggi / 64.0
	l.outline_size = 0
	l.modulate = warna
	l.shaded = false
	l.double_sided = false
	l.transform = t
	l.visibility_range_end = 120.0
	add_child(l)
	return l
