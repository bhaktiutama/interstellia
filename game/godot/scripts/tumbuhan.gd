class_name Tumbuhan
extends Node3D
## Rumput, jagung, dan pohon rinci di sekitar pemain. Letak pohon sama dengan versi web; rumput dan jagung dihitung di shader dari peta lahan.
## Angka kerapatan dan jarak untuk GTX 1060 (tingkat Tinggi); `kualitas` 0..1 mengecilkan jangkauan.

const F := "res://assets/distrik_cooper/"
## Templat pohon versi web (0..41) ke bentuk di Pohon.glb.
const NAMA := ["oval", "oak", "vas", "kolom", "ramping", "majemuk", "pinus", "cemara", "willow"]
const JENIS := [1, 1, 2, 2, 3, 3, 0, 0, 4, 4, 6, 6, 8, 8, 0, 0, 4, 4, 0, 0, 0, 0, 0, 0, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 7, 7, 7, 7, 7, 7, 7, 7]
## Jari-jari tajuk / 12 m, lalu jari-jari dan tinggi gambar (hasil pohon.py, baris UKURAN).
const LEBAR := [0.40, 0.46, 0.40, 0.13, 0.24, 0.42, 0.28, 0.24, 0.48]
const DEKAT := 26.0
const SEDANG := 70.0
const JURING := 8

var ukuran := []                       # [jari-jari gambar, tinggi gambar] per bentuk, dibaca dari T_Pohon_Ukuran.json
var peta: Peta
var kualitas := 1.0
var _lapis: Array = []                 # {mat, sel, simpul}
var _data: PackedFloat32Array
var _petak := {}                       # sel 64 m -> indeks pohon
var _mm := []                          # [jenis][lod] -> MultiMesh
var _mat_pohon: Array = []
var _mat_jauh: ShaderMaterial
var _akhir := Vector3(1e9, 0, 0)
var _hijau: PackedByteArray             # petak 16 m yang berisi rumput (peta_hijau.py), 393 x 500
var kosong: Array[Vector4] = []


func pasang(p: Peta) -> void:
	peta = p
	_hijau = FileAccess.get_file_as_bytes("res://data/hijau.bin")
	ukuran = JSON.parse_string(FileAccess.get_file_as_string(F + "T_Pohon_Ukuran.json"))
	var g: Node3D = load(F + "Tanaman.glb").instantiate()
	var ambil := func(n: String) -> Mesh: return (g.find_child(n, true, false) as MeshInstance3D).mesh
	_kisi(ambil.call("SM_Rumput_LOD0"), "rumput", Vector2(0.21, 0.21), Vector4(-2, -1, 8.0, 10.5))
	_kisi(ambil.call("SM_Rumput_LOD1"), "rumput", Vector2(0.36, 0.36), Vector4(8.0, 10.5, 24.0, 28.0))
	_kisi(ambil.call("SM_Rumput_LOD2"), "rumput", Vector2(0.80, 0.80), Vector4(24.0, 28.0, 62.0, 78.0))
	# jagung rinci (assets/ladang) sampai 16 m, lalu model sederhana, lalu kartu baris
	var j: Node3D = load("res://assets/ladang/Jagung.glb").instantiate()
	for r in range(2):
		var pudar := [Vector4(-2, -1, 2.8, 3.6), Vector4(2.8, 3.6, 7.0, 8.5), Vector4(7.0, 8.5, 14.0, 17.0)]
		for l in range(3):
			var ms: Mesh = (j.find_child("SM_Jagung_3_%d_LOD%d" % [r, l], true, false) as MeshInstance3D).mesh
			var m := _kisi(ms, "jagung_dekat", Vector2(0.76, 0.25), pudar[l])
			m.set_shader_parameter("ragam", float(r))
			m.set_shader_parameter("warna", load("res://assets/ladang/T_Jagung_Warna.webp"))
			m.set_shader_parameter("rinci", load("res://assets/ladang/T_Jagung_Rinci.webp"))
	j.queue_free()
	_kisi(ambil.call("SM_Jagung_LOD1"), "jagung", Vector2(0.76, 0.25), Vector4(14.0, 17.0, 24.0, 30.0))
	_kisi(_kartu(), "jagung", Vector2(0.76, 2.0), Vector4(24.0, 30.0, 150.0, 185.0), true)
	g.queue_free()
	_pohon()


func _kartu() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[-0.5, 1.0], [0.5, 1.0], [-0.5, 0.0], [0.5, 1.0], [0.5, 0.0], [-0.5, 0.0]]:
		st.set_uv(Vector2(q[0] + 0.5, q[1]))
		st.set_normal(Vector3(1, 0, 0))
		st.add_vertex(Vector3(0, 1.0 - q[1], q[0]))
	return st.commit()


## Satu lapis tanaman: sel terdekat dibagi 8 juring supaya yang di belakang kamera tidak digambar.
func _kisi(mesh: Mesh, sh: String, sel: Vector2, pudar: Vector4, kartu := false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % sh)
	m.set_shader_parameter("derau", peta.derau)
	m.set_shader_parameter("sel", sel)
	m.set_shader_parameter("pudar", pudar)
	if kartu:
		m.set_shader_parameter("kartu", true)
		m.set_shader_parameter("gambar", load(F + "T_Jagung_Baris_Warna.webp"))
		m.set_shader_parameter("gambar_n", load(F + "T_Jagung_Baris_Normal.webp"))
	var juring := []
	for i in range(JURING):
		juring.append([])
	var r := pudar.w * kualitas
	for i in range(-int(r / sel.x) - 1, int(r / sel.x) + 2):
		for j in range(-int(r / sel.y) - 1, int(r / sel.y) + 2):
			var c := Vector2(i * sel.x, j * sel.y)
			var d := c.length()
			if d > r + 1.0 or d < pudar.x - 1.0 - sel.length():
				continue
			juring[int(fposmod(c.angle(), TAU) / TAU * JURING) % JURING].append_array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, i, j, 0, 0])
	var node := Node3D.new()
	node.name = sh + str(_lapis.size())
	add_child(node)
	for i in range(JURING):
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = mesh
		mm.instance_count = juring[i].size() / 16
		mm.buffer = PackedFloat32Array(juring[i])
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sh.begins_with("jagung") and r < 40.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var kotak := AABB(Vector3(0, -14, 0), Vector3(0, 34, 0))
		for k in range(5):
			var a := (i + k / 4.0) / JURING * TAU
			kotak = kotak.expand(Vector3(cos(a), 0, sin(a)) * (r + 2.0))
		n.set_meta("kotak", kotak.grow(3.0))          # di sekitar pemain; shader menulis posisi dunia, jadi kotaknya ikut dipindah
		node.add_child(n)
	_lapis.append({"mat": m, "sel": sel, "simpul": node, "r": r, "jagung": sh.begins_with("jagung")})
	return m


# ---------- pohon ----------
func _pohon() -> void:
	_data = peta.blok("pohon.b").to_float32_array()
	for i in range(_data.size() / 20):
		var k := Stasiun.koord(Vector3(_data[i * 20 + 3], _data[i * 20 + 7], _data[i * 20 + 11]))
		var key := Vector2i(int(k.x / 64.0), int(k.y / 64.0))
		if not _petak.has(key):
			_petak[key] = PackedInt32Array()
		_petak[key].append(i)
	var g: Node3D = load(F + "Pohon.glb").instantiate()
	for lod in range(2):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/pohon_dekat.gdshader")
		m.set_shader_parameter("ranting", load(F + "T_Ranting_Warna.webp"))
		m.set_shader_parameter("ranting_n", load(F + "T_Ranting_Normal.webp"))
		m.set_shader_parameter("dasar", load(F + "T_Bahan_Dasar.webp"))
		m.set_shader_parameter("rinci", load(F + "T_Bahan_Rinci.webp"))
		m.set_shader_parameter("pudar", Vector4(-2, -1, DEKAT - 3.0, DEKAT) if lod == 0 else Vector4(DEKAT - 3.0, DEKAT, SEDANG - 6.0, SEDANG))
		_mat_pohon.append(m)
	for j in range(NAMA.size()):
		var a := []
		for lod in range(2):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = (g.find_child("SM_Pohon_%s_LOD%d" % [NAMA[j], lod], true, false) as MeshInstance3D).mesh
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.material_override = _mat_pohon[lod]
			n.name = "Pohon_%s_%d" % [NAMA[j], lod]
			add_child(n)
			a.append(mm)
		_mm.append(a)
	g.queue_free()
	# seluruh stasiun: petak bersilang
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var petak := func(k: float, o: Vector3, u: Vector3, v: Vector3) -> void:
		for q in [[0, 1], [1, 1], [0, 0], [1, 1], [1, 0], [0, 0]]:
			st.set_uv(Vector2(q[0], q[1]))
			st.set_uv2(Vector2(k, 0))
			st.set_normal(u.cross(v).normalized())
			st.add_vertex(o + u * (q[0] * 2.0 - 1.0) + v * (1.0 - q[1]))
	petak.call(0.0, Vector3.ZERO, Vector3(1, 0, 0), Vector3(0, 1, 0))
	petak.call(1.0, Vector3.ZERO, Vector3(0, 0, -1), Vector3(0, 1, 0))
	petak.call(2.0, Vector3(0, 0.62, 1.0), Vector3(1, 0, 0), Vector3(0, 0, -2))
	_mat_jauh = ShaderMaterial.new()
	_mat_jauh.shader = load("res://shaders/pohon.gdshader")
	_mat_jauh.set_shader_parameter("gambar", load(F + "T_Pohon_Jauh_Warna.webp"))
	_mat_jauh.set_shader_parameter("gambar_n", load(F + "T_Pohon_Jauh_Normal.webp"))
	_mat_jauh.set_shader_parameter("batas", Vector2(SEDANG - 6.0, SEDANG))
	var js := PackedFloat32Array(JENIS)
	_mat_jauh.set_shader_parameter("jenis", js)
	var uk := PackedVector2Array()
	for j in range(NAMA.size()):
		uk.append(Vector2(ukuran[j][0] / (LEBAR[j] * 12.0), 1.0))
	_mat_jauh.set_shader_parameter("ukuran", uk)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = st.commit()
	mm.instance_count = _data.size() / 20
	mm.buffer = _data
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = _mat_jauh
	n.name = "PohonJauh"
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)


func _pilih_pohon(p: Vector3, k: Vector3) -> void:
	var buf := []
	for j in range(NAMA.size()):
		buf.append([PackedFloat32Array(), PackedFloat32Array()])
	var c := Vector2i(int(k.x / 64.0), int(k.y / 64.0))
	for x in range(-2, 3):
		for z in range(-2, 3):
			var key := Vector2i(posmod(c.x + x, 99), c.y + z)
			if not _petak.has(key):
				continue
			for i in _petak[key]:
				var o: int = i * 20
				var q := Vector3(_data[o + 3], _data[o + 7], _data[o + 11])
				var d := q.distance_to(p)
				if d > SEDANG + 4.0:
					continue
				var j: int = JENIS[int(_data[o + 16] + 0.5)]
				var sr: float = _data[o + 18] / (LEBAR[j] * 12.0)
				var st: float = _data[o + 17] / float(ukuran[j][1])
				var w := clampf(_data[o + 15], 0.0, 0.98)
				var b := PackedFloat32Array([_data[o] * sr, _data[o + 1] * st, _data[o + 2] * sr, q.x, _data[o + 4] * sr, _data[o + 5] * st, _data[o + 6] * sr, q.y,
					_data[o + 8] * sr, _data[o + 9] * st, _data[o + 10] * sr, q.z, float(i * 37 % 64) + w, _data[o + 12] if w > 0.01 else 0.0, _data[o + 13] if w > 0.01 else 0.0, _data[o + 14] if w > 0.01 else 0.0])
				if d < DEKAT + 4.0:
					buf[j][0].append_array(b)
				if d > DEKAT - 7.0:
					buf[j][1].append_array(b)
	for j in range(NAMA.size()):
		for l in range(2):
			var mm: MultiMesh = _mm[j][l]
			mm.instance_count = buf[j][l].size() / 16
			if mm.instance_count > 0:
				mm.buffer = buf[j][l]


func perbarui(p: Vector3) -> void:
	var k := Stasiun.koord(p)
	visible = k.z < 400.0
	for m in _mat_pohon:
		m.set_shader_parameter("pemain", p)
	_mat_jauh.set_shader_parameter("pemain", p)
	for l in _lapis:
		var s: Vector2 = l["sel"]
		var c := Vector2(floorf(k.x / s.x), floorf(k.y / s.y))
		l["mat"].set_shader_parameter("pusat", c)
		l["mat"].set_shader_parameter("mata", Vector2(k.x, k.y))
	if p.distance_to(_akhir) > 2.0:
		_akhir = p
		_pilih_pohon(p, k)
		var t := Stasiun.di(k.x, k.y, 0.0)
		for l in _lapis:
			l["simpul"].visible = _ada(k, l["r"] + 4.0, l["jagung"])
			for n in l["simpul"].get_children():
				n.custom_aabb = t * (n.get_meta("kotak") as AABB)
		# persegi kosong terdekat saja yang dikirim ke shader
		var a := kosong.duplicate()
		a.sort_custom(func(u: Vector4, v: Vector4) -> bool: return _ke(u, k) < _ke(v, k))
		var ps := PackedVector4Array(a.slice(0, 24))
		for l in _lapis:
			l["mat"].set_shader_parameter("jumlah_kosong", ps.size())
			l["mat"].set_shader_parameter("kosong", ps)


## Lapisan disembunyikan di tempat yang pasti kosong: jagung hanya ada di za 3200..7850, rumput menurut peta petak 16 m.
func _ada(k: Vector3, r: float, jagung: bool) -> bool:
	if jagung:
		return k.y + r > 3200.0 and k.y - r < 7850.0
	for i in range(int(floor((k.x - r) / 16.0)), int(floor((k.x + r) / 16.0)) + 1):
		for j in range(maxi(int(floor((k.y - r) / 16.0)), 0), mini(int(floor((k.y + r) / 16.0)), 499) + 1):
			if _hijau[j * 393 + posmod(i, 393)] == 1:
				return true
	return false


func _ke(q: Vector4, k: Vector3) -> float:
	return Vector2((q.x + q.y) * 0.5 - k.x, (q.z + q.w) * 0.5 - k.y).length_squared()
