class_name MesinLadang
extends Node3D
## Mesin panen, traktor bajak, dan traktor semprot di ladang (versi web copper7.md 2.3): letaknya fungsi waktu, jadi tidak perlu disimpan.
## Beda dari web: di ujung petak mesin berputar balik pelan (bukan seketika), dan di luar jam kerja ia parkir di tepi ladang (bukan lenyap).

const MAKS := 10
const JAUH := 900.0
const LAJUR := 8.0
const BELOK := PI * LAJUR * 0.5
const RODA := {"SM_roda_besar": [0.86, [Vector3(1.55, 0.86, 1.10), Vector3(-1.55, 0.86, 1.10)]], "SM_roda_kecil": [0.60, [Vector3(1.20, 0.60, -2.35), Vector3(-1.20, 0.60, -2.35)]],
		"SM_traktor_belakang": [0.92, [Vector3(0.98, 0.92, -0.98), Vector3(-0.98, 0.92, -0.98)]], "SM_traktor_depan": [0.62, [Vector3(0.88, 0.62, 1.72), Vector3(-0.88, 0.62, 1.72)]]}

var peta: Peta
var pemain
var suara: Suara
var tumbuhan: Tumbuhan
var _petak: Array = []
var _m: Array = []                                         # {q petak, jenis, n simpul, roda, gulung, debu, dd}
var _mesh := {}
var _bh: ShaderMaterial
var _t := 0.0
var beku := false                                         # untuk foto: mesin berhenti di tempat
var _pilih := 0.0
var _debu_bh: StandardMaterial3D


func pasang(p: Peta, pl) -> void:
	peta = p
	pemain = pl
	_petak = JSON.parse_string(FileAccess.get_file_as_string("res://data/petak.json"))
	var g: Node3D = load("res://assets/ladang/Mesin.glb").instantiate()
	for n in g.get_children():
		_mesh[String(n.name)] = PerabotKota.mesh_custom((n as MeshInstance3D).mesh)
	g.free()
	_bh = PerabotKota.bahan(peta.derau, 0.0)
	_debu_bh = StandardMaterial3D.new()
	_debu_bh.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_debu_bh.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_debu_bh.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	_debu_bh.vertex_color_use_as_albedo = true
	_debu_bh.proximity_fade_enabled = true
	_debu_bh.proximity_fade_distance = 1.2
	_debu_bh.albedo_texture = _asap()


static func _asap() -> ImageTexture:
	var im := Image.create(96, 96, true, Image.FORMAT_RGBA8)
	var d := FastNoiseLite.new()
	d.seed = 4
	d.frequency = 0.045
	for y in range(96):
		for x in range(96):
			var r := Vector2(x - 47.5, y - 47.5).length() / 48.0
			im.set_pixel(x, y, Color(1, 1, 1, clampf((1.0 - smoothstep(0.15, 0.98, r + d.get_noise_2d(x, y) * 0.35)) * (0.55 + 0.45 * d.get_noise_2d(x + 300, y)), 0, 1)))
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


static func jenis(q: Array, siklus: float) -> String:
	var kode := int(q[4])
	var fase := float(q[5]) / 255.0
	if kode == 128:
		return "bajak"
	if kode == 176 and fase < 0.3:
		return "semprot"
	if kode == 160:
		var ph := fposmod(siklus + fase, 1.0)
		if ph >= 0.72 and ph < 0.82:
			return "panen"
	return ""


## Letak mesin di petak q pada jarak tempuh dd: (s, za, arah, maju 1 atau mundur -1).
static func letak(q: Array, dd: float) -> Array:
	var W := float(q[1]) - float(q[0]) - 12.0
	var nl := maxi(1, int(floor((float(q[3]) - float(q[2]) - 8.0) / LAJUR)))
	var cyc := W + BELOK
	var tot := cyc * nl - BELOK
	dd = fmod(dd, 2.0 * tot)
	var balik := dd > tot
	var x := 2.0 * tot - dd if balik else dd
	var l := mini(nl - 1, int(floor(x / cyc)))
	var u := x - l * cyc
	var dr := -1.0 if l % 2 == 1 else 1.0
	var zl := float(q[2]) + 4.0 + LAJUR * l
	var r := []
	if u < W:
		r = [float(q[0]) + 6.0 + u if dr > 0.0 else float(q[1]) - 6.0 - u, zl, dr * PI * 0.5]
	else:
		var a := (u - W) / BELOK * PI
		r = [(float(q[1]) - 6.0 if dr > 0.0 else float(q[0]) + 6.0) + dr * 4.0 * sin(a), zl + 4.0 - 4.0 * cos(a), dr * (PI * 0.5 - a)]
	if balik:
		r[2] += PI
	var uj := minf(minf(x, tot - x), 5.0) / 5.0                  # berputar di tempat di kedua ujung lintasan
	if uj < 1.0:
		var awal := x < tot * 0.5
		var sebelum := balik == awal
		r[2] += (0.5 * PI * (1.0 - uj)) * (1.0 if sebelum else -1.0)
	return r


func _pilih_petak() -> void:
	var k := Stasiun.koord(pemain.global_position)
	var sk := fposmod((15.0 + GameState.station_hours) / 96.0, 1.0)
	var calon := []
	for i in range(_petak.size()):
		var q: Array = _petak[i]
		var d := Vector2(Stasiun.bungkus((float(q[0]) + float(q[1])) * 0.5 - k.x), (float(q[2]) + float(q[3])) * 0.5 - k.y).length()
		if d < JAUH:
			var j := jenis(q, sk)
			if j != "" and not (absf(Stasiun.bungkus((float(q[0]) + float(q[1])) * 0.5 - 300.0)) < 260.0 and float(q[3]) > 7230.0 and float(q[2]) < 7380.0):   # halaman Rumah Cooper
				calon.append([d, i, j])
	calon.sort_custom(func(a, b): return a[0] < b[0])
	calon = calon.slice(0, MAKS)
	var ada := {}
	for c in calon:
		ada["%d%s" % [c[1], c[2]]] = c
	for m in _m.duplicate():
		if not ada.has(m["id"]):
			m["n"].queue_free()
			_m.erase(m)
		else:
			ada.erase(m["id"])
	for id in ada:
		_buat(id, _petak[ada[id][1]], ada[id][2])


func _bagian(nama: String, ke: Node3D, t := Vector3.ZERO) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = _mesh[nama]
	n.material_override = _bh
	n.position = t
	n.visibility_range_end = 950.0 if nama in ["SM_panen", "SM_traktor"] else 420.0
	ke.add_child(n)
	return n


func _buat(id: String, q: Array, j: String) -> void:
	var n := Node3D.new()
	add_child(n)
	var m := {"id": id, "q": q, "j": j, "n": n, "roda": [], "gulung": null, "benih": float(q[5]) / 255.0, "dd": 0.0, "tidur": true}
	_bagian("SM_panen" if j == "panen" else "SM_traktor", n)
	for r in (["SM_roda_besar", "SM_roda_kecil"] if j == "panen" else ["SM_traktor_belakang", "SM_traktor_depan"]):
		for p in RODA[r][1]:
			var w := _bagian(r, n, p)
			if p.x < 0.0:
				w.rotation.y = PI
			m["roda"].append([w, RODA[r][0], p.x < 0.0])
	if j == "panen":
		m["gulung"] = _bagian("SM_panen_gulung", n, Vector3(0, 1.16, 4.02))
	else:
		m["alat"] = _bagian("SM_bajak" if j == "bajak" else "SM_semprot", n, Vector3(0, 0, -2.2))
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(3.0, 3.4, 6.8) if j == "panen" else Vector3(2.4, 2.8, 4.4)
	c.shape = bx
	c.position.y = bx.size.y * 0.5
	b.add_child(c)
	n.add_child(b)
	var d := GPUParticles3D.new()
	d.amount = 70 if j == "panen" else 40
	d.lifetime = 5.5
	d.local_coords = false
	d.emitting = false
	d.draw_pass_1 = QuadMesh.new()
	d.draw_pass_1.material = _debu_bh
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(1.0, 0.25, 0.4)
	pm.gravity = Vector3.ZERO
	pm.initial_velocity_min = 0.3
	pm.initial_velocity_max = 0.7
	pm.spread = 60.0
	pm.scale_min = 0.8
	pm.scale_max = 1.3
	pm.angle_min = -180.0
	pm.angle_max = 180.0
	pm.angular_velocity_min = -8.0
	pm.angular_velocity_max = 8.0
	var cv := Curve.new()
	cv.max_value = 6.0
	cv.add_point(Vector2(0, 1.2))
	cv.add_point(Vector2(1, 5.7))
	pm.scale_curve = CurveTexture.new()
	pm.scale_curve.curve = cv
	var gr := Gradient.new()
	gr.set_color(0, Color(1, 1, 1, 0.0))
	gr.set_color(1, Color(1, 1, 1, 0.0))
	gr.add_point(0.1, Color(1, 1, 1, 0.34))
	pm.color_ramp = GradientTexture1D.new()
	pm.color_ramp.gradient = gr
	d.process_material = pm
	d.position = Vector3(0, 0.6, -3.5 if j == "panen" else -3.9)
	d.visibility_aabb = AABB(Vector3(-25, -8, -30), Vector3(50, 24, 60))
	n.add_child(d)
	m["debu"] = d
	_m.append(m)


func perbarui(dt: float, hujan := 0.0, malam := 0.0) -> void:
	_t += 0.0 if beku else dt
	_pilih -= dt
	if _pilih <= 0.0:
		_pilih = 3.0
		_pilih_petak()
	if _m.is_empty():
		return
	var j: float = GameState.jam()
	var kerja: bool = j > 6.5 and j < 18.5 and hujan < 0.3
	var k := Stasiun.koord(pemain.global_position)
	var cg: Color = Color(0.62, 0.55, 0.40) * (1.0 - 0.88 * malam)
	_debu_bh.albedo_color = Color(cg.r, cg.g, cg.b, 1.0)
	for m in _m:
		var v := 2.2 if m["j"] == "panen" else 3.0
		var q: Array = m["q"]
		var dd: float = _t * v + m["benih"] * 7000.0 if kerja else 0.0      # di luar jam kerja: parkir di pangkal lajur pertama
		var r := letak(q, dd)
		var s: float = r[0]
		var za: float = r[1]
		var a: float = r[2]
		if not kerja:
			s = float(q[0]) + 2.5
			a = PI * 0.5
		var h := peta.tinggi(s, za)
		var hd := peta.tinggi(s + sin(a) * 1.5, za + cos(a) * 1.5) - peta.tinggi(s - sin(a) * 1.5, za - cos(a) * 1.5)
		var n: Node3D = m["n"]
		n.global_transform = Stasiun.di(s, za, h, a) * Transform3D(Basis(Vector3.RIGHT, -atan2(hd, 3.0)), Vector3.ZERO)
		var dekat := Vector2(Stasiun.bungkus(s - k.x), za - k.y).length()
		m["debu"].emitting = kerja and dekat < 350.0
		if kerja and dekat < 250.0:
			for w in m["roda"]:
				w[0].basis = Basis(Vector3.UP, PI if w[2] else 0.0) * Basis(Vector3.RIGHT, fposmod(dd / w[1], TAU) * (-1.0 if w[2] else 1.0))
			if m["gulung"]:
				m["gulung"].rotation.x = fposmod(_t * 3.6, TAU)
	if tumbuhan and kerja:                                  # bekas potongan di petak yang sedang dipanen
		var pa := PackedVector4Array()
		var pb := PackedVector4Array()
		for m in _m:
			if m["j"] == "panen" and pa.size() < 4:
				var q: Array = m["q"]
				var W := float(q[1]) - float(q[0]) - 12.0
				var nl := maxi(1, int(floor((float(q[3]) - float(q[2]) - 8.0) / LAJUR)))
				var tot := (W + BELOK) * nl - BELOK
				var dd := fmod(_t * 2.2 + m["benih"] * 7000.0, 2.0 * tot)
				var x := 2.0 * tot - dd if dd > tot else dd
				var l := mini(nl - 1, int(floor(x / (W + BELOK))))
				pa.append(Vector4(q[0], q[1], q[2], q[3]))
				pb.append(Vector4(l, minf(x - l * (W + BELOK), W), -1.0 if l % 2 == 1 else 1.0, 1.0 if dd > tot else 0.0))
		while pa.size() < 4:
			pa.append(Vector4.ZERO)
			pb.append(Vector4.ZERO)
		tumbuhan.panen(pa, pb)
	if suara:
		suara.mesin_ladang(_dekat_mesin(k) if kerja else [])


func _dekat_mesin(_k: Vector3) -> Array:
	var bd := 180.0
	var r := []
	for m in _m:
		var d: float = m["n"].global_position.distance_to(pemain.global_position)
		if d < bd:
			bd = d
			r = [m["n"].global_position + m["n"].global_basis.y * 1.5, m["j"]]
	return r
