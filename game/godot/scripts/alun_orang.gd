class_name AlunOrang
extends RefCounted
## Pengunjung alun-alun kota (tambahan di luar versi web): duduk di bangku, mengobrol berdiri, dan berjalan memutar. Hanya alun-alun terdekat yang dihitung.
## Alun-alun dikenali dari kelompok tiang untaian lampu di peta, jadi letaknya selalu mengikuti versi web.

const JAUH := 170.0
var orang: Orang
var _peta: Peta
var _alun: Array = []                                     # {c: Vector2 (s, za), h: Vector2 setengah ukuran, isi: Array atau null}
var _kini := -1
var _t := 0.0


func pasang(peta: Peta, o: Orang) -> void:
	orang = o
	_peta = peta
	if not peta._set.has("p_bulbPole"):
		return
	var d: PackedFloat32Array = peta._set["p_bulbPole"]["data"]
	var p: Array[Vector2] = []
	for i in range(0, d.size(), 16):
		var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
		p.append(Vector2(k.x, k.y))
	var sudah := {}
	for i in range(p.size()):
		if sudah.has(i):
			continue
		sudah[i] = true
		var antre := [i]
		var a := Vector2.ZERO
		var b := Vector2.ZERO
		while not antre.is_empty():
			var q: Vector2 = p[antre.pop_back()]
			var r := Vector2(Stasiun.bungkus(q.x - p[i].x), q.y - p[i].y)
			a = a.min(r)
			b = b.max(r)
			for j in range(p.size()):
				if not sudah.has(j) and Vector2(Stasiun.bungkus(p[j].x - q.x), p[j].y - q.y).length_squared() < 200.0:
					sudah[j] = true
					antre.append(j)
		if b.x - a.x > 12.0 and b.y - a.y > 12.0:
			_alun.append({"c": p[i] + (a + b) * 0.5, "h": (b - a) * 0.5, "isi": null})


func _kosong(s: float, za: float, r: float) -> bool:
	for i in _peta._kol.get(Vector2i(posmod(int(floor(s / Peta.SEL_KOL)), 98), int(za / Peta.SEL_KOL)), PackedInt32Array()):
		var q: PackedFloat32Array = _peta._kol_data
		if absf(Stasiun.bungkus(q[i * 5] - s)) < q[i * 5 + 2] + r and absf(q[i * 5 + 1] - za) < q[i * 5 + 3] + r:
			return false
	return true


## Titik dan arah di persegi berjarak sisi x dari tepi alun-alun, u = meter dari sudut pertama.
static func _keliling(h: Vector2, u: float) -> Array:
	var pj := [2.0 * h.x, 2.0 * h.y, 2.0 * h.x, 2.0 * h.y]
	u = fposmod(u, 4.0 * (h.x + h.y))
	var i := 0
	while u > pj[i]:
		u -= pj[i]
		i += 1
	match i:
		0: return [Vector2(-h.x + u, -h.y), PI / 2]
		1: return [Vector2(h.x, -h.y + u), 0.0]
		2: return [Vector2(h.x - u, h.y), -PI / 2]
	return [Vector2(-h.x, h.y - u), PI]


func _susun(x: Dictionary, no: int) -> Array:
	var rn := RandomNumberGenerator.new()
	rn.seed = 7211 + no * 131
	var c: Vector2 = x["c"]
	var h: Vector2 = x["h"]
	var n := clampi(int(h.x * h.y * 4.0 / 28.0), 10, 56)
	var r := Plaza.di(c).duplicate()                         # yang memakai truk, panggung, meja, dan lapak (plaza.gd)
	n = n if r.is_empty() else mini(n, 26) + r.size()
	var bangku := []
	var d: PackedFloat32Array = _peta._set["p_bench"]["data"]
	for i in range(0, d.size(), 16):
		var o := Vector3(d[i + 3], d[i + 7], d[i + 11])
		var k := Stasiun.koord(o)
		if absf(Stasiun.bungkus(k.x - c.x)) < h.x + 2.0 and absf(k.y - c.y) < h.y + 2.0:
			var bs := Basis(Vector3(d[i], d[i + 4], d[i + 8]), Vector3(d[i + 1], d[i + 5], d[i + 9]), Vector3(d[i + 2], d[i + 6], d[i + 10]))
			var up := Stasiun.atas(o)
			var hd := atan2(bs.z.dot(Vector3(up.y, -up.x, 0.0)), bs.z.z)
			for g in [-0.45, 0.45]:
				var w := Stasiun.koord(o + bs * Vector3(g, 0, 0.05))
				bangku.append([w.x, w.y, hd])
	for i in range(bangku.size() - 1, 0, -1):
		var j := rn.randi() % (i + 1)
		var t = bangku[i]
		bangku[i] = bangku[j]
		bangku[j] = t
	for i in range(mini(bangku.size(), int((n - r.size()) * 0.38))):
		r.append(_satu(rn, bangku[i][0], bangku[i][1], bangku[i][2], 2))
	var batas := int(n * (0.72 if Plaza.di(c).is_empty() else 0.86))
	for coba in range(80):                                  # kelompok dua atau tiga orang yang mengobrol
		if r.size() >= batas:
			break
		var p := c + Vector2(rn.randf_range(-1, 1) * (h.x - 3.0), rn.randf_range(-1, 1) * (h.y - 3.0))
		if not _kosong(p.x, p.y, 1.5) or r.any(func(o): return Vector2(o["s"] - p.x, o["za"] - p.y).length_squared() < 5.0):
			continue
		var m := 2 + rn.randi() % 2
		var a0 := rn.randf() * TAU
		for i in range(m):
			var a := a0 + TAU * i / m + rn.randf_range(-0.2, 0.2)
			var jr := 0.58 if m == 2 else 0.72
			r.append(_satu(rn, p.x + sin(a) * jr, p.y + cos(a) * jr, a + PI, 3 if i == 0 or rn.randf() < 0.5 else 1))
	for coba in range(40):                                  # pejalan memutari alun-alun
		if r.size() >= n:
			break
		var hk := h - Vector2.ONE * rn.randf_range(2.2, minf(h.x, h.y) * 0.55)
		var bebas := true
		var u := 0.0
		while u < 4.0 * (hk.x + hk.y) and bebas:
			var q: Vector2 = c + _keliling(hk, u)[0]
			bebas = _kosong(q.x, q.y, 0.35)
			u += 1.0
		if bebas:
			var f := _satu(rn, c.x, c.y, 0.0, 0)
			f["hk"] = hk
			f["u"] = rn.randf() * 4.0 * (hk.x + hk.y)
			f["laju"] = rn.randf_range(0.85, 1.25) * (1.0 if rn.randf() < 0.5 else -1.0)
			r.append(f)
	return r


func _satu(rn: RandomNumberGenerator, s: float, za: float, hd: float, pose: int) -> Dictionary:
	return {"s": s, "za": za, "hd": hd, "pose": pose, "laju": 0.0, "fase": rn.randf(), "tokoh": rn.randi() % 14 if rn.randf() < 0.9 or pose == 2 else 14 + rn.randi() % 2, "benih": rn.randi() % 256, "thr": rn.randf()}


func perbarui(dt: float, k: Vector3, jam: float, hujan: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = 1.0
		_kini = -1
		var bd := JAUH
		for i in range(_alun.size()):
			var d := Vector2(Stasiun.bungkus(_alun[i]["c"].x - k.x), _alun[i]["c"].y - k.y).length()
			if d < bd and k.z < 150.0:
				bd = d
				_kini = i
	if _kini < 0:
		if not orang.tamu_alun.is_empty():
			orang.tamu_alun = []
		return
	var x: Dictionary = _alun[_kini]
	if x["isi"] == null:
		x["isi"] = _susun(x, _kini)
	# sore dan malam alun-alun paling ramai, lewat tengah malam tinggal beberapa orang
	var ramai := 0.10 + 0.75 * smoothstep(6.5, 9.5, jam) * (1.0 - smoothstep(22.0, 24.0, jam)) + 0.15 * smoothstep(16.0, 18.0, jam) * (1.0 - smoothstep(21.5, 23.0, jam))
	ramai *= (1.0 - 0.85 * smoothstep(0.1, 0.4, hujan)) * orang.pengali
	var a := []
	for f in x["isi"]:
		if f["thr"] > ramai:
			continue
		if f["pose"] == 0:
			f["u"] += f["laju"] * dt
			f["fase"] = fmod(f["fase"] + absf(f["laju"]) * dt / 1.25, 1.0)
			var q := _keliling(f["hk"], f["u"])
			f["s"] = x["c"].x + q[0].x
			f["za"] = x["c"].y + q[0].y
			var tuju: float = q[1] + (PI if f["laju"] < 0.0 else 0.0)
			f["hd"] = lerp_angle(f["hd"], tuju, minf(1.0, dt * 4.0))
		a.append([fposmod(f["s"], Stasiun.KEL), f["za"], f["hd"], f["pose"], absf(f["laju"]), f["fase"], f["tokoh"], f["benih"], f.get("naik", 0.0)])
	orang.tamu_alun = a
