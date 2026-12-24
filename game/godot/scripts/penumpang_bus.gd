class_name PenumpangBus
extends Node3D
## Penunggu halte dan penumpang bus di sekitar pemain (versi web copper8.md 38e). Halte dalam 80 m berisi 0 sampai 4 penunggu menurut jam; bus terdekat berisi
## sampai 14 penumpang dan seorang sopir. Saat pintu terbuka, yang sampai tujuan turun satu per satu lewat pintu belakang lalu pergi, penunggu naik lewat pintu depan
## ke kursi kosong. Pintu ditahan sampai semua lewat, paling lama 25 detik.
## Dua kerangka: "h" = halte (x searah laju bus, z ke jalan), "b" = bus (x sisi pintu, z maju); berpindah saat bus diam di halte.

const LANTAI := 0.36
const SETENGAH := 1.27
const PINTU := [4.75, -0.5]                               # depan, belakang
const TROTOAR := 2.22                                     # x di kerangka bus: 0,6 m di balik kerb
const BANGKU := [-0.72, 0.0, 0.72]
const BERDIRI := [Vector2(0.05, 1.9), Vector2(0.0, -1.5), Vector2(-0.05, 0.9), Vector2(0.02, -2.2)]
const JAUH := 140.0

var lalu: LaluLintas
var peta: Peta
var pemain
var orang: Orang
var aksi                                                   # AksiStasiun: kursi pemain di bus
var kursi: Array = []                                      # [x, z, y]
var halte: Array = []                                      # {s, za, dir, w: penunggu, b: bangku}
var kini: LaluLintas.Bus
var isi := {}                                              # Bus -> penumpangnya (disimpan supaya bus yang sama berisi orang yang sama)
var pernah := {"naik": 0, "turun": 0}
var _halte_bus := {}                                       # Lajur -> indeks halte
var _kolam: Array = []                                     # simpul orang yang bisa dipakai lagi
var _rn := RandomNumberGenerator.new()
var _dudukan: Array = []
var _semua: Array = []
var _cs := -1
var _ck := 0.0
var _cd := 0.0
var _sopir: Dictionary


func pasang(m) -> void:
	lalu = m.lalu
	peta = m.peta
	pemain = m.player
	orang = m.orang
	aksi = m.aksi
	_rn.seed = 38038
	for z: float in [1.9, 1.1, 0.3, -0.5, -1.3]:
		for x: float in [-0.98, -0.55]:
			kursi.append([x, z, LANTAI])
	for z: float in [2.2, 1.4]:
		for x: float in [0.98, 0.55]:
			kursi.append([x, z, LANTAI])
	for z: float in [3.3, -2.6]:
		for x: float in [-0.98, -0.55, 0.55, 0.98]:
			kursi.append([x, z, LANTAI + 0.70 * 0.55])
	for z: float in [-3.75, -4.55]:
		for x: float in [-0.98, -0.55, 0.55, 0.98]:
			kursi.append([x, z, LANTAI + 0.22])
	for x: float in [-0.98, -0.49, 0.0, 0.49, 0.98]:
		kursi.append([x, -5.28, 0.58])
	for l in lalu.lajur:
		var a := []
		for q in l.halte:
			a.append(halte.size())
			halte.append({"s": q[2], "za": q[3], "dir": l.dir, "w": [], "b": [null, null, null], "wr": 0.35 + 0.65 * _rn.randf(), "lagi": 0.0, "siap": false, "dekat": false})
		if not a.is_empty():
			_halte_bus[l] = a
	var d: Array = Tokoh.muat()["tokoh"]
	for i in range(d.size()):
		if d[i]["nama"] in ["budi", "lili"]:
			continue
		_semua.append(i)
		if not d[i]["nama"] in ["sari", "amina", "marta"]:     # rok dan mantel tidak dirancang untuk duduk
			_dudukan.append(i)


# ---------- orang ----------
func _baru() -> Dictionary:
	return {"tokoh": _dudukan[_rn.randi() % _dudukan.size()], "benih": _rn.randi() % 256, "m": "pergi", "f": "h", "h": null, "x": 0.0, "z": 0.0, "y": 0.0, "hd": 0.0, "muka": 0.0,
			"pose": 1, "fase": _rn.randf(), "jalan": [], "kursi": -1, "ke": 0, "t": 0.0, "sp": 1.0, "bangku": -1, "simpul": null, "ex": 1.0}


func _simpul(q: Dictionary) -> Node3D:
	if q["simpul"]:
		return q["simpul"]
	var n: Node3D
	if _kolam.is_empty():
		n = Node3D.new()
		for l in range(4):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = Tokoh.jaring(q["tokoh"], l)
			mm.instance_count = 1
			mm.set_instance_transform(0, Transform3D())
			var g := MultiMeshInstance3D.new()
			g.multimesh = mm
			g.visibility_range_begin = [0.0, 9.0, 26.0, 70.0][l]
			g.visibility_range_end = [9.0, 26.0, 70.0, JAUH][l]
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l == 1 or l == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.add_child(g)
	else:
		n = _kolam.pop_back()
		for l in range(4):
			n.get_child(l).multimesh.mesh = Tokoh.jaring(q["tokoh"], l)
		n.visible = true
	q["simpul"] = n
	return n


func _lepas(q: Dictionary) -> void:
	q["m"] = "pergi"
	if q["simpul"]:
		var n: Node3D = q["simpul"]
		if n.get_parent():
			n.get_parent().remove_child(n)
		_kolam.append(n)
		q["simpul"] = null


func _tampil(q: Dictionary, B: LaluLintas.Bus) -> void:
	var n := _simpul(q)
	var induk: Node3D = B.simpul if q["f"] == "b" else self
	if n.get_parent() != induk:
		if n.get_parent():
			n.get_parent().remove_child(n)
		induk.add_child(n)
	if q["f"] == "b":
		n.transform = Transform3D(Basis(Vector3.UP, q["hd"]), Vector3(q["x"], q["y"], q["z"]))
	else:
		var h: Dictionary = q["h"]
		var s: float = h["s"] + q["x"] * h["dir"]
		var za: float = h["za"] + q["z"] * h["dir"]
		n.transform = Stasiun.di(s, za, peta.tinggi(s, za), q["hd"])
	var klip: int = [0, 1, 3][q["pose"]]
	for l in range(4):
		n.get_child(l).multimesh.set_instance_custom_data(0, Color(klip + 16 * q["benih"], q["fase"], 0.0, 0.0))


func _hadap(q: Dictionary, dx: float, dz: float) -> float:
	return atan2(dx, dz) if q["f"] == "b" else atan2(dx * q["h"]["dir"], dz * q["h"]["dir"])


func _pindah(q: Dictionary, f: String) -> void:            # hanya saat bus diam di halte (_ck, _cd dari _tiba)
	if q["f"] == f:
		return
	var x: float = q["x"]
	var z: float = q["z"]
	q["x"] = _ck - z if f == "b" else _cd + z
	q["z"] = x - _cd if f == "b" else _ck - x
	q["f"] = f


## Jalan ke titik berikut [x, z, kerangka, y]; true bila titik terakhir tercapai.
func _jalan(q: Dictionary, dt: float) -> bool:
	var P: Array = q["jalan"]
	if P.is_empty():
		return true
	var p: Array = P[0]
	_pindah(q, p[2])
	var d := Vector2(p[0] - q["x"], p[1] - q["z"])
	var st: float = 1.3 * q["sp"] * dt
	q["pose"] = 0
	q["fase"] = fmod(q["fase"] + st / 1.25, 1.0)
	q["y"] = p[3]
	var j := d.length()
	if j > 1e-3:
		q["hd"] = _hadap(q, d.x, d.y)
	if j <= st:
		q["x"] = p[0]
		q["z"] = p[1]
		P.pop_front()
		return P.is_empty()
	q["x"] += d.x / j * st
	q["z"] += d.y / j * st
	return false


# ---------- halte ----------
func ramai() -> float:
	return clampf(Orang.ramai(GameState.jam(), 0) * orang.pengali, 0.0, 1.0)


func _tunggu(h: Dictionary, q: Dictionary, baru := true) -> void:
	q["m"] = "tunggu"
	q["f"] = "h"
	q["h"] = h
	q["y"] = 0.0
	q["jalan"] = []
	q["t"] = 2.0 + _rn.randf() * 10.0
	q["bangku"] = -1
	var k: int = h["b"].find(null)
	if baru and k >= 0 and _rn.randf() < 0.45:
		h["b"][k] = q
		q["bangku"] = k
		q["x"] = BANGKU[k]
		q["z"] = -0.45
		q["muka"] = atan2(0.0, h["dir"])
		q["pose"] = 2
	else:
		if baru:
			q["x"] = -2.6 + _rn.randf() * 5.2
			q["z"] = 0.2 + _rn.randf() * 1.3
		q["muka"] = atan2(-0.6 * h["dir"], h["dir"]) + (_rn.randf() - 0.5) * 0.8
		q["pose"] = 1
	q["hd"] = q["muka"]


func _halte(h: Dictionary, dt: float) -> void:
	var mau := int(4.99 * ramai() * h["wr"])
	if not h["siap"]:
		h["siap"] = true
		for i in range(mau):
			var q := _baru()
			_tunggu(h, q)
			h["w"].append(q)
	h["lagi"] -= dt
	if h["w"].size() < mau and h["lagi"] < 0.0:
		h["lagi"] = 15.0 + _rn.randf() * 35.0
		var q := _baru()
		q["m"] = "datang"
		q["h"] = h
		q["x"] = 22.0 if _rn.randf() < 0.5 else -22.0
		q["z"] = 0.9 + _rn.randf() * 0.6
		q["sp"] = 0.9 + _rn.randf() * 0.25
		q["jalan"] = [[-1.0 + _rn.randf() * 2.0, 0.6 + _rn.randf() * 0.8, "h", 0.0]]
		h["w"].append(q)
	for q: Dictionary in h["w"].duplicate():
		match q["m"]:
			"datang":
				if _jalan(q, dt):
					_tunggu(h, q, false)
			"tunggu":
				q["fase"] = fmod(q["fase"] + dt * 0.12, 1.0)
				if q["pose"] == 1:
					q["t"] -= dt
					if q["t"] < 0.0:
						q["t"] = 5.0 + _rn.randf() * 12.0
						q["hd"] = q["muka"] + (_rn.randf() - 0.5) * 0.9
			"pulang":
				if _jalan(q, dt):
					_lepas(q)
					h["w"].erase(q)
					continue
		_tampil(q, null)


func _bubar(h: Dictionary) -> void:
	for q in h["w"]:
		_lepas(q)
	h["w"].clear()
	h["b"] = [null, null, null]
	h["siap"] = false


# ---------- bus ----------
func _letak(i: int) -> Array:
	return [BERDIRI[i - 100].x, BERDIRI[i - 100].y, LANTAI] if i >= 100 else kursi[i]


func _terpakai(B: LaluLintas.Bus, i: int) -> bool:
	if aksi.naik_bus == B and i == 12:                        # kursi pemain
		return true
	for q in isi[B]:
		if q["kursi"] == i:
			return true
	return false


func _kursi_kosong(B: LaluLintas.Bus, dekat: float) -> int:
	var c := []
	for i in range(kursi.size()):
		if not _terpakai(B, i):
			c.append([absf(kursi[i][1] - dekat) + _rn.randf() * 2.5, i])
	if not c.is_empty():
		c.sort_custom(func(a, b): return a[0] < b[0])
		return c[_rn.randi() % mini(3, c.size())][1]
	for k in range(BERDIRI.size()):
		if not _terpakai(B, 100 + k):
			return 100 + k
	return -1


func _duduk(q: Dictionary, i: int) -> void:
	var p := _letak(i)
	q["kursi"] = i
	q["m"] = "ikut"
	q["f"] = "b"
	q["jalan"] = []
	q["x"] = p[0]
	q["z"] = p[1]
	q["y"] = p[2]
	q["pose"] = 1 if i >= 100 else 2
	q["hd"] = (PI * 0.5 if p[0] <= 0.0 else -PI * 0.5) if i >= 100 else 0.0


func _ganti(B: LaluLintas.Bus) -> void:
	if kini:
		for q: Dictionary in isi[kini].duplicate():
			if q["m"] == "turun" or (q["m"] == "naik" and q["f"] == "h"):
				isi[kini].erase(q)
			elif q["m"] == "naik":
				_duduk(q, q["kursi"])
			_lepas(q)
			if q in isi[kini]:
				q["m"] = "ikut"
		_lepas(_sopir)
		kini.sibuk = false
	kini = B
	_cs = -1
	if B == null:
		return
	if not isi.has(B):
		isi[B] = []
		for k in range(mini(14, roundi(14.0 * ramai()))):
			var i := _kursi_kosong(B, -2.0 + _rn.randf() * 6.0)
			if i < 0 or i >= 100:
				break
			var q := _baru()
			_duduk(q, i)
			q["ke"] = B.si + 1 + _rn.randi() % 6
			isi[B].append(q)
	_sopir = _baru()
	_sopir["tokoh"] = _dudukan[0]
	_sopir["f"] = "b"
	_sopir["pose"] = 2
	_sopir["x"] = -0.62
	_sopir["y"] = 0.42
	_sopir["z"] = 4.42


## Pintu terbuka di halte h: turun dulu, lalu naik.
func _tiba(B: LaluLintas.Bus, h: Dictionary) -> void:
	_cs = B.si
	_ck = (B.kini[1] - h["za"]) * B.dir
	_cd = Stasiun.bungkus(B.kini[0] - h["s"]) * B.dir
	var nb := B.lajur.halte.size()
	var k := 0
	for q: Dictionary in isi[B]:
		if q["m"] == "ikut" and posmod(q["ke"] - B.si, nb) >= nb - 1 or q["m"] == "ikut" and q["ke"] == B.si:
			var p := _letak(q["kursi"])
			q["m"] = "turun"
			q["kursi"] = -1
			q["t"] = 0.4 + 1.2 * k + _rn.randf() * 0.8
			q["sp"] = 0.95 + _rn.randf() * 0.2
			q["ex"] = 1.0 if _rn.randf() < 0.5 else -1.0
			q["h"] = h
			q["jalan"] = [[p[0] * 0.2, p[1], "b", p[2]], [0.0, PINTU[1], "b", LANTAI], [SETENGAH - 0.25, PINTU[1], "b", LANTAI], [SETENGAH + 0.3, PINTU[1], "b", 0.10], [TROTOAR, PINTU[1], "b", 0.12]]
			k += 1
	var j := 0
	for q: Dictionary in h["w"].duplicate():
		if q["m"] != "tunggu" or _rn.randf() > 0.9:
			continue
		var i := _kursi_kosong(B, PINTU[0])
		if i < 0:
			break
		if q["bangku"] >= 0:
			h["b"][q["bangku"]] = null
			q["bangku"] = -1
		var p := _letak(i)
		q["m"] = "naik"
		q["kursi"] = i
		q["t"] = 0.6 + 1.3 * j + _rn.randf() * 0.8
		q["sp"] = 0.95 + _rn.randf() * 0.25
		q["ke"] = (B.si + 1 + _rn.randi() % 7) % nb
		q["jalan"] = [[_cd + PINTU[0], _ck - TROTOAR, "h", 0.0], [SETENGAH + 0.3, PINTU[0], "b", 0.12], [SETENGAH - 0.45, PINTU[0], "b", LANTAI], [0.0, minf(4.2, PINTU[0] - 0.5), "b", LANTAI], [0.0, p[1], "b", LANTAI], [p[0], p[1], "b", p[2]]]
		h["w"].erase(q)
		isi[B].append(q)
		j += 1


func _bus(B: LaluLintas.Bus, dt: float) -> void:
	var diam: bool = B.kini[4] > 0.0
	var h: Dictionary = halte[_halte_bus[B.lajur][B.si]] if _halte_bus.has(B.lajur) else {}
	if diam and B.pintu > 0.9 and _cs != B.si and not h.is_empty():
		_tiba(B, h)
	elif not diam:
		_cs = -1
	var sibuk := false
	for q: Dictionary in isi[B].duplicate():
		if q["m"] == "naik":
			if not diam:
				if q["f"] == "h":                                 # bus pergi sebelum sempat naik
					isi[B].erase(q)
					q["kursi"] = -1
					if q["h"]["dekat"]:
						_tunggu(q["h"], q, false)
						q["h"]["w"].append(q)
					else:
						_lepas(q)
					continue
				_duduk(q, q["kursi"])
			else:
				sibuk = true
				q["t"] -= dt
				if q["t"] > 0.0:
					q["pose"] = 1
				elif _jalan(q, dt):
					_duduk(q, q["kursi"])
					pernah["naik"] += 1
		elif q["m"] == "turun":
			if not diam and q["f"] == "b" and q["x"] < SETENGAH:
				_duduk(q, maxi(0, _kursi_kosong(B, 0.0)))
				q["ke"] = B.si
			else:
				sibuk = sibuk or q["f"] == "b"
				q["t"] -= dt
				if q["t"] <= 0.0 and _jalan(q, dt):
					_pindah(q, "h")
					pernah["turun"] += 1
					isi[B].erase(q)
					q["m"] = "pulang"
					q["y"] = 0.0
					q["jalan"] = [[q["x"] + q["ex"] * 3.0, 0.9 + _rn.randf() * 0.5, "h", 0.0], [q["ex"] * 24.0, 0.8 + _rn.randf() * 0.7, "h", 0.0]]
					q["h"]["w"].append(q)
					_tampil(q, B)
					continue
		else:
			q["fase"] = fmod(q["fase"] + dt * 0.12, 1.0)
		_tampil(q, B)
	_sopir["fase"] = fmod(_sopir["fase"] + dt * 0.12, 1.0)
	_tampil(_sopir, B)
	B.sibuk = sibuk and diam


func perbarui(dt: float) -> void:
	dt = minf(dt, 0.25)
	var k := Stasiun.koord(pemain.global_position)
	var bawah := k.z < 60.0
	for h: Dictionary in halte:
		var d := Vector2(Stasiun.bungkus(h["s"] - k.x), h["za"] - k.y).length()
		h["dekat"] = bawah and (d < 80.0 or (h["dekat"] and d < 110.0))
		if h["dekat"]:
			_halte(h, dt)
		elif h["siap"]:
			_bubar(h)
	var pilih: LaluLintas.Bus = aksi.naik_bus
	if pilih == null and bawah:
		var bd := JAUH
		for B in lalu.bus:
			if B.kini.is_empty() or not B.simpul.visible:
				continue
			var d := Vector2(Stasiun.bungkus(B.kini[0] - k.x), B.kini[1] - k.y).length() - (20.0 if B == kini else 0.0)
			if d < bd:
				bd = d
				pilih = B
	if pilih != kini:
		_ganti(pilih)
	if kini:
		_bus(kini, dt)


func _exit_tree() -> void:
	for n in _kolam:
		n.free()
	_kolam.clear()
