class_name Burung
extends Node3D
## Kawanan burung, angsa berformasi V, dan merpati di plaza (rumus versi web, copper6.md 2.11).

const PUSAT := [[40.70, 647.39], [124.0, 229.0], [84.0, 229.0]]
var peta: Peta
var pemain
var pengali := 1.0
var _rn := RandomNumberGenerator.new()
var _kawan: Array = []                                    # tiap kawanan: {s, za, h, vs, vz, vh, tujuan, alt, ph, luncur}
var _v := {}
var _grup: Array = []
var _mm := {}
var _t := 0.0


func pasang(p: Peta, pl) -> void:
	peta = p
	pemain = pl
	_rn.seed = 230707
	var a: Node = load("res://assets/satwa/Burung.glb").instantiate()
	for q in [["SM_merpati", 0.0, 0.158, 0.028], ["SM_merpati_jauh", 0.0, 0.158, 0.028], ["SM_kecil", 1.0, 0.030, 0.018], ["SM_angsa", 1.0, 0.055, 0.074]]:
		var b := ShaderMaterial.new()
		b.shader = load("res://shaders/burung.gdshader")
		b.set_shader_parameter("derau", peta.derau)
		b.set_shader_parameter("selalu", q[1])
		b.set_shader_parameter("tinggi_bahu", q[2])
		b.set_shader_parameter("bahu", q[3])
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = (a.find_child(q[0], true, false) as MeshInstance3D).mesh
		mm.instance_count = 160
		mm.visible_instance_count = 0
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = b
		n.custom_aabb = AABB(Vector3(-1010, -1010, -4100), Vector3(2020, 2020, 8200))
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if q[0] == "SM_merpati_jauh" or q[0] == "SM_merpati" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		_mm[q[0]] = mm
	a.free()
	for i in range(3):
		var k := []
		for j in range(_rn.randi_range(15, 40)):
			k.append({})
		_kawan.append({"b": k, "ada": false})
	var pst: Array = PUSAT.duplicate()
	for q in peta.h["spots"]:
		if q["k"] == "baseball":
			pst.append([q["s"] - 60.0, q["za"] - 70.0])
	for c in pst:
		var n := 8 + int(_rn.randf() * 13.0)
		var m := []
		for i in range(n):
			var r := 0.3 * sqrt(i + 0.5) * 1.6
			var w := i * 2.39996
			m.append({"s": c[0] + cos(w) * r, "za": c[1] + sin(w) * r, "h": 0.0, "hd": _rn.randf() * TAU, "st": "diam", "t": _rn.randf() * 2.0, "fase": _rn.randf(), "corak": 1 if _rn.randf() < 0.08 else (2 if _rn.randf() < 0.14 else 0), "sk": _rn.randf_range(0.93, 1.07), "vs": 0.0, "vz": 0.0, "vh": 0.0, "mt": 0.0, "kp": 0.0, "op": 0.0})
		_grup.append({"s": c[0], "za": c[1], "m": m, "terbang": 0.0, "arah": 1.0})


func perbarui(dt: float, hujan: float) -> void:
	dt = minf(dt, 0.1)
	_t += dt
	var j := GameState.jam()
	var siang := j > 6.0 and j < 18.5 and hujan < 0.3 and pengali > 0.0
	var k := Stasiun.koord(pemain.global_position)
	_kawanan(dt, siang, k)
	_formasi(dt, siang, k)
	_merpati(dt, siang, k)


# ---------- kawanan ----------
## Pusat kawanan terdekat dari (s, za) di kerangka stasiun, INF bila tidak ada yang terbang.
func pusat(s: float, za: float) -> Vector3:
	var bd := 1e9
	var r := Vector3.INF
	for q in _kawan:
		if q["ada"]:
			var d := Vector2(Stasiun.bungkus(q["cs"] - s), q["cz"] - za).length()
			if d < bd:
				bd = d
				r = Stasiun.pos(q["cs"], q["cz"], q["b"][0]["p"].y)
	return r


func _tujuan(q: Dictionary, k: Vector3) -> void:
	var a := _rn.randf() * TAU
	var r := _rn.randf_range(60.0, 250.0)
	q["ts"] = k.x + sin(a) * r
	q["tz"] = clampf(k.y + cos(a) * r, 200.0, 7800.0)
	q["alt"] = _rn.randf_range(70.0, 100.0) if q["tz"] > 250.0 and q["tz"] < 2550.0 else _rn.randf_range(18.0, 45.0)


func _kawanan(dt: float, siang: bool, k: Vector3) -> void:
	var mm: MultiMesh = _mm["SM_kecil"]
	var n := 0
	for q in _kawan:
		if not siang:
			q["ada"] = false
			continue
		if q["ada"]:
			var d := Vector2(Stasiun.bungkus(q["cs"] - k.x), q["cz"] - k.y).length()
			if d > 480.0:
				q["ada"] = false
			elif Vector2(Stasiun.bungkus(q["ts"] - q["cs"]), q["tz"] - q["cz"]).length() < 25.0:
				_tujuan(q, k)
		if not q["ada"]:
			var a := _rn.randf() * TAU
			var r := _rn.randf_range(150.0, 300.0)
			var s0 := k.x + sin(a) * r
			var z0 := clampf(k.y + cos(a) * r, 200.0, 7800.0)
			_tujuan(q, k)
			for b in q["b"]:
				b["p"] = Vector3(s0 + _rn.randf_range(-6, 6), q["alt"] + _rn.randf_range(-3, 3), z0 + _rn.randf_range(-6, 6))
				b["v"] = Vector3(_rn.randf_range(-1, 1), 0, _rn.randf_range(-1, 1)).normalized() * 9.0
				b["ph"] = _rn.randf() * TAU
				b["lc"] = 0.0
			q["cs"] = s0
			q["cz"] = z0
			q["ada"] = true
		var c := Vector3.ZERO
		var vr := Vector3.ZERO
		for b in q["b"]:
			c += b["p"]
			vr += b["v"]
		c /= q["b"].size()
		vr /= q["b"].size()
		q["cs"] = c.x
		q["cz"] = c.z
		var ke := Vector3(q["ts"] - c.x, 0, q["tz"] - c.z).normalized()
		for b in q["b"]:
			var p: Vector3 = b["p"]
			var v: Vector3 = b["v"]
			var a := 0.08 * (c - p) + 0.4 * (vr - v) + 3.0 * ke
			for x in range(4):                                # tetangga acak cukup untuk menjaga jarak
				var o: Vector3 = p - q["b"][_rn.randi() % q["b"].size()]["p"]
				var l := o.length_squared()
				if l > 0.0001 and l < 4.0:
					a += 6.0 * o / l * 2.0
			a.y = 0.08 * (c.y - p.y) + 0.15 * (q["alt"] - p.y) + (a.y if absf(a.y) > 2.0 else 0.0) * 0.3
			v += a * dt
			var hz := Vector2(v.x, v.z)
			hz = hz.normalized() * clampf(hz.length(), 6.0, 12.0)
			v = Vector3(hz.x, clampf(v.y, -3.0, 3.0), hz.y)
			p += v * dt
			p.y = maxf(p.y, 3.0)
			b["p"] = p
			b["v"] = v
			if b["lc"] > 0.0:
				b["lc"] -= dt
			elif _rn.randf() < 0.15 * dt:
				b["lc"] = _rn.randf_range(1.0, 2.5)
			b["ph"] += 15.0 * dt
			var kp := 0.12 if b["lc"] > 0.0 else 0.75 * sin(b["ph"])
			if n < 160:
				var t := Stasiun.di(p.x, p.z, p.y, atan2(v.x, v.z)) * Transform3D(Basis(Vector3.RIGHT, -0.7 * atan2(v.y, hz.length())).scaled(Vector3.ONE * 1.15), Vector3.ZERO)
				mm.set_instance_transform(n, t)
				mm.set_instance_custom_data(n, Color(kp, 0, 1, 50))
				n += 1
	mm.visible_instance_count = n


# ---------- angsa ----------
func _formasi(dt: float, siang: bool, k: Vector3) -> void:
	var mm: MultiMesh = _mm["SM_angsa"]
	if not siang:
		_v = {}
		mm.visible_instance_count = 0
		return
	if _v.is_empty() or Vector2(Stasiun.bungkus(_v["s"] - k.x), _v["za"] - k.y).length() > 1300.0:
		var a := _rn.randf() * TAU
		var r := _rn.randf_range(700.0, 1000.0)
		_v = {"s": k.x + sin(a) * r, "za": clampf(k.y + cos(a) * r, 300.0, 7700.0), "h": _rn.randf_range(150.0, 250.0), "n": _rn.randi_range(7, 15), "hd": a + PI + _rn.randf_range(-0.4, 0.4)}
	_v["hd"] += sin(0.07 * _t) * 0.004 * dt * 60.0 * 0.05
	if _v["za"] < 250.0 and cos(_v["hd"]) < 0.0 or _v["za"] > 7750.0 and cos(_v["hd"]) > 0.0:
		_v["hd"] = PI - _v["hd"]
	var f := Vector2(sin(_v["hd"]), cos(_v["hd"]))
	_v["s"] += f.x * 13.0 * dt
	_v["za"] += f.y * 13.0 * dt
	for i in range(_v["n"]):
		var rank := ceili(i / 2.0)
		var sisi := 1.0 if i % 2 else -1.0
		var bl := rank * 4.5 * cos(0.61) + 0.6 * sin(0.5 * _t + i)
		var sm := sisi * rank * 4.5 * sin(0.61)
		var s: float = _v["s"] - f.x * bl + f.y * sm
		var z: float = _v["za"] - f.y * bl - f.x * sm
		var kp := 0.10 if sin(0.21 * _t) > 0.6 else 0.55 * sin(5.5 * _t - 0.5 * rank + i * 0.7)
		mm.set_instance_transform(i, Stasiun.di(s, z, _v["h"] + 0.8 * sin(0.3 * _t + i), _v["hd"]).scaled_local(Vector3.ONE * 1.1))
		mm.set_instance_custom_data(i, Color(kp, 0, 1, 50))
	mm.visible_instance_count = _v["n"]


# ---------- merpati ----------
func _merpati(dt: float, siang: bool, k: Vector3) -> void:
	var dk: MultiMesh = _mm["SM_merpati"]
	var jh: MultiMesh = _mm["SM_merpati_jauh"]
	var n := 0
	var m := 0
	for g in _grup:
		var d := Vector2(Stasiun.bungkus(g["s"] - k.x), g["za"] - k.y).length()
		if not siang or d > 160.0:
			continue
		var kaget: float = 12.0 if pemain.kendaraan else 6.0
		for b in g["m"]:
			if g["terbang"] <= 0.0 and Vector2(Stasiun.bungkus(b["s"] - k.x), b["za"] - k.y).length() < kaget and k.z < 6.0 and pemain.velocity.length() > 0.6 or g.get("paksa", false):
				g["paksa"] = false
				g["terbang"] = 0.01
				g["arah"] = 1.0 if _rn.randf() < 0.5 else -1.0
				for c in g["m"]:
					c["st"] = "siap"
					c["t"] = _rn.randf() * 0.3
				break
		if g["terbang"] > 0.0:
			g["terbang"] += dt
			var semua := true
			for b in g["m"]:
				semua = semua and not b["st"] in ["siap", "naik", "lingkar", "turun"]
			if semua:
				g["terbang"] = 0.0
		for i in range(g["m"].size()):
			var b: Dictionary = g["m"][i]
			_satu(b, g, i, dt, k, kaget)
			var dd := Vector3(Stasiun.bungkus(b["s"] - k.x), b["h"] - k.z, b["za"] - k.y).length()
			var tanah := peta.tinggi(b["s"], b["za"])
			var up := Basis(Vector3.RIGHT, 0.05 if b["op"] < 0.5 else -0.5 * atan2(b["vh"], 6.0))
			var t := Stasiun.di(b["s"], b["za"], tanah + b["h"], b["hd"]) * Transform3D(up.scaled(Vector3.ONE * b["sk"]), Vector3.ZERO)
			var fs: float = b["fase"]
			var kepala := (-0.025 + 0.055 * smoothstep(0.0, 0.3, fs) if fs < 0.3 else 0.03 - 0.055 * (fs - 0.3) / 0.7) if b["st"] == "jalan" else 0.0
			var cu := Color(b["kp"], sin(fs * TAU) if b["st"] == "jalan" else 0.0, b["op"] + 2.0 * b["corak"], floorf(50.0 + kepala * 1000.0) + clampf(b["mt"], 0.0, 0.98))
			if dd < 14.0 and n < 160:
				dk.set_instance_transform(n, t)
				dk.set_instance_custom_data(n, cu)
				n += 1
			elif m < 160:
				jh.set_instance_transform(m, t)
				jh.set_instance_custom_data(m, cu)
				m += 1
	dk.visible_instance_count = n
	jh.visible_instance_count = m


func _satu(b: Dictionary, g: Dictionary, i: int, dt: float, k: Vector3, kaget: float) -> void:
	b["t"] -= dt
	match b["st"]:
		"diam", "matuk", "jalan", "balik":
			b["op"] = 0.0
			b["mt"] = 0.0
			if b["st"] == "jalan":
				b["s"] += sin(b["hd"]) * 0.32 * dt
				b["za"] += cos(b["hd"]) * 0.32 * dt
				b["fase"] = fmod(b["fase"] + 3.5 * dt, 1.0)
			elif b["st"] == "matuk":
				b["mt"] = pow(sin(PI * fmod(maxf(b["t"], 0.0), 0.42) / 0.42), 2.0)
			elif b["st"] == "balik":
				b["hd"] += b["kp"] * dt
			for o in g["m"]:
				var ds: float = b["s"] - o["s"]
				var dz: float = b["za"] - o["za"]
				var l := sqrt(ds * ds + dz * dz)
				if l > 0.001 and l < 0.28:
					b["s"] += ds / l * (0.28 - l) * 0.5
					b["za"] += dz / l * (0.28 - l) * 0.5
			if b["t"] <= 0.0:
				var x := _rn.randf()
				b["kp"] = 0.0
				if x < 0.42:
					b["st"] = "matuk"
					b["t"] = 0.42 * _rn.randi_range(1, 4)
				elif x < 0.70:
					b["st"] = "jalan"
					b["t"] = _rn.randf_range(0.6, 2.4)
					var ke := Vector2(g["s"] - b["s"], g["za"] - b["za"])
					if ke.length() > 3.0:
						b["hd"] = atan2(ke.x, ke.y)
				elif x < 0.84:
					b["st"] = "balik"
					b["t"] = _rn.randf_range(0.3, 0.7)
					b["kp"] = _rn.randf_range(-3.0, 3.0)
				else:
					b["st"] = "diam"
					b["t"] = _rn.randf_range(0.5, 2.0)
		"siap":
			if b["t"] <= 0.0:
				b["st"] = "naik"
				b["t"] = 0.9
				b["op"] = 1.0
				b["mt"] = 0.0
				var a := Vector2(Stasiun.bungkus(b["s"] - k.x), b["za"] - k.y).normalized().rotated(_rn.randf_range(-0.5, 0.5))
				b["vs"] = a.x * 1.5
				b["vz"] = a.y * 1.5
				b["vh"] = 3.2
				b["r"] = _rn.randf_range(10.0, 14.0)
				b["ah"] = _rn.randf_range(5.0, 8.0)
		"naik":
			var a := Vector2(b["vs"], b["vz"])
			a = a.normalized() * minf(a.length() + 6.0 * dt, 7.0)
			b["vs"] = a.x
			b["vz"] = a.y
			b["vh"] = lerpf(b["vh"], 2.2, dt)
			b["kp"] = 1.05 * sin(TAU * 8.5 * _t + i)
			if b["t"] <= 0.0:
				b["st"] = "lingkar"
		"lingkar", "turun":
			var c := Vector2(b["s"] - g["s"], b["za"] - g["za"])
			var ingin := Vector2.ZERO
			var vh := 0.0
			if b["st"] == "lingkar":
				var r: float = maxf(c.length(), 0.5)
				var u := c / r
				ingin = Vector2(-u.y, u.x) * g["arah"] * 8.5 + u * (b["r"] - r) * 1.2
				vh = (b["ah"] - b["h"]) * 1.2
				b["kp"] = 0.85 * sin(TAU * 6.0 * _t + i)
				if g["terbang"] > 5.0 and Vector2(Stasiun.bungkus(g["s"] - k.x), g["za"] - k.y).length() > kaget + 8.0 or g["terbang"] > 30.0:
					b["st"] = "turun"
					b["t"] = 5.0
			else:
				var w := i * 2.39996
				var tj := Vector2(cos(w), sin(w)) * 0.48 * sqrt(i + 0.5) - c
				var d := tj.length()
				ingin = tj / maxf(d, 0.01) * minf(8.0, 1.1 * d + 0.4)
				vh = (maxf(0.0, 0.45 * d - 0.05) - b["h"]) * 2.5
				b["kp"] = 0.95 * sin(TAU * 7.5 * _t + i) + 0.2
				if d < 0.25 and b["h"] < 0.1 or b["t"] <= -4.0:
					b["st"] = "diam"
					b["t"] = _rn.randf_range(0.3, 1.5)
					b["h"] = 0.0
					b["op"] = 0.0
					b["kp"] = 0.0
					b["vh"] = 0.0
					return
			b["vs"] += (ingin.x - b["vs"]) * minf(1.0, 2.5 * dt)
			b["vz"] += (ingin.y - b["vz"]) * minf(1.0, 2.5 * dt)
			b["vh"] += (clampf(vh, -4.0, 3.0) - b["vh"]) * minf(1.0, 2.5 * dt)
	if b["op"] > 0.5:
		b["s"] += b["vs"] * dt
		b["za"] += b["vz"] * dt
		b["h"] = maxf(0.0, b["h"] + b["vh"] * dt)
		if absf(b["vs"]) + absf(b["vz"]) > 0.3:
			b["hd"] = lerp_angle(b["hd"], atan2(b["vs"], b["vz"]), minf(1.0, 8.0 * dt))


## Klakson membuat merpati dalam 30 m terbang.
func kejutkan(s: float, za: float, r := 30.0) -> void:
	for g in _grup:
		if g["terbang"] <= 0.0 and Vector2(Stasiun.bungkus(g["s"] - s), g["za"] - za).length() < r:
			g["paksa"] = true
