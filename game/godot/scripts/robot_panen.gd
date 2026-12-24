class_name RobotPanen
extends Node3D
## Wujud robot panen (dibeli di kotak kendali). Hasil panennya tetap dihitung plot.gd; robot ini mendatangi petak yang baru dipanen,
## berkeliling memeriksa tanaman, memetik dengan lengannya, lalu kembali ke samping peti. Berhenti bila pemain menghalangi.

const F := "res://assets/ladang/"
const LORONG := 226.35                                    # s jalur di samping petak
const DEPAN := 225.62                                     # s saat berhenti menghadap petak
const KANDANG := Vector2(226.35, 7286.2)
const POROS := [Vector3(0.41, 0.25, 0.46), Vector3(-0.41, 0.25, 0.46), Vector3(0.41, 0.25, -0.46), Vector3(-0.41, 0.25, -0.46)]
## Sikap lengan: putar bahu, tekuk bahu, tekuk siku (radian).
const LIPAT := Vector3(0.0, -0.42, 2.45)
const AMATI := Vector3(0.0, 0.10, 1.35)
const RAIH := Vector3(0.0, 0.72, 0.78)
const BAK := Vector3(PI, 0.25, 1.35)

var peta: Peta
var plots: Array
var letak := KANDANG
var hadap := PI                                           # arah maju: 0 = +za, PI/2 = +s
var kerja := ""                                           # nama tahap, untuk uji
var _badan: Node3D
var _roda: Array = []
var _bahu: Node3D
var _siku: Node3D
var _lampu: SpotLight3D
var _kotak: AnimatableBody3D
var _sikap := LIPAT
var _mau := LIPAT
var _antre: Array = []                                    # [Vector2 tujuan | "putar" sudut | "tunggu" detik, sikap]
var _putar_roda := [0.0, 0.0]
var _giliran := 0
var _diam := 4.0
var _panen := [0, 0, 0]


func pasang(distrik: DistrikCooper, p: Peta, petak: Array) -> void:
	peta = p
	plots = petak
	_badan = distrik.aset("Robot", letak.x, letak.y, hadap, F)
	_badan.reparent(self)
	for q: Vector3 in POROS:
		var r := distrik.aset("RobotRoda", letak.x, letak.y, 0.0, F)
		r.reparent(_badan)
		r.transform = Transform3D(Basis(Vector3.UP, 0.0 if q.x > 0.0 else PI), q)
		_roda.append(r)
	_bahu = distrik.aset("RobotLengan", letak.x, letak.y, 0.0, F)
	_bahu.reparent(_badan)
	_siku = distrik.aset("RobotCapit", letak.x, letak.y, 0.0, F)
	_siku.reparent(_bahu)
	_lampu = SpotLight3D.new()
	_lampu.position = Vector3(0, 0.50, 0.66)
	_lampu.rotation = Vector3(-0.12, PI, 0)
	_lampu.spot_range = 11.0
	_lampu.spot_angle = 48.0
	_lampu.light_color = Color(1.0, 0.95, 0.84)
	_lampu.light_volumetric_fog_energy = 0.0
	_badan.add_child(_lampu)
	_kotak = AnimatableBody3D.new()
	_kotak.collision_layer = Peta.LAPIS
	_kotak.sync_to_physics = false
	var c := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(1.0, 1.1, 1.45)
	c.shape = b
	c.position.y = 0.56
	_kotak.add_child(c)
	_badan.add_child(_kotak)
	_lengan()
	visible = false
	_kotak.process_mode = Node.PROCESS_MODE_DISABLED


func _tugas(i: int, memetik: bool) -> void:
	var za: float = LadangTani.PUSAT.y + LadangTani.PETAK_Z[i]
	kerja = "petik" if memetik else "periksa"
	_antre = [[Vector2(LORONG, za), LIPAT], [Vector2(DEPAN, za), LIPAT]]
	for k in range(3 if memetik else 1):
		var g := (k - 1) * 0.45 if memetik else 0.0
		_antre.append([1.6, RAIH + Vector3(g, 0, 0)])
		_antre.append([1.8, BAK if memetik else AMATI + Vector3(0.5, 0, 0)])
	_antre.append([0.8, LIPAT])
	_antre.append([-LORONG, LIPAT])                       # mundur ke lorong
	_antre.append([KANDANG, LIPAT])


func perbarui(delta: float, malam: float, pemain: Vector3) -> void:
	var ada: bool = GameState.has_robot
	if ada != visible:
		visible = ada
		_kotak.process_mode = Node.PROCESS_MODE_INHERIT if ada else Node.PROCESS_MODE_DISABLED
	if not ada:
		return
	_lampu.visible = malam > 0.02
	_lampu.light_energy = 14.0 * malam
	if _antre.is_empty():
		kerja = ""
		for i in range(plots.size()):
			if plots[i]._robot_harvests != _panen[i]:
				_panen[i] = plots[i]._robot_harvests
				if _panen[i] > 0:
					_tugas(i, true)
					return
		_diam -= delta
		if _diam <= 0.0:
			_diam = 14.0
			_tugas(_giliran % plots.size(), false)
			_giliran += 1
	else:
		var q: Array = _antre[0]
		_mau = q[1]
		var halang := _badan.global_position.distance_to(pemain) < 1.35
		if q[0] is Vector2:
			if not halang and _jalan(q[0], delta):
				_antre.pop_front()
		elif q[0] < 0.0:                                   # mundur lurus sampai s = LORONG
			if not halang:
				letak.x = move_toward(letak.x, -q[0], delta * 0.55)
				_gelinding(-delta * 0.55, -delta * 0.55)
			if absf(letak.x + q[0]) < 0.01:
				_antre.pop_front()
		else:
			q[0] -= delta
			if q[0] <= 0.0:
				_antre.pop_front()
	_sikap.x = move_toward(_sikap.x, _mau.x, delta * 2.4)
	_sikap.y = lerpf(_sikap.y, _mau.y, 1.0 - exp(-delta * 3.2))
	_sikap.z = lerpf(_sikap.z, _mau.z, 1.0 - exp(-delta * 3.2))
	_badan.global_transform = Stasiun.di(letak.x, letak.y, peta.tinggi(letak.x, letak.y), hadap)
	_lengan()


## Putar di tempat ke arah tujuan, lalu maju; benar bila sudah sampai.
func _jalan(ke: Vector2, delta: float) -> bool:
	var d := ke - letak
	if d.length() < 0.03:
		return true
	var beda := wrapf(atan2(d.x, d.y) - hadap, -PI, PI)
	if absf(beda) > 0.06:
		var p := clampf(beda, -delta * 1.1, delta * 1.1)
		hadap = wrapf(hadap + p, -PI, PI)
		_gelinding(-p * 0.41, p * 0.41)
		return false
	hadap += beda
	var l := minf(d.length(), delta * 0.8)
	letak += d.normalized() * l
	_gelinding(l, l)
	return false


func _gelinding(kiri: float, kanan: float) -> void:
	_putar_roda[0] += kiri / 0.25
	_putar_roda[1] += kanan / 0.25
	for i in range(4):
		var kn: bool = POROS[i].x > 0.0
		_roda[i].transform = Transform3D(Basis(Vector3.RIGHT, _putar_roda[0 if kn else 1]) * Basis(Vector3.UP, 0.0 if kn else PI), POROS[i])


func _lengan() -> void:
	_bahu.transform = Transform3D(Basis(Vector3.UP, _sikap.x) * Basis(Vector3.RIGHT, _sikap.y), Vector3(0.0, 0.80, 0.42))
	_siku.transform = Transform3D(Basis(Vector3.RIGHT, _sikap.z), Vector3(0.0, 0.58, 0.0))
