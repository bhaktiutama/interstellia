class_name TokoIsi
extends Node3D
## Isi toko sebagai benda sungguhan di balik kaca, untuk toko yang dekat dengan pemain; yang jauh memakai gambar berkedalaman di shaders/fasad.gdshaderinc.
## Model 11 jenis toko: assets/kota/Toko.bin dan T_Toko.webp (game/blender/scripts/kota/toko_nyata.py), cahayanya sudah dipanggang, jadi tidak menambah lampu.

const F := "res://assets/kota/"
const ISI_TOKO := [14, 13, 12, 12, 13, 16, 15, 14, 12, 14, 12, 19, 20, 22, 21, 12, 12, 12, 12, 17, 18, 17, 22, 22, 20, 14, 12, 12, 12, 18, 22, 15]      # sama dengan fasad.gdshaderinc
const DALAM := 6.0

var _data: PackedByteArray
var _isi: Array
var _mesh := {}                                           # [jenis, beretalase] -> ArrayMesh
var _kaca := {}                                           # nama modul -> mesh kacanya saja
var _bahan := {}
var _bahan_kaca := {}
var _ada := {}                                            # kunci toko -> Node3D
var _lembar: Texture2D


## Toko nomor si di muka q (lihat KotaDekat._hitung) boleh berisi sungguhan? Kembali kosong bila isinya akan bertabrakan dengan toko lain atau gedung sebelah.
static func periksa(kota: KotaDekat, x: KotaDekat.Gd, no: int, q: Array, u: float, lt: float, ds: float, w: float, si: int, nm: String) -> Dictionary:
	var utama: bool = (q[3] < 2) == (x.depan == 1 or x.depan == 2)      # pasangan muka yang searah muka depan gedung didahulukan di sudut
	var d := minf(DALAM, q[2] - 0.15)
	if not utama:
		var d2 := minf(DALAM, (x.d if q[3] >= 2 else x.w) * 0.5 - 0.15)
		if absf(u) + lt * 0.5 > w * 0.5 - d2 - 0.05:
			return {}
	if d < 3.2:
		return {}
	var luar: Vector3 = q[1]
	var kanan: Vector3 = q[0]
	for a in [[-0.45, 1.0], [0.45, 1.0], [0.0, d * 0.5], [-0.45, d], [0.45, d]]:
		var p: Vector3 = luar * (q[2] - a[1]) + kanan * (u + a[0] * lt)
		if kota._tertutup(x.s + p.x, x.za + p.z, no) - x.naik > 0.3:
			return {}
	var wn := x.n * 7 + si
	var balik := nm == "toko_ab"
	var t := x.tr * Transform3D(Basis(kanan, Vector3.UP, luar), luar * q[2] + kanan * u)
	var lantai := KotaDekat.naik(x.s + luar.x * (q[2] - 1.0) + kanan.x * u, x.za + luar.z * (q[2] - 1.0) + kanan.z * u) if x.naik < 0.5 else 0.0      # trotoar tinggi menerus di bawah gedung
	var tinggi := minf(ds / 4.2, 1.0)
	var jenis: int = ISI_TOKO[int(KotaDekat.acak(wn, 41) * 32.0)] - 12
	return {"o": t.origin, "tr": t * Transform3D(Basis.from_scale(Vector3((-1.0 if balik else 1.0) * lt / 4.2, (tinggi * 3.24 - lantai) / 3.24, d / DALAM)), Vector3(0.0, lantai, 0.0)), "jenis": jenis, "modul": nm,
		"buka": 1.0 if KotaDekat.acak(wn, 65) < 0.6 else 0.06}


func siap(modul: Dictionary, bahan: Dictionary) -> void:
	var b := FileAccess.get_file_as_bytes(F + "Toko.bin")
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(F + "Toko.json"))
	_data = b.decompress(int(j["besar"]), FileAccess.COMPRESSION_GZIP)
	_isi = j["toko"]
	_lembar = load(F + "T_Toko.webp")
	for nm in ["toko_a", "toko_ab", "toko_b", "toko_c"]:
		var a: Array = (modul[nm][0] as ArrayMesh).surface_get_arrays(0)
		var c: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var baru := PackedInt32Array()
		for i in range(0, idx.size(), 3):                     # bagian 3 = kaca
			if roundi(c[idx[i] * 4 + 2] / 16.0) == 3:
				baru.append_array([idx[i], idx[i + 1], idx[i + 2]])
		a[Mesh.ARRAY_INDEX] = baru
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		_kaca[nm] = m
		_bahan[nm] = bahan[nm]
		var k: ShaderMaterial = bahan[nm].duplicate()
		k.shader = load("res://shaders/kaca_toko.gdshader")
		_bahan_kaca[nm] = k


func _model(jenis: int, etalase: bool) -> ArrayMesh:
	var kunci := [jenis, etalase]
	if not _mesh.has(kunci):
		var h: Dictionary = _isi[jenis]
		var o := int(h["o"])
		var n := int(h["v"])
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = _data.slice(o, o + n * 12).to_vector3_array(); o += n * 12
		a[Mesh.ARRAY_TEX_UV] = _data.slice(o, o + n * 8).to_vector2_array(); o += n * 8
		a[Mesh.ARRAY_CUSTOM0] = _data.slice(o, o + n * 4); o += n * 4
		a[Mesh.ARRAY_CUSTOM1] = _data.slice(o, o + n * 4); o += n * 4
		a[Mesh.ARRAY_INDEX] = _data.slice(o, o + int(h["i" if etalase else "pajang"]) * 4).to_int32_array()
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
		_mesh[kunci] = m
	return _mesh[kunci]


## Pasang dan lepas isi toko di sekitar p. Modul fasad memakai titik dan jarak yang sama untuk melepas kaca bergambarnya, jadi keduanya selalu berganti bersamaan.
func perbarui(p: Vector3, sel: Array, toko: Dictionary, jarak: float) -> void:
	for nm in _bahan:
		_bahan[nm].set_shader_parameter("titik_toko", p)
		_bahan[nm].set_shader_parameter("jarak_toko", jarak)
	var pakai := {}
	for q in sel:
		var daftar: Array = toko.get(q, [])
		for i in range(daftar.size()):
			if (daftar[i]["o"] as Vector3).distance_to(p) < jarak:
				var kunci := Vector3i(q.x, q.y, i)
				pakai[kunci] = true
				if not _ada.has(kunci):
					_ada[kunci] = _pasang(daftar[i])
	for k in _ada.keys():
		if not pakai.has(k):
			_ada[k].queue_free()
			_ada.erase(k)


func _pasang(t: Dictionary) -> Node3D:
	var nm: String = t["modul"]
	var induk := Node3D.new()
	add_child(induk)
	var n := MeshInstance3D.new()
	n.mesh = _model(t["jenis"], nm != "toko_b")
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/toko.gdshader")
	m.set_shader_parameter("lembar", _lembar)
	m.set_shader_parameter("buka", t["buka"])
	if nm == "toko_a" or nm == "toko_ab":
		m.set_shader_parameter("ceruk", Vector4(0.40, 1.84, 0.965 * DALAM / 6.0 / t["tr"].basis.z.length(), 0.0))
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	induk.add_child(n)
	n.global_transform = t["tr"]
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _kaca[nm]
	mm.instance_count = 1
	mm.buffer = t["data"]
	var k := MultiMeshInstance3D.new()
	k.multimesh = mm
	k.material_override = _bahan_kaca[nm]
	k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	k.custom_aabb = AABB(t["o"], Vector3.ZERO).grow(5.0)
	induk.add_child(k)
	return induk
