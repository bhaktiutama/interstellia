class_name Luar
extends Node3D
## Pandangan dan benda di luar silinder: kulit lambung, utilitas (letaknya sama dengan versi web), kendaraan perawatan, dan kamera
## luar yang mengorbit stasiun (V). Semua dibuat saat pertama kali dipakai dan disembunyikan lagi begitu pemain kembali ke dalam.

const RL := 1080.0
const LAPIS := 1 << 19                                     # lapisan lambung (Matahari); dermaga dan kapal memakai 1 << 18
const LAPIS_DOK := 1 << 18
const UKUR := {"modul_a": [10, 4, 13], "modul_b": [10, 4, 13], "modul_c": [16, 6, 22], "modul_d": [9, 3, 12], "modul_jauh": [10, 4, 13], "pelana": [8, 4, 1.6], "sirip": [0.8, 34, 120], "sirip_jauh": [0.8, 34, 120], "gawang": [1.4, 15, 9], "landasan": [60, 2, 100], "tangki": [10, 10, 100], "tangki_jauh": [10, 10, 100], "pipa_z": [1.6, 1.6, 40], "pipa_x": [20, 2.5, 2.5], "cincin": [11, 11, 1.6],
		"nosel": [1.8, 1.8, 2.4], "cerobong": [2.2, 6, 2.2], "palka_udara": [11, 0.9, 11], "daun_palka": [7, 0.4, 7], "tiang_kisi": [1.1, 18, 1.1], "piringan": [10, 2.6, 10], "lampu": [1.4, 1, 1.4], "suar": [1, 1, 1], "rel": [9, 7, 50], "rel_jauh": [9, 7, 50], "rangka": [71.7, 12, 16], "rangka_jauh": [71.7, 12, 16], "perawat": [7, 5, 18]}
const FOKUS := [[-2400.0, 6500.0], [-4000.0, 2600.0], [4000.0, 2600.0], [0.0, 14000.0], [-4780.0, 700.0]]

var main
var aktif := false
var pernah := false
var pose = null                                             # pose kamera paksa di kerangka inersia (tur)
var bulan := -1                                          # bulan yang ditandai di layar (halaman Langit)
var siap := false
var kamera: Camera3D
var surya: DirectionalLight3D
var surya_dok: DirectionalLight3D
var jumlah := 0
var otomatis := true
var yaw := deg_to_rad(212.0)
var pitch := deg_to_rad(12.0)
var jarak := 6500.0
var jarak_t := 6500.0
var sasaran := Vector3(0, 0, -2400)
var sasaran_t := Vector3(0, 0, -2400)
var _vy := 0.0
var _vp := 0.0
var _mesh := {}
var _kumpul := {}                                          # "nama|peran|petak" -> PackedFloat32Array
var _perawat: MultiMesh
var _rawat: Array = []
var _tex_n: Texture2D
var _tex_m: Texture2D


func pasang(m) -> void:
	main = m
	visible = false
	kamera = Camera3D.new()
	kamera.fov = 60.0
	kamera.near = 2.0
	kamera.far = 120000.0
	kamera.cull_mask = 0xFFFFF & ~CerminKaca.LAPIS_RINGAN
	add_child(kamera)
	_tex_n = load("res://assets/luar/T_Lambung_N.png")
	_tex_m = load("res://assets/luar/T_Lambung_M.png")


func _bangun() -> void:
	siap = true
	var a: Node = load("res://assets/luar/Luar_bagian.glb").instantiate()
	for n in a.find_children("*", "MeshInstance3D", true, false):
		_mesh[str(n.name)] = n.mesh
	a.free()
	surya = _cahaya(Color(1.0, 1.0, 1.0), 1.6, LAPIS, 1800.0)
	surya_dok = _cahaya(Color(1.0, 0.957, 0.902), 2.2, LAPIS_DOK, 500.0)
	_kulit()
	_utilitas()


func _cahaya(w: Color, e: float, lapis: int, jauh: float) -> DirectionalLight3D:
	var c := DirectionalLight3D.new()
	c.light_color = w
	c.light_energy = e
	c.light_cull_mask = lapis
	c.shadow_enabled = true
	c.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	c.directional_shadow_max_distance = jauh
	c.directional_shadow_blend_splits = true
	c.shadow_caster_mask = lapis
	c.shadow_normal_bias = 2.0
	c.light_angular_distance = 0.06
	add_child(c)
	return c


func bahan(nama: String, isi := {}) -> ShaderMaterial:
	var b := ShaderMaterial.new()
	b.shader = load("res://shaders/%s.gdshader" % nama)
	b.set_shader_parameter("panel_n", _tex_n)
	b.set_shader_parameter("panel_m", _tex_m)
	for k in isi:
		b.set_shader_parameter(k, isi[k])
	return b


# ---------- kulit ----------
static func _pita(prof: Array, a0: float, a1: float, n: int, belah := 1) -> ArrayMesh:      # prof: [(r, z)]
	var v := PackedVector3Array()
	var nr := PackedVector3Array()
	var ix := PackedInt32Array()
	var ttk := []
	for i in range(prof.size() - 1):
		for j in range(belah):
			ttk.append(prof[i].lerp(prof[i + 1], float(j) / belah))
	ttk.append(prof[-1])
	for j in range(ttk.size()):
		var arah: Vector2 = ttk[mini(j + 1, ttk.size() - 1)] - ttk[maxi(j - 1, 0)]
		for i in range(n + 1):
			var a := lerpf(a0, a1, float(i) / n)
			v.append(Vector3(cos(a) * ttk[j].x, sin(a) * ttk[j].x, ttk[j].y))
			nr.append((Vector3(cos(a), sin(a), 0) * arah.y + Vector3(0, 0, -arah.x)).normalized())
	for j in range(ttk.size() - 1):
		for i in range(n):
			var p := j * (n + 1) + i
			ix.append_array([p, p + n + 1, p + 1, p + 1, p + n + 1, p + n + 2])
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v
	ar[Mesh.ARRAY_NORMAL] = nr
	ar[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	return m


func _tambah(m: Mesh, b: Material, nama: String, lapis := LAPIS, bayang := false) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = b
	n.name = nama
	n.layers = lapis
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if bayang else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	return n


func _kulit() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/luar.json"))
	var seg := PackedFloat32Array(d["seg"])
	var celah := 44.0 / RL
	var b0 := bahan("lambung", {"seg": seg})
	_tambah(_pita([Vector2(RL, -4000), Vector2(RL, 4000)], -PI + celah, PI - celah, 256, 32), b0, "Kulit")
	for sg: float in [-1.0, 1.0]:
		_tambah(_pita([Vector2(RL + 18, sg * 3960), Vector2(RL + 18, sg * 4022)], 0, TAU, 192), b0, "Kerah")
		_tambah(_pita([Vector2(994, sg * 4022), Vector2(RL + 18, sg * 4022)], 0, TAU, 192, 3), bahan("lambung", {"ragam": 1}), "MukaKerah")
		_tambah(_pita([Vector2(994, sg * 4000), Vector2(994, sg * 4022)], 0, TAU, 192), bahan("lambung", {"ragam": 2}), "DalamKerah")
		_tambah(_pita([Vector2(RL, sg * 3960), Vector2(RL + 18, sg * 3960)], 0, TAU, 192), bahan("lambung", {"ragam": 1}), "PunggungKerah")
		_tambah(_pita([Vector2(1000, sg * 4000.2), Vector2(RL, sg * 4000.2)], 0, TAU, 192, 8), bahan("penampang", {"cincin": true}), "Penampang")
	_benda(d["benda"])


# ---------- utilitas ----------
func _taruh(nama: String, peran: int, th: float, z: float, r: float, u: Vector3, w: Color, i: int, put := Basis.IDENTITY, geser := Vector3.ZERO) -> void:
	var petak := "x" if peran != 1 else "%d_%d" % [int((z + 4000.0) / 1000.0), int(fposmod(th, TAU) / TAU * 6.0)]
	var k := "%s|%d|%s" % [nama, peran, petak]
	if not _kumpul.has(k):
		_kumpul[k] = PackedFloat32Array()
	var c := cos(th)
	var s := sin(th)
	var B := Basis(Vector3(s, -c, 0), Vector3(c, s, 0), Vector3(0, 0, 1))
	var p := Vector3(r * c, r * s, z) + B * geser
	B = B * put
	var n: Array = UKUR[nama]
	_kumpul[k].append_array([B.x.x, B.y.x, B.z.x, p.x, B.x.y, B.y.y, B.z.y, p.y, B.x.z, B.y.z, B.z.z, p.z, w.r, w.g, w.b, 1.0, u.x / n[0], u.y / n[1], u.z / n[2], fposmod(i * 0.6180339, 1.0)])


const PUT_X := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))      # sumbu z model ke tangen
const PUT_Y := Basis(Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0))      # sumbu z model ke luar


func _benda(B: Dictionary) -> void:
	var i := 0
	var tg := {}
	for jenis in B:
		for q in B[jenis]:
			i += 1
			tg[jenis + q[0]] = tg.get(jenis + q[0], 0) + 1
			var u := Vector3(q[4], q[5], q[6])
			var th: float = q[1]
			var z: float = q[2] - 4000.0
			var r: float = RL + q[3]
			var w := Color(q[7]).srgb_to_linear()
			var acak := fposmod(i * 0.7548776, 1.0)
			match jenis:
				"box":
					var n := "modul_d"
					if u.z == 1.6 or q[0] == "tangki2":
						n = "pelana"
					elif q[0] == "radiator":
						n = "landasan" if u.y == 2.0 else "sirip"
					elif q[0] == "rak":
						n = "gawang"
					elif q[0] == "pompa":
						n = "modul_c" if u.x > 11.0 and u.y > 4.0 and u.z > 14.0 else "modul_b"
					elif q[0] == "palka":
						n = "modul_a"
					elif q[0] == "modul" and u.y > 2.4 and u.x > 6.0 and u.z > 7.0:
						n = "modul_a" if acak < 0.4 else "modul_b"
					_taruh(n, 1, th, z, r, u, w, i)
					if u.x * u.y > 12.0 or u.z > 12.0:
						_taruh("sirip_jauh" if n == "sirip" else "modul_jauh", 2, th, z, r, u, w, i)
				"cylZ", "cylX":
					var lx: bool = jenis == "cylX"
					if q[0] == "rcs":
						var balik: bool = tg[jenis + q[0]] % 2 == 1
						_taruh("nosel", 1, th, z, r, Vector3(1.8, 1.8, 2.4), w, i, (PUT_X if lx else Basis.IDENTITY) * (Basis(Vector3.UP, PI) if balik else Basis.IDENTITY))
						continue
					if lx:
						_taruh("pipa_x", 1, th, z, r, u, w, i)
						_taruh("tangki_jauh", 2, th, z, r, Vector3(u.z, u.y, u.x), w, i, PUT_X)
					else:
						_taruh("cincin" if u.z == 1.6 else ("tangki" if u.x > 3.2 else "pipa_z"), 1, th, z, r, u, w, i)
						if u.z > 5.0:
							_taruh("tangki_jauh", 2, th, z, r, u, w, i)
				"cylY":
					var n := "cerobong"
					if q[0] in ["tiang", "tiang2"]:
						n = "tiang_kisi"
					elif q[0] in ["palka", "tutup"]:
						n = "palka_udara" if u.x > 7.5 else "daun_palka"
					_taruh(n, 1, th, z, r, u, w, i)
					if n != "daun_palka":
						_taruh("tangki_jauh", 2, th, z, r, Vector3(u.x, u.z, u.y), w, i, PUT_Y, Vector3(0, u.y * 0.5, -u.z * 0.5))
				"dish":
					_taruh("piringan", 0, th, z, r, u, w, i)
				"lamp":
					_taruh("lampu", 0, th, z, r, u, w, i)
				"blink":
					_taruh("suar", 0, th, z, r, u, w, i)
	jumlah = i


static func dekat_celah(th: float) -> bool:
	return absf(wrapf(th - PI, -PI, PI)) < 69.0 / RL


func _utilitas() -> void:
	var gelap := Color(0.5, 0.5, 0.5)
	var i := 0
	for k in range(24):
		var th := k / 24.0 * TAU
		if dekat_celah(th):
			continue
		for j in range(160):
			i += 1
			_taruh("rel", 1, th, -3975.0 + j * 50.0, RL, Vector3(9, 7, 50), gelap, i)
			_taruh("rel_jauh", 2, th, -3975.0 + j * 50.0, RL, Vector3(9, 7, 50), gelap, i)
		if k % 2 == 0:
			_rawat.append([th, fmod(k * 997.0, 8000.0) - 4000.0, (1.0 if k % 4 == 0 else -1.0) * (12.0 + (k % 5) * 3.0)])
	for j in range(1, 16):
		for q in range(96):
			var th := (q + 0.5) / 96.0 * TAU
			if dekat_celah(th):
				continue
			i += 1
			var u := Vector3(TAU * RL / 96.0 + 1.0, 12, 16)
			_taruh("rangka", 1, th, -4000.0 + j * 500.0, RL, u, gelap, i)
			_taruh("rangka_jauh", 2, th, -4000.0 + j * 500.0, RL, u, gelap, i)
	var putih := Color("c9ced4").srgb_to_linear()
	for j in range(16):
		for k in [2, 6, 10, 14, 18, 22]:
			var th: float = k / 24.0 * TAU + TAU / 48.0
			if dekat_celah(th):
				continue
			for q in range(3):
				i += 1
				_taruh("sirip", 1, th, -3910.0 + j * 500.0 + q * 160.0, RL, Vector3(0.8, 34, 120), putih, i)
				_taruh("sirip_jauh", 2, th, -3910.0 + j * 500.0 + q * 160.0, RL, Vector3(0.8, 34, 120), putih, i)
	var bh := [bahan("luar", {"peran": 0}), bahan("luar", {"peran": 1}), bahan("luar", {"peran": 2})]
	for k in _kumpul:
		var b: PackedStringArray = k.split("|")
		var buf: PackedFloat32Array = _kumpul[k]
		var mm := _mm(_mesh[b[0]], buf.size() / 20)
		mm.buffer = buf
		var n := _simpul(mm, bh[int(b[1])])
		if b[1] == "1":
			var p := Vector3.ZERO
			for q in range(0, buf.size(), 20):
				p += Vector3(buf[q + 3], buf[q + 7], buf[q + 11])
			p /= buf.size() / 20
			n.visibility_range_end = 1350.0
			n.custom_aabb = AABB(p - Vector3(620, 620, 560), Vector3(1240, 1240, 1120))
		else:
			n.custom_aabb = AABB(Vector3(-1150, -1150, -4050), Vector3(2300, 2300, 8100))
	_kumpul.clear()
	_perawat = _mm(_mesh["perawat"], _rawat.size())
	var r := _simpul(_perawat, bh[0])
	r.custom_aabb = AABB(Vector3(-1150, -1150, -4050), Vector3(2300, 2300, 8100))
	for q in range(_rawat.size()):
		_perawat.set_instance_color(q, Color("e0a93a").srgb_to_linear())
		_perawat.set_instance_custom_data(q, Color(1, 1, 1, q * 0.17))


func _mm(m: Mesh, n: int) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = m
	mm.instance_count = n
	return mm


func _simpul(mm: MultiMesh, b: Material) -> MultiMeshInstance3D:
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = b
	n.layers = LAPIS
	add_child(n)
	return n


# ---------- tampil dan sembunyi ----------
## Benda luar terlihat (kamera luar, dermaga, atau terbang).
func tampilkan(ya: bool) -> void:
	if ya and not siap:
		_bangun()
	visible = ya
	main.cahaya.luar = ya


func ganti() -> void:
	if aktif:
		tutup()
	else:
		buka()


func buka() -> void:
	aktif = true
	pernah = true
	tampilkan(true)
	main.player.set_physics_process(false)
	main.player.set_process_unhandled_input(false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	kamera.make_current()
	perbarui(0.0)


func tutup() -> void:
	aktif = false
	bulan = -1
	tampilkan(false)
	main.player.set_physics_process(true)
	main.player.set_process_unhandled_input(true)
	main.player.camera.make_current()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func tombol(k: int) -> bool:
	match k:
		KEY_C:
			otomatis = not otomatis
			return true
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5:
			var f: Array = FOKUS[k - KEY_1]
			sasaran_t = Vector3(0, 0, f[0])
			jarak_t = f[1]
			return true
	return false


func roda(naik: bool) -> void:
	jarak_t = clampf(jarak_t * (0.9 if naik else 1.1), 300.0, 60000.0)


func putar(dx: float, dy: float) -> void:
	otomatis = false
	yaw -= dx * 0.004
	pitch = clampf(pitch + dy * 0.004, -1.45, 1.45)


static func _f(k: float, dt: float) -> float:
	return 1.0 - pow(1.0 - k, dt * 60.0)


## Kamera luar menghadap bulan ke-i, stasiun di samping; penandanya lingkaran kuning di layar.
func ke_bulan(i: int) -> String:
	var o: Angkasa = main.cahaya.angkasa
	var j: float = o.ke_bulan(i)
	o.perbarui(0.0)
	if not aktif:
		buka()
	bulan = i
	var d: Vector3 = o.arah_bulan(i)
	var u := Vector3(0, 0, 1).cross(d)
	u = u.normalized() if u.length() > 0.01 else Vector3.RIGHT
	otomatis = false
	_vy = 0.0
	_vp = 0.0
	pitch = clampf(asin(-d.y), -1.45, 1.45)
	yaw = atan2(-d.x, -d.z)
	sasaran_t = u * 3500.0
	jarak_t = 12000.0
	sasaran = sasaran_t
	jarak = jarak_t
	var q: Array = main.cahaya.angkasa.BULAN[i]
	return "%s: jarak %d ribu km, tampak %.2f derajat. Lingkaran kuning menandai letaknya. V kembali ke dalam." % [q[0], int(j), rad_to_deg(2.0 * atan(q[2] / 1000.0 / j))]


## Letak penanda bulan di layar, atau INF bila tidak ada.
func titik_bulan() -> Vector2:
	if not aktif or bulan < 0:
		return Vector2.INF
	var p: Vector3 = kamera.global_position + inersia() * main.cahaya.angkasa.arah_bulan(bulan) * 1000.0
	return Vector2.INF if kamera.is_position_behind(p) else kamera.unproject_position(p)


## Kerangka inersia ke kerangka stasiun (yang ikut berputar).
func inersia() -> Basis:
	return Basis(Vector3(0, 0, 1), -main.cahaya._sudut)


func perbarui(dt: float) -> void:
	if not visible:
		return
	var B := inersia()
	surya.visible = main.cahaya.angkasa.k > 0.01
	surya.light_energy = 1.6 * main.cahaya.angkasa.k
	surya.global_basis = Basis.looking_at(-(B * Angkasa.SURYA), Vector3.RIGHT)
	surya_dok.global_basis = Basis.looking_at(-(B * Vector3(0.75, 0.45, 0.35).normalized()), Vector3(0, 0, 1))
	for i in range(_rawat.size()):
		var c: Array = _rawat[i]
		c[1] += c[2] * dt
		if absf(c[1]) > 3940.0:
			c[2] = -signf(c[1]) * absf(c[2])
			c[1] = clampf(c[1], -3940.0, 3940.0)
		var a := cos(c[0])
		var s := sin(c[0])
		var bb := Basis(Vector3(s, -a, 0), Vector3(a, s, 0), Vector3(0, 0, 1))
		if c[2] < 0.0:
			bb = bb * Basis(Vector3.UP, PI)
		_perawat.set_instance_transform(i, Transform3D(bb, Vector3((RL + 7.75) * a, (RL + 7.75) * s, c[1])))
	if not aktif:
		return
	if pose != null:
		kamera.near = 0.5
		kamera.global_transform = Transform3D(B, Vector3.ZERO) * (pose as Transform3D)
		return
	var kx := 0.0
	var ky := 0.0
	if dt > 0.0 and main.layar.layar == "":
		kx = float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT))
		ky = float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)) - float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN))
		if Input.is_physical_key_pressed(KEY_EQUAL) or Input.is_physical_key_pressed(KEY_KP_ADD):
			jarak_t = maxf(300.0, jarak_t * pow(0.985, dt * 60.0))
		if Input.is_physical_key_pressed(KEY_MINUS) or Input.is_physical_key_pressed(KEY_KP_SUBTRACT):
			jarak_t = minf(60000.0, jarak_t * pow(1.015, dt * 60.0))
	if kx != 0.0 or ky != 0.0:
		otomatis = false
	_vy += (kx * 0.9 - _vy) * _f(0.08, dt)
	_vp += (ky * 0.6 - _vp) * _f(0.08, dt)
	yaw += (_vy + (0.035 if otomatis else 0.0)) * dt
	pitch = clampf(pitch + _vp * dt, -1.45, 1.45)
	jarak += (jarak_t - jarak) * _f(0.06, dt)
	sasaran = sasaran.lerp(sasaran_t, _f(0.04, dt))
	var cp := cos(pitch)
	var p := sasaran + Vector3(cp * sin(yaw), sin(pitch), cp * cos(yaw)) * jarak
	kamera.near = clampf(jarak * 0.001, 0.5, 5.0)
	kamera.global_transform = Transform3D(B, Vector3.ZERO) * Transform3D(Basis.looking_at(sasaran - p, Vector3.UP), p)


func hud() -> String:
	return "Kamera luar · W/A/S/D memutar, +/- atau roda mendekat, 1 sampai 5 titik lihat, C orbit otomatis, V kembali"
