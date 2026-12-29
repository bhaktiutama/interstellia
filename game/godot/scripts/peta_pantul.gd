class_name PetaPantul
extends Node
## Peta gedung dan pohon dilihat dari atas (2 m per titik, za 225 sampai 2525): warna rata muka dan tingginya. Shader kaca menelusuri sinar pantul
## di atas peta ini (pantulan_jalan.gdshaderinc), jadi gedung di pantulan adalah gedung yang benar-benar berdiri di sana, bukan deret gedung karangan.
## Alfa: 0 kosong, 1..60 pohon (tinggi x 3), 64..255 bangunan (63 + tinggi x 1,3).

const ZA0 := 225.0
const UKURAN := Vector2i(3142, 1150)

var _vp: SubViewport
var _tex: ImageTexture
var _tajuk: ImageTexture


func _lapis(jumlah: int) -> MultiMesh:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_2D
	mm.use_custom_data = true
	mm.mesh = q
	mm.instance_count = jumlah
	return mm


func _tambah(mm: MultiMesh, bulat: float, vp: SubViewport) -> void:
	var x := MultiMeshInstance2D.new()
	x.multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/peta_pantul.gdshader")
	m.set_shader_parameter("bulat", bulat)
	x.material = m
	vp.add_child(x)


## `pohon` = data pohon (20 angka per pohon), `peta._set` = kumpulan bangunan.
func pasang(peta: Peta, pohon: PackedFloat32Array) -> void:
	if DisplayServer.get_name() == "headless":
		return
	_vp = SubViewport.new()
	_vp.size = UKURAN
	_vp.disable_3d = true
	_vp.transparent_bg = true
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	var isi := []
	for i in range(0, pohon.size(), 20):
		var k := Stasiun.koord(Vector3(pohon[i + 3], pohon[i + 7], pohon[i + 11]))
		if k.y < ZA0 or k.y > 2525.0:
			continue
		var s := Vector3(pohon[i + 1], pohon[i + 5], pohon[i + 9]).length()
		var w := Color(pohon[i + 12], pohon[i + 13], pohon[i + 14]) if pohon[i + 15] > 0.2 else Color(0.10, 0.16, 0.035)
		var r := pohon[i + 18] * s * 0.85
		isi.append([Transform2D(Vector2(r, 0), Vector2(0, r), Vector2(k.x * 0.5, (k.y - ZA0) * 0.5)), Color(w.r * 0.6, w.g * 0.6, w.b * 0.6, clampf(pohon[i + 17] * s * 3.0, 3.0, 60.0) / 255.0)])
	isi.sort_custom(func(a, b): return a[1].a < b[1].a)
	var mp := _lapis(isi.size())
	for i in range(isi.size()):
		mp.set_instance_transform_2d(i, isi[i][0])
		mp.set_instance_custom_data(i, isi[i][1])
	_tambah(mp, 1.0, _vp)
	# Peta tajuk saja, 4 m per titik, berjenjang kabur: jalan basah memantulkan pohon sebagai sapuan lembut (basah.gdshaderinc), bukan bercak bertepi tajam.
	var vt := SubViewport.new()
	vt.size = UKURAN / 2
	vt.size_2d_override = UKURAN
	vt.size_2d_override_stretch = true
	vt.disable_3d = true
	vt.transparent_bg = true
	vt.render_target_update_mode = SubViewport.UPDATE_ONCE
	_tambah(mp, 2.0, vt)
	add_child(vt)
	var gd := []
	for nm in ["gedung_flat", "gedung_hip", "gedung_gable", "gedung_gablez", "gedung_gambrel"]:
		var d: PackedFloat32Array = peta._set[nm]["data"]
		for i in range(0, d.size(), 20):
			var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
			if k.y < ZA0 or k.y > 2525.0:
				continue
			var bx := Vector3(d[i], d[i + 4], d[i + 8])
			var bz := Vector3(d[i + 2], d[i + 6], d[i + 10])
			var t := Vector3(-sin(k.x / Stasiun.R), cos(k.x / Stasiun.R), 0)        # arah +s
			var tinggi := k.z + Vector3(d[i + 1], d[i + 5], d[i + 9]).length() * (1.0 if nm == "gedung_flat" else 0.82)
			if bx.length() < 1.0 or bz.length() < 1.0 or tinggi < 1.5:
				continue
			gd.append([tinggi, Transform2D(Vector2(bx.dot(t), bx.z) * 0.5, Vector2(bz.dot(t), bz.z) * 0.5, Vector2(k.x * 0.5, (k.y - ZA0) * 0.5)),
				Color(d[i + 12], d[i + 13], d[i + 14], clampf(63.0 + tinggi * 1.3, 64.0, 255.0) / 255.0)])
	gd.sort_custom(func(a, b): return a[0] < b[0])                                  # yang lebih tinggi menimpa
	var mm := _lapis(gd.size())
	for i in range(gd.size()):
		mm.set_instance_transform_2d(i, gd[i][1])
		mm.set_instance_custom_data(i, gd[i][2])
	_tambah(mm, 0.0, _vp)
	add_child(_vp)
	for i in range(3):
		await RenderingServer.frame_post_draw
	var g := _vp.get_texture().get_image()
	var gt := vt.get_texture().get_image()
	vt.queue_free()
	_vp.queue_free()
	_vp = null
	if g == null or g.is_empty():
		return
	g.convert(Image.FORMAT_RGBA8)
	_tex = ImageTexture.create_from_image(g)
	RenderingServer.global_shader_parameter_set("st_pantul", _tex)
	if gt != null and not gt.is_empty():
		gt.convert(Image.FORMAT_RGBA8)
		gt.generate_mipmaps()
		_tajuk = ImageTexture.create_from_image(gt)
		RenderingServer.global_shader_parameter_set("st_tajuk", _tajuk)
