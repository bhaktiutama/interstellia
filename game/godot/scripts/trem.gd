class_name Trem
extends Node3D
## Trem boulevard: 8 halte, percepatan 1 m/s2, 25 m/s, berhenti 12 detik, bolak-balik (rumus versi web, copper3.md 2.9), dan palang perlintasannya.

const HALTE := [[120.0, "Spaceport"], [625.0, "New York"], [1125.0, "Pasar New York"], [2125.0, "Kairo"], [2950.0, "Taman Nil"], [4800.0, "Pampas"], [6650.0, "Utilitas"], [7250.0, "Museum Cooper"]]
const DIAM := 12.0
const PALANG := [1, 2, 3, 5, 6, 7, 9, 10]

var za := 625.0
var laju := 0.0
var tuju := 2
var arah := 1
var diam := DIAM
var dari := 625.0
var tutup := [false, false, false, false, false, false, false, false]
var lengan := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
var badan: AngkutanAset
var tumpang: Tumpangan
var naik := false
var _papan: Array = []
var _tampil := -1
var _buka := -1.0
var _gulir := 0.0
var _lengan_n: Array = []                                 # simpul lengan per perlintasan
var _lampu: Array = []                                    # bahan lampu per perlintasan
var _t := 0.0
var _cahaya: Array[Light3D] = []


func pasang(peta: Peta) -> void:
	badan = AngkutanAset.new()
	add_child(badan)
	badan.pasang("trem", peta.derau, [-3.8, 3.8], 0.63, 1.336, [Vector3(0, 0.33, -6.6), Vector3(0, 0.33, -5.0), Vector3(0, 0.33, 5.0), Vector3(0, 0.33, 6.6)], 90.0)
	for sg in [1.0, -1.0]:
		_papan.append(badan.papan("", Transform3D(Basis(Vector3.UP, 0.0 if sg > 0.0 else PI), Vector3(0, 2.29, sg * 8.73)), 0.19))
	for z in [-1.9, 1.9]:
		for sg in [1.0, -1.0]:
			var l := badan.papan("", Transform3D(Basis(Vector3.UP, 0.0 if sg > 0.0 else PI), Vector3(0, 2.64, z + sg * 0.042)), 0.085, Color(0.75, 0.92, 1.0))
			l.visibility_range_end = 20.0
			_papan.append(l)
	for z in [-5.6, -0.0, 5.6]:                            # cahaya kabin yang jatuh ke rel dan peron
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.92, 0.78)
		l.omni_range = 9.0
		l.omni_attenuation = 1.2
		l.position = Vector3(0, 2.0, z)
		_cahaya.append(l)
	var dp := SpotLight3D.new()
	dp.light_color = Color(1.0, 0.95, 0.86)
	dp.spot_range = 45.0
	dp.spot_angle = 26.0
	dp.spot_attenuation = 0.9
	_cahaya.append(dp)
	for l: Light3D in _cahaya:
		l.shadow_enabled = false
		l.distance_fade_enabled = true
		l.distance_fade_begin = 260.0
		l.distance_fade_length = 60.0
		l.visible = false
		badan.add_child(l)
	_perlintasan(peta)
	_tata(0.0)


func sinari(malam: float) -> void:
	for i in range(_cahaya.size()):
		_cahaya[i].visible = malam > 0.05
		_cahaya[i].light_energy = (2.2 if i < 3 else 9.0) * malam
	var dp: SpotLight3D = _cahaya[3]
	dp.position = Vector3(0, 1.15, 8.9 * arah)
	dp.basis = Basis.looking_at(Vector3(0, -0.07, float(arah)))


func _perlintasan(peta: Peta) -> void:
	var k := AngkutanAset.mesh("palang").duplicate()
	for q in k:
		k[q] = PerabotKota.mesh_custom(k[q]) if q != "lampu" else k[q]
	var bh := PerabotKota.bahan(peta.derau, 0.0)
	var i := 0
	for m in PALANG:
		var zc: float = m * 250.0
		var lm := ShaderMaterial.new()
		lm.shader = load("res://shaders/lampu_palang.gdshader")
		_lampu.append(lm)
		_lengan_n.append([])
		for q in [[21.5, 13.5], [-21.5, -13.5], [21.5, -13.5], [-21.5, 13.5]]:
			var t := Stasiun.di(q[0], zc + q[1], 0.0, PI * 0.5 if q[0] > 0.0 else -PI * 0.5)
			for x in [["tiang", bh], ["lampu", lm]]:
				var n := MeshInstance3D.new()
				n.mesh = k[x[0]]
				n.material_override = x[1]
				n.transform = t
				n.visibility_range_end = 400.0
				add_child(n)
		for q in [[21.8, 13.5, PI], [-21.8, -13.5, 0.0]]:
			var n := MeshInstance3D.new()
			n.mesh = k["lengan"]
			n.material_override = bh
			n.set_meta("dasar", Stasiun.di(q[0], zc + q[1], 1.05, q[2]))
			n.visibility_range_end = 500.0
			add_child(n)
			_lengan_n[i].append(n)
		i += 1
	for j in range(8):
		_angkat(j)


func _angkat(j: int) -> void:
	var a := -1.45 * (1.0 - smoothstep(0.0, 1.0, lengan[j]))
	for n: MeshInstance3D in _lengan_n[j]:
		n.transform = n.get_meta("dasar") * Transform3D(Basis(Vector3.RIGHT, a), Vector3.ZERO)


var suara: Suara
var _bel := 0.0


## Bel berangkat dan bel palang untuk pemain di dekatnya.
func _bunyikan(dt: float, tadi: float) -> void:
	if suara == null or suara.mati:
		return
	var kam: Vector3 = suara.main.player.global_position
	if tadi > 0.0 and diam <= 0.0:
		suara.bunyi("bel_trem", Stasiun.pos(0.0, za, 2.0), -4.0)
	_bel -= dt
	if _bel <= 0.0:
		_bel = 0.55
		for j in range(8):
			if tutup[j]:
				var p := Stasiun.pos(21.8, PALANG[j] * 250.0 + 13.5, 2.4)
				if p.distance_to(kam) < 150.0:
					suara.bunyi("bel_palang", p, -10.0)


## Langkah simulasi, dipanggil dari main.gd dengan waktu nyata.
func perbarui(dt: float) -> void:
	_t += dt
	var tadi := diam
	var sisa_dt := dt
	while sisa_dt > 0.0:
		var h := minf(sisa_dt, 1.0 / 60.0)
		sisa_dt -= h
		_langkah(h)
	for j in range(8):
		var zc: float = PALANG[j] * 250.0
		var d := maxf(0.0, absf(za - zc) - 9.0)
		var ke: bool = diam <= 0.0 and signf(HALTE[tuju][0] - za) == signf(zc - za)
		tutup[j] = d < 30.0 or (ke and (d - 30.0) / maxf(laju, 2.0) < 10.0)
		var l := move_toward(lengan[j], 1.0 if tutup[j] else 0.0, dt / 5.0)
		if l != lengan[j]:
			lengan[j] = l
			_angkat(j)
		_lampu[j].set_shader_parameter("hidup", 0.0 if not tutup[j] else (1.0 if fmod(_t, 1.0) < 0.5 else 2.0))
	_tata(dt)
	_bunyikan(dt, tadi)


func _langkah(h: float) -> void:
	if diam > 0.0:
		diam -= h
		laju = 0.0
		return
	var goal: float = HALTE[tuju][0]
	var sisa := absf(goal - za)
	laju = minf(25.0, minf(sqrt(2.0 * (absf(za - dari) + 0.5)), sqrt(2.0 * sisa)))
	var g := minf(laju * h, sisa)
	za += signf(goal - za) * g
	_gulir += signf(goal - za) * g
	if sisa - g <= 1e-6:
		za = goal
		dari = goal
		diam = DIAM
		if tuju + arah < 0 or tuju + arah >= HALTE.size():
			arah = -arah
		tuju += arah


func _tata(_dt: float) -> void:
	badan.transform = Stasiun.di(0.0, za, 0.0)
	var b := smoothstep(0.0, 1.0, minf(DIAM - diam, diam - 0.6) / 1.2) if diam > 0.0 else 0.0
	if b != _buka:
		_buka = b
		badan.buka(b)
	badan.putar(fposmod(_gulir / 0.33, TAU))
	badan.bahan.set_shader_parameter("arah", float(arah))
	if _tampil != tuju:
		_tampil = tuju
		for l: Label3D in _papan:
			l.text = ("> " if arah > 0 else "< ") + Nama.t(HALTE[tuju][1])


func kerangka() -> Transform3D:
	return badan.global_transform if badan.is_inside_tree() else badan.transform


func dekat(s: float, z: float) -> bool:
	return diam > 0.0 and Vector2(Stasiun.bungkus(s), z - za).length() < 14.0


func berikut() -> String:
	return Nama.t(HALTE[tuju][1])


## Duduk di kursi jendela terdekat.
func masuk(pemain, z: float) -> void:
	var rel := z - za
	var terbaik := Vector3.ZERO
	var bd := 1e9
	for q in [-7.0, -6.1, -5.2, -2.5, -1.6, -0.7, 0.2, 1.1, 2.0, 5.6, 6.5, 7.4]:
		for sx in [1.0, -1.0]:
			var d := absf(q - rel) + (0.0 if sx > 0.0 else 0.5)
			if d < bd:
				bd = d
				terbaik = Vector3(sx * 1.0, 0.36 + 1.2, q)
	tumpang = Tumpangan.new()
	add_child(tumpang)
	var h := 1.0 if terbaik.z < 0.0 else -1.0
	tumpang.goyang = 1.0
	tumpang.mulai(pemain, kerangka, terbaik + Vector3(-signf(terbaik.x) * 0.08, 0, h * 0.02), atan2(0.85 * signf(terbaik.x), 0.5 * h), -0.05)
	badan.kaca.set_shader_parameter("dalam", 1.0)
	naik = true


func keluar() -> void:
	tumpang.turun(3.6, za + clampf(tumpang.kursi.z, -11.0, 11.0))
	tumpang.queue_free()
	badan.kaca.set_shader_parameter("dalam", 0.0)
	naik = false
