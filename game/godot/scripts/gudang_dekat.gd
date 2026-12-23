class_name GudangDekat
extends RumahDekat
## Kompleks utilitas dan spaceport dari dekat: gudang, hanggar, unit pendingin atap, rak pipa, cerobong, dan tangki, disusun dari modul Blender
## (assets/industri/Industri.glb) di atas kotak dan tabung versi web. Letak dan ukuran tidak berubah.

const G := "res://assets/industri/"
const BAGIAN := {"jendela_pita": [0, 31], "pintu_gulung": [10, 31], "pintu_orang": [10, 31], "kisi_udara": [10, 31], "tepi_atap": [5, 31], "alas_beton": [5, 31], "sudut_seng": [6, 31], "pipa_air": [6, 31], "unit_atap": [12, 31], "kipas_atap": [10, 31],
	"tangga_panjat": [10, 31], "rak_pipa": [5, 31], "portal_rak": [10, 31], "tiang_rak": [6, 31], "alas_tiang": [10, 31], "pita_cerobong": [5, 31], "tiang_pagar": [10, 31], "tangki_badan": [12, 31], "tangki_cincin": [10, 31], "tangki_puncak": [10, 31], "tangki_bawah": [10, 31], "polos": [4, 31]}


func _init() -> void:
	modul = BAGIAN
	berkas = G + "Industri.glb"
	kumpulan = ["gedung_flat", "gedung_silo"]
	gaya = [4, 10, 6]
	kecil = ["alas_tiang", "kisi_udara", "pintu_orang", "tangki_bawah"]
	bayang = ["unit_atap", "rak_pipa", "tangki_cincin"]
	jangkau = 85.0
	lod0 = 28.0


func _ukuran(nm: String) -> Array:
	return [Vector2(6.0, 3.0), Vector3(2.52, 0.4, 2.0)] if nm == "jendela_pita" else [Vector2.ONE, Vector3.ZERO]


func _susun(no: int) -> Dictionary:
	var x := rumah[no]
	var out := {}
	var a := func(k: int) -> float: return KotaDekat.acak(x.n, k)
	var tulis := _penulis(x, out)
	var hw := x.w * 0.5
	var hd := x.d * 0.5
	if x.g == 6:
		_tangki(x, tulis, a)
		return out
	if x.w < 1.3 and x.d < 1.3:                                   # tiang rak pipa
		tulis.call("tiang_rak", Basis.IDENTITY, Vector3.ZERO, Vector2(1, x.t), 1.0, 0.0, 0.0)
		tulis.call("alas_tiang", Basis.IDENTITY, Vector3.ZERO, Vector2.ONE, 1.0, 0.0, 0.0)
		return out
	if x.t < 1.4 and x.naik > 5.0 and minf(x.w, x.d) < 1.8:        # rak pipa
		var mx := x.w > x.d
		var p := maxf(x.w, x.d)
		var b := Basis.IDENTITY if mx else Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT)
		tulis.call("rak_pipa", b, Vector3.ZERO, Vector2(p, 1.0), p, 0.0, 0.0)
		var m := maxi(2, int(p / 6.0))
		for i in range(m + 1):
			tulis.call("portal_rak", b, b.x * (-p * 0.5 + 0.2 + (p - 0.4) * i / m), Vector2.ONE, p, 0.0, 0.0)
		return out
	if x.t <= 3.6 and x.naik > 1.0 and x.w <= 6.2 and x.d <= 6.2:   # unit pendingin atap
		tulis.call("unit_atap", Basis.IDENTITY if x.w >= x.d else Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3.ZERO, Vector2(maxf(x.w, x.d), minf(x.w, x.d)), x.w, 0.0, 0.0)
		return out
	var cerobong := x.w < 7.2 and x.d < 7.2 and x.t > 20.0
	var muka := [[Vector3.RIGHT, Vector3.BACK, hd, x.w], [Vector3.LEFT, Vector3.FORWARD, hd, x.w], [Vector3.FORWARD, Vector3.RIGHT, hw, x.d], [Vector3.BACK, Vector3.LEFT, hw, x.d]]
	var pintu := int(a.call(51) * 4.0)                            # muka yang berpintu gulung
	for i in range(4):
		var m: Array = muka[i]
		var kn: Vector3 = m[0]
		var lr: Vector3 = m[1]
		var w: float = m[3]
		var b := Basis(kn, Vector3.UP, lr)
		var o: Vector3 = lr * m[2]
		var atas := 0.0
		if x.t > 3.6 and w > 4.0 and not cerobong:
			var nb := maxi(1, roundi(w / 6.0))
			atas = 3.0
			for q in range(nb):
				var u := -w * 0.5 + (q + 0.5) * w / nb
				tulis.call("jendela_pita", b, o + kn * u + Vector3.UP * (x.t - 3.0), Vector2(w / nb, 3.0), w, u, x.t - 3.0, q, 0)
		tulis.call("polos", b, o, Vector2(w, x.t - atas), w, 0.0, 0.0)
		tulis.call("tepi_atap", b, o + Vector3.UP * x.t, Vector2(w + 0.09, 1.0), w, 0.0, x.t)
		if x.naik < 1.0 and x.t > 2.0:
			tulis.call("alas_beton", b, o, Vector2(w + 0.1, 1.0), w, 0.0, 0.0)
		if x.t > 3.6 and w > 9.0 and not cerobong:
			var np := maxi(1, int(w / 14.0))
			for q in range(np + 1):
				var u := -w * 0.5 + 0.45 + (w - 0.9) * q / np
				tulis.call("pipa_air", b, o + kn * u + Vector3.UP * (0.9 if x.naik < 1.0 else 0.0), Vector2(1.0, x.t - (1.1 if x.naik < 1.0 else 0.2)), w, u, 0.0)
		if x.naik < 1.0 and x.t > 5.9 and not cerobong:
			var u := (float(a.call(52 + i)) - 0.5) * maxf(w - 9.0, 0.0)
			if (i == pintu or i == (pintu + 1) % 4 and a.call(58) < 0.5) and w > 8.5 and x.t > 7.9:
				tulis.call("pintu_gulung", b, o + kn * u, Vector2.ONE, w, u, 0.0, i, 0)
				tulis.call("pintu_orang", b, o + kn * (u + (3.9 if u < 0.0 else -3.9)), Vector2.ONE, w, u, 0.0, i, 0)
			elif w > 6.0:
				tulis.call("pintu_orang", b, o + kn * u, Vector2.ONE, w, u, 0.0, i, 0)
				tulis.call("kisi_udara", b, o + kn * (u + (2.4 if u < 0.0 else -2.4)) + Vector3.UP * 1.5, Vector2.ONE, w, u, 0.0, i, 0)
			elif w > 2.5:
				tulis.call("kisi_udara", b, o + Vector3.UP * 1.5, Vector2.ONE, w, 0.0, 0.0, i, 0)
		if i == (pintu + 2) % 4 and x.t > 5.0:
			var y := 0.0
			var u := w * 0.5 - 1.6 if not cerobong else 0.0
			while y + 3.0 <= x.t + 0.4:
				tulis.call("tangga_panjat", b, o + kn * u + Vector3.UP * (y + (0.0 if x.naik > 1.0 else 0.3)), Vector2.ONE, w, u, y)
				y += 3.0
		if cerobong:
			var y := x.t * 0.32
			while y < x.t - 4.0:
				tulis.call("pita_cerobong", b, o + Vector3.UP * y, Vector2(w + 2.2, 1.0), w, 0.0, y)
				for q in range(6):
					tulis.call("tiang_pagar", b, o + kn * (-w * 0.5 - 1.05 + (w + 2.1) * q / 5.0) + Vector3.UP * y, Vector2.ONE, w, 0.0, y)
				y += x.t * 0.32
	for q in [[1, 1, Basis(Vector3.RIGHT, Vector3.UP, Vector3.BACK)], [1, -1, Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT)], [-1, -1, Basis(Vector3.LEFT, Vector3.UP, Vector3.FORWARD)], [-1, 1, Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT)]]:
		var y := 0.9 if x.naik < 1.0 and x.t > 2.0 else 0.0
		tulis.call("sudut_seng", q[2], Vector3(q[0] * hw, y, q[1] * hd), Vector2(1.0, x.t - y), 1.0, 0.0, y)
	if not cerobong and x.t > 5.0 and x.w > 9.0 and x.d > 9.0:      # ventilator turbin, tidak di bawah blok atas
		for q in range(int(a.call(60) * 4.0)):
			var p := Vector2((float(a.call(61 + q)) - 0.5) * (x.w - 3.0), (float(a.call(66 + q)) - 0.5) * (x.d - 3.0))
			if not _di_bawah(no, x.s + p.x, x.za + p.y, x.naik + x.t):
				tulis.call("kipas_atap", Basis.IDENTITY, Vector3(p.x, x.t, p.y), Vector2.ONE, x.w, 0.0, x.t)
	return out


func _di_bawah(no: int, s: float, za: float, tinggi: float) -> bool:
	for j in _sekitar(s, za, 10.0):
		var y := rumah[j]
		if j != no and y.naik > tinggi - 0.5 and absf(Stasiun.bungkus(y.s - s)) < y.w * 0.5 + 0.8 and absf(y.za - za) < y.d * 0.5 + 0.8:
			return true
	return false


func _tangki(x: Rm, tulis: Callable, a: Callable) -> void:
	var k := x.w / 7.5
	var sk := Basis.IDENTITY.scaled(Vector3.ONE * k)
	var yaw := Basis(Vector3.UP, TAU * float(a.call(51)))
	tulis.call("tangki_badan", Basis.IDENTITY, Vector3.ZERO, Vector2(x.w * 0.5, x.d * 0.5), TAU * x.w * 0.5, 0.0, 0.0)
	tulis.call("tangki_cincin", yaw * sk, Vector3.UP * x.t * 0.985, Vector2.ONE, x.w, 0.0, x.t)
	tulis.call("tangki_puncak", yaw * sk, Vector3.UP * x.t * 1.3, Vector2.ONE, x.w, 0.0, x.t * 1.3)
	tulis.call("tangki_bawah", yaw * sk, Vector3.ZERO, Vector2.ONE, x.w, 0.0, 0.0)
	var y := 0.0
	var lr := yaw * Vector3.LEFT
	while y + 3.0 <= x.t + 0.6:
		tulis.call("tangga_panjat", Basis(Vector3.UP.cross(lr), Vector3.UP, lr), lr * x.w * 0.5 + Vector3.UP * y, Vector2.ONE, x.w, 0.0, y)
		y += 3.0
