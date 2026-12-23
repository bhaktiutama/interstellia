class_name MobilAset
## Membaca model mobil hasil game/blender/scripts/mobil/ekspor.py (<jenis>.bin) menjadi mesh Godot; tiap jenis dibaca sekali lalu disimpan.

const F := "res://assets/mobil/"
static var _simpan := {}                                  # jenis -> {bagian: ArrayMesh, "titik": .., "ukuran": ..}


static func ambil(jenis: String) -> Dictionary:
	if _simpan.has(jenis):
		return _simpan[jenis]
	var d := FileAccess.get_file_as_bytes(F + jenis + ".bin").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
	assert(d.size() > 0, "assets/mobil/%s.bin tidak terbaca" % jenis)
	var n := d.decode_u32(0)
	var h: Dictionary = JSON.parse_string(d.slice(4, 4 + n).get_string_from_utf8())
	var o := 4 + n
	var r := {"titik": h["titik"], "ukuran": h["ukuran"]}
	for b in h["bagian"]:
		var nv := int(b["nv"])
		var ni := int(b["ni"])
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = d.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		a[Mesh.ARRAY_NORMAL] = d.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		a[Mesh.ARRAY_CUSTOM0] = d.slice(o, o + nv * 4); o += nv * 4
		a[Mesh.ARRAY_TEX_UV] = d.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
		if b["uv2"]:
			a[Mesh.ARRAY_TEX_UV2] = d.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
		a[Mesh.ARRAY_INDEX] = d.slice(o, o + ni * 4).to_int32_array(); o += ni * 4
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		r[b["nama"]] = m
	_simpan[jenis] = r
	return r


static func bahan(derau: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/mobil.gdshader")
	m.set_shader_parameter("derau", derau)
	m.set_shader_parameter("panel", load(F + "T_Panel.webp"))
	return m


static func bahan_kaca(derau: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/kaca_mobil.gdshader")
	m.set_shader_parameter("derau", derau)
	m.render_priority = 1
	return m
