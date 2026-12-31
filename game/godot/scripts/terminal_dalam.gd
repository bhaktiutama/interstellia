class_name TerminalDalam
extends Node3D
## Bagian dalam terminal spaceport dari Blender (assets/industri/Terminal_dalam.glb) di letak yang sama dengan versi web (copper6.md 2.7).
## Atap, kaca, papan arah, kursi, dan kotak tabrakan tetap dari peta; yang polos di bawah atap dibuang lewat buang().

const S0 := 110.0
const Z0 := 196.0
const W := 120.0
const D := 64.0
const JAUH := 420.0
const DEKAT_PLAFON := 28.0
## Kursi untuk aksi_stasiun.gd: baris transform 16 angka per bangku, sama dengan set peta.
static var kursi := PackedFloat32Array()
const PLAFON := Vector3(0.62, 0.57, 0.49)                  # cahaya rata dari lampu plafon

var papan: Array = []                                      # [Label3D kiri.. per baris]
var jam_lbl: Label3D
var _bahan: ShaderMaterial
var _t := 9.0


static func dalam(k: Vector3) -> bool:
	var x := Stasiun.bungkus(k.x - S0) * (1.0 - k.z / 1000.0)
	return absf(x) < 60.6 and absf(k.y - Z0) < 32.65 and k.z < 10.7 and k.z > -0.2


## Buang bagian dalam yang polos dari geometri peta. Atap (di atas 10,7 m) tetap.
static func buang(m: ArrayMesh, kaca := false) -> ArrayMesh:
	if m.get_surface_count() == 0:
		return m
	var bb := m.get_aabb()
	if not bb.intersects(AABB(Stasiun.pos(S0, Z0) - Vector3(70, 70, 40), Vector3(140, 140, 80))):
		return m
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var baru := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var pusat := (v[ix[i]] + v[ix[i + 1]] + v[ix[i + 2]]) / 3.0
		var k := Stasiun.koord(pusat)
		if dalam(k) or (kaca and absf(Stasiun.bungkus(k.x - S0)) < 61.0 and absf(k.y - Z0) < 32.6 and k.z < 11.5):
			var t0 := Stasiun.koord(v[ix[i]]).z
			var t1 := Stasiun.koord(v[ix[i + 1]]).z
			var t2 := Stasiun.koord(v[ix[i + 2]]).z
			if maxf(t0, maxf(t1, t2)) > 0.045:              # plaza di bawah lantai tetap
				continue
		baru.append_array([ix[i], ix[i + 1], ix[i + 2]])
	if baru.size() == ix.size():
		return m
	a[Mesh.ARRAY_INDEX] = baru
	var b := ArrayMesh.new()
	if baru.size() > 0:
		b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		b.surface_set_material(0, m.surface_get_material(0))
	return b


func pasang(p: Peta) -> void:
	_bahan = PerabotKota.bahan(p.derau, 0.0)
	_bahan.set_shader_parameter("aus_cat", 0.0)
	_bahan.set_shader_parameter("langit2", PLAFON)
	_bahan.set_shader_parameter("nyala_siang", 1.9)
	_bahan.set_shader_parameter("nyala_tetap", true)
	var g: Node = load("res://assets/industri/Terminal_dalam.glb").instantiate()
	var L := {}
	var tambah := func(nm: String, x: float, z: float, yaw := 0.0, sk := 1.0) -> void:
		if not L.has(nm):
			L[nm] = []
		L[nm].append(Stasiun.di(S0 + x, Z0 + z, -0.055, yaw) * Transform3D(Basis.from_scale(Vector3(sk, 1, 1)), Vector3.ZERO))
	for i in range(30):                                     # petak plafon 20 x 16 m; dari 42 m diganti bidang rata _plafon_jauh()
		for j in range(16):
			tambah.call("%s@%d_%d" % ["plafon" if i % 2 == 0 else "plafon_polos", i / 5, j / 4], -58.0 + i * 4.0, -30.0 + j * 4.0)
	for x in range(-60, 61, 20):
		for z in [-32.0, 32.0]:
			if x != 0:
				tambah.call("kolom", x - signf(x) * (0.9 if absi(x) == 60 else 0.0), z - signf(z) * 0.9)
	for z in [-16.0, 0.0, 16.0]:
		for x in [-60.0, 60.0]:
			if not (x < 0.0 and z == 0.0):
				tambah.call("kolom", x - signf(x) * 0.9, z)
	for x in [-30.0, 0.0, 30.0]:
		tambah.call("kolom", x, 0.0)
	for i in range(25):                                     # tiang kaca keempat dinding; bukaan pintu bebas
		var x := -60.0 + i * 5.0
		tambah.call("tiang_kaca", x, -31.95)
		if absf(x) > 6.0:
			tambah.call("tiang_kaca", x, 31.95, PI)
		if i < 24:
			var c := x + 2.5
			if absf(c) > 3.0:
				tambah.call("balok_kaca", c, -31.95)
			if absf(c) > 7.6:
				tambah.call("balok_kaca", c, 31.95, PI)
	for sg in [-1.0, 1.0]:                                  # sisa dinding di kiri kanan pintu selatan dan barat
		tambah.call("balok_kaca", sg * 8.25, 31.95, PI, 0.7)
		tambah.call("balok_kaca", -59.95, sg * 7.5, PI * 0.5)
	for i in range(1, 13):
		var z := -32.0 + i * 5.0
		tambah.call("tiang_kaca", 59.95, z, -PI * 0.5)
		if absf(z) > 5.0:
			tambah.call("tiang_kaca", -59.95, z, PI * 0.5)
		if i < 12:
			tambah.call("balok_kaca", 59.95, z + 2.5, PI * 0.5)
			if absf(z + 2.5) > 10.0:
				tambah.call("balok_kaca", -59.95, z + 2.5, PI * 0.5)
	for z in range(-24, -11, 3):
		var x := -40.0
		while x <= 40.0:
			if absf(x) > 4.0:
				tambah.call("kursi", x, float(z))
			x += 2.1
	for x in [-36.0, -18.0, 18.0, 36.0]:
		tambah.call("konter", x, 14.0)
		tambah.call("dinding", x, 16.2)
	tambah.call("gerbang", 0.0, -31.7)
	tambah.call("papan", 0.0, 4.0)
	for sg in [-1.0, 1.0]:
		tambah.call("kusen", sg * 6.25, 32.0)
		tambah.call("kusen", -60.0, sg * 5.25, PI * 0.5)
	for i in range(13):
		tambah.call("ambang", -6.0 + i, 32.0)
	for i in range(11):
		tambah.call("ambang", -60.0, -5.0 + i, PI * 0.5)
	for q in [[-8.6, 25.0], [-10.0, 25.0], [8.6, 25.0], [10.0, 25.0], [-51.0, 8.6], [-51.0, 10.0]]:   # kios lapor mandiri dekat pintu
		tambah.call("kios", q[0], q[1], PI if q[0] > -40.0 else -PI * 0.5)
	for q in [[-14.0, 28.6], [14.0, 28.6], [-26.0, 28.6], [26.0, 28.6], [-26.0, 3.2], [26.0, 3.2], [-48.0, -8.0], [50.0, 10.0], [50.0, -8.0]]:
		tambah.call("bak_tanaman", q[0], q[1])
	for q in [[-43.5, -26.5], [43.5, -26.5], [-22.0, 3.4], [22.0, 3.4], [20.0, 28.8]]:
		tambah.call("sampah", q[0], q[1])
	var jala := {}
	for nm: String in L:
		var petak: PackedStringArray = nm.split("@")
		var mi: MeshInstance3D = g.find_child("SM_" + petak[0], true, false)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		if not jala.has(petak[0]):
			jala[petak[0]] = PerabotKota.mesh_custom(mi.mesh)
		mm.mesh = jala[petak[0]]
		mm.instance_count = L[nm].size()
		var o := Stasiun.pos(S0, Z0)
		if petak.size() > 1:
			o = Stasiun.pos(S0 - 50.0 + int(petak[1].get_slice("_", 0)) * 20.0, Z0 - 24.0 + int(petak[1].get_slice("_", 1)) * 16.0, 10.4)
		for i in range(L[nm].size()):
			var t: Transform3D = L[nm][i]
			t.origin -= o
			mm.set_instance_transform(i, t)
		var n := MultiMeshInstance3D.new()
		n.name = nm
		n.multimesh = mm
		n.material_override = _bahan
		n.position = o
		n.visibility_range_end = DEKAT_PLAFON if petak.size() > 1 else JAUH if nm in ["kolom", "dinding", "gerbang", "kusen", "ambang", "balok_kaca", "tiang_kaca", "papan"] else 170.0
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nm in ["kolom", "kusen", "ambang", "gerbang", "dinding", "konter", "papan"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
	g.free()
	kursi.clear()
	for t: Transform3D in L["kursi"]:
		var b := t.basis * Basis(Vector3.UP, PI)          # model menghadap -z, aksi duduk memakai +z
		kursi.append_array([b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z, 1.0, 1.0, 1.0, 1.0])
	_lantai(p)
	_kaca(p)
	_plafon_jauh()
	_jauh()
	_papan()
	_papan_arah(p)


func _lantai(p: Peta) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var o := Stasiun.pos(S0, Z0)
	for i in range(30):
		for j in range(4):
			var q := []
			for e in [[0, 0], [1, 0], [1, 1], [0, 1]]:
				q.append([-60.0 + (i + e[0]) * 4.0, -32.0 + (j + e[1]) * 16.0])
			for e in [0, 1, 2, 0, 2, 3]:
				var x: float = q[e][0]
				var z: float = q[e][1]
				var w := Stasiun.pos(S0 + x, Z0 + z, 0.045)
				st.set_normal(Stasiun.atas(w))
				st.set_uv(Vector2(x, z))
				st.add_vertex(w - o)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/teraso.gdshader")
	m.set_shader_parameter("derau", p.derau)
	m.set_shader_parameter("langit2", PLAFON)
	var n := MeshInstance3D.new()
	n.name = "Lantai"
	n.mesh = st.commit()
	n.material_override = m
	n.position = o
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)


## Dinding kaca per panel 5 m; bukaan pintu selatan (12 m) dan barat (10 m) bebas, di atas ambang tetap berkaca seperti versi web.
func _kaca(p: Peta) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var o := Stasiun.pos(S0, Z0)
	var no := [0]
	var panel := func(x0: float, z0: float, x1: float, z1: float, nr: Vector3) -> void:
		if absf(x1 - x0) + absf(z1 - z0) < 0.05:
			return
		no[0] += 1
		for q in [[0.05, 3.77], [3.84, 7.37], [7.43, 10.75]]:
			var t := [Vector3(x0, q[0], z0), Vector3(x1, q[0], z1), Vector3(x1, q[1], z1), Vector3(x0, q[1], z0)]
			var uv := [Vector2(0, q[0] / 10.8), Vector2(1, q[0] / 10.8), Vector2(1, q[1] / 10.8), Vector2(0, q[1] / 10.8)]
			for e in [0, 1, 2, 0, 2, 3]:
				var b := Stasiun.basis(S0 + t[e].x, 0.0)
				st.set_normal(b * nr)
				st.set_uv(uv[e])
				st.set_uv2(Vector2(no[0], q[0]))
				st.add_vertex(Stasiun.pos(S0 + t[e].x, Z0 + t[e].z, t[e].y) - o)
	for i in range(24):
		var a := -60.0 + i * 5.0
		var b := a + 5.0
		panel.call(a, -32.0, b, -32.0, Vector3(0, 0, 1))
		if a < -6.0:
			panel.call(a, 32.0, minf(b, -6.0), 32.0, Vector3(0, 0, 1))
		if b > 6.0:
			panel.call(maxf(a, 6.0), 32.0, b, 32.0, Vector3(0, 0, 1))
	for i in range(13):
		var a := -32.0 + i * 5.0
		var b := minf(a + 5.0, 32.0)
		panel.call(60.0, a, 60.0, b, Vector3(1, 0, 0))
		if a < -5.0:
			panel.call(-60.0, a, -60.0, minf(b, -5.0), Vector3(1, 0, 0))
		if b > 5.0:
			panel.call(-60.0, maxf(a, 5.0), -60.0, b, Vector3(1, 0, 0))
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/kaca_gedung.gdshader")
	m.set_shader_parameter("derau", p.derau)
	var n := MeshInstance3D.new()
	n.name = "Kaca"
	n.mesh = st.commit()
	n.material_override = m
	n.position = o
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)


## Dari jauh: tiang kaca sebagai balok polos.
func _jauh() -> void:
	var b := BoxMesh.new()
	b.size = Vector3(0.22, 10.8, 0.3)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.30, 0.31, 0.33)
	b.material = m
	var t := []
	for i in range(13):
		for z in [-32.0, 32.0]:
			if not (z > 0.0 and i == 6):
				t.append(Stasiun.di(S0 - 60.0 + i * 10.0, Z0 + z, 5.4))
	for z in [-16.0, 16.0]:
		for x in [-60.0, 60.0]:
			t.append(Stasiun.di(S0 + x, Z0 + z, 5.4))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = b
	mm.instance_count = t.size()
	var o := Stasiun.pos(S0, Z0)
	for i in range(t.size()):
		mm.set_instance_transform(i, Transform3D(t[i].basis, t[i].origin - o))
	var n := MultiMeshInstance3D.new()
	n.name = "Jauh"
	n.multimesh = mm
	n.position = o
	n.visibility_range_begin = JAUH
	add_child(n)


## Papan arah dari peta (d_t36 sampai d_t43) terbaca dari satu muka, dengan rumah papan di belakangnya.
func _papan_arah(p: Peta) -> void:
	var geser := {41: Vector3(0, 0, 0.075), 42: Vector3(0, 0, -0.075), 43: Vector3(-0.075, 0, 0)}
	for i in range(36, 44):
		var n: MeshInstance3D = p.get_node_or_null("Dasar/d_t%d_0_0" % i)
		if n == null:
			continue
		var m: ShaderMaterial = n.mesh.surface_get_material(0).duplicate()
		m.set_shader_parameter("satu_muka", true)
		n.material_override = m
		if geser.has(i):
			n.position = Stasiun.basis(S0 + (-46.0 if i == 43 else 0.0), 0.0) * (geser[i] as Vector3)
	var b := StandardMaterial3D.new()
	b.albedo_color = Color(0.045, 0.05, 0.055)
	b.metallic = 0.3
	b.roughness = 0.45
	var t35: MeshInstance3D = p.get_node_or_null("Dasar/d_t35_0_0")
	if t35:
		var m: ShaderMaterial = t35.mesh.surface_get_material(0).duplicate()
		m.set_shader_parameter("satu_muka", true)
		t35.material_override = m
	for i in range(7):                                      # rumah papan nama gedung, mengikuti lengkung
		var k := MeshInstance3D.new()
		var x := BoxMesh.new()
		x.size = Vector3(26.3 / 7.0 + 0.01, 3.34, 0.14)
		x.material = b
		k.mesh = x
		k.transform = Stasiun.di(S0 + (i - 3) * 26.3 / 7.0, Z0 + 32.215, 9.1)
		k.visibility_range_end = 600.0
		add_child(k)
	for q in [[0.0, 4.65, 32.0, Vector3(6.16, 1.04, 0.56), 0.0], [-60.0, 4.65, 0.0, Vector3(6.16, 1.04, 0.56), PI * 0.5], [0.0, 5.0, -31.33, Vector3(7.16, 1.74, 0.12), 0.0],
			[0.0, 5.3, 22.0, Vector3(8.14, 1.02, 0.12), 0.0], [-46.0, 5.3, 0.0, Vector3(8.14, 1.02, 0.12), PI * 0.5]]:
		var k := MeshInstance3D.new()
		var x := BoxMesh.new()
		x.size = q[3]
		x.material = b
		k.mesh = x
		k.transform = Stasiun.di(S0 + q[0], Z0 + q[2], q[1], q[4])
		k.visibility_range_end = 300.0
		add_child(k)


func _plafon_jauh() -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/plafon_jauh.gdshader")
	m.set_shader_parameter("langit2", PLAFON)
	for i in range(6):
		for j in range(4):
			var x0 := -60.0 + i * 20.0
			var z0 := -32.0 + j * 16.0
			var o := Stasiun.pos(S0 + x0 + 10.0, Z0 + z0 + 8.0, 10.4)
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for u in range(5):
				for e in [[0, 0], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1]]:
					var x: float = x0 + (u + e[0]) * 4.0
					var z: float = z0 + e[1] * 16.0
					var w := Stasiun.pos(S0 + x, Z0 + z, 10.27)
					st.set_normal(-Stasiun.atas(w))
					st.set_uv(Vector2(x, z))
					st.add_vertex(w - o)
			var n := MeshInstance3D.new()
			n.mesh = st.commit()
			n.material_override = m
			n.position = o
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.visibility_range_begin = DEKAT_PLAFON
			n.visibility_range_end = JAUH
			add_child(n)


func _tulis(x: float, y: float, z: float, teks: String, tinggi: float, w: Color, rata := HORIZONTAL_ALIGNMENT_LEFT, yaw := 0.0) -> Label3D:
	var l := Label3D.new()
	l.text = Nama.t(teks)
	l.font_size = 72
	l.pixel_size = tinggi / 72.0
	l.outline_size = 0
	l.modulate = w
	l.shaded = false
	l.double_sided = false
	l.horizontal_alignment = rata
	l.transform = Stasiun.di(S0 + x, Z0 + z, y, yaw)
	l.visibility_range_end = 150.0
	add_child(l)
	return l


func _papan() -> void:
	var no := 0
	for x in [36.0, 18.0, -18.0, -36.0]:                    # nomor konter, terbaca dari sisi ruang tunggu
		for i in [2.0, 0.0, -2.0]:
			no += 1
			var l := _tulis(x + i, 2.825, 14.0 + 0.402, "LAPOR  %02d" % no, 0.20, Color(0.93, 0.97, 0.97), HORIZONTAL_ALIGNMENT_CENTER, PI)
			l.visibility_range_end = 70.0
	var z := 4.205
	_tulis(-5.05, 8.12, z, "KEBERANGKATAN · DEPARTURES", 0.34, Color(0.95, 0.72, 0.26))
	jam_lbl = _tulis(5.05, 8.12, z, "", 0.34, Color(0.62, 0.68, 0.72), HORIZONTAL_ALIGNMENT_RIGHT)
	for i in range(5):
		var y := 7.45 - i * 0.56
		var b := []
		for q in [[-5.05, 0.0], [-3.35, 0.0], [1.45, 0.0], [2.35, 0.0]]:
			b.append(_tulis(q[0], y, z, "", 0.30, Color(0.92, 0.95, 0.96)))
		papan.append(b)


func perbarui(dt: float, baris: Array, dekat: bool) -> void:
	_t += dt
	if not dekat or _t < 0.5:
		return
	_t = 0.0
	var j: float = GameState.jam()
	jam_lbl.text = "%02d:%02d" % [int(j), int(fmod(j, 1.0) * 60.0)]
	for i in range(mini(5, baris.size())):
		for q in range(4):
			papan[i][q].text = Nama.t(str(baris[i][q]))
		var s: String = baris[i][3]
		papan[i][3].modulate = Color(0.49, 0.88, 0.49) if s.begins_with("NAIK") or s.begins_with("SIAP") else Color(0.95, 0.76, 0.3) if s.begins_with("BERANGKAT") or s.begins_with("TIBA") or s.begins_with("TERBANG") else Color(0.60, 0.64, 0.68)
