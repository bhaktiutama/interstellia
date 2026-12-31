class_name LapanganMain
extends Node3D
## Lapangan baseball yang hidup: pertandingan siang hari, lampu stadion malam hari, dan dua layang-layang (versi web 19600, 7508, 18518).
## Kisi lapangan: u = searah +s dari home plate, v = searah +za.

const RUMAH := Vector2(4389.9, 1625.0)                    # home plate (s, za); diisi ulang dari peta di pasang()
const LEMPAR := 18.44
const B2 := 27.43 / 1.41421356
const BASIS := [Vector2(0, 0), Vector2(B2, B2), Vector2(2 * B2, 0), Vector2(B2, -B2)]
const TIANG := [Vector2(-16, 26), Vector2(-16, -26), Vector2(46, 64), Vector2(46, -64), Vector2(100, 44), Vector2(100, -44)]

var peta: Peta
var pemain
var orang: Orang
var suara: Suara
var h0 := RUMAH
var skor := [[0, 1, 2, 0, 1, -1, -1, -1, -1], [1, 0, 2, 1, 0, -1, -1, -1, -1]]     # tamu, tuan rumah per babak; -1 belum dimainkan (awal sama dengan papan versi web)
var babak := 4
var giliran := 1                                           # 0 tamu memukul, 1 tuan rumah
var strike := 0
var mati_ := 0                                             # out di setengah babak ini
var _papan := []
var _t := 0.0
var _tj := 0.0
var _kead := "siap"
var _org: Array = []                                       # kamus: u, v, hu, hv, hd, pose, laju, fase, tokoh, benih, naik
var _luar: Array = []
var _pelari: Array = []
var _pelempar := {}
var _pemukul := {}
var _kejar = null
var _sas := Vector2.ZERO
var _lama := 0.0
var _puncak := 0.0
var _dari := Vector3.ZERO
var _bola: MeshInstance3D
var _lampu: Array = []
var _kepala: StandardMaterial3D
var _layang: Array = []
var _rn := RandomNumberGenerator.new()


func pasang(p: Peta, pl, o: Orang) -> void:
	peta = p
	pemain = pl
	orang = o
	_rn.seed = 2718
	for q in p.h["spots"]:
		if q["k"] == "baseball":
			h0 = Vector2(float(q["s"]) + 7.0, float(q["za"]))      # titik SPOTS berdiri 7 m di belakang home plate
	_susun_orang()
	_pasang_papan()
	_bola = MeshInstance3D.new()
	var sp := SphereMesh.new()
	sp.radius = 0.055
	sp.height = 0.11
	_bola.mesh = sp
	var bh := StandardMaterial3D.new()
	bh.albedo_color = Color(0.93, 0.92, 0.88)
	_bola.material_override = bh
	_bola.visible = false
	add_child(_bola)
	_kepala = StandardMaterial3D.new()
	_kepala.albedo_color = Color(0.5, 0.5, 0.48)
	_kepala.emission_enabled = true
	_kepala.emission = Color(1.0, 0.95, 0.86)
	_kepala.emission_energy_multiplier = 0.0
	for q: Vector2 in TIANG:                                # kisi 4 x 2 lampu di muka tiap kepala tiang
		var arah := atan2(40.0 - q.x, -q.y)
		var t := _di(q.x, q.y, 22.2, arah)
		var n := MultiMeshInstance3D.new()
		n.multimesh = MultiMesh.new()
		n.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		var c := CylinderMesh.new()
		c.top_radius = 0.27
		c.bottom_radius = 0.20
		c.height = 0.12
		c.radial_segments = 16
		n.multimesh.mesh = c
		n.multimesh.instance_count = 8
		for i in range(8):
			n.multimesh.set_instance_transform(i, t * Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3((i % 4 - 1.5) * 0.74, (i / 4 - 0.5) * 0.74, 0.25)))
		n.material_override = _kepala
		n.visibility_range_end = 1400.0
		add_child(n)
		var l := SpotLight3D.new()
		l.light_color = Color(1.0, 0.96, 0.89)
		l.spot_range = 95.0
		l.spot_angle = 38.0
		l.spot_attenuation = 0.6
		l.light_energy = 0.0
		l.shadow_enabled = false
		l.global_transform = Transform3D.IDENTITY
		add_child(l)
		var a := t.origin
		var tj := _di(36.0 + (q.x - 36.0) * 0.25, q.y * 0.25, 0.0, 0.0).origin
		l.transform = Transform3D(Basis.looking_at(tj - a, Stasiun.atas(a)), a)
		_lampu.append(l)
	for q in [[Vector2(140, -40), Color(0.72, 0.09, 0.05)], [Vector2(-220, 90), Color(0.04, 0.16, 0.62)]]:
		_buat_layang(q[0], q[1])


func _di(u: float, v: float, t: float, hd: float) -> Transform3D:
	return Stasiun.di(h0.x + u, h0.y + v, peta.tinggi(h0.x + u, h0.y + v) + t, hd)


func _buat(u: float, v: float, tim: int, pose: int, hd := 0.0, naik := 0.0) -> Dictionary:
	return {"u": u, "v": v, "hu": u, "hv": v, "hd": hd, "pose": pose, "laju": 0.0, "fase": _rn.randf(), "tokoh": _rn.randi() % 14, "benih": tim * 4 + _rn.randi() % 4, "naik": naik}


## Pemain dan wasit: orang bercelana panjang saja, warna bajunya seragam tim (0 tuan rumah, 1 tamu, 2 wasit).
func _pemain(u: float, v: float, tim: int, pose: int, hd := 0.0) -> Dictionary:
	var f := _buat(u, v, tim, pose, hd)
	f["tokoh"] = 1 if tim == 2 else [1, 2, 13, 8][f["tokoh"] % 4]
	f["benih"] = 256 + tim
	return f


func _susun_orang() -> void:
	_pelempar = _pemain(LEMPAR, 0, 0, 1, -PI / 2)
	_pemukul = _pemain(0.3, -1.1, 1, 1, PI / 2)
	_org = [_pelempar, _pemain(-1.0, 0, 0, 1, PI / 2), _pemain(-2.2, 0, 2, 1, PI / 2)]
	for q in [Vector2(22, 17), Vector2(32, 9), Vector2(32, -9), Vector2(22, -17), Vector2(68, -38), Vector2(82, 0), Vector2(68, 38)]:
		var f := _pemain(q.x, q.y, 0, 1, -PI / 2)
		_luar.append(f)
		_org.append(f)
	for sg in [-1.0, 1.0]:                                  # bangku cadangan dan penonton di tribun
		var d := Vector2(0.70710678, sg * 0.70710678)
		var nn := Vector2(-0.70710678, sg * 0.70710678)
		var hd := atan2(-nn.x, -nn.y)
		for k in range(4):
			var p := d * (10.5 + k * 2.2) + nn * 8.8
			_org.append(_pemain(p.x, p.y, 0 if sg > 0 else 1, 2, hd))
		for k in range(9):
			var st := _rn.randi() % 5
			var p := d * (22.0 + _rn.randf() * 12.0) + nn * (12.0 + st * 0.75)
			_org.append(_buat(p.x, p.y, 2 + _rn.randi() % 2, 2, hd, 0.45 * st))


func _ke(f: Dictionary, tuju: Vector2, v: float, dt: float) -> bool:
	var d := tuju - Vector2(f["u"], f["v"])
	var l := d.length()
	if l < 0.1:
		f["pose"] = 1
		f["laju"] = 0.0
		return true
	var k := minf(1.0, v * dt / l)
	f["u"] += d.x * k
	f["v"] += d.y * k
	f["hd"] = atan2(d.x, d.y)
	f["pose"] = 0
	f["laju"] = v
	f["fase"] = fmod(f["fase"] + v * dt / 1.25, 1.0)
	return false


static func _lk(a: Vector3, b: Vector3, k: float, busur: float) -> Vector3:
	return a.lerp(b, k) + Vector3(0, 0, busur * 4.0 * k * (1.0 - k))


func perbarui(dt: float, hujan: float, malam: float) -> void:
	_t += dt
	var j: float = GameState.jam()
	var k := Stasiun.koord(pemain.global_position)
	var d := Vector2(Stasiun.bungkus(k.x - h0.x - 40.0), k.y - h0.y).length()
	var nyala := malam > 0.3 and d < 900.0
	_kepala.emission_energy_multiplier = 0.4 + 9.0 * malam
	for l: SpotLight3D in _lampu:
		l.visible = nyala
		l.light_energy = 7.0 * malam
	_gerak_layang(j > 7.5 and j < 18.0 and hujan < 0.3 and d < 1200.0)
	var main_ := j > 9.0 and j < 17.5 and hujan < 0.3 and d < 450.0 and k.z < 300.0
	_bola.visible = false
	if not main_:
		if not orang.tamu.is_empty():
			orang.tamu = []
		return
	_main(minf(dt, 0.1))
	var a := []
	for f in _org + _pelari + [_pemukul]:
		a.append([fposmod(h0.x + f["u"], Stasiun.KEL), h0.y + f["v"], f["hd"], f["pose"], f["laju"], f["fase"], f["tokoh"], f["benih"], f["naik"]])
	orang.tamu = a


func _main(dt: float) -> void:
	_tj += dt
	var b := Vector3.INF
	match _kead:
		"siap":
			if _tj > 3.0:
				_kead = "lempar"
				_tj = 0.0
		"lempar":
			var k := minf(1.0, _tj / 0.55)
			b = _lk(Vector3(LEMPAR - 0.5, 0.3, 1.9), Vector3(-0.6, 0, 0.8), k, 0.3)
			if k >= 1.0:
				_tj = 0.0
				if _rn.randf() < 0.3:
					_pukul()
				else:
					_kead = "balik"
					strike += 1
					if strike >= 3:
						_out()
		"balik":
			var k := minf(1.0, _tj / 1.1)
			b = _lk(Vector3(-0.6, 0, 1.2), Vector3(LEMPAR - 0.5, 0.3, 1.7), k, 1.5)
			if k >= 1.0:
				_kead = "siap"
				_tj = 0.0
		"pukul":
			var k := minf(1.0, _tj / _lama)
			b = _lk(Vector3(0.8, 0, 1.0), Vector3(_sas.x, _sas.y, 1.2), k, _puncak)
			var tiba := _ke(_kejar, _sas - Vector2(1, 0), 6.5, dt)
			if k >= 1.0 and tiba:
				_kead = "lempar_balik"
				_tj = 0.0
				_dari = Vector3(_kejar["u"], _kejar["v"], 1.8)
		"lempar_balik":
			var jr := Vector2(_dari.x - LEMPAR, _dari.y).length()
			var k := minf(1.0, _tj / (0.6 + jr / 30.0))
			b = _lk(_dari, Vector3(LEMPAR, 0, 1.4), k, jr * 0.08)
			if k >= 1.0:
				_kead = "pulang"
				_tj = 0.0
		"pulang":
			if _ke(_kejar, Vector2(_kejar["hu"], _kejar["hv"]), 2.2, dt) and _tj > 2.0:
				_kejar = null
				_kead = "siap"
				_tj = 0.0
	for r in _pelari:
		if r["basis"] < r["ke"]:
			if _ke(r, BASIS[(r["basis"] + 1) % 4] + Vector2(0.6, 0), 7.0, dt):
				r["basis"] += 1
		else:
			r["hd"] = atan2(LEMPAR - r["u"], -r["v"])
	for r in _pelari:
		if r["basis"] >= 4:
			skor[giliran][babak] += 1
			_tulis_skor()
	_pelari = _pelari.filter(func(r): return r["basis"] < 4)
	if _pelari.size() > 3:
		_pelari.pop_front()
	for f in _luar:
		if not is_same(f, _kejar) and _ke(f, Vector2(f["hu"], f["hv"]), 2.2, dt):
			f["hd"] = atan2(-f["u"], -f["v"])
	if b != Vector3.INF:
		_bola.visible = true
		_bola.position = Stasiun.pos(h0.x + b.x, h0.y + b.y, peta.tinggi(h0.x + b.x, h0.y + b.y) + b.z)


func _out() -> void:
	strike = 0
	mati_ += 1
	if mati_ >= 3:                                         # ganti sisi; sesudah 9 babak pertandingan baru
		mati_ = 0
		_pelari.clear()
		giliran = 1 - giliran
		if giliran == 0:
			babak += 1
			if babak > 8:
				babak = 0
				skor = [[-1, -1, -1, -1, -1, -1, -1, -1, -1], [-1, -1, -1, -1, -1, -1, -1, -1, -1]]
		skor[giliran][babak] = 0
	_tulis_skor()


## Papan skor hidup: tulisan di atas papan versi web, dengan jumlah strike dan out.
func _pasang_papan() -> void:
	var n: MeshInstance3D = peta.get_node_or_null("Dasar/d_t12_5_1")
	if n == null:
		return
	var a := n.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var P := {}
	for i in range(v.size()):
		P[Vector2i(uv[i].round())] = v[i]
	if P.size() < 4:
		return
	var up := Stasiun.atas(P[Vector2i(0, 0)])
	var atas0 := 0 if (P[Vector2i(0, 0)] - P[Vector2i(0, 1)]).dot(up) > 0.0 else 1     # baris UV yang berada di sisi atas
	var o: Vector3 = P[Vector2i(0, atas0)]
	var X: Vector3 = P[Vector2i(1, atas0)] - o
	var Y: Vector3 = o - P[Vector2i(0, 1 - atas0)]
	var z := X.cross(Y).normalized()
	var B := Basis(X.normalized(), Y.normalized(), z)
	var alas := MeshInstance3D.new()
	var bx := BoxMesh.new()
	bx.size = Vector3(X.length() + 0.24, Y.length() + 0.24, 0.12)
	alas.mesh = bx
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.030, 0.075, 0.042).linear_to_srgb()
	m.roughness = 0.62
	alas.material_override = m
	alas.transform = Transform3D(B, o + X * 0.5 - Y * 0.5 - z * 0.03)
	add_child(alas)
	n.visible = false
	var tulis := func(x: float, y: float, teks: String, t: float, w: Color, tengah := true) -> Label3D:
		var l := Label3D.new()
		l.text = Nama.t(teks).to_upper()
		l.font_size = 72
		l.pixel_size = t * Y.length() / 72.0
		l.outline_size = 0
		l.modulate = w
		l.shaded = false
		l.double_sided = false
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if tengah else HORIZONTAL_ALIGNMENT_LEFT
		l.transform = Transform3D(B, o + X * x - Y * y + z * 0.04)
		l.visibility_range_end = 260.0
		add_child(l)
		return l
	var putih := Color(0.92, 0.93, 0.88)
	tulis.call(0.5, 0.17, "Copper Corn Station", 0.17, putih)
	tulis.call(0.045, 0.50, "GUEST", 0.13, putih, false)
	tulis.call(0.045, 0.70, "HOME", 0.13, putih, false)
	tulis.call(0.93, 0.33, "R", 0.13, Color(1.0, 0.8, 0.3))
	for i in range(9):
		tulis.call(0.30 + i * 0.062, 0.33, str(i + 1), 0.12, Color(0.65, 0.72, 0.66))
	for t in range(2):
		var b := []
		for i in range(10):
			b.append(tulis.call(0.30 + i * 0.062 if i < 9 else 0.93, 0.50 + t * 0.20, "", 0.14, putih if i < 9 else Color(1.0, 0.8, 0.3)))
		_papan.append(b)
	_papan.append(tulis.call(0.5, 0.89, "", 0.11, Color(1.0, 0.62, 0.2)))
	_tulis_skor()


func _tulis_skor() -> void:
	if _papan.size() < 3:
		return
	for t in range(2):
		var n := 0
		for i in range(9):
			_papan[t][i].text = "" if skor[t][i] < 0 else str(skor[t][i])
			n += maxi(skor[t][i], 0)
		_papan[t][9].text = str(n)
	_papan[2].text = "STRIKE %d     OUT %d     INNING %d" % [strike, mati_, babak + 1]


func _pukul() -> void:
	strike = 0
	if _rn.randf() < 0.35:                                 # ditangkap
		_out()
	var a := (_rn.randf() * 2.0 - 1.0) * 0.7
	var jr := 40.0 + _rn.randf() * 45.0
	_sas = Vector2(cos(a), sin(a)) * jr
	_lama = 2.4 + jr / 60.0
	_puncak = 10.0 + _rn.randf() * 16.0
	_kead = "pukul"
	if suara:
		suara.bunyi("bola", Stasiun.pos(h0.x, h0.y, peta.tinggi(h0.x, h0.y) + 1.0), 4.0, 1.7)
	var bd := 1e9
	for f in _luar:
		var q := Vector2(f["u"], f["v"]).distance_to(_sas)
		if q < bd:
			bd = q
			_kejar = f
	for r in _pelari:
		r["ke"] = mini(4, r["basis"] + 1)
	_tulis_skor()
	_pemukul["basis"] = 0
	_pemukul["ke"] = 1
	_pelari.append(_pemukul)
	_pemukul = _pemain(0.3, -1.1, 1, 1, PI / 2)


# ---------- layang-layang ----------
func _buat_layang(q: Vector2, w: Color) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var K := [Vector3(0, 0.6, 0), Vector3(-0.45, 0, 0.05), Vector3(0, -0.8, 0), Vector3(0.45, 0, 0.05), Vector3(0, 0, 0)]
	for t in [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]:
		for i in t:
			st.set_color(w.srgb_to_linear() if t[0] % 2 == 0 else Color(0.85, 0.82, 0.72))
			st.add_vertex(K[i])
	for i in range(7):                                      # ekor pita
		for v in [Vector3(-0.05, -0.8 - i * 0.28, 0), Vector3(0.05, -0.8 - i * 0.28, 0), Vector3(0.09 * (1 if i % 2 else -1), -1.02 - i * 0.28, 0.03)]:
			st.set_color(w.srgb_to_linear())
			st.add_vertex(v)
	st.generate_normals()
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.backlight_enabled = true
	m.backlight = Color(0.5, 0.5, 0.5)
	n.material_override = m
	add_child(n)
	var tl := MeshInstance3D.new()
	tl.mesh = ImmediateMesh.new()
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.albedo_color = Color(0.75, 0.75, 0.75, 0.55)
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tl.material_override = mt
	add_child(tl)
	_layang.append({"q": h0 + q, "n": n, "tali": tl, "f": _rn.randf() * 10.0})


func _gerak_layang(ada: bool) -> void:
	for x in _layang:
		x["n"].visible = ada
		x["tali"].visible = ada
		if not ada:
			continue
		var q: Vector2 = x["q"]
		var f: float = x["f"]
		var s := q.x + 17.6 + sin(_t * 0.4 + f) * 2.5
		var z := q.y + 13.2 + cos(_t * 0.33 + f) * 2.5
		var g := peta.tinggi(q.x, q.y)
		var h := g + 27.5 + sin(_t * 0.7 + f) * 1.5
		var t := Stasiun.di(s, z, h, 0.93) * Transform3D(Basis(Vector3.BACK, sin(_t * 1.3 + f) * 0.3) * Basis(Vector3.RIGHT, 0.5), Vector3.ZERO)
		x["n"].transform = t.scaled_local(Vector3.ONE * 1.6)
		var im: ImmediateMesh = x["tali"].mesh
		var a := Stasiun.pos(q.x, q.y, g + 1.3)
		var up := Stasiun.atas(a)
		im.clear_surfaces()
		im.surface_begin(Mesh.PRIMITIVE_LINE_STRIP)
		for i in range(13):                                  # tali melengkung oleh beratnya
			var u := i / 12.0
			im.surface_add_vertex(a.lerp(t.origin, u) - up * 2.6 * 4.0 * u * (1.0 - u) * 0.4)
		im.surface_end()
