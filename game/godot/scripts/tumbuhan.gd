class_name Tumbuhan
extends Node3D
## Rumput dan jagung rinci di sekitar pemain, dihitung di shader dari peta lahan. Pohonnya ada di pohon_nyata.gd.
## Angka kerapatan dan jarak untuk GTX 1060 (tingkat Tinggi); `kualitas` 0..1 mengecilkan jangkauan.

const F := "res://assets/distrik_cooper/"
const JURING := 8

var peta: Peta
var kualitas := 1.0
var _lapis: Array = []                 # {mat, sel, simpul}
var pohon: PohonNyata
var _akhir := Vector3(1e9, 0, 0)
var _hijau: PackedByteArray             # petak 16 m yang berisi rumput (peta_hijau.py), 393 x 500
var kosong: Array[Vector4] = []


func pasang(p: Peta) -> void:
	peta = p
	_hijau = FileAccess.get_file_as_bytes("res://data/hijau.bin")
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
	pohon = PohonNyata.new()
	pohon.name = "Pohon"
	add_child(pohon)
	pohon.pasang(peta)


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
	for q in range(JURING):                              # urut dari yang terdekat supaya jangkauan bisa dipendekkan (atur)
		var urut := []
		for x in range(0, juring[q].size(), 16):
			urut.append([Vector2(juring[q][x + 12], juring[q][x + 13]).length_squared() if sel.x == sel.y else Vector2(juring[q][x + 12] * sel.x, juring[q][x + 13] * sel.y).length_squared(), x])
		urut.sort_custom(func(u: Array, v: Array) -> bool: return u[0] < v[0])
		var baru := []
		for e in urut:
			baru.append_array(juring[q].slice(e[1], e[1] + 16))
		juring[q] = baru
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
	_lapis.append({"mat": m, "sel": sel, "simpul": node, "r": r, "pudar": pudar, "jagung": sh.begins_with("jagung")})
	return m


## Kualitas gambar: jangkauan lapis terjauh rumput dan jagung, dan anggaran segitiga pohon (setelan.gd).
func atur(m: float) -> void:
	pohon.pengali = m
	for l in _lapis:
		var q: Vector4 = l["pudar"]
		if q.w < 60.0:
			continue
		l["mat"].set_shader_parameter("pudar", Vector4(q.x, q.y, q.z * m, q.w * m))
		for n in l["simpul"].get_children():
			var mm: MultiMesh = n.multimesh
			mm.visible_instance_count = -1 if m >= 1.0 else int(mm.instance_count * m * m)


func perbarui(p: Vector3) -> void:
	var k := Stasiun.koord(p)
	visible = k.z < 400.0
	pohon.perbarui(p)
	for l in _lapis:
		var s: Vector2 = l["sel"]
		var c := Vector2(floorf(k.x / s.x), floorf(k.y / s.y))
		l["mat"].set_shader_parameter("pusat", c)
		l["mat"].set_shader_parameter("mata", Vector2(k.x, k.y))
	if p.distance_to(_akhir) > 2.0:
		_akhir = p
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
