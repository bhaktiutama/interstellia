class_name Tumpangan
extends Node3D
## Pemain duduk atau berdiri di tempat yang bisa bergerak: trem, bus, kereta, bangku. Kerangka = fungsi yang memberi Transform3D (+z maju, +y atas).
## Dipasang sebagai player.kendaraan, jadi langkah, kamera, dan tombolnya lewat sini.

signal selesai

var pemain
var kerangka: Callable
var kursi := Vector3.ZERO                                 # letak mata di kerangka
var hadap := 0.0                                          # arah duduk di kerangka (radian, 0 = +z)
var pandang := 0.0
var angguk := 0.0
var bebas := PI                                           # batas menoleh
var g := Callable()                                       # berat terasa, bila berbeda
var tombol_lain := Callable()                             # tombol khusus: true = sudah ditangani
var goyang := 0.0
var luar := false                                          # kamera luar yang mengorbit kendaraan (V di bus)
var pusat_luar := Vector3(0, 2.0, 0)
var jarak_luar := 20.0
var _t := 0.0
var _angguk0 := 0.0


func mulai(p, k: Callable, mata: Vector3, arah: float, angguk_awal := -0.05) -> void:
	pemain = p
	kerangka = k
	kursi = mata
	hadap = arah
	pandang = 0.0
	angguk = angguk_awal
	p.mulai_kendara(self, 0.32)
	langkah(0.0)


func langkah(dt: float) -> void:
	_t += dt
	var t: Transform3D = kerangka.call()
	var m := t * kursi
	var k := Stasiun.koord(m)
	pemain.velocity = Vector3.ZERO
	pemain.arah = arah_dunia()
	pemain.global_position = Stasiun.pos(k.x, k.y, maxf(k.z - 1.7, 0.0))
	pemain._tegakkan()
	pemain.camera.global_transform = kamera()
	pemain.camera.fov = lerpf(pemain.camera.fov, Setelan.sudut(), 0.1)


## Arah pandang di lantai stasiun (0 = +za, 90 derajat = +s).
func arah_dunia() -> float:
	var t: Transform3D = kerangka.call()
	var d := t.basis * Vector3(sin(hadap + pandang), 0.0, cos(hadap + pandang))
	var up := Stasiun.atas(t.origin)
	return atan2(d.dot(Vector3(up.y, -up.x, 0.0)), d.z)


func kamera() -> Transform3D:
	var t: Transform3D = kerangka.call()
	var a := hadap + pandang
	var b := t.basis * Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, -angguk) * Basis(Vector3.UP, PI)
	if luar:
		var p := t * pusat_luar + b.z * jarak_luar + b.y * 2.2
		var k := Stasiun.koord(p)
		return Transform3D(b, p if k.z > 0.6 else Stasiun.pos(k.x, k.y, 0.6))
	return Transform3D(b, t * (kursi + Vector3(0, goyang * (0.004 * sin(_t * 11.0) + 0.003 * sin(_t * 17.3 + 1.0)), 0)))


func fov() -> float:
	return Setelan.sudut()


func tengok(dx: float, dy: float) -> void:
	pandang = clampf(wrapf(pandang + dx, -PI, PI), -bebas, bebas) if bebas < PI else wrapf(pandang + dx, -PI, PI)
	angguk = clampf(angguk + dy, -1.4, 0.25 if luar else 1.4)


func tombol(k: int) -> void:
	if tombol_lain.is_valid() and tombol_lain.call(k):
		return
	if k == KEY_E or k == KEY_C and not tombol_lain.is_valid():
		selesai.emit()


func ganti_kamera() -> void:
	luar = not luar
	if luar:
		_angguk0 = angguk
		angguk = deg_to_rad(-12.0)
	else:
		angguk = _angguk0


func berat() -> float:
	return g.call() if g.is_valid() else Stasiun.berat(pemain.global_position, 0.0)


## Turun di (s, za) menghadap arah pandang terakhir.
func turun(s: float, za: float) -> void:
	pemain.selesai_kendara(s, za, arah_dunia(), 0.0)
