extends Control
## Penunjuk di layar saat menerbangkan wahana: lingkar bidik, tanda hidung, arah sandaran, bilah laju, dan ringkasan tombol.

var main
var huruf: Font
const HIJAU := Color(0.55, 1.0, 0.80)
const KUNING := Color(1.0, 0.78, 0.33)
const PUTIH := Color(0.94, 0.96, 0.98)
const TOMBOL := [["Mouse / panah", "arah"], ["W S", "laju"], ["A D", "guling"], ["Shift", "cepat"], ["Spasi", "rem"], ["R F Z C", "geser halus"], ["Klik kanan", "lihat sekitar"], ["V", "kamera"], ["E", "sandar"]]
const TOMBOL_PAD := [["Stik kiri", "arah"], ["RT LT", "laju"], ["RB LB", "guling"], ["A", "cepat"], ["X", "rem"], ["Stik kanan", "lihat sekitar"], ["Back", "kamera"], ["B", "sandar"]]


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	visible = false


func _process(_dt: float) -> void:
	visible = main.pelabuhan.dok != null and main.pelabuhan.mode in ["terbang", "auto"] and not ModeVR.hidup and main.layar.layar == ""
	if visible:
		queue_redraw()


func _titik(arah: Vector3) -> Vector2:                      # arah di kerangka dermaga ke titik layar; INF bila di belakang kamera
	var km: Camera3D = main.player.camera
	var p: Vector3 = km.global_position + main.pelabuhan.dok.global_basis * arah * 1000.0
	return Vector2.INF if km.is_position_behind(p) else km.unproject_position(p)


func _bayang(t: String, p: Vector2, u: int, w: Color, rata := HORIZONTAL_ALIGNMENT_LEFT, lebar := -1.0) -> void:
	draw_string(huruf, p + Vector2(1, 1), t, rata, lebar, u, Color(0, 0, 0, 0.7))
	draw_string(huruf, p, t, rata, lebar, u, w)


func _draw() -> void:
	var pb: Pelabuhan = main.pelabuhan
	var terbang: bool = pb.mode == "terbang"
	var sk := clampf(size.y / 900.0, 0.7, 2.0)
	var depan := Vector3(0, 0, -1)
	if terbang:
		var h := _titik(pb.q * depan)
		var b := _titik(pb.arah * depan)
		if h != Vector2.INF:                                  # hidung
			for s in [-1.0, 1.0]:
				draw_line(h + Vector2(s * 9, 0) * sk, h + Vector2(s * 24, 0) * sk, Color(0, 0, 0, 0.45), 4.0 * sk)
				draw_line(h + Vector2(s * 9, 0) * sk, h + Vector2(s * 24, 0) * sk, PUTIH, 2.0 * sk)
			draw_circle(h, 2.4 * sk, PUTIH)
		if b != Vector2.INF:                                  # bidik
			draw_arc(b, 17.0 * sk, 0.0, TAU, 40, Color(0, 0, 0, 0.45), 4.5 * sk, true)
			draw_arc(b, 17.0 * sk, 0.0, TAU, 40, HIJAU, 2.0 * sk, true)
			if h != Vector2.INF and h.distance_to(b) > 40.0 * sk:
				draw_line(h.move_toward(b, 28.0 * sk), b.move_toward(h, 20.0 * sk), Color(HIJAU, 0.35), 1.5 * sk, true)
	_sandaran(pb, sk)
	# bilah laju di kiri: laju kini terisi, segitiga = laju yang dituju
	var sf: Dictionary = Pelabuhan.SIFAT[pb.pilihan]
	var t := Vector2(size.x * 0.5 - 330.0 * sk, size.y * 0.5 - 90.0 * sk)
	var tg := 180.0 * sk
	var v: float = pb.v.length()
	var ngebut: bool = v > float(sf["laju"]) * 1.05
	var atas: float = sf["cepat"] if ngebut else sf["laju"]
	draw_rect(Rect2(t, Vector2(8 * sk, tg)), Color(0, 0, 0, 0.4))
	var isi := pow(clampf(v / atas, 0.0, 1.0), 0.5)          # skala akar: laju pelan saat sandar tetap terbaca
	draw_rect(Rect2(t + Vector2(0, tg * (1.0 - isi)), Vector2(8 * sk, tg * isi)), KUNING if ngebut or pb.dibatasi else HIJAU)
	if terbang:
		var y := t.y + tg * (1.0 - pow(clampf(pb.laju_tuju / atas, 0.0, 1.0), 0.5))
		draw_colored_polygon(PackedVector2Array([Vector2(t.x + 11 * sk, y), Vector2(t.x + 20 * sk, y - 5 * sk), Vector2(t.x + 20 * sk, y + 5 * sk)]), PUTIH)
	_bayang("%d m/s" % int(round(v)), t + Vector2(-96 * sk, tg * 0.5 + 6 * sk), int(20 * sk), PUTIH, HORIZONTAL_ALIGNMENT_RIGHT, 86 * sk)
	var ket: String = "SANDAR" if not terbang else ("REM" if pb.rem else ("DEKAT DERMAGA" if pb.dibatasi else ("CEPAT" if ngebut else "GAS %d%%" % int(maxf(pb.gas, 0.0) * 100.0))))
	_bayang(Bahasa.t(ket), t + Vector2(-136 * sk, tg * 0.5 + 24 * sk), int(12 * sk), KUNING if ket != "" and not ket.begins_with("GAS") else HIJAU, HORIZONTAL_ALIGNMENT_RIGHT, 126 * sk)
	# ringkasan tombol, meredup setelah 45 detik terbang
	var a := clampf((45.0 - pb._t_terbang) / 3.0, 0.0, 1.0) if terbang else 0.0
	if a > 0.0:
		var d: Array = TOMBOL_PAD if main.gamepad.tersambung else TOMBOL
		var u := int(13 * sk)
		var lebar := 0.0
		for q in d:
			lebar += huruf.get_string_size(q[0] + "  " + Bahasa.t(q[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, u).x + 22 * sk
		var x := (size.x - lebar) * 0.5
		draw_rect(Rect2(x - 14 * sk, 18 * sk, lebar + 6 * sk, 28 * sk), Color(0, 0, 0, 0.42 * a))
		for q in d:
			var l1 := huruf.get_string_size(Bahasa.t(q[0]) + "  ", HORIZONTAL_ALIGNMENT_LEFT, -1, u).x
			_bayang(Bahasa.t(q[0]), Vector2(x, 37 * sk), u, Color(HIJAU, a))
			_bayang(Bahasa.t(q[1]), Vector2(x + l1, 37 * sk), u, Color(PUTIH, a))
			x += l1 + huruf.get_string_size(Bahasa.t(q[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, u).x + 22 * sk


## Belah ketupat di letak sandaran; di luar layar menjadi panah di tepi.
func _sandaran(pb: Pelabuhan, sk: float) -> void:
	var km: Camera3D = main.player.camera
	var g: Vector3 = pb.dok.global_transform * (pb.sandaran(0)[0] as Vector3)
	var j: float = pb.p.distance_to(pb.sandaran(0)[0])
	if j < 25.0 and pb.mode == "terbang":
		return
	var l := km.global_transform.affine_inverse() * g
	var tengah := size * 0.5
	var p: Vector2 = km.unproject_position(g) if l.z < 0.0 else Vector2.INF
	var w := HIJAU if pb.boleh_sandar() or pb.mode == "auto" else KUNING
	var ket := Pelabuhan._m(j)
	if p != Vector2.INF and Rect2(Vector2(40, 60) * sk, size - Vector2(80, 130) * sk).has_point(p):
		var r := 11.0 * sk
		var bk := PackedVector2Array([p + Vector2(0, -r), p + Vector2(r, 0), p + Vector2(0, r), p + Vector2(-r, 0), p + Vector2(0, -r)])
		draw_polyline(bk, Color(0, 0, 0, 0.45), 4.5 * sk, true)
		draw_polyline(bk, w, 2.0 * sk, true)
		_bayang(Bahasa.t("Sandaran 1") + "  " + ket, p + Vector2(18, 5) * sk, int(14 * sk), w)
	else:
		var ar := Vector2(l.x, -l.y).normalized() if Vector2(l.x, l.y).length() > 0.01 else Vector2.DOWN
		var e := tengah + ar * minf(size.x, size.y) * 0.36
		var n := ar.orthogonal()
		draw_colored_polygon(PackedVector2Array([e + ar * 16 * sk, e - ar * 4 * sk + n * 9 * sk, e - ar * 4 * sk - n * 9 * sk]), w)
		_bayang(ket, e - ar * 26 * sk + Vector2(-30, 5) * sk, int(14 * sk), w, HORIZONTAL_ALIGNMENT_CENTER, 60 * sk)
