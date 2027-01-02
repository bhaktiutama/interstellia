class_name Tumbuhan
extends Node3D
## Rumput dan jagung rinci di sekitar pemain, dihitung di shader dari peta lahan. Pohonnya ada di pohon_nyata.gd.
## Angka kerapatan dan jarak untuk GTX 1060 (tingkat Tinggi); `kualitas` 0..1 mengecilkan jangkauan.

const F := "res://assets/distrik_cooper/"
const JURING := 8
const DEKAT_MIN := 0.45                 # pengali terkecil batas lapis dekat (atur)

var peta: Peta
var kualitas := 1.0
var _lapis: Array = []                 # {mat, sel, simpul}
var pohon: PohonNyata
var daun := ""                                            # suasana daun yang sedang dipakai
var gugur: DaunJatuh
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
	_palawija()
	gugur = DaunJatuh.new()
	gugur.name = "DaunJatuh"
	add_child(gugur)
	gugur.pasang(peta)
	musim(String(Setelan.isi["daun"]))


func _kartu() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[-0.5, 1.0], [0.5, 1.0], [-0.5, 0.0], [0.5, 1.0], [0.5, 0.0], [-0.5, 0.0]]:
		st.set_uv(Vector2(q[0] + 0.5, q[1]))
		st.set_normal(Vector3(1, 0, 0))
		st.add_vertex(Vector3(0, 1.0 - q[1], q[0]))
	return st.commit()


## Gandum, kedelai, dan sorgum di petak yang sama dengan versi web: rumpun rinci, dua tingkat lebih ringan, lalu kartu baris.
func _palawija() -> void:
	const A := "res://assets/ladang/"
	var g: Node3D = load(A + "Palawija.glb").instantiate()
	var j := 0
	for q in [["Gandum", 0.95, Vector2(0.18, 0.18), [2.3, 7.0, 20.0], Vector2(0.38, 0.38), Vector2(0.60, 2.0)],
			["Kedelai", 0.92, Vector2(0.76, 0.25), [4.0, 11.0, 30.0], Vector2(0.76, 0.25), Vector2(0.76, 2.0)],
			["Sorgum", 1.35, Vector2(0.76, 0.20), [4.0, 11.0, 28.0], Vector2(0.76, 0.20), Vector2(0.76, 2.0)]]:
		var r: Array = q[3]
		for l in range(4):
			var sel: Vector2 = q[2] if l < 2 else q[4] if l == 2 else q[5]
			var a: float = -2.0 if l == 0 else r[l - 1]
			var b: float = r[l] if l < 3 else 130.0
			var pd := Vector4(a, a + 1.0 if l == 0 else a * 1.22, b, b * 1.22)
			var ms: Mesh = (g.find_child("SM_%s_0_LOD%d" % [q[0], l], true, false) as MeshInstance3D).mesh if l < 3 else _kartu_dua(0.60 if j == 0 else 0.80, 0.80 if j == 0 else 0.72)
			var m := _kisi(ms, "palawija", sel, pd)
			m.set_shader_parameter("jenis", j)
			m.set_shader_parameter("tinggi_t", q[1])
			if l == 3:
				m.set_shader_parameter("kartu", true)
				m.set_shader_parameter("gambar", load(A + "T_%s_Baris_Warna.webp" % q[0]))
				m.set_shader_parameter("gambar_n", load(A + "T_%s_Baris_Normal.webp" % q[0]))
			_lapis[-1]["jenis"] = j
		j += 1
	for l in range(3):
		var pk := [Vector4(-2, -1, 7.0, 9.0), Vector4(7.0, 9.0, 24.0, 28.0), Vector4(24.0, 28.0, 62.0, 74.0)][l] as Vector4
		_kisi((g.find_child("SM_Pakis_0_LOD%d" % l, true, false) as MeshInstance3D).mesh, "pakis", Vector2(1.15, 1.15), pk)
		_lapis[-1]["hutan"] = true
	g.queue_free()


## Kartu baris: satu lembar tegak (separuh atas gambar) dan satu lembar tajuk mendatar (separuh bawah).
func _kartu_dua(lebar: float, tajuk: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[-0.5, 1.0], [0.5, 1.0], [-0.5, 0.0], [0.5, 1.0], [0.5, 0.0], [-0.5, 0.0]]:
		st.set_uv(Vector2(q[0] + 0.5, q[1] * 0.5))
		st.set_normal(Vector3(1, 0, 0))
		st.add_vertex(Vector3(0, 1.0 - q[1], q[0]))
	for q in [[-0.5, 1.0], [0.5, 1.0], [-0.5, 0.0], [0.5, 1.0], [0.5, 0.0], [-0.5, 0.0]]:
		st.set_uv(Vector2(q[0] + 0.5, 0.5 + q[1] * 0.5))
		st.set_normal(Vector3(0, 1, 0))
		st.add_vertex(Vector3((q[1] - 0.5) * lebar, tajuk, q[0]))
	return st.commit()


## Satu lapis tanaman: sel terdekat dibagi 8 juring supaya yang di belakang kamera tidak digambar.
func _kisi(mesh: Mesh, sh: String, sel: Vector2, pudar: Vector4, kartu := false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % sh)
	m.set_shader_parameter("derau", peta.derau)
	if sh == "rumput":
		m.set_shader_parameter("baseball", peta.denah_baseball)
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
			if d > r + 1.0 or d < pudar.x * DEKAT_MIN - 1.0 - sel.length():      # sel di dalam batas dalam dipakai saat mutu memendekkan lapis di bawahnya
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
		n.layers = 1 if sh.begins_with("jagung") or r > 60.0 else CerminKaca.LAPIS_HALUS
		n.set_meta("kotak", kotak.grow(3.0))          # di sekitar pemain; shader menulis posisi dunia, jadi kotaknya ikut dipindah
		node.add_child(n)
	_lapis.append({"mat": m, "sel": sel, "simpul": node, "r": r, "pudar": pudar, "jagung": sh.begins_with("jagung")})
	return m


## Kualitas gambar: jangkauan lapis terjauh rumput dan jagung, dan anggaran segitiga pohon (setelan.gd).
func atur(m: float, dekat := 1.0) -> void:
	pohon.pengali = m
	var kali := func(x: float) -> float: return x * dekat if x > 0.0 and x < 60.0 else x * m if x >= 60.0 else x
	for l in _lapis:
		var q: Vector4 = l["pudar"]
		if l.has("hutan"):                                  # pakis sedikit dan besar: jarak rincinya tetap
			continue
		var b := Vector4(kali.call(q.x), kali.call(q.y), kali.call(q.z), kali.call(q.w))
		l["mat"].set_shader_parameter("pudar", b)
		var r0 := maxf(q.x * DEKAT_MIN - 1.0 - (l["sel"] as Vector2).length(), 0.0)
		var bagian := clampf((pow(b.w + 1.0, 2.0) - r0 * r0) / (pow(q.w + 1.0, 2.0) - r0 * r0), 0.0, 1.0)      # sel sudah urut dari yang terdekat
		for n in l["simpul"].get_children():
			var mm: MultiMesh = n.multimesh
			mm.visible_instance_count = -1 if bagian >= 1.0 else int(ceil(mm.instance_count * bagian))
			if l["jagung"] and q.w < 60.0:
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if dekat >= 1.0 or q.w < 20.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func perbarui(p: Vector3) -> void:
	var k := Stasiun.koord(p)
	visible = k.z < 400.0 and k.z > -12.0                     # di dek bawah Skyway tumbuhan di permukaan tidak terlihat
	pohon.perbarui(p)
	gugur.perbarui(k)
	for l in _lapis:
		var s: Vector2 = l["sel"]
		var c := Vector2(floorf(k.x / s.x), floorf(k.y / s.y))
		l["mat"].set_shader_parameter("pusat", c)
		l["mat"].set_shader_parameter("mata", Vector2(k.x, k.y))
	_saring_juring(k)
	RenderingServer.global_shader_parameter_set("st_siklus", fposmod((15.0 + GameState.station_hours) / 96.0, 1.0))
	if p.distance_to(_akhir) > 2.0:
		_akhir = p
		var dk := _petak_dekat(k)
		var t := Stasiun.di(k.x, k.y, 0.0)
		for l in _lapis:
			l["simpul"].visible = (k.x > 2424.0 - l["r"] and k.x < 2892.0 + l["r"] and k.y > 4260.0 - l["r"] and k.y < 4940.0 + l["r"]) if l.has("hutan") else _ada(k, l["r"] + 4.0, l["jagung"]) and (not l["jagung"] or l["r"] > 155.0 or dk[3] < l["r"] + 24.0) if not l.has("jenis") else dk[l["jenis"]] < l["r"] + 29.0
			for n in l["simpul"].get_children():
				n.custom_aabb = t * (n.get_meta("kotak") as AABB)
		# persegi kosong terdekat saja yang dikirim ke shader
		var a := kosong.duplicate()
		a.sort_custom(func(u: Vector4, v: Vector4) -> bool: return _ke(u, k) < _ke(v, k))
		var ps := PackedVector4Array(a.slice(0, 24))
		for l in _lapis:
			l["mat"].set_shader_parameter("jumlah_kosong", ps.size())
			l["mat"].set_shader_parameter("kosong", ps)


## Kotak tiap juring memuat kamera, jadi penyaringan mesin selalu meloloskan kedelapannya: juring di luar sudut pandang disembunyikan di sini.
## Bayangan tidak hilang: hanya juring yang seluruhnya di luar pandangan yang mati, dan bayangan jagung jatuh lurus ke bawah.
func _saring_juring(k: Vector3) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var atas := Stasiun.atas(cam.global_position)
	var maju := -cam.global_basis.z
	var turun := absf(maju.dot(atas))
	var vs := get_viewport().get_visible_rect().size
	var lebar := atan(tan(deg_to_rad(cam.fov) * 0.5) * maxf(vs.x / maxf(vs.y, 1.0), 1.0))
	# menunduk atau menengadah melebarkan sudut mendatar; di atas 60 derajat semua juring dipakai
	var semua := turun > 0.86 or PohonNyata.segala_arah or ModeVR.hidup
	var t := Vector3(-sin(k.x / Stasiun.R), cos(k.x / Stasiun.R), 0.0)
	var arah := Vector2(maju.dot(t), maju.z).angle()
	var batas := minf(lebar / maxf(sqrt(1.0 - turun * turun), 0.3) + 0.12, PI)
	for l in _lapis:
		if not l["simpul"].visible:
			continue
		var g := minf(asin(clampf(3.0 / l["r"], 0.0, 1.0)), 0.6)                   # mata tidak tepat di pusat kisi
		for i in range(JURING):
			var n: Node3D = l["simpul"].get_child(i)
			n.visible = semua or absf(wrapf((i + 0.5) / JURING * TAU - arah, -PI, PI)) < batas + PI / JURING + g


## Lapisan disembunyikan di tempat yang pasti kosong: jagung hanya ada di za 3200..7850, rumput menurut peta petak 16 m.
func _ada(k: Vector3, r: float, jagung: bool) -> bool:
	if jagung:
		return k.y + r > 3200.0 and k.y - r < 7850.0
	for i in range(int(floor((k.x - r) / 16.0)), int(floor((k.x + r) / 16.0)) + 1):
		for j in range(maxi(int(floor((k.y - r) / 16.0)), 0), mini(int(floor((k.y + r) / 16.0)), 499) + 1):
			if _hijau[j * 393 + posmod(i, 393)] == 1:
				return true
	return false


## Suasana daun: hijau, campur (bawaan), atau gugur (versi web K9). Pohon dibangun ulang dengan warna baru.
func musim(m: String) -> void:
	if m == daun:
		return
	daun = m
	var pl := 1.0
	if pohon:
		pl = pohon.pengali
		pohon.free()
	pohon = PohonNyata.new()
	pohon.name = "Pohon"
	pohon.suasana = m
	add_child(pohon)
	pohon.pasang(peta)
	var pp := PetaPantul.new()
	add_child(pp)
	pp.pasang(peta, pohon._data)
	pohon.pengali = pl
	gugur.pohon = pohon


var _lahan_r := PackedVector4Array()
var _lahan_d := PackedVector4Array()


## Lahan sewa pemain: jenis, tinggi, dan bagian yang masih berisi, untuk semua lapis tanaman dan tanahnya.
func lahan(r: PackedVector4Array, d: PackedVector4Array) -> void:
	_lahan_r = r
	_lahan_d = d
	var m: Array = _lapis.map(func(l): return l["mat"])
	m.append(peta._mat["tanah"])
	for x: ShaderMaterial in m:
		x.set_shader_parameter("jumlah_lahan", r.size())
		if r.size() > 0:
			x.set_shader_parameter("lahan_r", r)
			x.set_shader_parameter("lahan_d", d)
	_akhir = Vector3(1e9, 0, 0)


func panen(a: PackedVector4Array, b: PackedVector4Array) -> void:
	for l in _lapis:
		if l.get("jenis", -1) == 0:
			l["mat"].set_shader_parameter("panen_a", a)
			l["mat"].set_shader_parameter("panen_b", b)


## Jarak ke petak gandum, kedelai, sorgum, dan jagung terdekat (contoh tiap 20 m).
func _petak_dekat(k: Vector3) -> Array:
	var r := [1e9, 1e9, 1e9, 1e9]
	var im: Image = peta.gambar_ladang
	var u := im.get_size()
	for i in range(-9, 10):
		for j in range(-9, 10):
			var z := k.y + j * 20.0
			if z <= 3200.0 or z >= 7850.0:
				continue
			var b := im.get_pixel(int(fposmod((k.x + i * 20.0) / Stasiun.KEL, 1.0) * u.x), clampi(int((1.0 - (z - 3200.0) / 4650.0) * u.y), 0, u.y - 1)).b
			for q in range(4):
				if absf(b - [0.627, 0.690, 0.878, 0.784][q]) < 0.03:
					r[q] = minf(r[q], Vector2(i, j).length() * 20.0)
	for i in range(_lahan_r.size()):
		for q in range(4):
			if absf(_lahan_d[i].x - [0.627, 0.690, 0.878, 0.784][q]) < 0.03:
				r[q] = minf(r[q], maxf(sqrt(_ke(_lahan_r[i], k)) - 12.0, 0.0))
	return r


func _ke(q: Vector4, k: Vector3) -> float:
	return Vector2((q.x + q.y) * 0.5 - k.x, (q.z + q.w) * 0.5 - k.y).length_squared()
