class_name Bola
extends Node3D
## Lempar bola (tahan lalu lepas B) dan jatuhkan bola (G). Lintasannya dihitung persis di kerangka inersia seperti versi web
## (copper3.md 2.2 sampai 2.5): garis kuning = lintasan sebenarnya, garis abu putus-putus = bila gravitasi biasa.

signal pesan(teks: String)

const MAKS := 24
const W := Stasiun.OMEGA
const R := Stasiun.R
var pemain
var peta: Peta
var bola: Array = []                                       # {n, x, y, z, vx, vy, vz, t, te, th0, z0, jejak, selesai, putar}
var laju := 20.0
var naik := 45.0                                           # derajat
var tinggi_jatuh := 10.0                                    # m, tombol G dan halaman Lab fisika
var tahan := false
var suara: Suara
var terakhir := {}
var _garis: MeshInstance3D
var _im := ImmediateMesh.new()
var _jejak: MeshInstance3D
var _imj := ImmediateMesh.new()
var _tanda: MultiMesh
var _n_tanda := 0
var _mesh: Mesh
var _bahan: Material
var _t := 0.0


func pasang(p: Peta, pl) -> void:
	peta = p
	pemain = pl
	var a: Node = load("res://assets/luar/Bola.glb").instantiate()
	_mesh = (a.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	a.free()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bola.gdshader")
	_bahan = sm
	var g := StandardMaterial3D.new()
	g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	g.vertex_color_use_as_albedo = true
	g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	for q in [[_im, "_garis"], [_imj, "_jejak"]]:
		var n := MeshInstance3D.new()
		n.mesh = q[0]
		n.material_override = g
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.custom_aabb = AABB(Vector3(-1000, -1000, -4000), Vector3(2000, 2000, 8000))
		add_child(n)
		set(q[1], n)
	_tanda = MultiMesh.new()                                # tiang penanda: biru tempat lepas, merah tempat mendarat
	_tanda.transform_format = MultiMesh.TRANSFORM_3D
	_tanda.use_colors = true
	var c := CylinderMesh.new()
	c.top_radius = 0.02
	c.bottom_radius = 0.02
	c.height = 2.4
	_tanda.mesh = c
	_tanda.instance_count = 48
	_tanda.visible_instance_count = 0
	var m := MultiMeshInstance3D.new()
	m.multimesh = _tanda
	m.material_override = g
	m.custom_aabb = _garis.custom_aabb
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


# ---------- lintasan ----------
static func lempar_dari(p: Vector3, v: Vector3) -> Dictionary:
	var px := float(p.x)
	var py := float(p.y)
	var vx := v.x - W * py
	var vy := v.y + W * px
	var a := vx * vx + vy * vy
	var b := 2.0 * (px * vx + py * vy)
	var c := px * px + py * py - R * R
	var tl := INF if a < 1e-12 else (-b + sqrt(maxf(0.0, b * b - 4.0 * a * c))) / (2.0 * a)
	var tw := INF if absf(v.z) < 1e-9 else ((3999.5 if v.z > 0.0 else -3999.5) - p.z) / v.z
	return {"x": px, "y": py, "z": float(p.z), "vx": vx, "vy": vy, "vz": float(v.z), "t": 0.0, "te": minf(tl, tw), "dinding": tw < tl}


static func di(b: Dictionary, t: float) -> Vector3:
	var x: float = b["x"] + b["vx"] * t
	var y: float = b["y"] + b["vy"] * t
	var C := cos(W * t)
	var S := sin(W * t)
	return Vector3(x * C + y * S, -x * S + y * C, b["z"] + b["vz"] * t)


static func laju_di(b: Dictionary, t: float) -> Vector3:
	return (di(b, t + 0.001) - di(b, t - 0.001)) / 0.002


## Titik lepas dan kecepatan awal dari keadaan pemain sekarang.
func _awal(jatuh: bool) -> Array:
	var kam: Transform3D = pemain.camera.global_transform
	if pemain.kendaraan is Hub:
		var h: Hub = pemain.kendaraan
		return [kam.origin - kam.basis.z * 0.8, h.v + (Vector3.ZERO if jatuh else -kam.basis.z * laju)]
	var p: Vector3 = pemain.global_position
	var up := Stasiun.atas(p)
	var tg := Vector3(up.y, -up.x, 0.0)
	var a: float = pemain.arah
	var maju := Vector3(0, 0, 1) * cos(a) + tg * sin(a)
	var k := Stasiun.koord(p)
	if jatuh:
		if k.z > 100.0:                                      # dari dek: lewat pagar
			var kk := 10.6 / maxf(absf(cos(a)), absf(sin(a)))
			return [Stasiun.pos(Hub.DEK.x + sin(a) * kk * R / (R - Hub.DEK.z), Hub.DEK.y + cos(a) * kk, Hub.DEK.z + 1.5), Vector3.ZERO]
		return [Stasiun.pos(k.x + sin(a) * 5.0, k.y + cos(a) * 5.0, peta.tinggi(k.x, k.y) + tinggi_jatuh), Vector3.ZERO]
	var v: Vector3 = maju * laju * cos(deg_to_rad(naik)) + up * laju * sin(deg_to_rad(naik))
	return [p + up * 1.5 + maju * 0.45, v + (pemain.velocity if pemain.berpijak else Vector3.ZERO)]


func lepas(jatuh: bool) -> Dictionary:
	var q := _awal(jatuh)
	var b := lempar_dari(q[0], q[1])
	b["th0"] = atan2(q[0].y, q[0].x)
	b["z0"] = q[0].z
	b["jatuh"] = jatuh
	b["jejak"] = PackedVector3Array([q[0]])
	b["selesai"] = false
	b["poros"] = Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized()
	b["pantul"] = 0
	b["udara"] = 0.0
	if bola.size() >= MAKS:
		bola[0]["n"].queue_free()
		bola.pop_front()
	var n := MeshInstance3D.new()
	n.mesh = _mesh
	n.material_override = _bahan
	add_child(n)
	b["n"] = n
	bola.append(b)
	terakhir = b
	_tandai(q[0], Color(0.25, 0.55, 1.0))
	return b


func _tandai(p: Vector3, w: Color) -> void:
	var k := Stasiun.koord(p)
	if k.z > 60.0:
		return
	var i := _n_tanda % 48
	_n_tanda += 1
	_tanda.set_instance_transform(i, Stasiun.di(k.x, k.y, peta.tinggi(k.x, k.y) + 1.2))
	_tanda.set_instance_color(i, w)
	_tanda.visible_instance_count = mini(_n_tanda, 48)


func tekan(k: int, turun: bool) -> bool:
	if pemain.kendaraan and not pemain.kendaraan is Hub:
		return false
	if k == KEY_B:
		if turun:
			tahan = true
		elif tahan:
			tahan = false
			_im.clear_surfaces()
			lepas(false)
		return true
	if k == KEY_G and turun and (pemain.kendaraan or pemain.target() == null):
		lepas(true)
		return true
	return false


## Atur elevasi dan laju dengan roda tetikus selama B ditahan.
func roda(naik_: bool, ctrl: bool) -> void:
	if ctrl:
		naik = clampf(naik + (5.0 if naik_ else -5.0), 0.0, 90.0)
	else:
		laju = clampf(laju + (2.0 if naik_ else -2.0), 2.0, 80.0)


func hud() -> String:
	return "Lepas B untuk melempar: %d m/s, %d derajat (roda: laju, Ctrl + roda: sudut)" % [int(laju), int(naik)] if tahan else ""


func perbarui(dt: float) -> void:
	_t += dt
	for b in bola:
		if b["selesai"]:
			continue
		_langkah(b, dt)
	if tahan and _t > 0.05:
		_t = 0.0
		_prediksi()
	_gambar_jejak()


func _langkah(b: Dictionary, dt: float) -> void:
	var p0 := di(b, b["t"])
	b["t"] = minf(b["t"] + dt, b["te"])
	b["udara"] += dt
	var p := di(b, b["t"])
	var k := Stasiun.koord(p)
	var dasar := peta.tinggi(k.x, k.y)
	# gedung, pohon, kendaraan, dan pagar memantulkan bola
	var ruang := get_world_3d().direct_space_state
	if p0.distance_to(p) > 0.001:
		var q := PhysicsRayQueryParameters3D.create(p0, p, 1)
		q.exclude = [pemain.get_rid()]
		var kena := ruang.intersect_ray(q)
		if kena:
			_pantul(b, kena["position"] + kena["normal"] * 0.05, kena["normal"], 0.45)
			p = kena["position"]
			k = Stasiun.koord(p)
	if b["t"] > 0.05 and k.z <= dasar + 0.04 and Vector2(p.x, p.y).length() > 500.0:
		if b["pantul"] == 0:
			_catat(b, p)
			if b.has("tur") and suara:                         # tur: kamera mengejar bola, pendengar ikut di sana
				suara.bunyi("kaca_pecah", p, 0.0)
		var air := peta.air(k.x, k.y)
		var v := laju_di(b, b["t"])
		var up := Stasiun.atas(p)
		if air.y > 0.1 or v.length() < 0.7 or b["pantul"] > 7:
			b["selesai"] = true
			p = Stasiun.pos(k.x, k.y, dasar + 0.037)
			if air.y > 0.1:
				b["n"].visible = false
		else:
			_pantul(b, Stasiun.pos(k.x, k.y, dasar + 0.045), up, 0.42 if peta.jenis_tanah(k.x, k.y) == "rumput" else 0.55)
	elif b["t"] >= b["te"]:
		if b["dinding"]:
			_pantul(b, p, Vector3(0, 0, -signf(p.z)), 0.5)
		else:
			b["selesai"] = true
	var n: MeshInstance3D = b["n"]
	n.global_transform = Transform3D(Basis(b["poros"], b["udara"] * 14.0), p)
	var j: PackedVector3Array = b["jejak"]
	if j.size() < 160 and j[-1].distance_to(p) > maxf(0.25, float(j.size()) * 0.02):
		j.append(p)
		b["jejak"] = j


func _pantul(b: Dictionary, p: Vector3, n: Vector3, lenting: float) -> void:
	var v := laju_di(b, b["t"])
	var vn := v.dot(n)
	if vn > 0.0:
		return
	var b2 := lempar_dari(p, (v - n * vn) * 0.72 - n * vn * lenting)
	for k in b2:
		b[k] = b2[k]
	b["pantul"] += 1
	if suara:
		suara.bunyi("bola", p, clampf(vn * -1.2 - 26.0, -28.0, -4.0) if vn < 0.0 else -20.0, randf_range(0.93, 1.07))


func _catat(b: Dictionary, p: Vector3) -> void:
	_tandai(p, Color(1.0, 0.25, 0.18))
	var ds := wrapf(atan2(p.y, p.x) - b["th0"], -PI, PI) * R
	var dz: float = p.z - b["z0"]
	b["hasil"] = [b["udara"], ds, dz]
	var arah := "searah putaran" if ds >= 0.0 else "melawan putaran"
	pesan.emit(("Bola jatuh %.2f detik, melenceng %.2f m %s." % [b["udara"], absf(ds), arah]) if b["jatuh"] else ("Bola di udara %.2f detik: %.1f m %s, %.1f m sepanjang sumbu." % [b["udara"], absf(ds), arah, absf(dz)]))


func _prediksi() -> void:
	var q := _awal(false)
	var b := lempar_dari(q[0], q[1])
	var tE := minf(b["te"], 60.0)
	_im.clear_surfaces()
	_im.surface_begin(Mesh.PRIMITIVE_LINE_STRIP)
	for i in range(72):
		_im.surface_set_color(Color(1.0, 0.82, 0.29, 0.95))
		_im.surface_add_vertex(di(b, tE * i / 71.0))
	_im.surface_end()
	var p: Vector3 = q[0]
	var v: Vector3 = q[1]
	var up := Stasiun.atas(p)
	var r0 := Vector2(p.x, p.y).length()
	if r0 < 100.0:
		return
	var g0 := W * W * r0
	var vu := v.dot(up)
	var tF := (vu + sqrt(maxf(0.0, vu * vu + 2.0 * g0 * (R - r0)))) / g0
	_im.surface_begin(Mesh.PRIMITIVE_LINES)
	for i in range(48):
		var t0 := tF * i / 48.0
		for t in [t0, t0 + tF / 96.0]:
			var x: Vector3 = p + v * t - up * 0.5 * g0 * t * t
			_im.surface_set_color(Color(0.72, 0.74, 0.78, 0.8 if Vector2(x.x, x.y).length() < R + 0.05 else 0.0))
			_im.surface_add_vertex(x)
	_im.surface_end()


func _gambar_jejak() -> void:
	_imj.clear_surfaces()
	for b in bola:
		var j: PackedVector3Array = b["jejak"]
		if j.size() < 2:
			continue
		_imj.surface_begin(Mesh.PRIMITIVE_LINE_STRIP)
		for i in range(j.size()):
			_imj.surface_set_color(Color(1.0, 0.95, 0.85, 0.5 * (0.2 + 0.8 * float(i) / j.size())))
			_imj.surface_add_vertex(j[i])
		_imj.surface_end()


func bersihkan() -> void:
	for b in bola:
		b["n"].queue_free()
	bola.clear()
	_n_tanda = 0
	_tanda.visible_instance_count = 0
	_imj.clear_surfaces()
