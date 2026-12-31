class_name Rel
extends Node3D
## Ekspres Skyway (3 gerbong, 3 stasiun, 360 km/jam sejajar sumbu) dan kapsul Lingkar Nol-G (melawan putaran sampai berat nol).
## Gerak, jarak, dan urutan naik dari versi web (copper7.md 2.7, 2.8). Saat pemain di jaringan rel, node ini menjadi player.kendaraan.

signal pesan(teks: String)
signal layar_tujuan(jalur: Jalur, i: int)

const S0 := Stasiun.KEL * 0.5 + 11.0
const T_LIFT := 7.0
const G := 9.81


class Jalur:
	var id := ""
	var nama := ""
	var st: Array = []                                    # {s, za, nama, k: Transform3D, pintu: [], lift, y, lampu}
	var a := 1.5
	var vmax := 100.0
	var diam := 22.0
	var diam_tengah := 8.0
	var naik_lift := 12.45                                 # tinggi peron
	var lift := Vector3.ZERO                               # pusat lift di kerangka stasiun
	var kaki := Vector3.ZERO                               # tempat berdiri di layar tujuan
	var hadap := 0.0                                       # arah dari lift ke peron
	var peron := Vector3.ZERO                              # titik bawaan di peron
	var batas := Rect2()                                   # geser yang boleh dari titik bawaan
	var bahan_pandu: ShaderMaterial
	# keadaan kendaraan
	var z := 0.0                                           # sx: za pusat kereta; lk: sudut (radian)
	var u := 0.0
	var acc := 0.0
	var arah := 1.0
	var antre: Array = []
	var di := 0
	var jeda := 8.0
	var pintu := 1.0
	var tahan := false
	var sendiri := true
	var arah_sendiri := 1
	var sisa := 0.0                                        # lk: sisa busur
	var kirim: Array = []                                  # AngkutanAset
	var lonceng := false


var sx := Jalur.new()
var lk := Jalur.new()
var peta: Peta
var pemain
# perjalanan pemain
var j: Jalur                                              # jalur yang sedang dinaiki, null = tidak
var fase := ""                                            # naik, tunggu, siap, jalan, tiba, turun
var dari := 0
var ke := 0
var ragam := ""
var nama_ragam := ""
var pandang := 0.0                                        # arah menoleh di lantai (0 = +za)
var angguk := 0.0
var kamera_ke := 0                                        # 0 kursi, 1 luar, 2 lantai kaca
var berdiri := false
var duduk := false
var geser := Vector2.ZERO
var melayang := false
var p_layang := Vector3.ZERO
var v_layang := Vector3.ZERO
var kembali := false
var miring := 0.0
var ikut_miring := true
var cepat := 1.0
var nol_t := 0.0
var _t := 0.0
var _kursi_z := 0.0
var _kursi: Array = []                                   # [MultiMesh, gerbong]
var _duduk_kereta: Array = []                            # [simpul penumpang, nomor kursi]
var _putar := 1.0
var _antar: Array = []                                    # pintu antargerbong: [simpul, z, sisi, bukaan]
var _t_waktu := 0.0
var _angguk0 := 0.0
var _hang: Node3D
var _hx := 0.0
var _hv := 0.0
var _bh: ShaderMaterial
var _kc: ShaderMaterial
var _penumpang: Array = []
var _isi: Array = []


func pasang(p: Peta, pl) -> void:
	peta = p
	pemain = pl
	_bh = PerabotKota.bahan(peta.derau, 0.0)
	_kc = ShaderMaterial.new()
	_kc.shader = load("res://shaders/kaca_angkutan.gdshader")
	_kc.set_shader_parameter("derau", peta.derau)
	_kc.set_shader_parameter("dalam", 1.0)
	_kc.set_shader_parameter("bening", 1.0)
	sx.id = "sx"
	sx.nama = "Ekspres Skyway"
	sx.lift = Vector3(8.2, 0, 30.0)
	sx.kaki = Vector3(10.6, 0, 30.0)
	sx.hadap = -PI * 0.5
	sx.peron = Vector3(2.7, 12.45, -6.0)
	sx.batas = Rect2(-0.45, -36.5, 4.25, 85.0)
	for q in [["Skyway A", 375.0], ["Skyway Tengah", 3875.0], ["Skyway B", 7625.0]]:
		sx.st.append({"s": S0, "za": q[1], "nama": q[0], "k": Stasiun.di(S0, q[1])})
	sx.z = 3875.0
	sx.di = 1
	lk.id = "lk"
	lk.nama = "Lingkar Nol-G"
	lk.a = 2.0
	lk.vmax = Stasiun.OMEGA * 985.0
	lk.diam = 20.0
	lk.naik_lift = 15.49
	lk.lift = Vector3(0, 0, -10.5)
	lk.kaki = Vector3(0, 0, -12.8)
	lk.hadap = 0.0
	lk.peron = Vector3(-4.4, 15.49, -4.2)
	lk.batas = Rect2(-7.3, -3.5, 23.4, 5.6)
	for q in [["Cap B Barat", 25.0], ["Cap B Skyway", Stasiun.KEL * 0.5 + 30.0]]:
		lk.st.append({"s": q[1], "za": 7994.0, "nama": q[0], "k": Stasiun.di(q[1], 7994.0)})
	lk.z = lk.st[0]["s"] / Stasiun.R
	_bangun_ekspres()
	_bangun_lingkar()
	for l: Jalur in [sx, lk]:
		_bangun_stasiun(l)
	_kereta()
	_orang()
	_tata()


# ---------- bangunan tetap ----------
func _simpul(m: Mesh, b: Material, t: Transform3D, a := 0.0, z := 0.0, bayang := true) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = b
	n.transform = t
	n.visibility_range_begin = a
	n.visibility_range_end = z
	if not bayang:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	return n


## MultiMesh per potong supaya jarak tampil dihitung dari dekat; AABB memakai pusat potongnya.
func _deret(m: Mesh, b: Material, T: Array, a: float, z: float, bayang := true) -> void:
	if T.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = T.size()
	var pusat: Vector3 = T[T.size() / 2].origin
	for i in range(T.size()):
		mm.set_instance_transform(i, Transform3D(T[i].basis, T[i].origin - pusat))
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = b
	n.position = pusat
	n.visibility_range_begin = a
	n.visibility_range_end = z
	if not bayang:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)


func _aset(nama: String) -> Dictionary:
	var k := AngkutanAset.mesh(nama)
	var r := {}
	for q in k:
		r[q] = k[q] if String(q).ends_with("kaca") or String(q).ends_with("kaca_jauh") else PerabotKota.mesh_custom(k[q])
	return r


func _bangun_ekspres() -> void:
	var k := _aset("rel_ekspres")
	var kunci := func(z: float) -> int: return int(z / 200.0)
	var isi := {"balok": {}, "tiang": {}, "rusuk": {}, "tabung": {}}
	var masuk := func(q: String, z: float, t: Transform3D) -> void:
		var i: int = kunci.call(z)
		if not isi[q].has(i):
			isi[q][i] = []
		isi[q][i].append(t)
	for i in range(294):
		var z := 337.5 + 25.0 * i
		masuk.call("balok", z, Stasiun.di(S0, z))
	for z in tiang():
		masuk.call("tiang", z, Stasiun.di(S0, z))
	for q in [[325.0, 331.0], [419.0, 3831.0], [3919.0, 7581.0], [7669.0, 7675.0]]:
		var z: float = q[0] + 12.5
		while z < q[1]:
			masuk.call("rusuk", z, Stasiun.di(S0, z))
			z += 25.0
		var n := maxi(1, roundi((q[1] - q[0]) / 25.0))
		var l: float = (q[1] - q[0]) / n
		for i in range(n):
			var t := Stasiun.di(S0, q[0] + l * (i + 0.5))
			masuk.call("tabung", q[0] + l * (i + 0.5), t.scaled_local(Vector3(1, 1, l / 25.0)))
	for i in isi["balok"]:
		_deret(k["balok"], _bh, isi["balok"][i], 0.0, 170.0)
		_deret(k["balok_jauh"], _bh, isi["balok"][i], 170.0, 0.0)
	for i in isi["tiang"]:
		_deret(k["tiang"], _bh, isi["tiang"][i], 0.0, 170.0)
		_deret(k["tiang_jauh"], _bh, isi["tiang"][i], 170.0, 0.0)
	for i in isi["rusuk"]:
		_deret(k["rusuk"], _bh, isi["rusuk"][i], 0.0, 170.0)
		_deret(k["rusuk_jauh"], _bh, isi["rusuk"][i], 170.0, 1800.0, false)
	for i in isi["tabung"]:
		_deret(k["tabung_kaca"], _kc, isi["tabung"][i], 0.0, 1200.0, false)
	_simpul(k["penahan"], _bh, Stasiun.di(S0, 325.0, 0.0, PI))
	_simpul(k["penahan"], _bh, Stasiun.di(S0, 7675.0, 0.0, 0.0))
	sx.bahan_pandu = _pandu()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var t0 := Stasiun.di(S0, 0.0)
	for x in [-0.44, 0.44]:
		for i in range(49):
			var a := 325.0 + 150.0 * i
			for q in [[-0.04, a], [0.04, a], [-0.04, a + 150.0], [0.04, a], [0.04, a + 150.0], [-0.04, a + 150.0]]:
				st.set_uv(Vector2(q[1], 0))
				st.add_vertex(t0 * Vector3(x + q[0], 12.012, q[1]))
	_simpul(st.commit(), sx.bahan_pandu, Transform3D(), 0.0, 0.0, false)


static func tiang() -> Array:
	var r: Array = []
	var z := 350.0
	while z < 7665.0:
		var ok := true
		for q in [375.0, 3875.0, 7625.0]:
			ok = ok and absf(z - q) >= 52.0
		for q in [250.0, 500.0, 750.0, 1250.0, 1500.0, 1750.0, 2250.0, 2500.0]:
			ok = ok and absf(z - q) >= 15.0
		if ok and absf(z - 2381.7) >= 28.0 and absf(z - roundf(z / 1000.0) * 1000.0) >= 10.0:
			r.append(z)
		z += 50.0
	return r


func _pandu() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/pemandu.gdshader")
	return m


func _bangun_lingkar() -> void:
	var k := _aset("rel_lingkar")
	for b in range(26):                                    # 206 ruas, 8 per potong
		var T: Array = []
		for i in range(b * 8, mini(b * 8 + 8, 206)):
			T.append(Stasiun.di((i + 0.5) / 206.0 * Stasiun.KEL, 7994.0))
		_deret(k["ruas"], _bh, T, 0.0, 260.0, false)
		_deret(k["ruas_jauh"], _bh, T, 260.0, 0.0, false)
	lk.bahan_pandu = _pandu()
	lk.bahan_pandu.set_shader_parameter("keliling", TAU * 985.0)
	lk.bahan_pandu.set_shader_parameter("arah", -1.0)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for x in [3993.6, 3994.4]:
		for i in range(720):
			var a := TAU * i / 720.0
			var b := TAU * (i + 1) / 720.0
			for q in [[a, -0.04], [a, 0.04], [b, -0.04], [a, 0.04], [b, 0.04], [b, -0.04]]:
				st.set_uv(Vector2(q[0] * 985.0, 0))
				st.add_vertex(Vector3(cos(q[0]) * 985.185, sin(q[0]) * 985.185, x + q[1]))
	_simpul(st.commit(), lk.bahan_pandu, Transform3D(), 0.0, 0.0, false)


func _bangun_stasiun(l: Jalur) -> void:
	var k := _aset("stasiun_ekspres" if l.id == "sx" else "stasiun_lingkar")
	var kl := ShaderMaterial.new()
	kl.shader = _kc.shader
	kl.set_shader_parameter("derau", peta.derau)
	kl.set_shader_parameter("dalam", 1.0)
	kl.set_shader_parameter("bening", 1.0)
	for q in l.st:
		var t: Transform3D = q["k"]
		_simpul(k["badan"], _bh, t, 0.0, 260.0)
		_simpul(k["jauh"], _bh, t, 260.0, 0.0)
		_simpul(k["kaca"], kl, t, 0.0, 260.0, false)
		_simpul(k["kaca_jauh"], kl, t, 260.0, 1500.0, false)
		q["pintu"] = []
		for d in ([-32.0, -20.0, -6.0, 6.0, 20.0, 32.0] if l.id == "sx" else [-4.4, 4.4]):
			for sg in [-1.0, 1.0]:
				var c := Vector3(1.95, 12.45, d) if l.id == "sx" else Vector3(d, 15.49, -2.05)
				var n := _simpul(k["pintu_a" if sg < 0.0 else "pintu_b"], _bh, t.translated_local(c), 0.0, 260.0)
				var g := MeshInstance3D.new()
				g.mesh = k["pintu_a_kaca" if sg < 0.0 else "pintu_b_kaca"]
				g.material_override = kl
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				n.add_child(g)
				q["pintu"].append([n, n.transform, (Vector3(0, 0, sg) if l.id == "sx" else Vector3(sg, 0, 0)) * 0.78])
		q["y"] = 0.0
		var kb := _simpul(k["lift"], _bh, t.translated_local(l.lift), 0.0, 400.0)
		var kg := MeshInstance3D.new()
		kg.mesh = k["lift_kaca"]
		kg.material_override = kl
		kg.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kb.add_child(kg)
		q["lift"] = kb
		q["lampu"] = []
		var lampu: Array = [Vector3(0, 17.07, -43.62), Vector3(0, 17.07, 43.62)] if l.id == "sx" else [Vector3(-11.9, 18.25, -2.3), Vector3(11.9, 18.25, -2.3)]
		var bl := StandardMaterial3D.new()
		bl.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		q["warna"] = bl
		for c in lampu:
			var bx := BoxMesh.new()
			bx.size = Vector3(0.6, 0.18, 0.06) if l.id == "sx" else Vector3(0.06, 0.18, 0.6)
			_simpul(bx, bl, t.translated_local(c), 0.0, 900.0, false)
		_papan(l, q, t)


func _tulis(t: Transform3D, teks: String, u: float, w: Color, jarak := 160.0) -> Label3D:
	var n := Label3D.new()
	n.text = Nama.t(teks)
	n.font = load("res://assets/huruf/Inter-SemiBold.otf")
	n.font_size = 96
	n.pixel_size = u / 96.0
	n.modulate = w
	n.outline_size = 0
	n.double_sided = false
	n.shaded = false
	n.transform = t
	n.visibility_range_end = jarak
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	return n


## Papan nama, layar keberangkatan, dan layar tujuan di kaki lift.
func _papan(l: Jalur, q: Dictionary, t: Transform3D) -> void:
	var putih := Color(0.93, 0.96, 0.97)
	q["layar"] = []
	var pj := MeshInstance3D.new()
	if l.id == "sx":
		for e in [-1.0, 1.0]:
			var b := Basis(Vector3.UP, 0.0 if e > 0.0 else PI)
			_plat(t * Transform3D(b, Vector3(4.6, 16.05, e * 44.35)), Vector2(4.2, 0.62))
			_tulis(t * Transform3D(b, Vector3(4.6, 16.07, e * 44.41)), q["nama"], 0.40, putih, 500.0)
			_plat(t * Transform3D(Basis(Vector3.UP, PI) * b, Vector3(4.6, 16.05, e * 43.6)), Vector2(4.2, 0.62))
			_tulis(t * Transform3D(Basis(Vector3.UP, PI) * b, Vector3(4.6, 16.07, e * 43.54)), q["nama"], 0.40, putih)
		_plat(t * Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(9.62, 3.12, 30.0)), Vector2(3.0, 0.5))
		_tulis(t * Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(9.68, 3.14, 30.0)), q["nama"], 0.32, putih, 300.0)
		_tulis(t * Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(10.681, 1.10, 27.8)), "SELECT\nDESTINATION\n\nE", 0.055, Color(0.45, 0.9, 1.0), 25.0)
	else:
		for e in [-6.0, 6.0]:
			for b in [Basis(), Basis(Vector3.UP, PI)]:
				_plat(t * Transform3D(b, Vector3(e, 18.45, -2.0)).translated_local(Vector3(0, 0, 0.14)), Vector2(3.6, 0.5))
				_tulis(t * Transform3D(b, Vector3(e, 18.47, -2.0)).translated_local(Vector3(0, 0, 0.20)), q["nama"], 0.32, putih, 300.0)
		var b2 := Basis(Vector3.UP, PI)
		_plat(t * Transform3D(b2, Vector3(0, 3.12, -11.92)), Vector2(3.0, 0.5))
		_tulis(t * Transform3D(b2, Vector3(0, 3.14, -11.98)), q["nama"], 0.32, putih, 300.0)
		_tulis(t * Transform3D(b2, Vector3(1.6, 1.10, -12.981)), "SELECT\nDESTINATION\n\nE", 0.055, Color(0.45, 0.9, 1.0), 25.0)
	pj.free()
	for v in ([-15.0, 15.0] if l.id == "sx" else [-6.0, 6.0]):    # layar keberangkatan gantung, dua muka
		for e in [0.0, PI]:
			var d := Basis(Vector3.UP, e) if l.id == "sx" else Basis(Vector3.UP, PI * 0.5 + e)
			var c := Vector3(4.0, 15.45, v) if l.id == "sx" else Vector3(v, 18.49, -5.0)
			var a := _tulis(t * Transform3D(d, c).translated_local(Vector3(-1.12, 0.10, 0.086)), "", 0.15, Color(1.0, 0.68, 0.2), 70.0)
			a.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			var b := _tulis(t * Transform3D(d, c).translated_local(Vector3(-1.12, -0.12, 0.086)), "", 0.11, Color(0.75, 0.9, 1.0), 70.0)
			b.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			q["layar"].append([a, b])


func _plat(t: Transform3D, u: Vector2) -> void:
	var m := BoxMesh.new()
	m.size = Vector3(u.x, u.y, 0.05)
	var b := StandardMaterial3D.new()
	b.albedo_color = Color(0.012, 0.065, 0.085)
	b.emission_enabled = true
	b.emission = Color(0.006, 0.05, 0.065)
	b.roughness = 0.35
	_simpul(m, b, t.translated_local(Vector3(0, 0, -0.03)), 0.0, 500.0)
	var g := BoxMesh.new()
	g.size = Vector3(u.x, 0.05, 0.056)
	var c := StandardMaterial3D.new()
	c.albedo_color = Color(0.03, 0.36, 0.38)
	c.emission_enabled = true
	c.emission = Color(0.02, 0.30, 0.32)
	_simpul(g, c, t.translated_local(Vector3(0, -u.y * 0.5 + 0.03, -0.028)), 0.0, 500.0)


# ---------- kendaraan ----------
static func cermin_z(m: Mesh) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	for i in range(v.size()):
		v[i].z = -v[i].z
		n[i].z = -n[i].z
	for i in range(0, ix.size(), 3):
		var q := ix[i]
		ix[i] = ix[i + 1]
		ix[i + 1] = q
	var r := []
	r.resize(Mesh.ARRAY_MAX)
	r[Mesh.ARRAY_VERTEX] = v
	r[Mesh.ARRAY_NORMAL] = n
	r[Mesh.ARRAY_INDEX] = ix
	r[Mesh.ARRAY_COLOR] = a[Mesh.ARRAY_COLOR]
	r[Mesh.ARRAY_TEX_UV] = a[Mesh.ARRAY_TEX_UV]
	var b := ArrayMesh.new()
	b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, r)
	return b


func _kereta() -> void:
	var a := AngkutanAset.mesh("kereta")
	var tg := AngkutanAset.mesh("kereta_tengah")
	var b := {}
	for q in ["badan", "jauh", "kaca", "kaca_jauh"]:
		b[q] = cermin_z(a[q])
	for q in ["pintu_a", "pintu_b", "pintu_a_kaca", "pintu_b_kaca"]:
		b[q] = a[q]
		tg[q] = a[q]
	AngkutanAset._simpan["kereta_balik"] = b
	for q in [["kereta_balik", -26.0], ["kereta_tengah", 0.0], ["kereta", 26.0]]:
		var n := AngkutanAset.new()
		add_child(n)
		n.set_meta("z", q[1])
		n.pasang(q[0], peta.derau, [-6.0, 6.0], 0.82, 1.487, [], 110.0)
		sx.kirim.append(n)
	var gt: AngkutanAset = sx.kirim[1]                      # pintu kaca antargerbong, membuka sendiri saat penumpang mendekat
	for z: float in [-12.42, 12.42]:
		for sg: float in [-1.0, 1.0]:
			var d := gt._simpul(a["pintu_a" if sg < 0.0 else "pintu_b"], gt.bahan, gt)
			gt._simpul(a["pintu_a_kaca" if sg < 0.0 else "pintu_b_kaca"], gt.kaca, d).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			d.visibility_range_end = 90.0
			_antar.append([d, z, sg, 0.0])
	_pintu_antar(0.0)
	var ku := AngkutanAset.mesh("kursi_kereta")              # 48 kursi putar, 16 per gerbong
	for i in range(3):
		for l in range(2):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = ku[["kursi", "kursi_jauh"][l]]
			mm.instance_count = 16
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.material_override = sx.kirim[i].bahan
			n.visibility_range_begin = [0.0, 22.0][l]
			n.visibility_range_end = [22.0, 110.0][l]
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			sx.kirim[i].add_child(n)
			_kursi.append([mm, i])
	_putar_kursi(1.0)
	for x in [4.4, -4.4]:
		var n := AngkutanAset.new()
		add_child(n)
		n.set_meta("z", x)
		n.pasang("kapsul", peta.derau, [0.0], 0.78, 1.60, [], 110.0)
		lk.kirim.append(n)
	_hang = Node3D.new()
	lk.kirim[1].add_child(_hang)
	_hang.position = Vector3(-0.9, 2.2, 0.8)
	var tali := CylinderMesh.new()
	tali.top_radius = 0.004
	tali.bottom_radius = 0.004
	tali.height = 0.42
	var bola := SphereMesh.new()
	bola.radius = 0.07
	bola.height = 0.14
	for q in [[tali, -0.21, Color(0.8, 0.8, 0.8)], [bola, -0.45, Color(0.75, 0.12, 0.05)]]:
		var n := MeshInstance3D.new()
		n.mesh = q[0]
		var m := StandardMaterial3D.new()
		m.albedo_color = q[2]
		n.material_override = m
		n.position.y = q[1]
		n.visibility_range_end = 40.0
		_hang.add_child(n)


## Letak kursi ke-k di gerbong i (kerangka gerbong): gerbong ujung lebih pendek di sisi moncongnya.
static func _letak_kursi(i: int, k: int) -> Vector3:
	var z: float = [-11.4, -9.6, -7.6, -4.6, 4.6, 7.6, 9.6, 11.4][k >> 1]
	if (i == 2 and z > 11.0) or (i == 0 and z < -11.0):
		z = signf(z) * 11.2
	return Vector3(-0.82 if k & 1 == 0 else 0.82, 0.31, z)


## u 1 = semua kursi menghadap +za, 0 = menghadap -za; di antaranya sedang berputar (penumpangnya ikut).
func _putar_kursi(u: float) -> void:
	_putar = u
	for q in _kursi:
		for k in range(16):
			var e := smoothstep(0.0, 1.0, clampf(u * 1.5 - 0.5 * float((k >> 1) % 4) / 3.0, 0.0, 1.0))
			q[0].set_instance_transform(k, Transform3D(Basis(Vector3.UP, PI * (1.0 - e)), _letak_kursi(q[1], k)))
	for q in _duduk_kereta:
		var e := smoothstep(0.0, 1.0, clampf(u * 1.5 - 0.5 * float((q[1] >> 1) % 4) / 3.0, 0.0, 1.0))
		q[0].basis = Basis(Vector3.UP, PI * (1.0 - e))


## Penumpang duduk di kereta dan kapsul, serta penunggu di peron.
func _orang() -> void:
	var rn := RandomNumberGenerator.new()
	rn.seed = 4242
	var daftar: Array = Tokoh.muat()["tokoh"]
	var pilih := []
	for i in range(daftar.size()):
		if not daftar[i]["nama"] in ["budi", "lili", "sari", "amina", "marta", "bagas"]:
			pilih.append(i)
	var taruh := func(induk: Node3D, t: Transform3D, klip: int) -> void:
		var i: int = pilih[rn.randi() % pilih.size()]
		var s := 1.7 / 1.7
		for l in range(3):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = Tokoh.jaring(i, l)
			for sf in range(mm.mesh.get_surface_count()):
				(mm.mesh.surface_get_material(sf) as ShaderMaterial).set_shader_parameter("derau", peta.derau)
			mm.instance_count = 1
			mm.set_instance_transform(0, Transform3D(Basis().scaled(Vector3.ONE * s), Vector3.ZERO))
			mm.set_instance_custom_data(0, Color(klip + 16 * rn.randi_range(0, 255), rn.randf(), 0.0, 0.0))
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.transform = t
			n.visibility_range_begin = [0.0, 9.0, 26.0][l]
			n.visibility_range_end = [9.0, 26.0, 90.0][l]
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			induk.add_child(n)
			n.set_meta("fase", rn.randf())
			n.set_meta("laju", rn.randf_range(0.10, 0.15))
			n.set_meta("ambang", rn.randf())
			_penumpang.append(n)
	var kursi := []
	for c in range(3):
		for k in range(16):
			if absf(_letak_kursi(c, k).z) > 5.0:               # empat kursi dekat pintu tengah untuk pemain
				kursi.append([c, k])
	for n in range(18):
		var q: Array = kursi.pop_at(rn.randi() % kursi.size())
		var dari := _penumpang.size()
		taruh.call(sx.kirim[q[0]], Transform3D(Basis(), _letak_kursi(q[0], q[1])), 3)
		for i in range(dari, _penumpang.size()):
			_duduk_kereta.append([_penumpang[i], q[1]])
	_putar_kursi(1.0)
	for q in [[0, -2.4], [0, 0.8], [1, 2.4], [0, 2.4]]:
		taruh.call(lk.kirim[q[0]], Transform3D(Basis(Vector3.UP, -PI * 0.5), Vector3(0.30, 0.36, q[1])), 3)
	for l: Jalur in [sx, lk]:
		for q in l.st:
			var n := Node3D.new()
			n.transform = q["k"]
			add_child(n)
			if l.id == "sx":
				for z in [-36.0, -24.0, 12.0, 24.0]:
					taruh.call(n, Transform3D(Basis(Vector3.UP, -PI * 0.5), Vector3(5.92, 12.45, z + [-0.5, 0.0, 0.5][rn.randi() % 3])), 3)
				for i in range(5):
					taruh.call(n, Transform3D(Basis(Vector3.UP, -PI * 0.5 + rn.randf_range(-0.8, 0.8)), Vector3(rn.randf_range(2.9, 4.6), 12.45, rn.randf_range(-38.0, 26.0))), 1 if i % 3 else 2)
			else:
				for x in [-9.0, 3.0]:
					taruh.call(n, Transform3D(Basis(), Vector3(x + 0.3, 15.49, -6.92)), 3)
				for i in range(2):
					taruh.call(n, Transform3D(Basis(Vector3.UP, rn.randf_range(-0.6, 0.6)), Vector3(rn.randf_range(-9.0, 9.0), 15.49, rn.randf_range(-5.2, -3.4))), 1)


# ---------- simulasi ----------
static func lama(d: float, a: float, v: float) -> float:
	return d / v + v / a if d >= v * v / a else 2.0 * sqrt(d / a)


static func tiba_dalam(d: float, u: float, a: float, v: float) -> float:
	if d <= 0.05:
		return 0.0
	if d <= u * u / (2.0 * a) + 0.05:
		return u / a
	var da := (v * v - u * u) / (2.0 * a)
	if da + v * v / (2.0 * a) <= d:
		return (v - u) / a + (d - da - v * v / (2.0 * a)) / v + v / a
	var vp := sqrt((2.0 * a * d + u * u) / 2.0)
	return (vp - u) / a + vp / a


func busur(i: int) -> float:
	return fposmod(lk.z - lk.st[i]["s"] / Stasiun.R, TAU) * 985.0


func _tuju_lingkar(i: int, putaran := 0) -> void:
	var d := busur(i)
	if lk.u > 0.01 and d < lk.u * lk.u / (2.0 * lk.a) + 1.0:
		d += TAU * 985.0
	lk.antre = [i]
	lk.sisa = d + putaran * TAU * 985.0


func langkah_jalur(l: Jalur, dt: float) -> void:
	if l.jeda > 0.0 or l.tahan:
		if not l.tahan:
			l.jeda -= dt
		l.pintu = minf(1.0, l.pintu + dt / 1.4) if l.tahan or l.jeda > 1.6 else maxf(0.0, l.pintu - dt / 1.4)
		l.u = 0.0
		l.acc = 0.0
		return
	if l.pintu > 0.0:
		l.pintu = maxf(0.0, l.pintu - dt / 1.4)
		l.acc = 0.0
		return
	if l.antre.is_empty():
		if not l.sendiri:
			return
		if l.id == "lk":
			_tuju_lingkar((l.di + 1) % 2)
		else:
			var nx := l.di + l.arah_sendiri
			if nx < 0 or nx >= l.st.size():
				l.arah_sendiri = -l.arah_sendiri
				nx = l.di + l.arah_sendiri
			l.antre = [nx]
	var ad := l.sisa
	var sg := 1.0
	if l.id == "sx":
		var d: float = l.st[l.antre[0]]["za"] - l.z
		ad = absf(d)
		sg = signf(d) if d != 0.0 else l.arah
		if l.u > 0.01 and sg != l.arah:                    # dipanggil dari arah lain: rem dulu
			var u1 := l.u
			l.u = maxf(0.0, u1 - l.a * dt)
			l.z += l.arah * (u1 + l.u) * 0.5 * dt
			l.acc = -l.a
			return
		l.arah = sg
	var u0 := l.u
	var u := sqrt(2.0 * l.a * maxf(ad, 0.0)) if ad <= u0 * u0 / (2.0 * l.a) + 0.05 else minf(l.vmax, u0 + l.a * dt)
	var g := (u0 + u) * 0.5 * dt
	if g >= ad or ad < 0.03:
		l.di = l.antre.pop_front()
		l.z = l.st[l.di]["za"] if l.id == "sx" else l.st[l.di]["s"] / Stasiun.R
		l.u = 0.0
		l.acc = 0.0
		l.sisa = 0.0
		l.jeda = l.diam_tengah if not l.antre.is_empty() else l.diam
		l.lonceng = true
		return
	if l.id == "sx":
		l.z += sg * g
	else:
		l.z = fposmod(l.z - g / 985.0, TAU)
		l.sisa -= g
	l.acc = (u - u0) / dt
	l.u = u


func siap_di(l: Jalur, i: int) -> bool:
	return l.u == 0.0 and l.di == i and l.antre.is_empty() and l.pintu >= 1.0


func panggil(l: Jalur, i: int) -> void:
	l.sendiri = false
	if l.u == 0.0 and l.di == i and l.antre.is_empty():
		l.jeda = maxf(l.jeda, 2.0)
		return
	if l.id == "lk":
		_tuju_lingkar(i)
	else:
		l.antre = [i]
	l.jeda = minf(l.jeda, 3.0)


func tiba_panggil(l: Jalur, i: int) -> float:
	var d: float = busur(i) if l.id == "lk" else absf(l.st[i]["za"] - l.z)
	if l.id == "lk" and l.u > 0.01 and d < l.u * l.u / (2.0 * l.a) + 1.0:
		d += TAU * 985.0
	return (l.jeda + 1.4 if l.jeda > 0.0 else 0.0) + tiba_dalam(d, l.u, l.a, l.vmax)


## [sisa meter, sisa detik]
func sisa(l: Jalur) -> Array:
	var d := l.sisa
	var e := 0.0
	if l.id == "sx":
		d = absf(l.st[l.antre[0]]["za"] - l.z) if not l.antre.is_empty() else 0.0
	if not l.antre.is_empty():
		e = tiba_dalam(d, l.u, l.a, l.vmax)
	if l.id == "sx":
		for k in range(1, l.antre.size()):
			var x := absf(l.st[l.antre[k]]["za"] - l.st[l.antre[k - 1]]["za"])
			d += x
			e += l.diam_tengah + 1.4 + lama(x, l.a, l.vmax)
	return [d, e + maxf(0.0, l.jeda)]


## Pilihan di layar tujuan: [tulisan, ke, rute, putaran, ragam, nama].
func pilihan(l: Jalur, i: int) -> Array:
	var r: Array = []
	if l.id == "lk":
		var o := 1 - i
		var w := func(d: float) -> String: return _durasi(lama(d, l.a, l.vmax) + 6.0)
		var c := TAU * 985.0
		return [["Wisata nol-g, 1 putaran, kembali ke sini, sekitar %s" % w.call(c), i, [i], 1, "w1", "Wisata nol-g 1 putaran"],
				["Pindah sisi ke %s, sekitar %s" % [l.st[o]["nama"], w.call(fposmod((l.st[i]["s"] - l.st[o]["s"]) / Stasiun.R, TAU) * 985.0)], o, [o], 0, "pindah", "Pindah sisi"],
				["Wisata nol-g, 2 putaran, sekitar %s" % w.call(2.0 * c), i, [i], 2, "w2", "Wisata nol-g 2 putaran"],
				["Horizon: ikut miring (ubah ke tetap, untuk yang mudah pusing)" if ikut_miring else "Horizon: tetap (ubah ke ikut miring)", -1, [], 0, "horizon", ""]]
	for k in range(l.st.size()):
		if k == i:
			continue
		var d := absf(l.st[k]["za"] - l.st[i]["za"])
		r.append([d, ["%s, ekspres tanpa henti, sekitar %s" % [l.st[k]["nama"], _durasi(lama(d, l.a, l.vmax) + 6.0)], k, [k], 0, "ekspres", "Ekspres"]])
		if absi(k - i) == 2:
			var t := lama(absf(l.st[1]["za"] - l.st[i]["za"]), l.a, l.vmax) + lama(absf(l.st[k]["za"] - l.st[1]["za"]), l.a, l.vmax) + l.diam_tengah + 9.0
			r.append([d - 1.0, ["%s, lambat, berhenti di %s, sekitar %s" % [l.st[k]["nama"], l.st[1]["nama"], _durasi(t)], k, [1, k], 0, "lambat", "Lambat"]])
	r.sort_custom(func(x, y): return x[0] > y[0])
	return r.map(func(x): return x[1])


static func _durasi_papan(d: float) -> String:              # di layar peron, selalu Inggris
	return "%d sec" % roundi(d) if d < 90.0 else "%.1f min" % (d / 60.0)


static func _durasi(d: float) -> String:
	return "%d detik" % roundi(d) if d < 90.0 else ("%.1f menit" % (d / 60.0)).replace(".", ",")


# ---------- tiap bingkai ----------
func perbarui(dt: float) -> void:
	cepat = 5.0 if j != null and not melayang and Input.is_physical_key_pressed(KEY_SHIFT) and pemain.arah_tombol() == Vector3.ZERO else 1.0
	var h := dt * cepat
	_t_waktu += dt
	while h > 0.0:
		var x := minf(h, 1.0 / 60.0)
		h -= x
		langkah_jalur(sx, x)
		langkah_jalur(lk, x)
		if j:
			_langkah_fase(x)
	var hd := _hadap_kursi()
	if _putar != hd:
		_putar_kursi(move_toward(_putar, hd, dt * cepat / 3.0))
	_tata(dt)


## Arah kursi: mengikuti tujuan berikutnya, dan hanya berganti saat kereta berhenti.
func _hadap_kursi() -> float:
	if sx.u > 0.01:
		return roundf(_putar)
	var a := 0.0
	if not sx.antre.is_empty():
		a = signf(sx.st[sx.antre[0]]["za"] - sx.z)
	elif sx.sendiri:
		a = sx.arah_sendiri if sx.di + sx.arah_sendiri >= 0 and sx.di + sx.arah_sendiri < sx.st.size() else -sx.arah_sendiri
	return roundf(_putar) if a == 0.0 else (1.0 if a > 0.0 else 0.0)


func letak(l: Jalur, n: Node3D) -> Transform3D:
	var z: float = n.get_meta("z")
	if l.id == "sx":
		return Stasiun.di(S0, l.z + z, 12.15)
	return Stasiun.di(l.z * Stasiun.R, 7994.0, 15.15).translated_local(Vector3(z, 0, 0)) * Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3.ZERO)


func _tata(dt := 0.0) -> void:
	if j == sx or (not _antar.is_empty() and _antar[0][3] + _antar[2][3] > 0.0):
		_pintu_antar(dt)
	for l: Jalur in [sx, lk]:
		for n: AngkutanAset in l.kirim:
			n.transform = letak(l, n)
			if n.get_meta("p", -1.0) != l.pintu:
				n.set_meta("p", l.pintu)
				n.buka(smoothstep(0.0, 1.0, l.pintu))
			n.bahan.set_shader_parameter("arah", l.arah if l.id == "sx" else -1.0)
			n.bahan.set_shader_parameter("rem", 1.0 if l.acc < -0.2 else 0.0)
		for i in range(l.st.size()):
			var q: Dictionary = l.st[i]
			var dkt: bool = absf(l.z - q["za"]) < 45.0 if l.id == "sx" else (busur(i) < 60.0 or TAU * 985.0 - busur(i) < 20.0)
			var b := smoothstep(0.0, 1.0, l.pintu) if dkt and l.u == 0.0 else 0.0
			if q.get("b", -1.0) != b:
				q["b"] = b
				for p in q["pintu"]:
					p[0].transform = p[1].translated_local(p[2] * b)
			q["warna"].albedo_color = Color(1.6, 0.55, 0.04) if dkt else Color(0.08, 1.5, 0.30)
			q["lift"].transform = (q["k"] as Transform3D).translated_local(l.lift + Vector3(0, maxf(q["y"], 0.05), 0))      # lantai kabin selalu di atas tanah
			if _t_waktu > q.get("tl", -1.0):
				q["tl"] = _t_waktu + 0.5
				var e := tiba_panggil(l, i) if l.antre.is_empty() or l.antre.has(i) or not l.sendiri else -1.0
				var di_sini := dkt and l.u == 0.0
				var ke_ := ""
				if l.id == "sx":
					var a: int = l.antre[-1] if not l.antre.is_empty() else (l.di + (l.arah_sendiri if l.di + l.arah_sendiri >= 0 and l.di + l.arah_sendiri < 3 else -l.arah_sendiri))
					ke_ = l.st[a]["nama"] if a != i else ("Skyway Tengah" if i != 1 else "Skyway B")
				else:
					ke_ = l.st[1 - i]["nama"]
				for w in q["layar"]:
					w[0].text = Nama.t(ke_)
					w[1].text = "Doors open" if di_sini and l.pintu > 0.5 else ("Departing" if di_sini else ("Arrives in %s" % _durasi_papan(e) if e >= 0.0 else "En route"))
		l.bahan_pandu.set_shader_parameter("letak", l.z if l.id == "sx" else l.z * 985.0)
		l.bahan_pandu.set_shader_parameter("laju", l.u)
		l.bahan_pandu.set_shader_parameter("waktu", _t_waktu)
	sx.bahan_pandu.set_shader_parameter("arah", sx.arah)
	var gg := berat_kapsul() * G                             # gantungan: bandul yang ikut berat terasa
	var f := Vector2(lk.acc, gg).length()
	var ingin := atan2(-lk.acc, gg) if f > 0.4 else _hx + sin(_t_waktu * 0.37) * 0.02
	_hv += ((ingin - _hx) * (4.0 if f > 0.4 else 0.2) - _hv * (1.5 if f > 0.4 else 0.05)) * dt
	_hx += _hv * dt
	_hang.rotation = Vector3(-_hx, 0.0, 0.0 if f > 0.4 else sin(_t_waktu * 0.23) * 1.2)
	var am := Orang.ramai(GameState.jam(), 2)
	for n: MultiMeshInstance3D in _penumpang:
		n.visible = n.get_meta("ambang") < am
		if n.visible and n.is_inside_tree() and _t_waktu - n.get_meta("tk", -9.0) > 1.0:
			n.set_meta("tk", _t_waktu)
			var c := n.multimesh.get_instance_custom_data(0)
			c.g = fmod(n.get_meta("fase") + _t_waktu * n.get_meta("laju"), 1.0)
			c.b = n.get_meta("laju")
			n.multimesh.set_instance_custom_data(0, c)


func berat_kapsul() -> float:
	var w := Stasiun.OMEGA * 985.0 - lk.u
	return w * w / (Stasiun.R - 15.15 - 1.2) / G


# ---------- perjalanan pemain ----------
func dekat_layar() -> Array:
	if j or pemain.kendaraan:
		return []
	var k := Stasiun.koord(pemain.global_position)
	if k.z > 4.0:
		return []
	for l: Jalur in [sx, lk]:
		for i in range(l.st.size()):
			var c := kaki(l, i)
			if Vector2(Stasiun.bungkus(k.x - c.x), k.y - c.y).length() < 3.2:
				return [l, i]
	return []


func kaki(l: Jalur, i: int) -> Vector2:
	return Vector2(l.st[i]["s"] + l.kaki.x, l.st[i]["za"] + l.kaki.z)


func mulai(l: Jalur, i: int, o: Array) -> void:
	j = l
	dari = i
	ke = o[1]
	ragam = o[4]
	nama_ragam = o[5]
	set_meta("o", o)
	fase = "naik"
	_t = 0.0
	nol_t = 0.0
	geser = Vector2.ZERO
	berdiri = false
	duduk = false
	melayang = false
	kamera_ke = 0
	miring = 0.0
	pandang = l.hadap
	angguk = 0.0
	l.st[i]["y"] = 0.0
	pemain.mulai_kendara(self, 0.32)
	langkah(0.0)


func _langkah_fase(dt: float) -> void:
	_t += dt
	match fase:
		"naik", "turun":
			var i := dari if fase == "naik" else ke
			var k := minf(1.0, _t / T_LIFT)
			var e := k * k * (3.0 - 2.0 * k)
			j.st[i]["y"] = (e if fase == "naik" else 1.0 - e) * j.naik_lift
			if k >= 1.0:
				if fase == "naik":
					fase = "tunggu"
					_t = 0.0
					panggil(j, dari)
					geser = Vector2.ZERO
				else:
					j.st[i]["y"] = 0.0
					var c := kaki(j, i)
					var a := pandang
					_bersih()
					pemain.selesai_kendara(c.x, c.y, a, 0.0)
		"tunggu":
			if siap_di(j, dari):
				fase = "siap"
				j.tahan = true
		"jalan":
			if j.id == "lk":
				if berat_kapsul() < 0.02:
					nol_t += dt
					if nol_t > 3.0 and not get_meta("nol", false):
						set_meta("nol", true)
						pesan.emit("Nol-g. Di 351 km/jam melawan putaran, kapsul diam terhadap bintang. Tidak ada lantai yang mendorong ke atas, jadi berat hilang.")
				if melayang:
					_melayang(dt)
				if berdiri and berat_kapsul() < 0.3:
					berdiri = false
					pesan.emit("Berat hampir nol: kembali ke kursi, sabuk terpasang.")
			if j.antre.is_empty() and j.di == ke and j.u == 0.0 and j.pintu >= 1.0:
				fase = "tiba"
				j.tahan = true
				melayang = false
				if kamera_ke == 2:
					kamera_ke = 0
					angguk = _angguk0
				if j.id == "sx":
					set_meta("skyex", true)
					pesan.emit("Tiba di %s. Melaju sejajar sumbu putar tidak mengubah berat: gaya Coriolis nol karena arah gerak sejajar sumbu." % j.st[ke]["nama"])
				elif ragam == "pindah":
					set_meta("pindah", true)
					pesan.emit("Tiba di %s. Setengah putaran melawan arah putaran: berat turun ke 0,04 g di tengah jalan." % j.st[ke]["nama"])
				else:
					pesan.emit("Kembali di %s. Lama nol-g sekitar %s." % [j.st[ke]["nama"], _durasi(nol_t)])


func _bersih() -> void:
	if j:
		j.tahan = false
		j.sendiri = true
		for q in j.st:
			q["y"] = 0.0
	_kaca_dalam(0.0)
	j = null
	fase = ""
	melayang = false
	duduk = false
	berdiri = false
	kamera_ke = 0


## Terputus karena pindah tempat.
func batal() -> void:
	if j == null:
		return
	_bersih()
	pemain.kendaraan = null


func _pintu_antar(dt: float) -> void:
	var q: Vector3 = sx.kirim[1].global_transform.affine_inverse() * pemain.global_position if pemain and pemain.is_inside_tree() else Vector3.INF
	for d in _antar:
		var mau: bool = j == sx and pemain.kendaraan != null and absf(q.z - d[1]) < 2.3 and absf(q.x) < 1.2
		d[3] = move_toward(d[3], 1.0 if mau else 0.0, dt * (4.2 if mau else 2.1))
		var k: float = d[3] * d[3] * (3.0 - 2.0 * d[3]) * 0.74
		var b := Basis(Vector3.UP, -PI * 0.5)
		d[0].transform = Transform3D(b, Vector3(0, 0, d[1]) + b * Vector3(0, 0, (0.0 if d[2] > 0.0 else -0.82) + d[2] * k))


func _kaca_dalam(k: float) -> void:
	for n: AngkutanAset in (j.kirim if j else []):
		n.kaca.set_shader_parameter("dalam", k)


## [kunci, tulisan]
func aksi() -> Array:
	match fase:
		"naik":
			return ["", "Lift kaca naik ke peron %s" % j.st[dari]["nama"]]
		"turun":
			return ["", "Lift kaca turun di %s" % j.st[ke]["nama"]]
		"tunggu":
			if duduk:
				return ["rel_bangku", "Berdiri"]
			if not _bangku_dekat().is_empty():
				return ["rel_bangku", "Duduk"]
			return ["rel_batal", "Batal, turun lagi (%s tiba sekitar %s)" % ["kereta" if j.id == "sx" else "kapsul", _durasi(tiba_panggil(j, dari))]]
		"siap":
			return ["rel_naik", "Naik kereta ke %s" % j.st[ke]["nama"] if j.id == "sx" else "Naik kapsul (%s)" % nama_ragam]
		"tiba":
			return ["rel_turun", "Turun di %s" % j.st[ke]["nama"]]
		"jalan":
			if berdiri:
				return ["rel_duduk", "Duduk lagi di kursi"]
			if melayang:
				return ["rel_sabuk", "Kembali ke kursi dan kencangkan sabuk"]
			if bisa_melayang():
				return ["rel_lepas", "Lepas sabuk dan melayang di kabin"]
			return ["", "V kamera, tahan Shift = 5x, mouse menoleh"]
	return []


func _rem_dalam() -> float:
	return 0.0 if lk.antre.is_empty() or lk.u < 1.0 else maxf(0.0, (lk.sisa - lk.u * lk.u / (2.0 * lk.a)) / lk.u)


func bisa_melayang() -> bool:
	return j == lk and fase == "jalan" and not melayang and berat_kapsul() < 0.02 and _rem_dalam() > 6.0


func lakukan(kunci: String) -> void:
	match kunci:
		"rel_naik":
			var o: Array = get_meta("o")
			fase = "jalan"
			_t = 0.0
			kamera_ke = 0
			berdiri = false
			duduk = false
			j.tahan = false
			j.sendiri = false
			j.jeda = 2.5
			angguk = -0.05
			_kaca_dalam(1.0)
			if j.id == "sx":
				j.antre = o[2].duplicate()
				var a := signf(j.st[j.antre[0]]["za"] - j.z)
				a = 1.0 if a == 0.0 else a
				_kursi_z = -a * 4.6
				pandang = 0.0 if a > 0.0 else PI
			else:
				j.antre = [ke]
				j.sisa = (0.0 if ke == dari else busur(ke)) + o[3] * TAU * 985.0
				j.di = -1
				pandang = 0.0
				angguk = 0.05
		"rel_turun", "rel_batal":
			if kunci == "rel_batal":
				ke = dari
			_kaca_dalam(0.0)
			fase = "turun"
			_t = 0.0
			geser = Vector2.ZERO
			duduk = false
			berdiri = false
			kamera_ke = 0
			j.st[ke]["y"] = j.naik_lift
			j.tahan = false
			j.sendiri = true
			j.jeda = maxf(j.jeda, 6.0)
			pandang = j.hadap + PI
			angguk = 0.0
		"rel_duduk":
			berdiri = false
		"rel_lepas":
			melayang = true
			kembali = false
			berdiri = false
			kamera_ke = 0
			p_layang = Vector3(-5.2, 1.54, -0.2)
			v_layang = Vector3(0, 0.15, 0.05)
			set_meta("nolg_layang", true)
			pesan.emit("Sabuk terbuka. W A S D melayang menurut arah pandang, Spasi naik, C turun. Sabuk menarik kembali 5 detik sebelum rem.")
		"rel_sabuk":
			kembali = true
		"rel_bangku":
			if duduk:
				duduk = false
				geser.x -= 0.6 if j.id == "sx" else 0.0
				geser.y += 0.6 if j.id == "lk" else 0.0
			else:
				var b := _bangku_dekat()
				if not b.is_empty():
					geser = b[0]
					duduk = true


func _bangku_dekat() -> Array:
	var r := []
	var bd := 1.2
	for z in ([-36.0, -24.0, -12.0, 12.0, 24.0, 36.0] if j.id == "sx" else [-9.0, -3.0, 3.0, 9.0]):
		for e in [-0.55, 0.0, 0.55]:
			var g := Vector2(5.85 - j.peron.x, z + e - j.peron.z) if j.id == "sx" else Vector2(z + e * 0.9 - j.peron.x, -6.85 - j.peron.z)
			if geser.distance_to(g) < bd:
				bd = geser.distance_to(g)
				r = [g]
	return r


## Kerangka lantai tempat pemain berada, dan letak mata di dalamnya.
func _tempat() -> Array:
	var i := ke if fase == "turun" else dari
	if fase in ["naik", "turun"]:
		return [j.st[i]["k"], j.lift + Vector3(geser.x, j.st[i]["y"] + 1.7, geser.y)]
	if fase in ["tunggu", "siap"]:
		return [j.st[i]["k"], j.peron + Vector3(geser.x, 1.15 if duduk else 1.7, geser.y)]
	if j.id == "sx":
		var t := Stasiun.di(S0, j.z, 12.15)
		if kamera_ke == 2:
			return [t, Vector3(0.9, 1.45, 0)]
		if berdiri:
			return [t, Vector3(geser.x, 2.01, geser.y)]
		var a := -signf(_kursi_z)
		var k := clampf((0.05 - cos(pandang) * a) / 0.75, 0.0, 1.0)
		return [t, Vector3(-0.82 + 0.15 * k, 1.51 + 0.1 * k, _kursi_z + a * 0.32 * k)]
	var t2 := Stasiun.di(j.z * Stasiun.R, 7994.0, 15.15)
	if melayang:
		return [t2, p_layang]
	if berdiri:
		return [t2, Vector3(geser.x, 1.94, geser.y)]
	var k2 := clampf((0.05 - cos(pandang)) / 0.75, 0.0, 1.0)
	return [t2, Vector3(-5.2, 1.54 + 0.1 * k2, -0.2 + 0.3 * k2)]


func _boleh(g: Vector2) -> bool:
	if fase in ["naik", "turun"]:
		return absf(g.x) <= 0.85 and absf(g.y) <= 0.85
	if fase in ["tunggu", "siap"]:
		return j.batas.has_point(g)
	if j.id == "lk":
		return absf(g.x) <= 7.2 and absf(absf(g.x) - 4.4) <= 3.1 and g.y >= 0.35 and g.y <= 1.15 or absf(g.x) < 1.4 and absf(g.y) < 0.5
	if absf(g.y) > 39.6:
		return false
	if absf(g.y) > 37.3:
		return absf(g.x) <= 1.05
	if absf(g.x) <= 0.4:
		return true
	for c in [-26.0, 0.0, 26.0]:
		if absf(g.x) <= 1.15 and absf(g.y - c) <= 2.9:
			return true
	return false


func langkah(dt: float) -> void:
	if j == null:
		return
	var d: Vector3 = pemain.arah_tombol()
	if d != Vector3.ZERO and not melayang and kamera_ke == 0:
		var bisa := fase in ["naik", "turun", "tunggu", "siap"] or j.id == "sx" or berat_kapsul() > 0.3
		if bisa:
			if duduk:
				lakukan("rel_bangku")
			if fase in ["jalan", "tiba"] and not berdiri:
				berdiri = true
				geser = Vector2(0, _kursi_z) if j.id == "sx" else Vector2(-5.2, 0.55)
			var a := pandang
			var f := -d.z
			var sp := (4.2 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.4) * dt
			var g := Vector2(sin(a) * f - cos(a) * d.x, cos(a) * f + sin(a) * d.x) * sp
			if _boleh(geser + g):
				geser += g
			elif _boleh(geser + Vector2(g.x, 0)):
				geser.x += g.x
			elif _boleh(geser + Vector2(0, g.y)):
				geser.y += g.y
	var q := _tempat()
	var m: Vector3 = q[0] * q[1]
	var k := Stasiun.koord(m)
	pemain.velocity = Vector3.ZERO
	pemain.arah = pandang
	pemain.global_position = Stasiun.pos(k.x, k.y, maxf(k.z - 1.7, 0.0))
	pemain._tegakkan()
	var ingin := 0.0
	if fase == "jalan" and kamera_ke != 1 and not melayang and ikut_miring:
		if j.id == "lk":
			ingin = clampf(atan2(-j.acc, maxf(berat_kapsul() * G, 0.0)), -0.349, 0.349)
		else:
			ingin = 0.5 * clampf(atan2(j.acc * j.arah, G), -0.2094, 0.2094)
	miring += (ingin - miring) * minf(1.0, dt * 1.5)
	pemain.camera.global_transform = kamera()
	pemain.camera.fov = lerpf(pemain.camera.fov, Setelan.sudut(), 0.1)


func _melayang(dt: float) -> void:
	var kursi := Vector3(-5.2, 1.54, -0.2)
	if not kembali and _rem_dalam() < 5.0:
		kembali = true
		pesan.emit("Sabuk menarik kembali ke kursi sebelum rem.")
	if kembali:
		p_layang = p_layang.lerp(kursi, minf(1.0, dt * 2.5))
		v_layang = Vector3.ZERO
		if p_layang.distance_to(kursi) < 0.03:
			melayang = false
		return
	var d: Vector3 = pemain.arah_tombol()
	var cp := cos(angguk)
	var w := Vector3(sin(pandang) * cp, sin(angguk), cos(pandang) * cp) * -d.z + Vector3(-cos(pandang), 0, sin(pandang)) * d.x
	if Input.is_physical_key_pressed(KEY_SPACE):
		w.y += 1.0
	if Input.is_physical_key_pressed(KEY_C):
		w.y -= 1.0
	if w != Vector3.ZERO:
		v_layang += w.normalized() * 2.2 * dt
	v_layang *= exp(-0.6 * dt)
	p_layang += v_layang * dt
	var lo := Vector3(-7.8, 0.7, -1.05)
	var hi := Vector3(7.8, 2.05, 1.05)
	for i in range(3):
		if p_layang[i] < lo[i]:
			p_layang[i] = lo[i]
			v_layang[i] = absf(v_layang[i]) * 0.3
		elif p_layang[i] > hi[i]:
			p_layang[i] = hi[i]
			v_layang[i] = -absf(v_layang[i]) * 0.3


func kamera() -> Transform3D:
	var q := _tempat()
	var t: Transform3D = q[0]
	var b := t.basis
	if kamera_ke == 1 and fase in ["jalan", "tiba", "siap"]:
		angguk = clampf(angguk, -1.4, 0.02 if j.id == "lk" else 0.2)
		var c: Transform3D = Stasiun.di(S0, j.z, 13.65) if j.id == "sx" else Stasiun.di(j.z * Stasiun.R, 7994.0, 16.25)
		var a := c.basis * Basis(Vector3.UP, pandang) * Basis(Vector3.RIGHT, -angguk) * Basis(Vector3.UP, PI)
		return Transform3D(a, c.origin + a.z * (24.0 if j.id == "lk" else 40.0) + a.y * 2.5)
	b = b * (Basis(Vector3(0, 0, 1), -miring) if j.id == "lk" else Basis(Vector3(1, 0, 0), miring))
	return Transform3D(b * Basis(Vector3.UP, pandang) * Basis(Vector3.RIGHT, -angguk) * Basis(Vector3.UP, PI), t * q[1])


func fov() -> float:
	return Setelan.sudut()


func berat() -> float:
	if j == lk and fase in ["jalan", "tiba"]:
		return berat_kapsul()
	return Stasiun.OMEGA * Stasiun.OMEGA * (Stasiun.R - Stasiun.koord(pemain.global_position).z) / G


func tengok(dx: float, dy: float) -> void:
	pandang = wrapf(pandang + dx, -PI, PI)
	angguk = clampf(angguk + dy, -1.4, 1.4)


func tombol(k: int) -> void:
	if k == KEY_E:
		var a := aksi()
		if not a.is_empty() and a[0] != "":
			lakukan(a[0])
	elif k == KEY_V and fase in ["jalan", "tiba", "siap"] and not melayang:
		var n := 3 if j.id == "sx" and fase == "jalan" else 2
		var lama_ := kamera_ke
		kamera_ke = (kamera_ke + 1) % n
		if kamera_ke == 1:
			_angguk0 = angguk
			angguk = -0.26
		elif kamera_ke == 2:
			angguk = -1.4
		elif lama_:
			angguk = _angguk0
		pesan.emit(["Kamera: kursi", "Kamera: luar kendaraan", "Kamera: lantai kaca"][kamera_ke])


## Tulisan perjalanan untuk layar: [judul, angka besar, keterangan, bagian berat 0..1 atau -1].
func hud() -> Array:
	if j == null:
		return []
	var x := "   5x" if cepat > 1.0 else ""
	if fase in ["naik", "turun"]:
		return [j.nama, "", ("Lift kaca, %.1f m" % j.st[dari if fase == "naik" else ke]["y"]).replace(".", ",") + x, -1.0]
	if fase in ["tunggu", "siap"]:
		return [j.nama, "", "Pintu terbuka" if fase == "siap" else "%s tiba sekitar %s%s" % ["Kereta" if j.id == "sx" else "Kapsul", _durasi(tiba_panggil(j, dari)), x], -1.0]
	var r := sisa(j)
	var jr: String = "%d m" % int(r[0]) if r[0] < 1000.0 else ("%.1f km" % (r[0] / 1000.0)).replace(".", ",")
	if j.id == "sx":
		return ["%s, %s ke %s" % [j.nama, nama_ragam.to_lower(), j.st[ke]["nama"]], "%d km/jam" % roundi(j.u * 3.6), "sisa %s, tiba sekitar %s%s" % [jr, _durasi(r[1]), x], -1.0]
	return ["%s, %s" % [j.nama, nama_ragam.to_lower()], ("%.2f g" % berat_kapsul()).replace(".", ","), "%d km/jam, sisa %s, tiba sekitar %s%s" % [roundi(j.u * 3.6), jr, _durasi(r[1]), x], clampf(berat_kapsul(), 0.0, 1.0)]


## Tempat yang diberi label di kaca kereta: [nama, letak].
func label_kaca() -> Array:
	if _isi.is_empty():
		for q in Trem.HALTE:
			_isi.append(["Halte %s" % q[1], Stasiun.pos(0.0, q[0], 3.0)])
		for q in peta.h["spots"]:
			if q["k"] in ["lake", "cooper", "baseball"]:
				_isi.append([{"lake": "Danau", "cooper": "Rumah Cooper", "baseball": "Lapangan baseball"}[q["k"]], Stasiun.pos(q["s"], q["za"], 2.0)])
		_isi.append(["Menara lift", Stasiun.pos(Hub.S, Hub.ZA, 20.0)])
		for q in sx.st:
			_isi.append([q["nama"], Stasiun.pos(S0, q["za"], 14.0)])
	return _isi if j == sx and fase in ["jalan", "tiba"] and kamera_ke == 0 else []
