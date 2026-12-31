class_name PapanHalte
extends Node3D
## Layar kedatangan di halte bus terdekat (dua muka) dan keterangan untuk layar pemain: dua bus berikutnya, dari letak bus sebenarnya
## (versi web b38Eta: jarak dibagi laju rata-rata, ditambah waktu berhenti di halte antara).

const LAJU := 9.2                                          # m/s rata-rata
const HENTI := 14.0                                        # detik per halte
const WARNA := [Color(0.95, 0.30, 0.25), Color(0.35, 0.62, 1.0), Color(0.45, 0.85, 0.45)]

var peta: Peta
var lalu: LaluLintas
var pemain
var _t := 1.0
var _kotak: Node3D
var _tulis: Array = []                                     # [Label3D nama, baris 1, baris 2] tiap muka
var _kini := -1
var hud := ""


func pasang(p: Peta, l: LaluLintas, pl) -> void:
	peta = p
	lalu = l
	pemain = pl
	_kotak = Node3D.new()
	_kotak.visible = false
	add_child(_kotak)
	var b := MeshInstance3D.new()
	var x := BoxMesh.new()
	x.size = Vector3(0.98, 0.40, 0.07)
	b.mesh = x
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.03, 0.035, 0.04)
	m.roughness = 0.35
	b.material_override = m
	_kotak.add_child(b)
	for e in [0.0, PI]:
		var g := []
		for q in [[-0.44, 0.125, 0.075, Color(0.92, 0.95, 0.96)], [-0.44, 0.0, 0.085, Color(1.0, 0.68, 0.2)], [-0.44, -0.125, 0.085, Color(1.0, 0.68, 0.2)]]:
			var t := Label3D.new()
			t.font_size = 64
			t.pixel_size = q[2] / 64.0
			t.outline_size = 0
			t.shaded = false
			t.double_sided = false
			t.modulate = q[3]
			t.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			t.transform = Transform3D(Basis(Vector3.UP, e), Vector3.ZERO) * Transform3D(Basis(), Vector3(q[0], q[1], 0.038))
			_kotak.add_child(t)
			g.append(t)
		_tulis.append(g)


static func lama(s: float, papan := false) -> String:
	if papan:                                              # di kotak halte selalu Inggris
		return "due" if s < 20.0 else "%d sec" % (roundi(s / 10.0) * 10) if s < 90.0 else "%d min" % roundi(s / 60.0)
	return Bahasa.t("segera") if s < 20.0 else Bahasa.t("%d detik") % (roundi(s / 10.0) * 10) if s < 90.0 else Bahasa.t("%d menit") % roundi(s / 60.0)


## Dua bus berikutnya di halte ke-`i` lajur `l`: [[jalur, detik], ...].
func berikut(l, i: int) -> Array:
	var r := []
	for B in lalu.bus:
		if B.lajur != l or B.kini.is_empty():
			continue
		var u: float = fposmod(B.kini[0] - l.seg0, Stasiun.KEL)
		if B.dir < 0.0:
			u = l.pj - u
		var d: float = fposmod(l.halte[i][0] - u, l.pj)
		if B.kini[4] > 0.0 and (d < 6.0 or d > l.pj - 6.0):
			r.append([B.jalur, 0.0])
			continue
		var n := 0
		for q in l.halte:
			var dq: float = fposmod(q[0] - u, l.pj)
			if dq > 2.0 and dq < d - 1.0:
				n += 1
		r.append([B.jalur, d / LAJU + n * HENTI])
	r.sort_custom(func(a, b): return a[1] < b[1])
	return r.slice(0, 2)


func perbarui(dt: float) -> void:
	_t += dt
	if _t < 0.5:
		return
	_t = 0.0
	var k := Stasiun.koord(pemain.global_position)
	var bd := 90.0
	var pilih := []
	for l in lalu.lajur:
		for i in range(l.halte.size()):
			var j := Vector2(Stasiun.bungkus(l.halte[i][2] - k.x), l.halte[i][3] - k.y).length()
			if j < bd:
				bd = j
				pilih = [l, i]
	hud = ""
	_kotak.visible = not pilih.is_empty() and k.z < 40.0
	if not _kotak.visible:
		return
	var h: Array = pilih[0].halte[pilih[1]]
	var d: PackedFloat32Array = peta._set["p_busStop"]["data"]      # letak pada tiang halte itu
	for i in range(0, d.size(), 16):
		var o := Vector3(d[i + 3], d[i + 7], d[i + 11])
		var c := Stasiun.koord(o)
		if absf(Stasiun.bungkus(c.x - h[2])) < 0.5 and absf(c.y - h[3]) < 0.5:
			_kotak.transform = Transform3D(Basis(Vector3(d[i], d[i + 4], d[i + 8]), Vector3(d[i + 1], d[i + 5], d[i + 9]), Vector3(d[i + 2], d[i + 6], d[i + 10])).orthonormalized() * Basis(Vector3.UP, PI * 0.5), o) * Transform3D(Basis(), Vector3(0.15, 2.18, 1.35))
			break
	var a := berikut(pilih[0], pilih[1])
	for g in _tulis:
		g[0].text = Nama.t(str(h[1]))
		for i in range(2):
			g[i + 1].text = "%s  %s" % [LaluLintas.JALUR_BUS[a[i][0]][2], lama(a[i][1], true)] if i < a.size() else ""
			g[i + 1].modulate = WARNA[a[i][0] % 3] if i < a.size() else Color.WHITE
	if bd < 8.0 and a.size() > 0:
		hud = Bahasa.t("Halte %s") % Nama.t(h[1]) + ": " + ", ".join(a.map(func(q): return "%s %s" % [LaluLintas.JALUR_BUS[q[0]][2], lama(q[1])]))
