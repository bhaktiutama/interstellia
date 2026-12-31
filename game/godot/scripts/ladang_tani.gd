class_name LadangTani
extends Node3D
## Lahan bertani pemain: relung di tepi ladang jagung asli stasiun, sebelah halaman Rumah Cooper.
## Peta tidak berubah; tiga petak memakai baris tanam yang sama (kelipatan 0,76 m) dengan jagung di sekelilingnya.

const F := "res://assets/ladang/"
const PUSAT := Vector2(223.44, 7281.0)                 # petak kedua (s, za)
const PETAK_Z := [-2.4, 0.0, 2.4]                      # sama dengan selang.py
const RELUNG := Vector4(222.20, 227.10, 7276.7, 7284.9)
const TANGKI := Vector2(229.79, 7275.92)
const KENDALI := Vector2(228.7, 7285.6)
const PETI := Vector2(228.3, 7287.1)
const LAMPU := Vector2(227.6, 7278.1)
const PlotScript := preload("res://scripts/plot.gd")
const TerminalScript := preload("res://scripts/terminal.gd")

var plots: Array = []
var _bahan_tangki: ShaderMaterial
var robot: RobotPanen
var _lampu_kerja: Array = []
var _model: Node3D
var lahan: Array[Lahan] = []                              # empat lahan sewa; yang sudah disewa ikut di plots
var tumpukan: TumpukanPeti
var _lahan_n := -1


static func kosong() -> Array[Vector4]:
	return [RELUNG, Vector4(TANGKI.x - 0.85, TANGKI.x + 0.85, TANGKI.y - 0.85, TANGKI.y + 1.5),
		Vector4(KENDALI.x - 0.32, KENDALI.x + 0.32, KENDALI.y - 0.52, KENDALI.y + 0.52), Vector4(PETI.x - 0.30, PETI.x + 1.65, PETI.y - 0.40, PETI.y + 2.5),
		Vector4(227.0, 229.6, 7277.05, 7277.35)]


func pasang(peta: Peta, distrik: DistrikCooper) -> void:
	(peta._mat["tanah"] as ShaderMaterial).set_shader_parameter("relung", RELUNG)
	_model = load(F + "Jagung.glb").instantiate()
	var bj := ShaderMaterial.new()
	bj.shader = load("res://shaders/jagung_petak.gdshader")
	bj.set_shader_parameter("warna", load(F + "T_Jagung_Warna.webp"))
	bj.set_shader_parameter("rinci", load(F + "T_Jagung_Rinci.webp"))
	bj.set_shader_parameter("derau", peta.derau)
	for i in range(3):
		var p := Node3D.new()
		p.set_script(PlotScript)
		p.name = "P%d" % (i + 1)
		p.peta = peta
		p.model = _model
		p.bahan = bj
		add_child(p)
		var za: float = PUSAT.y + PETAK_Z[i]
		p.global_transform = Stasiun.di(PUSAT.x, za, peta.tinggi(PUSAT.x, za))
		plots.append(p)
	distrik.aset("Selang", PUSAT.x, PUSAT.y, 0.0, F)
	var t := distrik.aset("Tangki", TANGKI.x, TANGKI.y, PI, F)
	_bahan_tangki = t.get_meta("bahan")
	var sil := CylinderShape3D.new()
	sil.radius = 0.63
	sil.height = 2.0
	distrik._badan(t, sil, Transform3D(Basis.IDENTITY, Vector3(0, 1.0, 0)))
	distrik._lantai(t, Vector3(0.30, 0.2, -0.9), Vector3(0.24, 0.5, 0.70))
	var k := distrik.aset("Kendali", KENDALI.x, KENDALI.y, PI / 2, F)
	var term := Node3D.new()
	term.set_script(TerminalScript)
	term.name = "Terminal"
	k.add_child(term)
	robot = RobotPanen.new()
	robot.name = "RobotPanen"
	add_child(robot)
	robot.pasang(distrik, peta, plots)
	var lk := distrik.aset("LampuKerja", LAMPU.x, LAMPU.y, -PI / 2 + 0.55, F)
	for sg: float in [-1.0, 1.0]:
		var sl := SpotLight3D.new()
		sl.position = Vector3(0.20 * sg, 2.20, 0.10)
		sl.rotation = Vector3(-0.62, PI + 0.16 * sg, 0)
		sl.spot_range = 13.0
		sl.spot_angle = 52.0
		sl.light_color = Color(1.0, 0.96, 0.87)
		sl.shadow_enabled = sg > 0.0
		sl.light_volumetric_fog_energy = 0.3
		sl.distance_fade_enabled = true
		sl.distance_fade_begin = 90.0
		lk.add_child(sl)
		_lampu_kerja.append(sl)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/tongkol.gdshader")
	m.set_shader_parameter("warna", load(F + "T_Tongkol_Warna.webp"))
	m.set_shader_parameter("rinci", load(F + "T_Tongkol_Rinci.webp"))
	TumpukanPeti.siapkan(distrik, range(2).map(func(l: int) -> Mesh: return (_model.find_child("SM_Tongkol_LOD%d" % l, true, false) as MeshInstance3D).mesh), m)
	tumpukan = TumpukanPeti.new()
	add_child(tumpukan)
	tumpukan.global_transform = Stasiun.di(PETI.x, PETI.y, peta.tinggi(PETI.x, PETI.y))
	_badan_tumpukan = StaticBody3D.new()
	_badan_tumpukan.collision_layer = 1
	_bentuk = CollisionShape3D.new()
	_bentuk.shape = BoxShape3D.new()
	_badan_tumpukan.add_child(_bentuk)
	tumpukan.add_child(_badan_tumpukan)
	for i in range(Usaha.LAHAN.size()):
		var h := Lahan.new()
		add_child(h)
		h.pasang(peta, distrik, i)
		lahan.append(h)
	atur_lahan()
	GameState.dimuat.connect(atur_lahan)


var _badan_tumpukan: StaticBody3D
var _bentuk: CollisionShape3D


## Letak peti di samping ladang: tumpuk empat, empat lajur sepanjang tepi, tiga baris menjauh dari jagung.
static func letak_tumpukan() -> Array:
	var r := []
	for kol in range(12):
		for y in range(4):
			var a := kol * 4 + y
			r.append(Transform3D(Basis(Vector3.UP, PI * 0.5 + sin(a * 2.3) * 0.055), Vector3(0.47 * (kol / 4) + 0.012 * sin(a * 1.7), 0.204 * y, 0.655 * (kol % 4) + 0.014 * sin(a * 3.1))))
	return r


## Lahan yang sudah disewa masuk daftar petak, sesuai jumlah di GameState.
func atur_lahan() -> void:
	for h in lahan:
		h.milik = h.nomor <= GameState.lahan_milik
		if h.milik and h not in plots:
			plots.append(h)
			h.pagi = GameState.nomor_pagi(GameState.station_hours)
		elif not h.milik and h in plots:
			plots.erase(h)
			h.from_dict({})
		h.berubah = false
		h._segarkan()


## Tongkol di satu peti: susunan tetap per benih, 24 di lapis bawah lalu 24 di atas.
static func letak_tongkol(benih: int) -> Array[Transform3D]:
	var rng := RandomNumberGenerator.new()
	rng.seed = benih
	var letak: Array[Transform3D] = []
	for i in range(48):
		var lap := i / 24
		var kol := (i % 24) % 3
		var brs := (i % 24) / 3
		var x := (kol - 1) * 0.193 + rng.randf_range(-0.004, 0.004) + (0.02 if lap else 0.0)
		var z := (brs - 3.5) * 0.0475 + (0.021 if lap and brs < 7 else 0.0)
		var b := Basis(Vector3.UP, rng.randf_range(-0.09, 0.09) + (PI if rng.randf() < 0.5 else 0.0)) * Basis(Vector3.RIGHT, rng.randf() * TAU)
		letak.append(Transform3D(b, Vector3(x, 0.032 + 0.0232 + lap * 0.0405, z) - b * Vector3(0, 0.0232, 0)))
	return letak


## Lampu kerja dan robot, dipanggil main.gd tiap bingkai.
func perbarui(delta: float, malam: float, pemain: Vector3) -> void:
	for l: SpotLight3D in _lampu_kerja:
		l.visible = malam > 0.02
		l.light_energy = 16.0 * malam
	robot.perbarui(delta, malam, pemain)


func _process(_d: float) -> void:
	_bahan_tangki.set_shader_parameter("isi_air", GameState.water_tank / maxf(GameState.tank_cap, 1.0))
	var n := maxi(GameState.kotak - GameState.kotak_pakai(), 0)        # kotak kosong milikmu ikut ditumpuk
	tumpukan.atur(GameState.stok, letak_tumpukan(), n)
	var t := tumpukan.jumlah()
	if t != _lahan_n:
		_lahan_n = t
		_bentuk.disabled = t == 0
		var kol := ceili(t / 4.0)
		var u := Vector3(0.45 + 0.47 * ((maxi(kol, 1) - 1) / 4), 0.204 * mini(t, 4), 0.63 + 0.655 * (clampi(kol, 1, 4) - 1))
		(_bentuk.shape as BoxShape3D).size = u
		_bentuk.position = Vector3((u.x - 0.45) * 0.5, u.y * 0.5, (u.z - 0.63) * 0.5)
	if lahan.any(func(h: Lahan) -> bool: return h.peta_baru):
		var r := PackedVector4Array()
		var d := PackedVector4Array()
		for h in lahan:
			h.peta_baru = false
			if h.milik:
				r.append(h.kotak_peta())
				d.append(h.data_peta())
		peta_lahan.emit(r, d)


signal peta_lahan(r: PackedVector4Array, d: PackedVector4Array)


func _exit_tree() -> void:
	if _model:
		_model.free()
		_model = null
