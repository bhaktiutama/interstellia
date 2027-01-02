class_name PetaM
extends Control
## Peta silinder yang dibuka (M): perbesar, geser, klik untuk pindah; trem, bus, dan pemain bergerak di atasnya.

signal pindah(s: float, za: float)
signal ke(kunci: String)

const TANDA := [["1", "Rumah Cooper", 300.0, 7281.0, "cooper", 0], ["2", "Puncak bukit", 640.0, 7560.0, "hill", 0], ["3", "Ladang jagung", 238.64, 7374.11, "corn", 0], ["4", "Ladang gandum", 5872.78, 4949.04, "wheat", 0],
	["5", "Skyway", 3143.59, 1400.0, "skyway", 0], ["6", "Lapangan baseball", 4382.9, 1625.0, "baseball", 0], ["7", "Terminal spaceport", 110.0, 218.0, "spaceport", 0], ["9", "Air mancur Coriolis", 40.7, 669.39, "fountain", 0], ["0", "Hutan lebat", 2634.5, 4600.0, "forest", 0],
	["L", "Lift ke sumbu", 60.0, 18.0, "", 0], ["N", "Pusat New York", 40.7, 657.39, "nyc", 0], ["P", "Pasar New York", 64.17, 1053.5, "market", 0], ["T", "Pasar tani Taman Nil", 50.0, 2931.5, "farmmarket", 0], ["X", "Stasiun Skyway A", 3163.19, 405.0, "r37sx0", 0], ["Y", "Stasiun Skyway Tengah", 3163.19, 3905.0, "r37sx1", 0],
	["Z", "Stasiun Skyway B", 3163.19, 7655.0, "r37sx2", 0], ["O", "Stasiun Cap B Barat", 25.0, 7981.2, "r37lk0", 0], ["Q", "Stasiun Cap B Skyway", 3171.59, 7981.2, "r37lk1", 0], ["R1", "Apartemen (rumahmu)", 6072.53, 525.28, "h38apt", 0], ["R2", "Rumah tapak (rumahmu)", 2095.07, 374.09, "h38tapak", 0],
	["D", "Dek pandang menara 175 m", 95.61, 539.26, "@dek", 1], ["H", "Hub nol-g di sumbu", 60.0, 44.0, "@hub", 1], ["A", "Akuaduk Skyway dan pipa pompa", 3141.59, 2381.66, "aqueduct", 1], ["U", "Rumah pompa utilitas", 2979.35, 6481.89, "pump", 1], ["W", "Danau terbesar", 4100.0, 5426.0, "lake", 1],
	["J", "Jalan cincin struktur", 600.0, 5000.0, "ring", 1], ["B", "Tepi end cap B (sinar Matahari)", 300.0, 7800.0, "capB", 1], ["S", "Dek bawah Skyway", 3116.5, 1412.5, "", 1]]

var main
var zoom := 1.0
var pusat := Vector2(4000.0, 0.0)                         # za, s
var sorot := -1
var distrik := true
var fasilitas := true
var _latar: ColorRect
var _tekan := Vector2.INF
var _geser := false
var huruf: Font


func _ready() -> void:
	clip_contents = true
	_latar = ColorRect.new()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/peta_m.gdshader")
	_latar.material = m
	_latar.set_anchors_preset(Control.PRESET_FULL_RECT)
	_latar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_latar.show_behind_parent = true
	add_child(_latar)


func skala() -> float:
	return minf(size.x / 8000.0, size.y / Stasiun.KEL) * zoom


func ke_layar(s: float, za: float) -> Vector2:
	var k := skala()
	return Vector2(size.x * 0.5 + (za - pusat.x) * k, size.y * 0.5 + Stasiun.bungkus(s - pusat.y) * k)


func ke_dunia(p: Vector2) -> Vector2:
	var k := skala()
	return Vector2(fposmod(pusat.y + (p.y - size.y * 0.5) / k, Stasiun.KEL), pusat.x + (p.x - size.x * 0.5) / k)


func ke_saya() -> void:
	var k := Stasiun.koord(main.player.global_position)
	zoom = 4.0
	pusat = Vector2(k.y, k.x)
	_batas()


func _batas() -> void:
	zoom = clampf(zoom, 1.0, 12.0)
	var l := size.x * 0.5 / skala()
	pusat.x = clampf(pusat.x, minf(l, 4000.0), maxf(8000.0 - l, 4000.0))
	pusat.y = fposmod(pusat.y, Stasiun.KEL)


func perbesar(f: float, di := Vector2.INF) -> void:
	if di == Vector2.INF:
		di = size * 0.5
	var a := ke_dunia(di)
	zoom = clampf(zoom * f, 1.0, 12.0)
	var b := ke_dunia(di)
	pusat += Vector2(a.y - b.y, Stasiun.bungkus(a.x - b.x))
	_batas()


func _gui_input(e: InputEvent) -> void:
	var mb := e as InputEventMouseButton
	if mb:
		if mb.button_index == MOUSE_BUTTON_WHEEL_UP and mb.pressed:
			perbesar(1.2, mb.position)
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN and mb.pressed:
			perbesar(1.0 / 1.2, mb.position)
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				_tekan = mb.position
				_geser = false
			else:
				if not _geser and _tekan != Vector2.INF:
					_klik(mb.position)
				_tekan = Vector2.INF
		accept_event()
		return
	var mm := e as InputEventMouseMotion
	if mm:
		if _tekan != Vector2.INF:
			if mm.position.distance_to(_tekan) > 5.0:
				_geser = true
			if _geser:
				var k := skala()
				pusat -= Vector2(mm.relative.x, mm.relative.y) / k
				_batas()
		sorot = _tanda_di(mm.position)


func _tanda_di(p: Vector2) -> int:
	var b := -1
	var bd := 16.0
	for i in range(TANDA.size()):
		var d := ke_layar(TANDA[i][2], TANDA[i][3]).distance_to(p)
		if d < bd:
			bd = d
			b = i
	return b


func _klik(p: Vector2) -> void:
	var i := _tanda_di(p)
	if i >= 0:
		pilih(i)
		return
	if zoom >= 1.3 and fasilitas:
		for l in main.lalu.lajur:
			for h in l.halte:
				if ke_layar(h[2], h[3]).distance_to(p) < 10.0:
					pindah.emit(h[2], h[3] + 1.2 * l.dir)
					return
		for h in Trem.HALTE:
			if ke_layar(0.0, h[0]).distance_to(p) < 10.0:
				pindah.emit(4.0, h[0])
				return
	var w := ke_dunia(p)
	if w.y > 1.0 and w.y < 7999.0:
		pindah.emit(w.x, w.y)


func pilih(i: int) -> void:
	if TANDA[i][4] == "":
		pindah.emit(TANDA[i][2], TANDA[i][3])
	else:
		ke.emit(TANDA[i][4])


func _process(_d: float) -> void:
	if is_visible_in_tree():
		var m: ShaderMaterial = _latar.material
		m.set_shader_parameter("pusat", pusat)
		m.set_shader_parameter("k", skala())
		m.set_shader_parameter("ukuran", size)
		queue_redraw()


func _tulis(p: Vector2, s: String, u: int, w: Color, tengah := true) -> void:
	s = Nama.t(s)
	var l := huruf.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, u).x
	if tengah:
		p.x -= l * 0.5
	draw_string_outline(huruf, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, u, 5, Color(0.02, 0.03, 0.05, 0.85))
	draw_string(huruf, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, u, w)


## Garis sepanjang za pada s tetap.
func _garis(s: float, z0: float, z1: float, w: Color, tebal: float) -> void:
	draw_line(ke_layar(s, z0), ke_layar(s, z1), w, tebal, true)


func _draw() -> void:
	var k := skala()
	_garis(0.0, 30.0, 7970.0, Color("e8b765"), 2.0)
	for q in [-15.0, 15.0]:
		_garis(3141.59 + q, 0.0, 8000.0, Color(0.55, 0.75, 0.95, 0.5), 1.0)
	_garis(3152.59, 325.0, 7675.0, Color("3fc6ff"), 2.0)
	draw_line(Vector2(ke_layar(0, 7994.0).x, 0), Vector2(ke_layar(0, 7994.0).x, size.y), Color("f2994a"), 2.0)
	if fasilitas:
		for l in main.lalu.lajur:
			if not l.halte.is_empty() and zoom >= 1.3:
				var w := Color(LaluLintas.JALUR_BUS[SIM_BUS(l.garis)][1])
				for h in l.halte:
					var p := ke_layar(h[2], h[3])
					draw_rect(Rect2(p - Vector2(2.5, 2.5), Vector2(5, 5)), w)
					if zoom >= 3.0:
						_tulis(p + Vector2(0, -6), h[1], 11, Color(0.86, 0.90, 0.95))
		for h in Trem.HALTE:
			var p := ke_layar(0.0, h[0])
			draw_circle(p, 5.0, Color("e8b765"))
			draw_circle(p, 2.6, Color(0.05, 0.06, 0.08))
			if zoom >= 1.8:
				_tulis(p + Vector2(0, 18), h[1], 12, Color("f3dcae"))
		if zoom >= 1.3:
			for B in main.lalu.bus:
				if not B.kini.is_empty():
					var p := ke_layar(B.kini[0], B.kini[1])
					draw_circle(p, 4.4, Color("ffe36a") if main.aksi.naik_bus == B else Color(0.03, 0.04, 0.05))
					draw_circle(p, 3.6, Color(LaluLintas.JALUR_BUS[B.jalur][1]).lightened(0.15))
	draw_circle(ke_layar(0.0, main.trem.za), 5.5, Color(1, 1, 1))
	draw_circle(ke_layar(0.0, main.trem.za), 3.5, Color("e8b765"))
	if distrik and zoom >= 1.0:
		for d in main.peta.h["distrik"]:
			if d.has("c") and d["c"] is Dictionary and d["c"].has("s"):
				_tulis(ke_layar(d["c"]["s"], d["c"]["za"]), String(d["name"]).to_upper(), 12 + int(minf(zoom, 4.0) * 2.0), Color(1, 1, 1, 0.86))
	for i in range(TANDA.size()):
		var q: Array = TANDA[i]
		var p := ke_layar(q[2], q[3])
		var w := Color("6fe3ff") if q[5] else Color("e8b765")
		var r := 12.0 if sorot == i else 9.5
		draw_circle(p, r + 1.5, Color(0.02, 0.03, 0.05, 0.9))
		draw_circle(p, r, w)
		var l := huruf.get_string_size(q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
		draw_string(huruf, p + Vector2(-l * 0.5, 4.5), q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.04, 0.05, 0.07))
		if sorot == i or zoom >= 2.6:
			_tulis(p + Vector2(0, -15), Bahasa.t(q[1]), 13, Color(1, 1, 1))
	var lk: Dictionary = main.tani.kini() if main.tani and Setelan.isi["penunjuk"] else {}
	if lk.get("tuju", Vector3.INF) != Vector3.INF:                # tujuan langkah berikutnya
		var tj := Stasiun.koord(lk["tuju"])
		var pt := ke_layar(tj.x, tj.y)
		var ry := 13.0 + 2.5 * sin(Time.get_ticks_msec() * 0.004)
		draw_arc(pt, ry, 0.0, TAU, 40, Color(0.02, 0.03, 0.05, 0.9), 6.0, true)
		draw_arc(pt, ry, 0.0, TAU, 40, Color("ffd27a"), 3.0, true)
		_tulis(pt + Vector2(0, 32), Bahasa.t(lk["judul"]), 13, Color("ffd27a"))
	var kk := Stasiun.koord(main.player.global_position)
	var c := ke_layar(kk.x, kk.y)
	var a: float = main.player.arah
	var f := Vector2(cos(a), sin(a))
	var n := Vector2(-f.y, f.x)
	var tr := PackedVector2Array([c + f * 13.0, c - f * 8.0 + n * 8.0, c - f * 4.0, c - f * 8.0 - n * 8.0])
	draw_polyline(tr + PackedVector2Array([tr[0]]), Color(0.02, 0.03, 0.05), 4.0, true)
	draw_colored_polygon(tr, Color("ff5a3c"))
	var u := 1000.0 if k * 1000.0 < 260.0 else 200.0
	var b := Vector2(18.0, size.y - 18.0)
	draw_line(b, b + Vector2(u * k, 0), Color(1, 1, 1, 0.9), 2.0)
	for x in [0.0, u * k]:
		draw_line(b + Vector2(x, -5), b + Vector2(x, 1), Color(1, 1, 1, 0.9), 2.0)
	_tulis(b + Vector2(u * k * 0.5, -8), "1 km" if u > 500.0 else "200 m", 12, Color(1, 1, 1))


static func SIM_BUS(garis: float) -> int:
	return 0 if garis < 800.0 else (1 if garis < 1500.0 else 2)
