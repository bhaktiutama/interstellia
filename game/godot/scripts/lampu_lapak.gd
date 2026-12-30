class_name LampuLapak
extends Node3D
## Cahaya malam pasar dan alun-alun: bohlam gantung di tiap lapak, kabel untaian lampu alun-alun, atap halte trem, dan 14 lampu yang berpindah ke tempat terdekat.

const TINGGI := 2.12
const JUMLAH := 14
var _lapak := PackedVector3Array()                        # letak bohlam di dunia
var _lampu: Array[OmniLight3D] = []
var _mm: MultiMeshInstance3D
var _bahan: StandardMaterial3D
var _t := 0.0
var _n_lapak := 0
var _halte := {}                                          # nomor tempat -> true: lampu rendah berjangkau sedang (halte trem, bibir kolam)


func pasang(p: Peta, lapak: Array) -> void:
	var b := SphereMesh.new()
	b.radius = 0.055
	b.height = 0.13
	b.radial_segments = 7
	b.rings = 3
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = b
	mm.instance_count = lapak.size()
	_n_lapak = lapak.size()
	for i in range(lapak.size()):
		var t := Stasiun.di(lapak[i][0], lapak[i][1], p.tinggi(lapak[i][0], lapak[i][1]) + TINGGI)
		_lapak.append(t.origin)
		mm.set_instance_transform(i, t)
	_bahan = StandardMaterial3D.new()
	_bahan.albedo_color = Color(0.9, 0.86, 0.76)
	_bahan.roughness = 0.2
	_bahan.emission_enabled = true
	_bahan.emission = Color(1.0, 0.74, 0.42)
	_mm = MultiMeshInstance3D.new()
	_mm.multimesh = mm
	_mm.material_override = _bahan
	_mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_mm)
	_untaian(p)
	for h in Trem.HALTE:                                  # lampu atap halte trem menerangi peronnya
		for z in [-3.2, 3.2]:
			_lapak.append(Stasiun.di(3.6, h[0] + z, 2.05).origin)
			_halte[_lapak.size() - 1] = true
	for a in range(4):                                     # lampu bibir kolam air mancur New York
		var q: Vector2 = KotaDekat.KOLAM + Vector2.from_angle(a * PI * 0.5 + 0.7) * 5.6
		_lapak.append(Stasiun.di(q.x, q.y, 0.9).origin)
		_halte[_lapak.size() - 1] = true
	for i in range(JUMLAH):
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.76, 0.48)
		l.omni_range = 7.5
		l.omni_attenuation = 1.4
		l.shadow_enabled = false
		l.visible = false
		add_child(l)
		_lampu.append(l)


func perbarui(dt: float, kamera: Vector3, malam: float, mutu: int) -> void:
	_t -= dt
	_bahan.emission_energy_multiplier = 7.0 * malam
	for l in _lampu:
		l.light_energy = (2.4 if l.omni_range < 8.0 else 2.6 if l.omni_range < 11.0 else 6.5) * malam
	if _t > 0.0:
		return
	_t = 0.4
	var dekat := []
	if malam > 0.05 and mutu < 4:
		for i in range(_lapak.size()):
			var d := _lapak[i].distance_squared_to(kamera)
			if d < 3600.0:
				dekat.append([d, i])
		dekat.sort_custom(func(a, b): return a[0] < b[0])
	for i in range(JUMLAH):
		var ya: bool = i < dekat.size() and (mutu < 3 or i < 6)
		_lampu[i].visible = ya
		if ya:
			_lampu[i].global_position = _lapak[dekat[i][1]]
			_lampu[i].omni_range = 7.5 if dekat[i][1] < _n_lapak else 10.0 if _halte.has(dekat[i][1]) else 14.0      # tiang untaian alun-alun menerangi lebih lebar


## Kabel antar bohlam untaian (bohlam dan tiangnya dari peta versi web); tiap tiang juga jadi tempat lampu.
func _untaian(p: Peta) -> void:
	if not p._set.has("p_bulb") or not p._set.has("p_bulbPole"):
		return
	var tiang := _titik(p, "p_bulbPole", 3.18)
	var bohlam := _titik(p, "p_bulb", 0.09)
	for t in tiang:
		_lapak.append(t - Stasiun.atas(t) * 0.5)
	var petak := {}
	for i in range(bohlam.size()):
		var k := Vector3i((bohlam[i] / 1.6).floor())
		if not petak.has(k):
			petak[k] = PackedInt32Array()
		petak[k].append(i)
	var petak_tiang := {}
	for i in range(tiang.size()):
		var k := Vector3i((tiang[i] / 1.6).floor())
		petak_tiang[k] = petak_tiang.get(k, PackedInt32Array()) + PackedInt32Array([i])
	var ruas := PackedVector3Array()
	for i in range(bohlam.size()):
		var a := bohlam[i]
		var k := Vector3i((a / 1.6).floor())
		var n := 0
		for x in range(-1, 2):
			for y in range(-1, 2):
				for z in range(-1, 2):
					for j in petak.get(k + Vector3i(x, y, z), []):
						if j != i and a.distance_squared_to(bohlam[j]) < 2.45:
							n += 1
							if j > i:
								ruas.append_array([a, bohlam[j]])
		if n < 2:
			for x in range(-1, 2):
				for y in range(-1, 2):
					for z in range(-1, 2):
						for j in petak_tiang.get(k + Vector3i(x, y, z), []):
							if a.distance_squared_to(tiang[j]) < 2.6:
								ruas.append_array([a, tiang[j]])
	_kabel(ruas)


func _titik(p: Peta, nm: String, naik: float) -> PackedVector3Array:
	var d: PackedFloat32Array = p._set[nm]["data"]
	var r := PackedVector3Array()
	for i in range(0, d.size(), 16):
		var q := Vector3(d[i + 3], d[i + 7], d[i + 11])
		var k := Stasiun.koord(q)
		r.append(q + Stasiun.atas(q) * (naik + KotaDekat.naik(k.x, k.y)))
	return r


func _kabel(ruas: PackedVector3Array) -> void:
	if ruas.is_empty():
		return
	var b := BoxMesh.new()
	b.size = Vector3(0.012, 0.012, 1.0)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.03, 0.03, 0.03)
	m.roughness = 0.8
	var petak := {}                                      # satu jala per 200 m supaya yang jauh tidak digambar
	for i in range(0, ruas.size(), 2):
		var k := Vector3i((ruas[i] / 200.0).floor())
		petak[k] = petak.get(k, PackedVector3Array()) + PackedVector3Array([ruas[i], ruas[i + 1]])
	for k in petak:
		var r: PackedVector3Array = petak[k]
		var pusat := r[0]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = b
		mm.instance_count = r.size() / 2
		for i in range(0, r.size(), 2):
			var v := r[i + 1] - r[i]
			var t := Basis.looking_at(v, Stasiun.atas(r[i])) * Basis.from_scale(Vector3(1, 1, v.length()))
			mm.set_instance_transform(i / 2, Transform3D(t, (r[i] + r[i + 1]) * 0.5 - pusat))
		var n := MultiMeshInstance3D.new()
		n.name = "Kabel_%d_%d_%d" % [k.x, k.y, k.z]
		n.multimesh = mm
		n.material_override = m
		n.position = pusat
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visibility_range_end = 320.0
		add_child(n)
