class_name Angkasa
extends RefCounted
## Orbit stasiun mengelilingi Saturnus (260.000 km, 37,57 jam) atau Jupiter (82.550 km, 3,68 jam), gerhana, dan bulan-bulannya. Rumus versi web (copper1.md 2.4).

## nama, jari-jari ekuator, kutub, orbit (ribu km), miring (derajat), GM, rotasi (detik), putaran yang menutup, lebar sudut Matahari, laju orbit bawaan
const PLANET := {"saturnus": ["Saturnus", 60.268, 54.364, 260.0, 15.0, 3.7931e16, 38018.0, 25.0, 0.0557, 0], "jupiter": ["Jupiter", 71.492, 66.854, 82.55, 12.0, 1.26687e17, 35730.0, 100.0, 0.1026, 1]}
const SURYA := Vector3(0.0, 0.422618, 0.906308)
const LAJU := [1.0, 100.0, 1000.0, 10000.0]
## nama, jari-jari orbit (ribu km), jari-jari (km), periode (hari), kemiringan (derajat), warna, terang
const BULAN_SATURNUS := [["Mimas", 185.52, 199.0, 0.9424218, 1.53, Color(0.80, 0.80, 0.80), 1.25], ["Enceladus", 238.02, 252.0, 1.370218, 0.0, Color(0.96, 0.98, 1.0), 1.4], ["Tethys", 294.66, 530.0, 1.887802, 1.86, Color(0.90, 0.89, 0.87), 0.95], ["Dione", 377.4, 561.0, 2.736915, 0.02, Color(0.84, 0.83, 0.82), 0.85],
		["Rhea", 527.04, 763.0, 4.5175, 0.35, Color(0.82, 0.80, 0.78), 0.85], ["Titan", 1221.87, 2575.0, 15.945421, 0.33, Color(0.86, 0.62, 0.30), 1.0], ["Iapetus", 3560.85, 735.0, 79.330183, 14.72, Color(0.62, 0.56, 0.48), 1.0], ["Hyperion", 1500.93, 139.0, 21.2766, 0.43, Color(0.62, 0.54, 0.46), 0.6]]
const BULAN_JUPITER := [["Io", 421.8, 1821.5, 1.769138, 0.04, Color(0.84, 0.72, 0.36), 1.0], ["Europa", 671.1, 1560.8, 3.551181, 0.47, Color(0.86, 0.83, 0.77), 0.95], ["Ganymede", 1070.4, 2631.2, 7.154553, 0.18, Color(0.55, 0.52, 0.48), 1.0], ["Callisto", 1882.7, 2410.3, 16.689017, 0.19, Color(0.42, 0.38, 0.34), 0.55], ["Amalthea", 181.4, 83.0, 0.4982, 0.38, Color(0.50, 0.26, 0.16), 0.35]]

var planet := "saturnus"
var nama := "Saturnus"
var R_EQ := 60.268
var R_KUTUB := 54.364
var JARAK := 260.0
var BULAN: Array = BULAN_SATURNUS
var _rot := 38018.0
var _tutup := 25.0
var _surya := 0.0557
var t := 0.0                                              # waktu orbit (detik)
var laju_i := 0
var k := 1.0                                              # bagian Matahari yang terlihat
var T := TAU * sqrt(pow(260.0 * 1e6, 3.0) / 3.7931e16)
var bahan: ShaderMaterial
var arah := Vector3.ZERO
var gerhana := false
var pernah := false
var _ingat := false
var _qo := Basis(Vector3.RIGHT, deg_to_rad(65.0))
var _planet: Basis
var _phi_c := 0.0
var _m0 := PackedFloat32Array()


func _init() -> void:
	pilih("saturnus")


## Ganti planet yang dikelilingi stasiun.
func pilih(k_: String) -> void:
	var q: Array = PLANET.get(k_, PLANET["saturnus"])
	planet = k_ if PLANET.has(k_) else "saturnus"
	nama = q[0]
	R_EQ = q[1]
	R_KUTUB = q[2]
	JARAK = q[3]
	_rot = q[6]
	_tutup = q[7]
	_surya = q[8]
	laju_i = q[9]
	T = TAU * sqrt(pow(JARAK * 1e6, 3.0) / float(q[5]))
	BULAN = BULAN_SATURNUS if planet == "saturnus" else BULAN_JUPITER
	_planet = _qo * Basis(Vector3.UP, deg_to_rad(q[4])) * Basis(Vector3.RIGHT, PI * 0.5)
	_ingat = false
	_m0.clear()
	var b := -2.0
	for i in range(7200):
		var d := _arah(i / 7200.0 * TAU).dot(SURYA)
		if d > b:
			b = d
			_phi_c = i / 7200.0 * TAU
	var rn := RandomNumberGenerator.new()
	rn.seed = 31
	for i in range(8):
		_m0.append(rn.randf() * TAU)
	if bahan:
		pasang(bahan)


func pasang(m: ShaderMaterial) -> void:
	bahan = m
	m.set_shader_parameter("cincin", load("res://assets/langit/T_Cincin.png"))
	m.set_shader_parameter("pita", load("res://assets/langit/T_Pita.png"))
	m.set_shader_parameter("ke_lokal", _planet.transposed())
	m.set_shader_parameter("jupiter", planet == "jupiter")
	m.set_shader_parameter("peta_jupiter", load("res://assets/langit/T_Jupiter.jpg") if planet == "jupiter" else null)
	m.set_shader_parameter("SKALA", Vector3(R_EQ, R_KUTUB, R_EQ))
	m.set_shader_parameter("JARAK", JARAK)


func _arah(phi: float) -> Vector3:
	return _qo * Vector3(-cos(phi), -sin(phi), 0.0)


func fase() -> float:
	return TAU * t / T


## Detik waktu orbit sampai gerhana berikutnya dimulai.
func gerhana_dalam() -> float:
	return fposmod(_phi_c - asin(R_EQ / JARAK) - fase(), TAU) / TAU * T


func _terlihat(p: Vector3, s: Vector3) -> float:            # p = letak pengamat di kerangka planet (ribu km)
	var a := p.dot(s)
	if a >= 0.0:
		return 1.0
	var sk := Vector3(R_EQ, R_KUTUB, R_EQ)
	var ss := s / sk
	var pp := p / sk
	var d := (pp - ss * (pp.dot(ss) / ss.dot(ss))).length()
	var w := -a * deg_to_rad(_surya) / R_EQ
	return smoothstep(0.0, 1.0, (d - (1.0 - 0.5 * w)) / (w + 0.004))


## Hasil: pemberitahuan untuk pemain, kosong bila tidak ada.
func perbarui(dt: float) -> String:
	t += dt * LAJU[laju_i]
	arah = _arah(fase())
	RenderingServer.global_shader_parameter_set("st_saturnus", arah)
	var s := _planet.transposed() * SURYA
	k = _terlihat(_planet.transposed() * (-arah * JARAK), s)
	if bahan:
		bahan.set_shader_parameter("putar_planet", fmod(TAU * t / _rot, TAU * _tutup))
		bahan.set_shader_parameter("terang_surya", k)
		var a: Array = []
		var w: Array = []
		for i in range(8):
			if i >= BULAN.size():
				a.append(Vector4(0, 0, 0, 0))
				w.append(Vector4(0, 0, 0, 0))
				continue
			var q: Array = BULAN[i]
			var m: float = _m0[i] + TAU * t / (q[3] * 86400.0)
			var ik: float = deg_to_rad(q[4])
			var lok: Vector3 = Vector3(cos(m), sin(m) * sin(ik), sin(m) * cos(ik)) * q[1]
			var p: Vector3 = _planet * lok + arah * JARAK
			var jr: float = p.length()
			var d: Vector3 = p / jr
			var f: float = 0.5 * (1.0 - SURYA.dot(d))
			a.append(Vector4(d.x, d.y, d.z, q[2] / 1000.0 / jr))
			w.append(Vector4(q[5].r, q[5].g, q[5].b, (0.12 + 0.88 * f) * _terlihat(lok, s) * q[6]))
		bahan.set_shader_parameter("bulan", a)
		bahan.set_shader_parameter("bulan_w", w)
	var on := k < 0.5
	var r := ""
	if on != gerhana:
		gerhana = on
		pernah = pernah or on
		if LAJU[laju_i] <= 100.0:
			r = "Gerhana %s dimulai: %s menutup Matahari." % [nama, nama] if on else "Gerhana %s selesai." % nama
	var n := gerhana_dalam()
	if not on and n < 600.0 and not _ingat and LAJU[laju_i] <= 100.0:
		_ingat = true
		r = "Gerhana %s dalam %d menit. Lihat ke end cap B atau kamera luar (V)." % [nama, maxi(1, ceili(n / 60.0))]
	if n > 900.0:
		_ingat = false
	return r


## Lompat ke saat bulan `i` paling dekat dengan stasiun; hasil: jarak (ribu km).
func ke_bulan(i: int) -> float:
	var q: Array = BULAN[i]
	var tm: float = q[3] * 86400.0
	var hor := minf(1.05 / maxf(absf(1.0 / tm - 1.0 / T), 1e-9), 40.0 * 86400.0)
	var bd := INF
	var tb := t
	var ik: float = deg_to_rad(q[4])
	var d := 0.0
	while d <= hor:
		var m: float = _m0[i] + TAU * (t + d) / tm
		var j: float = (_planet * (Vector3(cos(m), sin(m) * sin(ik), sin(m) * cos(ik)) * q[1]) + _arah(TAU * (t + d) / T) * JARAK).length()
		if j < bd:
			bd = j
			tb = t + d
		d += 60.0
	t = tb
	_ingat = true
	return bd


## Arah bulan `i` dari stasiun, kerangka inersia.
func arah_bulan(i: int) -> Vector3:
	var q: Array = BULAN[i]
	var m: float = _m0[i] + TAU * t / (q[3] * 86400.0)
	var ik: float = deg_to_rad(q[4])
	return (_planet * (Vector3(cos(m), sin(m) * sin(ik), sin(m) * cos(ik)) * q[1]) + arah * JARAK).normalized()


func ganti_laju() -> String:
	laju_i = (laju_i + 1) % LAJU.size()
	return "Kecepatan orbit: %s kali." % ["1", "100", "1.000", "10.000"][laju_i]


func ke_gerhana() -> String:
	var d := gerhana_dalam() - 120.0
	t += d if d >= 0.0 else d + T
	_ingat = true
	return "Gerhana %s dimulai dalam 2 menit. Lihat ke end cap B atau kamera luar (V). T mempercepat orbit." % nama
