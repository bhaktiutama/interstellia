class_name Awan
extends Node3D
## Awan dan cuaca: gugus, hanyut, dan mesin cuaca memakai angka acak dan rumus versi web (docs/app/inventaris/copper3.md 2.11), jadi letak awannya sama.
## Gambarnya baru: gumpalan volume dari game/blender/scripts/langit/awan.py. Peta tutupan awan dipakai untuk bayangan di tanah, pantulan, dan hujan.

const MODE := [["auto", "Otomatis"], ["cerah", "Cerah"], ["berawan", "Berawan"], ["mendung", "Mendung"]]
const SASARAN := {"cerah": 0.14, "berawan": 0.5, "mendung": 0.93}
const PETA := Vector2i(512, 1024)

var mode := "auto"
var keadaan := "berawan"
var tutup := 0.5
var pekat := 0.0                                          # 0 berawan biasa, 1 mendung penuh (ov di web)
var gugus: Array = []
var jumlah := 0
var _tunggu := 300.0
var _T := 0.0
var _mm: MultiMesh
var _bahan: ShaderMaterial
var _layar: SubViewport
var _lukis: Node2D
var _cakram: Texture2D
var _dt := 0.0
var _peta_dt := 0.0
var _isi := PackedVector4Array()                          # u, v, rx, ry tiap gumpalan di peta tutupan
var _al := PackedFloat32Array()


static func _ss(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)


func _ready() -> void:
	var sd := [99]
	var rr := func() -> float:
		sd[0] = (sd[0] * 16807) % 2147483647
		return float(sd[0]) / 2147483647.0
	for i in range(130):
		var g := {"th": rr.call() * TAU, "za": 300.0 + rr.call() * 7500.0, "h": 260.0 + rr.call() * 160.0, "rank": rr.call(), "ph": rr.call() * TAU, "rate": TAU / (360.0 + rr.call() * 540.0), "vs": (rr.call() - 0.5) * 1.2, "isi": [], "w": 0.0}
		for q in range(4 + int(floor(rr.call() * 3.0))):
			g["isi"].append({"ds": (rr.call() - 0.5) * 150.0, "dz": (rr.call() - 0.5) * 190.0, "dh": (rr.call() - 0.5) * 30.0, "uk": 80.0 + rr.call() * 70.0, "ph": rr.call() * TAU, "bentuk": int(floor(rr.call() * 4.0)) + 4 * (jumlah % 2), "no": jumlah})
			jumlah += 1
		gugus.append(g)
	_bahan = ShaderMaterial.new()
	_bahan.shader = load("res://shaders/awan.gdshader")
	_bahan.set_shader_parameter("awan_a", load("res://assets/langit/T_Awan_A.webp"))
	_bahan.set_shader_parameter("awan_b", load("res://assets/langit/T_Awan_B.webp"))
	_bahan.render_priority = 5
	var qm := QuadMesh.new()
	qm.size = Vector2(1.55, 1.55)                          # gumpalan mengisi sekitar dua pertiga petak gambar
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.use_custom_data = true
	_mm.mesh = qm
	_mm.instance_count = jumlah
	var n := MultiMeshInstance3D.new()
	n.multimesh = _mm
	n.material_override = _bahan
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3(-1000, -1000, -4000), Vector3(2000, 2000, 8000))
	add_child(n)
	_layar = SubViewport.new()
	_layar.size = PETA
	_layar.disable_3d = true
	_layar.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_layar.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS
	add_child(_layar)
	_lukis = Node2D.new()
	var cm := CanvasItemMaterial.new()
	cm.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_lukis.material = cm
	_layar.add_child(_lukis)
	_lukis.draw.connect(_gambar_peta)
	var gr := GradientTexture2D.new()
	gr.fill = GradientTexture2D.FILL_RADIAL
	gr.fill_from = Vector2(0.5, 0.5)
	gr.fill_to = Vector2(1.0, 0.5)
	gr.width = 64
	gr.height = 64
	var w := Gradient.new()
	w.set_color(0, Color.WHITE)
	w.set_color(1, Color.BLACK)
	gr.gradient = w
	_cakram = gr
	RenderingServer.global_shader_parameter_set("st_awan", _layar.get_texture())
	hitung(0.0)
	_perbarui_peta()


## Tutupan awan menuju sasaran cuaca lebih cepat (tur dan halaman Langit).
func percepat(w: float) -> void:
	var t: float = SASARAN[keadaan if mode == "auto" else mode]
	tutup += clampf(t - tutup, -w / 120.0, w / 120.0)


## Majukan cuaca `dt` detik nyata; `laju` = jam stasiun per detik nyata (waktu dipercepat, cuaca ikut dipercepat, paling banyak 20 kali).
func perbarui(dt: float, laju: float) -> void:
	var k := clampf(laju * 60.0, 1.0, 20.0)
	_dt += dt * k
	_peta_dt -= dt
	if _dt < 0.1 * k:
		return
	hitung(_dt)
	_dt = 0.0
	if _peta_dt <= 0.0:
		_perbarui_peta()
		_peta_dt = clampf(3.0 / k, 0.25, 1.5)


func hitung(w: float) -> void:
	_T += w
	if mode == "auto":
		_tunggu -= w
		if _tunggu <= 0.0:
			keadaan = "berawan" if keadaan != "berawan" else ("cerah" if randf() < 0.5 else "mendung")
			_tunggu = 240.0 + randf() * 240.0
	var t: float = SASARAN[keadaan if mode == "auto" else mode]
	tutup += clampf(t - tutup, -w / 120.0, w / 120.0)
	pekat = _ss(0.55, 1.0, tutup)
	var grow := 1.0 + 0.9 * pekat
	var mt := get_viewport().get_camera_3d().global_position if get_viewport().get_camera_3d() else Vector3.ZERO
	var urut := []
	_isi.clear()
	_al.clear()
	for g in gugus:
		g["za"] += (1.8 + 0.6 * sin(g["th"] * 3.0 + _T * 0.002)) * w
		g["th"] += (g["vs"] + 0.5 * sin(g["za"] / 1200.0 + _T * 0.001)) / (Stasiun.R - g["h"]) * w
		if g["za"] > 7800.0:
			g["za"] -= 7500.0
		var r: float = 0.65 * g["rank"] + 0.35 * (0.5 + 0.5 * sin(_T * g["rate"] + g["ph"]))
		g["w"] = _ss(r - 0.1, r + 0.1, tutup) * _ss(300.0, 700.0, g["za"]) * (1.0 - _ss(7400.0, 7800.0, g["za"]))
		if g["w"] <= 0.005:
			continue
		for p in g["isi"]:
			var br: float = 0.85 + 0.15 * sin(_T * 0.004 + p["ph"])
			var uk: float = p["uk"] * grow * br * (0.55 + 0.45 * g["w"])
			var a: float = g["w"] * (0.8 + 0.2 * br)
			var th: float = g["th"] + p["ds"] * grow / (Stasiun.R - g["h"])
			var za: float = g["za"] + p["dz"] * grow
			var rj: float = Stasiun.R - g["h"] - p["dh"]
			var o := Vector3(rj * cos(th), rj * sin(th), za - 4000.0)
			urut.append([-o.distance_squared_to(mt), o, uk, p["bentuk"], a, 0.35 * sin(p["ph"] + _T * 0.0015), p["ph"]])
			var hh: float = g["h"] + p["dh"]
			_isi.append(Vector4(fposmod(th / TAU, 1.0) * PETA.x, (1.0 - za / Stasiun.L) * PETA.y, 0.35 * uk / Stasiun.KEL * PETA.x, 0.35 * uk * (1.0 + hh / 300.0) / Stasiun.L * PETA.y))
			_al.append(minf(1.0, g["w"] * a))
	urut.sort_custom(func(x, y): return x[0] < y[0])               # dari yang terjauh
	var b := PackedFloat32Array()
	for x in urut:
		b.append_array([x[2], 0, 0, x[1].x, 0, x[2], 0, x[1].y, 0, 0, x[2], x[1].z, x[3], x[4], x[5], x[6]])
	_mm.visible_instance_count = urut.size()
	b.resize(jumlah * 16)
	_mm.buffer = b
	_bahan.set_shader_parameter("mendung", pekat)


func _perbarui_peta() -> void:
	_lukis.queue_redraw()
	_layar.render_target_update_mode = SubViewport.UPDATE_ONCE


func _gambar_peta() -> void:
	for i in range(_isi.size()):
		var q := _isi[i]
		var c := Color(_al[i] * 90.0 / 255.0, _al[i], 0.0)          # merah: bayangan (rumus web); hijau: tutupan untuk pantulan
		for dx in ([0, PETA.x] if q.x - q.z < 0.0 else [0, -PETA.x] if q.x + q.z > PETA.x else [0]):
			_lukis.draw_texture_rect(_cakram, Rect2(q.x - q.z + dx, q.y - q.w, q.z * 2.0, q.w * 2.0), false, c)


## Tutupan awan 0..1 tepat di atas (s, za), rumus sama dengan peta bayangan.
func tutupan(s: float, za: float) -> float:
	var x := fposmod(s, Stasiun.KEL) / Stasiun.KEL * PETA.x
	var y := (1.0 - za / Stasiun.L) * PETA.y
	var v := 0.0
	for i in range(_isi.size()):
		var q := _isi[i]
		var dy := (y - q.y) / q.w
		if dy * dy >= 1.0:
			continue
		var dx := x - q.x
		dx = (dx - PETA.x * roundf(dx / PETA.x)) / q.z
		var d := sqrt(dx * dx + dy * dy)
		if d < 1.0:
			v += _al[i] * 90.0 * (1.0 - d)
	return minf(255.0, v) / 255.0


func ganti() -> String:
	var i := 0
	while MODE[i][0] != mode:
		i += 1
	mode = MODE[(i + 1) % MODE.size()][0]
	if mode == "auto":
		_tunggu = 240.0 + randf() * 240.0
	else:
		keadaan = mode
	return "Cuaca: %s. Awan berubah bertahap sekitar 1-2 menit." % teks()


func teks() -> String:
	var nama := func(k: String) -> String:
		for x in MODE:
			if x[0] == k:
				return x[1]
		return ""
	return "Otomatis (%s)" % nama.call(keadaan) if mode == "auto" else nama.call(mode)
