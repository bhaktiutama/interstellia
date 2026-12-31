class_name KawasanOrang
extends RefCounted
## Orang di dua kawasan New York (tambahan di luar versi web, docs/app/kawasan-new-york.md). Pejalan versi web hanya melewati jalan trem dan jalan besar, jadi
## jalan kecil di dalam blok sepi. Di sini ada pejalan yang mengitari tiap blok, orang yang berdiri mengobrol atau membeli di mesin dan lapak, dan orang yang
## duduk di bangku. Cyberpunk paling ramai malam hari, modern future siang sampai petang. Saat hujan sebagian pulang, sisanya berpayung.

const AS_S := [[-232.0, -186.0, -113.5, -57.0, -12.0], [262.0, 307.5, 367.0, 424.0, 470.0]]      # as jalan tiap kawasan
const AS_ZA := [[262.0, 319.5, 376.0, 439.0, 494.0], [262.0, 305.5, 367.5, 433.5, 486.0]]
const JAUH := 135.0
const MAKS := 110
var orang: Orang
var _kw: Kawasan
var _isi: Array = [null, null]
var _dekat: Array = []
var _t := 0.0
var _kini := -1


func pasang(peta: Peta, o: Orang) -> void:
	orang = o
	_kw = peta.kawasan


## Titik di trotoar pada sisi blok yang menghadap jalan: 1,4 sampai 1,65 m dari dinding, atau 6,1 m dari as jalan bila tidak ada bangunan.
func _trotoar(a: Vector2, ke_dalam: Vector2) -> Vector2:
	var t := 3.0
	while t < 11.0 and _kw._atap(a.x + ke_dalam.x * t, a.y + ke_dalam.y * t, -1) < 0.5:
		t += 0.35
	return a + ke_dalam * (clampf(maxf(t - 1.65, minf(5.9, t - 1.4)), 4.4, 9.0) if t < 11.0 else 6.1)


func _susun(j: int) -> Array:
	var rn := RandomNumberGenerator.new()
	rn.seed = 9107 + j * 311
	var r := []
	var sg: Array = AS_S[j]
	var zg: Array = AS_ZA[j]
	for a in range(4):
		for b in range(4):
			var s0: float = sg[a]
			var s1: float = sg[a + 1]
			var z0: float = zg[b]
			var z1: float = zg[b + 1]
			var kd := Kawasan.kadar(j, (s0 + s1) * 0.5, (z0 + z1) * 0.5)
			if kd < 0.15:
				continue
			var jl := PackedVector2Array()
			var dl: Array[Vector2] = []                             # arah ke dalam blok di tiap titik
			for sisi in [[Vector2(s0 + 6.1, z0), Vector2(s1 - 6.1, z0), Vector2(0, 1)], [Vector2(s1, z0 + 6.1), Vector2(s1, z1 - 6.1), Vector2(-1, 0)], [Vector2(s1 - 6.1, z1), Vector2(s0 + 6.1, z1), Vector2(0, -1)], [Vector2(s0, z1 - 6.1), Vector2(s0, z0 + 6.1), Vector2(1, 0)]]:
				var m := int((sisi[1] as Vector2).distance_to(sisi[0]) / 3.0) + 1
				for i in range(m + 1):
					jl.append(_trotoar((sisi[0] as Vector2).lerp(sisi[1], float(i) / m), sisi[2]))
					dl.append(sisi[2])
			for lewat in range(2):                                 # haluskan lekuk di celah antarbangunan
				var x := jl.duplicate()
				for i in range(jl.size()):
					x[i] = (jl[i - 1] + jl[i] * 2.0 + jl[(i + 1) % jl.size()]) * 0.25
				jl = x
			for i in range(jl.size()):                              # menjauh dari sudut bangunan yang menjorok
				for coba in range(14):
					var kena := false
					for o in [Vector2.ZERO, Vector2(0.7, 0), Vector2(-0.7, 0), Vector2(0, 0.7), Vector2(0, -0.7), Vector2(0.0, 1.5), Vector2(0.0, -1.5), Vector2(1.5, 0.0), Vector2(-1.5, 0.0)]:
						kena = kena or _kw._atap(jl[i].x + o.x, jl[i].y + o.y, -1) > 0.5
					if not kena:
						break
					jl[i] -= dl[i] * 0.25
			var pj := PackedFloat32Array([0.0])
			for i in range(jl.size()):
				pj.append(pj[i] + jl[i].distance_to(jl[(i + 1) % jl.size()]))
			var n := int(pj[jl.size()] / (6.5 if j == 0 else 9.0) * kd)
			for i in range(n):
				var laju := rn.randf_range(0.85, 1.35) * (1.0 if rn.randf() < 0.5 else -1.0)
				var u := rn.randf() * pj[jl.size()]
				var berdua := rn.randf() < 0.28                      # sebagian berjalan berdua
				for d in range(2 if berdua else 1):
					var f := _satu(rn, 0.0, 0.0, 0.0, 0)
					f.merge({"jl": jl, "pj": pj, "u": u, "lat": rn.randf_range(-0.28, 0.28) if not berdua else 0.34 - 0.68 * d})
					f["laju"] = laju
					r.append(f)
	# berdiri: di depan mesin jual, lapak, kios, tiang informasi; mengobrol di depan lobi
	for q in [["cy_mesin_a", 0.75, 0.50], ["cy_mesin_bb", 0.75, 0.50], ["cy_lapak", 1.75, 0.95], ["cy_terminal", 0.80, 0.40], ["md_kios", 1.75, 0.95], ["md_totem", 0.80, 0.40], ["md_pengisi", 0.70, 0.25]]:
		_di_benda(r, rn, j, q[0], q[1], q[2], 1)
	_di_benda(r, rn, j, "md_bangku", 0.86, 0.45, 2)
	return r


## Orang yang memakai benda kawasan: berdiri menghadapnya, atau duduk membelakanginya (bangku); sebagian ditemani teman mengobrol.
func _di_benda(r: Array, rn: RandomNumberGenerator, j: int, nm: String, z: float, peluang: float, pose: int) -> void:
	if not _kw.peta._set.has(nm):
		return
	var d: PackedFloat32Array = _kw.peta._set[nm]["data"]
	for i in range(0, d.size(), 16):
		var o := Vector3(d[i + 3], d[i + 7], d[i + 11])
		var k := Stasiun.koord(o)
		if rn.randf() > peluang or Kawasan.kadar(j, Stasiun.bungkus(k.x), k.y) <= 0.0:
			continue
		var bs := Basis(Vector3(d[i], d[i + 4], d[i + 8]), Vector3(d[i + 1], d[i + 5], d[i + 9]), Vector3(d[i + 2], d[i + 6], d[i + 10])).orthonormalized()
		var up := Stasiun.atas(o)
		var hd := atan2(bs.z.dot(Vector3(up.y, -up.x, 0.0)), bs.z.z)
		if pose == 2:
			for g in [-0.62, 0.05, 0.70]:
				if rn.randf() < 0.55:
					var w := Stasiun.koord(o + bs * Vector3(g, 0, z))
					r.append(_satu(rn, w.x, w.y, hd, 2))
			continue
		var x := rn.randf_range(-0.25, 0.25)
		var w := Stasiun.koord(o + bs * Vector3(x, 0, z))
		if rn.randf() < 0.45:                                    # dua orang saling bicara di dekatnya
			var v := Stasiun.koord(o + bs * Vector3(x + 0.95, 0, z + 0.12))
			var ah := atan2(Stasiun.bungkus(v.x - w.x), v.y - w.y)
			r.append(_satu(rn, w.x, w.y, ah, 3))
			r.append(_satu(rn, v.x, v.y, ah + PI, 1))
		else:
			r.append(_satu(rn, w.x, w.y, hd + PI, 1))


func _satu(rn: RandomNumberGenerator, s: float, za: float, hd: float, pose: int) -> Dictionary:
	return {"s": s, "za": za, "hd": hd, "pose": pose, "laju": 0.0, "fase": rn.randf(), "tokoh": rn.randi() % 14, "benih": rn.randi() % 256, "thr": rn.randf(), "payung": rn.randf() < 0.72}


static func ramai(j: int, jam: float) -> float:
	if j == 0:                                               # kawasan malam: puncaknya pukul 19 sampai 1
		return 0.34 + 0.66 * maxf(smoothstep(16.5, 19.5, jam), 1.0 - smoothstep(1.0, 3.5, jam))
	return 0.16 + 0.70 * smoothstep(6.5, 9.0, jam) * (1.0 - smoothstep(21.0, 23.5, jam)) + 0.14 * smoothstep(16.0, 18.0, jam) * (1.0 - smoothstep(20.0, 22.0, jam))


func perbarui(dt: float, k: Vector3, jam: float, hujan: float) -> void:
	_t -= dt
	var p := Vector2(Stasiun.bungkus(k.x), k.y)
	if _t <= 0.0:                                              # sekali sedetik: siapa saja yang cukup dekat
		_t = 1.0
		_kini = -1
		_dekat = []
		for j in range(2):
			if k.z < 150.0 and Vector2(Stasiun.bungkus(k.x - Kawasan.PUSAT[j].x), k.y - Kawasan.PUSAT[j].y).length() < 260.0:
				_kini = j
		if _kini < 0:
			if not orang.tamu_kawasan.is_empty():
				orang.tamu_kawasan = []
			return
		if _isi[_kini] == null:
			_isi[_kini] = _susun(_kini)
		var am := ramai(_kini, jam) * (1.0 - 0.45 * smoothstep(0.1, 0.4, hujan)) * orang.pengali
		var urut := []
		for f in _isi[_kini]:
			if f["thr"] > am or (f["pose"] == 2 and hujan > 0.15):
				continue
			if f["pose"] == 0:
				_di_jalur(f, 0.0)
			var d := Vector2(Stasiun.bungkus(f["s"] - p.x), f["za"] - p.y).length()
			if d < JAUH:
				urut.append([d, f])
		if urut.size() > MAKS:
			urut.sort_custom(func(a, b) -> bool: return a[0] < b[0])
			urut.resize(MAKS)
		for q in urut:
			_dekat.append(q[1])
	if _kini < 0:
		return
	var a := []
	for f in _dekat:
		if f["pose"] == 0:
			_di_jalur(f, dt)
		var pay: bool = hujan > 0.12 and f["payung"] and f["pose"] != 2
		a.append([fposmod(f["s"], Stasiun.KEL), f["za"], f["hd"], f["pose"], absf(f["laju"]), f["fase"], f["tokoh"], f["benih"], 0.0, 1.0 if pay else 0.0])
	orang.tamu_kawasan = a


func _di_jalur(f: Dictionary, dt: float) -> void:
	var jl: PackedVector2Array = f["jl"]
	var pj: PackedFloat32Array = f["pj"]
	var n := jl.size()
	f["u"] = fposmod(f["u"] + f["laju"] * dt, pj[n])
	f["fase"] = fmod(f["fase"] + absf(f["laju"]) * dt / 1.25, 1.0)
	var i := clampi(pj.bsearch(f["u"]) - 1, 0, n - 1)
	var a := jl[i]
	var b := jl[(i + 1) % n]
	var g := (b - a).normalized()
	var q: Vector2 = a.lerp(b, (f["u"] - pj[i]) / maxf(pj[i + 1] - pj[i], 0.01)) + Vector2(g.y, -g.x) * f["lat"]
	var tuju := atan2(g.x, g.y) + (PI if f["laju"] < 0.0 else 0.0)
	f["hd"] = lerp_angle(f["hd"], tuju, minf(1.0, dt * 4.0)) if dt > 0.0 else tuju
	f["s"] = q.x
	f["za"] = q.y
