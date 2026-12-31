class_name Muatan
extends Node3D
## Kotak panen yang sedang di jalan: di tangan, di motor, di kursi mobil pinjaman, dan di bak pikap milik sendiri.
## Isinya di GameState.muat; di sini letak, gambar, kendaraan di dekat pemain, dan pikap milik yang terparkir.

const JARAK_MUAT := 14.0                                  # kendaraan yang bisa dimuati dari tumpukan di samping ladang
const JARAK_JUAL := 60.0                                  # kendaraan yang isinya ikut terjual dari meja kasir
const SET_PIKAP := "p_r24carP4"
const PARKIR_PIKAP := Vector3(234.0, 7291.5, PI)          # tempat pikap saat baru dibeli atau dibawa pulang
const CAT_PIKAP := [0.045, 0.105, 0.085, 0.0]
const NAMA := {"tangan": "tangan", "motor": "motor", "mobil": "mobil", "pikap": "pikap"}

var main
var peta: Peta
var pemain
var tumpuk := {}                                          # tempat -> TumpukanPeti
var _lama := ""
var _pikap_t: Transform3D
var _mobil_t: Transform3D
var _t := 0.0


func pasang(m) -> void:
	main = m
	peta = m.peta
	pemain = m.player
	for k in ["motor", "mobil", "pikap"]:
		tumpuk[k] = TumpukanPeti.new()
		add_child(tumpuk[k])
		tumpuk[k].visible = false
	GameState.dimuat.connect(_pulihkan)


# ---------- letak peti ----------
static func letak(k: String) -> Array:
	var r := []
	match k:
		"tangan":
			r = [Transform3D.IDENTITY]
		"motor":
			for i in range(3):
				r.append(Transform3D(Basis(Vector3.UP, [0.0, 0.05, -0.04][i]), Vector3(0, 0.204 * i, 0)))
		"mobil":                                          # kursi samping, lalu tiga di kursi belakang; nol di mata pengemudi, x dari tengah mobil
			r.append(Transform3D(Basis(Vector3.UP, 0.05), Vector3(0.39, -0.62, 0.12)))
			for x: float in [0.44, 0.0, -0.44]:
				r.append(Transform3D(Basis(Vector3.UP, PI * 0.5 + x * 0.06), Vector3(x, -0.60, -0.92)))
		"pikap":                                          # lapis bawah menghindari rumah roda; dua lapis rata dengan bibir bak
			for q in [[-0.93, [-0.43, 0.0, 0.43]], [-1.57, [-0.22, 0.22]], [-2.21, [-0.22, 0.22]]]:
				for x: float in q[1]:
					r.append(Transform3D(Basis(Vector3.UP, PI * 0.5 + 0.03 * sin(x * 9.0 + q[0] * 5.0)), Vector3(x, 0.662, q[0])))
			for q in [[-0.93, [-0.43, 0.0, 0.43]], [-1.57, [-0.43, 0.0, 0.43]], [-2.21, [-0.43, 0.0, 0.43]]]:
				for x: float in q[1]:
					r.append(Transform3D(Basis(Vector3.UP, PI * 0.5 + 0.03 * sin(x * 7.0 + q[0] * 3.0)), Vector3(x, 0.866, q[0])))
	return r


static func muat_maks(k: String) -> int:
	return Usaha.MUAT_MOTOR_RAK if k == "motor" and GameState.rak_motor else int(Usaha.MUAT[k])


# ---------- kendaraan ----------
## Tempat kotak yang sedang dipakai pemain: kendaraannya, atau tangan.
func di() -> String:
	if main.motor.dikendarai:
		return "motor"
	if main.mobil.dikendarai:
		return "pikap" if main.mobil.milik else "mobil"
	return "tangan"


func letak_kendaraan(k: String) -> Vector2:
	match k:
		"motor":
			return Vector2(main.motor.s, main.motor.za) if main.motor.terparkir or main.motor.dikendarai else Vector2.INF
		"pikap":
			if main.mobil.dikendarai and main.mobil.milik:
				return Vector2(main.mobil.s, main.mobil.za)
			return Vector2(GameState.pikap_pos[0], GameState.pikap_pos[1]) if GameState.pikap > 0 and GameState.pikap_pos.size() == 3 else Vector2.INF
		"mobil":
			if main.mobil.dikendarai and not main.mobil.milik:
				return Vector2(main.mobil.s, main.mobil.za)
			return Vector2(GameState.mobil_pos[0], GameState.mobil_pos[1]) if GameState.mobil_pos.size() == 3 else Vector2.INF
	return Vector2.INF


func jarak(k: String, ke: Vector2) -> float:
	var q := letak_kendaraan(k)
	return 1e9 if q == Vector2.INF else Vector2(Stasiun.bungkus(q.x - ke.x), q.y - ke.y).length()


## Kendaraan di dekat titik yang masih punya tempat; yang paling besar dulu.
func bisa_dimuati(ke: Vector2) -> String:
	for k in ["pikap", "mobil", "motor"]:
		if jarak(k, ke) < JARAK_MUAT and Usaha.jml_kotak(GameState.muat[k]) < muat_maks(k):
			return k
	return ""


## Wadah yang isinya bisa dijual dari titik ini: tangan dan kendaraan di sekitar.
func wadah(ke: Vector2, r := JARAK_JUAL) -> Array:
	var a := [GameState.muat["tangan"]]
	for k in ["pikap", "mobil", "motor"]:
		if jarak(k, ke) < r:
			a.append(GameState.muat[k])
	return a


## Muat dari tumpukan di samping ladang ke kendaraan k. Hasil: jumlah kotak.
func muati(k: String) -> int:
	var n0 := Usaha.jml_kotak(GameState.muat[k])
	Usaha.pindah(GameState.stok, GameState.muat[k], muat_maks(k))
	return Usaha.jml_kotak(GameState.muat[k]) - n0


func naik(k: String) -> void:
	if k == "mobil" and GameState.mobil_pos.size() == 3 and Usaha.satuan(GameState.muat["mobil"]) > 0:
		if jarak_pos(GameState.mobil_pos) > 3.0:          # mobil lain: kotak di mobil sebelumnya tidak hilang
			_pulangkan("mobil")
			main._say("Kotak di mobil sebelumnya dibawa pulang ke samping ladang.")
	if k == "mobil":
		GameState.mobil_pos = []
	Usaha.pindah(GameState.muat["tangan"], GameState.muat[k], muat_maks(k))


func jarak_pos(q: Array) -> float:
	return Vector2(Stasiun.bungkus(main.mobil.s - q[0]), main.mobil.za - q[1]).length()


func _pulangkan(k: String) -> void:
	Usaha.pindah(GameState.muat[k], GameState.stok, 1 << 20)


# ---------- pikap milik ----------
func adalah_pikap(s: float, za: float) -> bool:
	var q: Array = GameState.pikap_pos
	return GameState.pikap > 0 and q.size() == 3 and Vector2(Stasiun.bungkus(s - q[0]), za - q[1]).length() < 0.6


func pasang_pikap() -> void:
	GameState.pikap_pos = [PARKIR_PIKAP.x, PARKIR_PIKAP.y, PARKIR_PIKAP.z]
	_taruh_pikap()


func _taruh_pikap() -> void:
	var q: Array = GameState.pikap_pos
	main.mobil.taruh_di(SET_PIKAP, q[0], q[1], q[2], PackedFloat32Array(CAT_PIKAP))
	_pikap_lama = q.duplicate()


## Bawa pulang pikap yang ditinggal jauh.
func panggil_pikap() -> void:
	if main.mobil.dikendarai and main.mobil.milik:
		return
	_angkat_pikap()
	pasang_pikap()


var _pikap_lama := []                                     # letak pikap yang sedang tergambar di peta


func _angkat_pikap() -> void:
	if _pikap_lama.size() == 3:
		main.mobil.angkat_di(SET_PIKAP, _pikap_lama[0], _pikap_lama[1])
		_pikap_lama = []


func _pulihkan() -> void:
	if main.mobil.dikendarai:
		var q: Array = GameState.pikap_pos                # letak dari simpanan, bukan tempat mobil ditinggal barusan
		main.mobil.turun(true)
		GameState.pikap_pos = q
	_angkat_pikap()
	if GameState.pikap > 0:
		if GameState.pikap_pos.size() == 3:
			_taruh_pikap()
		else:
			pasang_pikap()
	_pulangkan("mobil")                                   # mobil pinjaman kembali ke tempat parkirnya saat permainan dimuat; isinya pulang ke ladang
	GameState.mobil_pos = []
	_lama = ""


## Setelah kendaraan ditinggal: catat letaknya supaya kotaknya tetap terlihat dan bisa dijual.
func turun(milik: bool, s: float, za: float, arah: float) -> void:
	if milik:
		GameState.pikap_pos = [s, za, arah]
		_pikap_lama = [s, za, arah]
	elif Usaha.satuan(GameState.muat["mobil"]) > 0:
		GameState.mobil_pos = [s, za, arah]


# ---------- tiap bingkai ----------
func perbarui() -> void:
	var d := di()
	if d != _lama:
		if d != "tangan":
			naik(d)
		_lama = d
	var g := GameState
	for k: String in tumpuk:
		var isi: Dictionary = g.muat[k]
		var n: TumpukanPeti = tumpuk[k]
		if isi.is_empty() or letak_kendaraan(k) == Vector2.INF:
			n.visible = false
			continue
		n.visible = true
		n.atur(isi, letak(k))
		match k:
			"motor":
				var r: Vector3 = main.motor._titik["lampu_rem"]
				n.global_transform = main.motor._badan.global_transform * Transform3D(Basis(), Vector3(0, r.y + 0.10, minf(r.z + 0.16, -0.80)))
			"pikap":
				n.global_transform = main.mobil._isi.global_transform if d == k else _rangka(g.pikap_pos)
			"mobil":
				var m: Vector3 = main.mobil.mata_isi
				var t: Transform3D = main.mobil._isi.global_transform if d == k else _rangka(g.mobil_pos)
				n.global_transform = t * Transform3D(Basis(), Vector3(0, m.y, m.z))


func _rangka(q: Array) -> Transform3D:
	return main.mobil.rangka_di(q[0], q[1], q[2])
