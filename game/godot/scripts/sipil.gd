class_name Sipil
extends Node3D
## Rincian 9 sekolah dan 2 rumah sakit di atas gedung peta web: serambi, garis lintasan dan lapangan, gawang, tribun, rak sepeda, kanopi, landasan helikopter, dan papan nama.
## Letak dan ukuran gedung serta lapangannya tetap milik peta (web buildCivic): lintasan 52 x 34 m di belakang gedung sekolah, sayap rumah sakit di +za.

const JAUH := 420.0

var _tumpuk := {}                                          # nama mesh -> Array[Transform3D]
var _bahan: ShaderMaterial
var _cat: ShaderMaterial
var sekolah: Array = []                                    # [s, za, nama]
var rumah_sakit: Array = []


func pasang(p: Peta) -> void:
	_bahan = PerabotKota.bahan(p.derau, 0.0)
	_bahan.set_shader_parameter("nyala_siang", 0.7)
	_cat = ShaderMaterial.new()
	_cat.shader = load("res://shaders/garis.gdshader")
	_cat.set_shader_parameter("derau", p.derau)
	var g: Node = load("res://assets/kota/Sipil.glb").instantiate()
	for x in p.kota.gedung:
		if x.g == 8 and absf(x.t - 8.0) < 0.05 and absf(x.d - 16.0) < 0.05 and x.w > 25.0 and x.w < 46.5:
			_sekolah(x.s, x.za, x.w, p.distrik(x.s, x.za))
		elif absf(x.t - 24.0) < 0.05 and absf(x.d - 22.0) < 0.05 and x.g == 0 and x.w > 40.0 and x.w < 52.5:
			_rumah_sakit(x.s, x.za, x.w, p.distrik(x.s, x.za))
		else:
			continue
		var o := Stasiun.pos(x.s, x.za)
		for nm: String in _tumpuk:
			var mi: MeshInstance3D = g.find_child("SM_" + nm, true, false)
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			if not mi.has_meta("jala"):
				mi.set_meta("jala", PerabotKota.mesh_custom(mi.mesh))
			mm.mesh = mi.get_meta("jala")
			mm.instance_count = _tumpuk[nm].size()
			for i in range(mm.instance_count):
				var t: Transform3D = _tumpuk[nm][i]
				t.origin -= o
				mm.set_instance_transform(i, t)
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.material_override = _cat if nm == "garis" else _bahan
			n.position = o
			n.visibility_range_end = 260.0 if nm in ["garis", "rak"] else JAUH
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if nm == "garis" else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			add_child(n)
		_tumpuk.clear()
	g.free()


func _taruh(nm: String, s: float, za: float, h: float, yaw := 0.0, sk := Vector3.ONE) -> void:
	if not _tumpuk.has(nm):
		_tumpuk[nm] = []
	_tumpuk[nm].append(Stasiun.di(s, za, h, yaw) * Transform3D(Basis.from_scale(sk), Vector3.ZERO))


## Garis cat selebar `l` dari a ke b (s, za), dipotong pendek supaya mengikuti lengkung lantai.
func _garis(a: Vector2, b: Vector2, l := 0.08) -> void:
	var d := b - a
	var n := maxi(1, int(ceil(absf(d.x) / 6.0)))
	for i in range(n):
		var c := a + d * (i + 0.5) / n
		_taruh("garis", c.x, c.y, 0.035, atan2(d.x, d.y), Vector3(l, 1.0, d.length() / n + 0.02))


## Bujur sangkar bersudut bulat (r = jari-jari sudut), untuk garis lintasan.
func _lintasan(c: Vector2, hs: float, hz: float, r: float) -> void:
	var t := []
	for q in [[1, 1, 0.0], [-1, 1, PI * 0.5], [-1, -1, PI], [1, -1, PI * 1.5]]:
		for i in range(6 if r > 0.1 else 1):
			var w: float = q[2] + PI * 0.5 * i / 5.0
			t.append(c + Vector2(q[0] * (hs - r), q[1] * (hz - r)) + Vector2(cos(w), sin(w)) * r)
	for i in range(t.size()):
		_garis(t[i], t[(i + 1) % t.size()])


func _tulis(s: float, za: float, h: float, maju: float, yaw: float, teks: String, tinggi: float, w: Color) -> void:
	var l := Label3D.new()
	l.text = Nama.t(teks)
	l.font = load("res://assets/huruf/InterDisplay-SemiBold.otf")
	l.font_size = 96
	l.pixel_size = tinggi / 70.0
	l.outline_size = 0
	l.modulate = w
	l.shaded = false
	l.double_sided = false
	l.visibility_range_end = 260.0
	l.transform = Stasiun.di(s, za, h, yaw).translated_local(Vector3(0, 0, maju))
	add_child(l)


func _sekolah(s: float, za: float, w: float, distrik: String) -> void:
	sekolah.append([s, za, distrik])
	_taruh("serambi", s, za - 8.0, 0.0, PI)
	_tulis(s, za - 8.0, 4.05, 2.17, PI, (Nama.t(distrik) + " School").to_upper(), 0.34, Color(0.93, 0.90, 0.80))
	for sg: float in [-1.0, 1.0]:
		_taruh("rak", s + sg * (w * 0.5 - 4.5), za - 8.75, 0.0, PI)
		_taruh("tribun", s + sg * 11.0, za + 11.7, 0.0)
	var c := Vector2(s, za + 29.0)                          # lintasan 52 x 34 m; lajur dibatasi garis tiap 1,3 m
	var hs := minf(26.0, w * 0.5 + 3.0)
	for q: float in [0.12, 1.36, 2.62, 3.88]:
		_lintasan(c, hs - q, 17.0 - q, 7.0 - q)
	_garis(c + Vector2(-6.0, -16.9), c + Vector2(-6.0, -13.1), 0.12)
	var ls := hs - 6.4
	var lz := 11.2
	_lintasan(c, ls, lz, 0.0)
	_garis(c + Vector2(0, -lz), c + Vector2(0, lz))
	for i in range(20):
		var a0 := TAU * i / 20.0
		var a1 := TAU * (i + 1) / 20.0
		_garis(c + Vector2(cos(a0), sin(a0)) * 3.6, c + Vector2(cos(a1), sin(a1)) * 3.6)
	for sg: float in [-1.0, 1.0]:
		var x := sg * ls
		var d := -sg * 5.0
		_garis(c + Vector2(x, -5.5), c + Vector2(x + d, -5.5))
		_garis(c + Vector2(x, 5.5), c + Vector2(x + d, 5.5))
		_garis(c + Vector2(x + d, -5.5), c + Vector2(x + d, 5.5))
		_taruh("gawang", c.x + x, c.y, 0.0, -sg * PI * 0.5)


func _rumah_sakit(s: float, za: float, w: float, distrik: String) -> void:
	rumah_sakit.append([s, za, distrik])
	var nama := (Nama.t(distrik) + " Hospital").to_upper()
	_taruh("kanopi_rs", s, za - 11.0, 0.0, PI)
	_tulis(s, za - 11.0, 5.0, 6.32, PI, nama, 0.52, Color(0.10, 0.25, 0.75))
	_tulis(s, za - 11.0, 23.05, 0.14, PI, nama, 1.05, Color(0.06, 0.20, 0.62))
	var sy := s + w * 0.5 - 8.0                             # gawat darurat di sayap +s, menghadap halaman belakang
	_taruh("kanopi_rs", sy, za + 23.0, 0.0, 0.0)
	_tulis(sy, za + 23.0, 5.0, 6.32, 0.0, "EMERGENCY", 0.52, Color(0.85, 0.05, 0.03))
	_taruh("totem", s - 11.0, za - 20.5, 0.0, PI)
	_tulis(s - 11.0, za - 20.5, 3.75, 0.19, PI, "H", 0.95, Color(0.95, 0.97, 1.0))
	_tulis(s - 11.0, za - 20.5, 2.55, 0.19, PI, "HOSPITAL", 0.17, Color(0.03, 0.10, 0.40))
	_tulis(s - 11.0, za - 20.5, 2.15, 0.19, PI, Nama.t(distrik).to_upper(), 0.15, Color(0.05, 0.06, 0.08))
	_tulis(s - 11.0, za - 20.5, 1.45, 0.19, PI, "Emergency: rear yard", 0.10, Color(0.6, 0.04, 0.03))
	_taruh("helipad", s + 10.0, za, 24.0, 0.0)
