class_name Tokoh
## Tokoh pejalan kaki dari assets/orang (game/blender/scripts/orang): jaring 4 tingkat, kartu rambut 3 tingkat, tekstur, dan matriks geraknya.
## Satu MultiMesh per tokoh dan tingkat; gerak dihitung di shader dari tekstur, jadi ratusan orang tidak butuh kerangka.

const F := "res://assets/orang/"
const ATAS := ["8c9aa5", "3d5167", "7a3b34", "d8d2c4", "54614a", "b98a4e", "2e3238", "6d5a78", "a9b7a0", "c46f4a", "405e63", "e4e1da", "5b4636", "93a9c4", "7f2f3f", "cfc08e"]
const BAWAH := ["3f5272", "506488", "343b47", "77705f", "a39678", "2c2f35", "646a5c", "4b6488", "8c7860", "3a4860", "b3a88a", "43474e", "5f7090", "6e5e4c", "50564e", "7886a0"]
static var info := {}
static var _jaring := {}
static var _bahan := {}
static var _gerak: ImageTexture
static var _palet: ImageTexture


static func muat() -> Dictionary:
	if info.is_empty():
		info = JSON.parse_string(FileAccess.get_file_as_string(F + "Orang.json"))
		var g := FileAccess.get_file_as_bytes(F + "Gerak.bin")
		_gerak = ImageTexture.create_from_image(Image.create_from_data(66, int(info["baris"]), false, Image.FORMAT_RGBAH, g))
		var p := Image.create(16, 2, false, Image.FORMAT_RGBA8)
		for i in range(16):
			p.set_pixel(i, 0, Color(ATAS[i]))
			p.set_pixel(i, 1, Color(BAWAH[i]))
		_palet = ImageTexture.create_from_image(p)
	return info


## Jaring tokoh ke-i tingkat l: permukaan 0 badan, permukaan 1 rambut (bila ada).
static func jaring(i: int, l: int) -> ArrayMesh:
	var kunci := i * 10 + l
	if _jaring.has(kunci):
		return _jaring[kunci]
	var q: Dictionary = muat()["tokoh"][i]
	var f := FileAccess.open(F + "Orang.bin", FileAccess.READ)
	var m := ArrayMesh.new()
	var bagian: Array = [[q["badan"][mini(l, q["badan"].size() - 1)], bahan(i, false)]]
	if l < q["kartu"].size() and l < 2:
		bagian.append([q["kartu"][l], bahan(i, true)])
	for b in bagian:
		var e: Dictionary = b[0]
		var n := int(e["v"])
		f.seek(int(e["o"]))
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = f.get_buffer(n * 12).to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = f.get_buffer(n * 12).to_vector3_array()
		a[Mesh.ARRAY_TEX_UV] = f.get_buffer(n * 8).to_vector2_array()
		var c := f.get_buffer(n * 4)
		var w := PackedColorArray()
		w.resize(n)
		for k in range(n):
			w[k] = Color8(c[k * 4], c[k * 4 + 1], c[k * 4 + 2], c[k * 4 + 3])
		a[Mesh.ARRAY_COLOR] = w
		a[Mesh.ARRAY_CUSTOM0] = f.get_buffer(n * 4)
		a[Mesh.ARRAY_CUSTOM1] = f.get_buffer(n * 4)
		a[Mesh.ARRAY_INDEX] = f.get_buffer(int(e["i"]) * 4).to_int32_array()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, (Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT))
		m.surface_set_material(m.get_surface_count() - 1, b[1])
	m.custom_aabb = AABB(Vector3(-1.2, -0.1, -1.2), Vector3(2.4, 2.4, 2.4))
	_jaring[kunci] = m
	return m


static func bahan(i: int, rambut: bool) -> ShaderMaterial:
	var kunci := i * 2 + int(rambut)
	if _bahan.has(kunci):
		return _bahan[kunci]
	var q: Dictionary = muat()["tokoh"][i]
	var b := ShaderMaterial.new()
	b.shader = load("res://shaders/%s.gdshader" % ("rambut" if rambut else "orang"))
	b.set_shader_parameter("gerak", _gerak)
	b.set_shader_parameter("baris_tokoh", int(q["baris"]))
	if rambut:
		b.set_shader_parameter("helai", load(F + "T_Rambut.webp"))
		b.set_shader_parameter("warna", Vector3(q["rambut"][0], q["rambut"][1], q["rambut"][2]))
	else:
		b.set_shader_parameter("warna", load(F + "T_%s_warna.webp" % q["nama"]))
		b.set_shader_parameter("rinci", load(F + "T_%s_normal.webp" % q["nama"]))
		b.set_shader_parameter("muka_warna", load(F + "T_%s_mukawarna.webp" % q["nama"]))
		b.set_shader_parameter("muka_rinci", load(F + "T_%s_mukanormal.webp" % q["nama"]))
		b.set_shader_parameter("palet", _palet)
	_bahan[kunci] = b
	return b
