class_name RumahDekat
extends Node3D
## Rumah dan garasi di seluruh stasiun dari dekat: petak dinding berjendela, pintu, papan sudut, fondasi, lisplang, bubungan, dan cerobong
## dari modul Blender (assets/rumah/Rumah.glb), ditata di atas kotak rumah versi web. Letak, ukuran, warna, jumlah jendela, dan letak pintu
## memakai rumus versi web (gaya 3 dan 9). Rumah yang jauh digambar shaders/gedung.gdshader dari lembar gambar modul yang sama.

const F := "res://assets/rumah/"
const SEL := 48.0
const SET := ["gedung_gable", "gedung_gablez", "gedung_hip", "gedung_flat"]
## nama -> [jenis di modul.gdshader, lembar gambar atau 31]
const RUMAH := {"papan_a": [0, 0], "papan_b": [0, 1], "papan_c": [0, 2], "papan_d": [0, 3], "bata_e": [0, 4], "modern_f": [0, 5], "pintu_a": [7, 6], "pintu_b": [7, 7], "pintu_c": [7, 8], "pintu_d": [7, 9], "garasi": [7, 10],
	"sudut": [6, 31], "fondasi": [5, 31], "pangkal": [5, 31], "lisplang": [5, 31], "bubungan": [9, 31], "soffit": [8, 31], "segitiga": [11, 31], "polos": [4, 31], "ventilasi": [10, 31], "cerobong": [10, 31], "pipa_atap": [10, 31], "lampu": [10, 31]}
const JENDELA := ["papan_a", "papan_b", "papan_c", "papan_d", "bata_e", "modern_f"]
const PINTU := ["pintu_a", "pintu_b", "pintu_c", "pintu_d"]
const BUKA := {"pintu": Vector3(0.5, 0.0, 2.1), "jendela": Vector3(0.68, 0.928, 2.32), "garasi": Vector3(1.5, 0.0, 2.3)}
## Hanya sampai LOD0: bagian kecil yang tidak terbaca dari jauh.
const KECIL := ["pangkal", "soffit", "ventilasi", "pipa_atap", "lampu"]

class Rm:
	var bentuk: int; var i: int; var s: float; var za: float; var w: float; var t: float; var d: float; var g: int; var depan: int; var warna: Color; var n: int; var tr: Transform3D; var naik: float

var modul: Dictionary = RUMAH
var berkas := F + "Rumah.glb"
var kumpulan: Array = SET
var gaya: Array = [3, 9]
var kecil: Array = KECIL
var bayang: Array = ["cerobong"]
static var faktor := 1.0                                  # menurut mutu (setelan.gd): kusen setipis satu piksel lebih baik dilukis daripada dibangun
var jangkau := 96.0
var lod0 := 24.0
var peta: Peta
var rumah: Array[Rm] = []
var _sel := {}
var _jadi := {}                                           # no rumah -> { nama modul: PackedFloat32Array }
var _dekat := {}                                          # no rumah -> tingkat yang sedang tampil
var _mm := {}                                             # nama -> [MultiMesh LOD0, LOD1]
var _acu := Vector3(1e9, 0, 0)
var _antre: PackedInt32Array = []


static func dinding(n: int) -> int:
	var q := KotaDekat.acak(n, 31)
	return 0 if q < 0.34 else 1 if q < 0.50 else 2 if q < 0.64 else 3 if q < 0.74 else 4 if q < 0.88 else 5


static func jendela(n: int) -> int:
	var d := dinding(n)
	var q := KotaDekat.acak(n, 32)
	if d == 4:
		return 4
	if d == 5:
		return 4 if q < 0.55 else 5
	return 0 if q < 0.32 else 1 if q < 0.58 else 2 if q < 0.72 else 3 if q < 0.88 else 5


func pasang(p: Peta) -> void:
	peta = p
	var g: Node = load(berkas).instantiate()
	for nm: String in modul:
		var j: int = modul[nm][0]
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/modul.gdshader")
		KotaDekat.isi_bahan(sm, p.derau)
		var uk := _ukuran(nm)
		sm.set_shader_parameter("acuan", uk[0])
		sm.set_shader_parameter("bukaan", uk[1])
		sm.set_shader_parameter("jenis", j)
		_mm[nm] = []
		for l in range(2):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = true
			mm.mesh = PerabotKota.mesh_custom((g.find_child("SM_%s_LOD%d" % [nm, l], true, false) as MeshInstance3D).mesh)
			var x := MultiMeshInstance3D.new()
			x.multimesh = mm
			x.material_override = sm
			x.name = "%s_%d" % [nm, l]
			x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nm in bayang else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(x)
			_mm[nm].append(mm)
	g.free()
	for b in range(kumpulan.size()):
		var data: PackedFloat32Array = p._set[kumpulan[b]]["data"]
		for i in range(data.size() / 20):
			var o := i * 20
			var gy := int(data[o + 16] + 0.5)
			if not gy in gaya:
				continue
			var x := Rm.new()
			var pt := Vector3(data[o + 3], data[o + 7], data[o + 11])
			var k := Stasiun.koord(pt)
			x.bentuk = b; x.i = i; x.s = Stasiun.bungkus(k.x); x.za = k.y; x.naik = k.z; x.g = gy; x.depan = int(data[o + 17] + 0.5)
			x.w = Vector3(data[o], data[o + 4], data[o + 8]).length()
			x.t = Vector3(data[o + 1], data[o + 5], data[o + 9]).length()
			x.d = Vector3(data[o + 2], data[o + 6], data[o + 10]).length()
			x.warna = Color(data[o + 12], data[o + 13], data[o + 14]); x.n = int(fposmod(data[o + 15], 1.0) * 1024.0 + 0.5)
			x.tr = Transform3D(Basis(Vector3(data[o], data[o + 4], data[o + 8]) / x.w, Vector3(data[o + 1], data[o + 5], data[o + 9]) / x.t, Vector3(data[o + 2], data[o + 6], data[o + 10]) / x.d), pt)
			var q := Vector2i(int(floor(x.s / SEL)), int(floor(x.za / SEL)))
			if not _sel.has(q):
				_sel[q] = PackedInt32Array()
			_sel[q].append(rumah.size())
			rumah.append(x)


## [ukuran acuan modul, bukaan (setengah lebar, y bawah, y atas)]
func _ukuran(nm: String) -> Array:
	if nm in JENDELA:
		return [Vector2(3.4, 2.9), BUKA["jendela"]]
	if nm in PINTU:
		return [Vector2(3.4, 2.9), BUKA["pintu"]]
	if nm == "garasi":
		return [Vector2(5.5, 3.0), BUKA["garasi"]]
	return [Vector2.ONE, Vector3.ZERO]


## Penulis satu bagian: tulis.call(nama, basis, letak, ukuran, lebar muka, u, y, nomor petak, nomor lantai).
func _penulis(x: Rm, out: Dictionary) -> Callable:
	var kb := PackedByteArray()
	kb.resize(16)
	return func(nm: String, b: Basis, o: Vector3, uk: Vector2, w: float, u: float, y: float, bi := 0, fi := 0) -> void:
		var t := x.tr * Transform3D(b, o)
		kb.encode_half(0, uk.x); kb.encode_half(2, uk.y); kb.encode_half(4, w); kb.encode_half(6, x.t); kb.encode_half(8, u); kb.encode_half(10, y)
		if not out.has(nm):
			out[nm] = PackedFloat32Array()
		out[nm].append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z,
			x.warna.r, x.warna.g, x.warna.b, x.n / 1024.0, kb.decode_float(0), kb.decode_float(4), kb.decode_float(8), float(x.g + 16 * int(modul[nm][1]) + 512 * (bi & 63) + 32768 * mini(fi, 63))])


func _sekitar(s: float, za: float, r: float) -> PackedInt32Array:
	var h := PackedInt32Array()
	var m := int(ceil(r / SEL))
	var kol := int(ceil(Stasiun.KEL / SEL))
	var c := Vector2i(int(floor(s / SEL)), int(floor(za / SEL)))
	for a in range(c.x - m, c.x + m + 1):
		for b in range(c.y - m, c.y + m + 1):
			for dx in [0, kol, -kol]:                            # sambungan keliling di s = +-3.141,6
				if _sel.has(Vector2i(a + dx, b)):
					h.append_array(_sel[Vector2i(a + dx, b)])
	return h


## Muka samping yang tertutup rumah sebelah (rumah deret).
func _tertutup(no: int, luar: Vector3, jarak: float, lebar: float) -> bool:
	var x := rumah[no]
	var p := luar * (jarak + 0.3)
	for j in _sekitar(x.s, x.za, SEL * 0.5):
		var y := rumah[j]
		if j != no and absf(Stasiun.bungkus(x.s + p.x - y.s)) < y.w * 0.5 and absf(x.za + p.z - y.za) < y.d * 0.5 and y.t > x.t * 0.7 and (y.d if absf(luar.x) > 0.5 else y.w) > lebar * 0.8:
			return true
	return false


func _susun(no: int) -> Dictionary:
	var x := rumah[no]
	var out := {}
	var a := func(k: int) -> float: return KotaDekat.acak(x.n, k)
	var tulis := _penulis(x, out)
	var hw := x.w * 0.5
	var hd := x.d * 0.5
	var jd: String = JENDELA[jendela(x.n)]
	var pt: String = PINTU[int(a.call(33) * 4.0)]
	var tutup := []
	# muka: kanan, luar, jarak, lebar, nomor versi web, arah hitung petak (+1 bila kanan searah sumbu +s atau +za)
	for m in [[Vector3.RIGHT, Vector3.BACK, hd, x.w, 2, 1], [Vector3.LEFT, Vector3.FORWARD, hd, x.w, 1, -1], [Vector3.FORWARD, Vector3.RIGHT, hw, x.d, 4, -1], [Vector3.BACK, Vector3.LEFT, hw, x.d, 3, 1]]:
		var kn: Vector3 = m[0]
		var lr: Vector3 = m[1]
		var w: float = m[3]
		var b := Basis(kn, Vector3.UP, lr)
		var o: Vector3 = lr * m[2]
		var depan: bool = m[4] == x.depan
		var ttp: bool = not depan and x.g == 3 and _tertutup(no, lr, m[2], w)
		tutup.append(ttp)
		if ttp:
			tulis.call("polos", b, o, Vector2(w, x.t), w, 0.0, 0.0)
			continue
		var nb := maxi(1, roundi(w / 3.4)) if x.g == 3 else 1
		var bay := w / nb
		var nf := (int(floor((x.t - 2.82) / 2.9 + 0.001)) + 1 if x.t >= 2.82 else 0) if x.g == 3 else 0
		var ub := 1e9                                              # tengah pintu di muka ini
		if x.g == 9:
			tulis.call("garasi" if depan else "polos", b, o, Vector2(w, x.t), w, 0.0, 0.0)
			ub = 0.0 if depan else 1e9
		for i in range(nb):
			var u := -w * 0.5 + (i + 0.5) * bay
			var bu: int = i if m[5] > 0 else nb - 1 - i
			for f in range(nf):
				if depan and f == 0 and bu == nb / 2:
					ub = u
					tulis.call(pt, b, o + kn * u, Vector2(bay, 2.9), w, u, 0.0, bu, 0)
				else:
					tulis.call(jd, b, o + kn * u + Vector3.UP * f * 2.9, Vector2(bay, 2.9), w, u, f * 2.9, bu, f)
		if x.g == 3 and x.t - nf * 2.9 > 0.02:
			tulis.call("polos", b, o + Vector3.UP * nf * 2.9, Vector2(w, x.t - nf * 2.9), w, 0.0, nf * 2.9)
		# fondasi dan papan air, putus di depan pintu
		var lp := 0.5 + 0.13 if x.g == 3 else minf(w - 1.0, 3.0) * 0.5 + 0.14
		if x.g == 3 and pt == "pintu_b" and depan:
			lp = 0.97
		var ruas := [[-w * 0.5, w * 0.5]] if ub > 1e8 else [[-w * 0.5, ub - lp], [ub + lp, w * 0.5]]
		for r in ruas:
			var p: float = r[1] - r[0]
			if p < 0.05:
				continue
			var ut: float = (r[0] + r[1]) * 0.5
			tulis.call("fondasi", b, o + kn * ut, Vector2(p + (0.06 if ub > 1e8 else 0.0), 1.0), w, ut, 0.0)
			if x.g == 3 and dinding(x.n) < 4:
				tulis.call("pangkal", b, o + kn * ut, Vector2(p, 1.0), w, ut, 0.0)
		if depan and x.g == 3 and nf > 0:
			var sd := 1.0 if a.call(41) < 0.5 else -1.0
			tulis.call("lampu", b, o + kn * (ub + sd * (lp + 0.28)) + Vector3.UP * 1.72, Vector2.ONE, w, ub, 1.72)
	# papan sudut
	if dinding(x.n) < 4:
		for q in [[1, 1, Basis(Vector3.RIGHT, Vector3.UP, Vector3.BACK), 0, 2], [1, -1, Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT), 1, 2], [-1, -1, Basis(Vector3.LEFT, Vector3.UP, Vector3.FORWARD), 1, 3], [-1, 1, Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), 0, 3]]:
			tulis.call("sudut", q[2], Vector3(q[0] * hw, 0.25, q[1] * hd), Vector2(1.0, x.t - 0.25), 1.0, 0.0, 0.25)
	_atap(x, tulis, tutup, a)
	return out


func _atap(x: Rm, tulis: Callable, tutup: Array, a: Callable) -> void:
	var hw := x.w * 0.5
	var hd := x.d * 0.5
	var t := x.t
	if x.bentuk == 3:                                            # atap datar garasi: lisplang keliling
		for m in [[Vector3.RIGHT, Vector3.BACK, hd, x.w], [Vector3.LEFT, Vector3.FORWARD, hd, x.w], [Vector3.FORWARD, Vector3.RIGHT, hw, x.d], [Vector3.BACK, Vector3.LEFT, hw, x.d]]:
			tulis.call("lisplang", Basis(m[0], Vector3.UP, m[1]), m[1] * (m[2] + 0.03) + Vector3.UP * (t + 0.012), Vector2(m[3] + 0.06, 1.0), m[3], 0.0, t)
		return
	var ry := 0.0                                               # tinggi bubungan
	if x.bentuk == 0 or x.bentuk == 1:
		var pz := x.bentuk == 0                                  # bubungan searah x (pelana) atau z (pelana-z)
		var tb: float = 0.34 if pz else 0.30                     # tinggi atap (bagian tinggi dinding)
		var lebih: float = 0.06 if pz else 0.05                   # tritisan bawah (bagian kedalaman)
		var ujung: float = 0.03 if pz else 0.02                   # tritisan ujung
		var da := x.d if pz else x.w                              # kedalaman tegak lurus bubungan
		var pj := x.w if pz else x.d
		var ye := (1.0 - tb * lebih / 0.5) * t
		var lari := (0.5 + lebih) * da
		ry = (1.0 + tb) * t
		var mir := atan2(ry - ye, lari)
		var ax := Vector3.RIGHT if pz else Vector3.BACK
		for sg: float in [-1.0, 1.0]:
			var lr := (Vector3.BACK if pz else Vector3.RIGHT) * sg
			var kn := Vector3.UP.cross(lr)
			tulis.call("lisplang", Basis(kn, Vector3.UP, lr), lr * lari + Vector3.UP * ye, Vector2(pj * (1.0 + 2.0 * ujung), 1.0), pj, 0.0, ye)
			tulis.call("soffit", Basis(kn, Vector3.UP, lr), lr * da * 0.5 + Vector3.UP * (ye - 0.17), Vector2(pj * (1.0 + 2.0 * ujung), lebih * da), pj, 0.0, ye)
			var luar := ax * sg                                    # ujung pelana
			var sisi := Vector3.UP.cross(luar)
			var ttp: bool = tutup[(2 if sg > 0 else 3) if pz else (0 if sg > 0 else 1)]
			if not ttp:
				tulis.call("segitiga", Basis(sisi, Vector3.UP, luar), luar * pj * 0.5 + Vector3.UP * t, Vector2(da, ry - t), da, 0.0, t)
				if ry - t > 1.9:
					tulis.call("ventilasi", Basis(sisi, Vector3.UP, luar), luar * pj * 0.5 + Vector3.UP * (t + (ry - t) * 0.34), Vector2.ONE, da, 0.0, t)
				for q: float in [-1.0, 1.0]:                          # lisplang miring
					var naik := (sisi * -q * cos(mir) + Vector3.UP * sin(mir))
					var x_ := naik if q < 0 else -naik
					var y_ := luar.cross(x_)
					var pjg := lari / cos(mir)
					tulis.call("lisplang", Basis(x_, y_, luar), luar * pj * (0.5 + ujung) + sisi * q * lari * 0.5 + Vector3.UP * (ye + ry) * 0.5, Vector2(pjg, 1.0), pj, q * lari * 0.5, ye)
		var bx := ax
		tulis.call("bubungan", Basis(bx, Vector3.UP, bx.cross(Vector3.UP)), Vector3.UP * (ry + 0.012), Vector2(pj * (1.0 + 2.0 * ujung), 1.0), pj, tan(mir), ry)
	else:                                                       # perisai
		var e := 0.53
		var ye := 0.985 * t
		ry = 1.3 * t
		for m in [[Vector3.RIGHT, Vector3.BACK, x.d, x.w], [Vector3.LEFT, Vector3.FORWARD, x.d, x.w], [Vector3.FORWARD, Vector3.RIGHT, x.w, x.d], [Vector3.BACK, Vector3.LEFT, x.w, x.d]]:
			var lr: Vector3 = m[1]
			tulis.call("lisplang", Basis(m[0], Vector3.UP, lr), lr * m[2] * e + Vector3.UP * ye, Vector2(m[3] * 2.0 * e, 1.0), m[3], 0.0, ye)
			tulis.call("soffit", Basis(m[0], Vector3.UP, lr), lr * m[2] * 0.5 + Vector3.UP * (ye - 0.17), Vector2(m[3] * 2.0 * e, m[2] * (e - 0.5)), m[3], 0.0, ye)
		tulis.call("bubungan", Basis(Vector3.RIGHT, Vector3.UP, Vector3.BACK), Vector3.UP * (ry + 0.012), Vector2(x.w * 0.36, 1.0), x.w, (ry - ye) / (x.d * e), ry)
		var nd := Vector3(0, x.d * e, ry - ye).normalized()        # normal bidang depan (y, z)
		for sx: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:                           # jurai: dari sudut tritisan ke ujung bubungan
				var p0 := Vector3(sx * x.w * e, ye, sz * x.d * e)
				var p1 := Vector3(sx * x.w * 0.18, ry, 0.0)
				var n1 := Vector3(0, x.d * e, sz * (ry - ye)).normalized()
				var n2 := Vector3(sx * (ry - ye), x.w * (e - 0.18), 0).normalized()
				var up := (n1 + n2).normalized()
				var dr := (p1 - p0).normalized()
				up = (up - dr * up.dot(dr)).normalized()
				var c := clampf(n1.dot(up), 0.2, 1.0)
				tulis.call("bubungan", Basis(dr, up, dr.cross(up)), (p0 + p1) * 0.5 + up * 0.012, Vector2(p0.distance_to(p1), 1.0), x.w, sqrt(1.0 - c * c) / c, ye)
	# cerobong dan pipa ventilasi
	if a.call(42) < 0.55:
		var u: float = (0.22 + 0.16 * a.call(43)) * (1.0 if a.call(44) < 0.5 else -1.0)
		if x.bentuk == 2:
			u *= 0.35
		var o := Vector3(u * x.w, ry, 0) if x.bentuk != 1 else Vector3(0, ry, u * x.d)
		tulis.call("cerobong", Basis.IDENTITY if x.bentuk != 1 else Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), o, Vector2.ONE, x.w, 0.0, ry)
	var nz := 0.5 if x.depan != 2 else -0.5                      # sisi belakang rumah
	var sr := 0.18 + 0.2 * float(a.call(45))
	var by := lerpf(ry, t, 0.42)
	var op := Vector3((sr - 0.28) * x.w, by, nz * 0.42 * x.d) if x.bentuk != 1 else Vector3(0.42 * 0.5 * x.w * (1.0 if x.depan == 3 else -1.0), by, (sr - 0.28) * x.d)
	if x.bentuk != 2:
		tulis.call("pipa_atap", Basis.IDENTITY, op, Vector2.ONE, x.w, 0.0, ry)


func _tandai(no: int, dekat: bool) -> void:
	var x := rumah[no]
	var c := x.warna
	c.a = x.n / 1024.0 + (1.0 if dekat else 0.0)
	(peta._set[kumpulan[x.bentuk]]["jauh"] as MultiMeshInstance3D).multimesh.set_instance_color(x.i, c)


func perbarui(p: Vector3, semua := false) -> void:
	var cam := get_viewport().get_camera_3d()
	var mt := cam.global_position if cam else p
	if mt.distance_to(_acu) < 1.5 and _antre.is_empty():
		return
	_acu = mt
	var k := Stasiun.koord(mt)
	var perlu := {}
	_antre.clear()
	if k.z < 120.0:
		var s := Stasiun.bungkus(k.x)
		for no in _sekitar(s, k.y, jangkau * faktor + 10.0):
			var x := rumah[no]
			var d := Vector3(maxf(absf(Stasiun.bungkus(x.s - s)) - x.w * 0.5, 0.0), maxf(k.z - x.t, 0.0), maxf(absf(x.za - k.y) - x.d * 0.5, 0.0)).length()
			if d > jangkau * faktor * (1.06 if _dekat.has(no) else 1.0):
				continue
			if _jadi.has(no):
				perlu[no] = 0 if d < lod0 * maxf(faktor, 0.7) else 1
			else:
				_antre.append(no)
	var kerja := _antre.size() if semua else 3
	while kerja > 0 and not _antre.is_empty():
		var no := _antre[-1]
		_antre.remove_at(_antre.size() - 1)
		_jadi[no] = _susun(no)
		perlu[no] = 1
		kerja -= 1
		_acu = Vector3.INF                                       # panggilan berikutnya menghitung ulang tingkat rincinya
	if perlu == _dekat:
		return
	for no in _dekat:
		if not perlu.has(no):
			_tandai(no, false)
	for no in perlu:
		if not _dekat.has(no):
			_tandai(no, true)
	_dekat = perlu
	for nm: String in modul:
		var buf := [PackedFloat32Array(), PackedFloat32Array()]
		var kc: bool = nm in kecil
		for no in perlu:
			if _jadi[no].has(nm) and not (kc and perlu[no] == 1):
				buf[perlu[no]].append_array(_jadi[no][nm])
		for l in range(2):
			var mm: MultiMesh = _mm[nm][l]
			mm.instance_count = buf[l].size() / 20
			if mm.instance_count > 0:
				mm.buffer = buf[l]
	if _jadi.size() > 1500:                                       # buang hitungan rumah yang sudah jauh
		for no in _jadi.keys():
			if not perlu.has(no):
				_jadi.erase(no)
