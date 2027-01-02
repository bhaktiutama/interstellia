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
		r[b["nama"]] = JaringLod.buat(m)
	r["atap"] = _atap(r["p2"]) if jenis in ["sedan", "hatch", "suv"] else Vector4.ZERO
	r["pelat"] = _pelat(r["badan"])
	_simpan[jenis] = r
	return r


## Tinggi tengah pelat nomor belakang dan depan, dari muka pelat berwarna krem di model.
static func _pelat(m: ArrayMesh) -> Vector2:
	var b := [Vector2(9, -9), Vector2(9, -9)]
	for l in range(m.get_surface_count()):
		var a := m.surface_get_arrays(l)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var c: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]
		for i in range(v.size()):
			if absi(c[i * 4 + 3] - 64) < 8 and absi(c[i * 4] - 209) < 4 and absi(c[i * 4 + 1] - 203) < 4 and absi(c[i * 4 + 2] - 179) < 4 and absf(v[i].x) < 0.18:
				var k := 0 if v[i].z < 0.0 else 1
				b[k] = Vector2(minf(b[k].x, v[i].y), maxf(b[k].y, v[i].y))
	return Vector2((b[0].x + b[0].y) * 0.5, (b[1].x + b[1].y) * 0.5)


## Bidang atap: (tinggi terendah, z belakang, z depan, setengah lebar), dari cat yang menghadap ke atas di bagian teratas badan.
static func _atap(m: ArrayMesh) -> Vector4:
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var c: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]
	var t := 0.0
	for i in range(v.size()):
		if c[i * 4 + 3] < 8:
			t = maxf(t, v[i].y)
	var r := Vector4(t, 9.0, -9.0, 0.0)
	for i in range(v.size()):
		if c[i * 4 + 3] < 8 and n[i].y > 0.9 and v[i].y > t - 0.11:
			r = Vector4(minf(r.x, v[i].y), minf(r.y, v[i].z), maxf(r.z, v[i].z), maxf(r.w, absf(v[i].x)))
	return r


## Benih ragam mobil dari letak parkirnya; rumus yang sama ada di mobil.gdshader (bilangan bulat, jadi hasilnya sama).
static func benih(p: Vector3) -> float:
	var x := (int(floorf(p.x * 3.0)) * 374761393 + int(floorf(p.y * 3.0)) * 668265263 + int(floorf(p.z * 3.0)) * 1610612741) & 0xFFFFFFFF
	x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
	x ^= x >> 16
	return float(x & 65535) / 65535.0


static func bahan(derau: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/mobil.gdshader")
	m.set_shader_parameter("derau", derau)
	m.set_shader_parameter("panel", load(F + "T_Panel.webp"))
	m.set_shader_parameter("huruf_pelat", load("res://assets/kota/T_Pelat.png"))
	return m


static func bahan_kaca(derau: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/kaca_mobil.gdshader")
	m.set_shader_parameter("derau", derau)
	m.render_priority = 1
	return m
