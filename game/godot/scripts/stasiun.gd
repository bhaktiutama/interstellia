class_name Stasiun
## Geometri dan fisika silinder stasiun. Angka sama dengan versi web:
## radius 1.000 m, panjang 8.000 m, 1 g di tanah, satu putaran 63,4 detik.
## s = busur keliling (m), za = jarak dari end cap A (m), h = tinggi di atas silinder. Dunia Godot = kerangka yang ikut berputar.

const R := 1000.0
const L := 8000.0
const G := 9.81
const KEL := TAU * R
const ART := KEL / 26.0
const OMEGA := 0.0990454


static func pos(s: float, za: float, h := 0.0) -> Vector3:
	var a := s / R
	return Vector3((R - h) * cos(a), (R - h) * sin(a), za - 4000.0)


## (s, za, h) dari posisi dunia.
static func koord(p: Vector3) -> Vector3:
	return Vector3(fposmod(atan2(p.y, p.x) * R, KEL), p.z + 4000.0, R - Vector2(p.x, p.y).length())


static func atas(p: Vector3) -> Vector3:
	var r := Vector2(p.x, p.y)
	return Vector3(-p.x, -p.y, 0.0) / maxf(r.length(), 0.001)


## Basis permukaan: X = +s (searah putaran), Y = atas, Z = +za, lalu diputar yaw mengelilingi Y.
static func basis(s: float, yaw := 0.0) -> Basis:
	var a := s / R
	var b := Basis(Vector3(-sin(a), cos(a), 0), Vector3(-cos(a), -sin(a), 0), Vector3(0, 0, 1))
	return b * Basis(Vector3.UP, yaw)


static func di(s: float, za: float, h := 0.0, yaw := 0.0) -> Transform3D:
	return Transform3D(basis(s, yaw), pos(s, za, h))


## Percepatan benda lepas di kerangka berputar: sentrifugal + Coriolis.
static func percepatan(p: Vector3, v: Vector3) -> Vector3:
	return Vector3(p.x, p.y, 0.0) * OMEGA * OMEGA + Vector3(v.y, -v.x, 0.0) * 2.0 * OMEGA


## Berat terasa (g) bila kaki berpijak dan bergerak vs m/s searah putaran.
static func berat(p: Vector3, vs: float) -> float:
	var r := Vector2(p.x, p.y).length()
	return pow(OMEGA * r + vs, 2.0) / maxf(r, 1.0) / G


static func bungkus(d: float) -> float:
	return fposmod(d + KEL * 0.5, KEL) - KEL * 0.5
