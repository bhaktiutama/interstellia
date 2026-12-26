class_name Pelabuhan
extends Node3D
## Dermaga despun di ujung sumbu, kapsul terowongan, kapal-kapal, dan KS-07S yang bisa diterbangkan. Gerak dan urutannya dari versi web
## (copper6.md 2.3 sampai 2.6). Semua letak kapal disimpan di kerangka dermaga (inersia); node "dok" memutarnya ke kerangka stasiun.

signal pesan(teks: String)

const RING_Z := -4780.0
const Z_HUB := -3999.0
const Z_DOK := -4765.0
const SUDUT := [PI * 0.25, PI * 0.75, PI * 1.25, PI * 1.75]
const GERBANG := Vector2(110.0, 166.5)                    # s, za
const TURUN_KS := -1.58                                    # geser badan KS-07S supaya punggungnya menempel di kerah sandar
const MATA := Vector3(0.0, 2.55 + TURUN_KS, -1.52)
const NAMA_KAPAL := {"ks07": ["KS-07S", "KS-07S Kestrel", 1, "10,6 x 10,2"], "pr11": ["PR-11", "PR-11 Petrel", 2, "19 x 13,8"], "gx01": ["GX-01", "GX-01 Ambang", 2, "27,5 x 9,9"]}
const URUT := ["ks07", "pr11", "gx01"]
const WARNA_KAPAL := {"ks07": Vector3(0.72, 0.73, 0.73), "pr11": Vector3(0.60, 0.575, 0.52), "gx01": Vector3(0.50, 0.49, 0.45)}
## Letak kabin di kerangka kapal terhadap kabin KS-07S; kabin yang sama dipakai ketiga kapal (di web PR-11 juga memakai kokpit KS-07).
const GESER_KABIN := {"ks07": Vector3.ZERO, "pr11": Vector3(0, 0.15, -1.25), "gx01": Vector3(0, -0.62, -5.18)}
## Bagian lambung yang tidak digambar saat dilihat dari kursi pilot: [bak kokpit dari, sampai, gelembung dari, sampai].
const LUBANG := {"pr11": [Vector3(-0.585, 0.05, -4.25), Vector3(0.585, 2.0, -2.05), Vector3(-0.74, 0.80, -5.7), Vector3(0.74, 1.6, -1.0)], "gx01": [Vector3(-0.62, -0.74, -8.2), Vector3(0.62, 0.45, -5.95), Vector3.ZERO, Vector3.ZERO]}
const KOTAK := {"ks07": Vector3(5.6, 2.2, 5.6), "pr11": Vector3(7.3, 2.2, 10.0), "gx01": Vector3(5.6, 2.4, 14.2)}
## Sifat terbang tiap wahana: laju penuh dan laju Shift (m/s), percepatan, rem (m/s2), putaran angguk, geleng, guling (rad/s), miring saat menikung (rad).
const SIFAT := {"ks07": {"laju": 260.0, "cepat": 1100.0, "tarik": 45.0, "rem": 95.0, "putar": Vector3(1.25, 1.10, 2.4), "miring": 0.75},
	"pr11": {"laju": 220.0, "cepat": 900.0, "tarik": 34.0, "rem": 80.0, "putar": Vector3(0.95, 0.85, 1.7), "miring": 0.60},
	"gx01": {"laju": 240.0, "cepat": 1000.0, "tarik": 28.0, "rem": 70.0, "putar": Vector3(0.75, 0.68, 1.3), "miring": 0.50}}
const JAUH_SANDAR := 2000.0                                # tombol E: sandar otomatis dari jarak ini
const LAJU_SANDAR := 300.0
const BATAS_BIDIK := Vector2(0.55, 1.25)                   # sudut terjauh lingkar bidik dari hidung: kokpit, kamera luar
const JAUH_PILIH := {"ks07": 20.0, "pr11": 27.0, "gx01": 35.0}

var main
var luar: Luar
var pemain
var dok: Node3D
var siap := false
var _mode_lalu := ""
var mode := ""                                             # "", kapsul, pilih, masuk, sandar, lepas, terbang, auto
var perjalanan := false                                    # dari gerbang B1: semuanya 5 kali lebih cepat
var pernah := {"kapsul": false, "kokpit": false, "terbang": false}
# kapsul
var kapsul: Node3D
var kz := Z_HUB
var kv := 0.0
var karah := -1
var _bas := Basis.IDENTITY
# kapal
var kapal: Node3D
var pilihan := "ks07"                                      # kapal pemain, ikut tersimpan
var _samping := 1.0
var jarak_kejar := 24.0                                    # kamera belakang, diatur roda tetikus (12 sampai 90 m)
var _cad: Node3D
var _kabin: Node3D
var p := Vector3.ZERO
var q := Quaternion.IDENTITY
var v := Vector3.ZERO
var w := Vector3.ZERO
var stk := Vector2.ZERO
var geser := Vector3.ZERO
var gas := 0.0
var mesin := 0.0
var dorong := 1.0
var belok := 0.0
var arah := Quaternion.IDENTITY                            # kerangka bidik: mouse, panah, atau stik memutarnya, hidung wahana mengejar, kamera luar mengikutinya
var pad := {}                                              # masukan analog dari gamepad atau tangan VR (gamepad.gd, mode_vr.gd)
var laju_tuju := 0.0
var dibatasi := false                                      # laju dipangkas karena mendekati sandaran
var _lihat_bebas := false
var _t_terbang := 0.0
var _magnet := false                                       # sandar sendiri bila merapat pelan; baru hidup setelah pernah menjauh 60 m
var rem := false
var thr := 0.0
var rcs := 0.0
var belakang := false
var uji := {}                                              # masukan paksa untuk uji: f, sx, sy, roll, kx, ky, boost
var _t := 0.0
var _dari := {}
var _lihat := Vector2.ZERO
var _lihat_kapsul := Vector2.ZERO
var _kepala := Vector3.ZERO
var _akel := Vector3.ZERO
var _toleh := Vector2.ZERO
var _qk := Quaternion.IDENTITY
var _qk_ada := false
var _p0 := Transform3D.IDENTITY
var _T := 0.0                                              # detik simulasi dermaga
var _bahan_mesin: ShaderMaterial
var _bahan_ai: ShaderMaterial
var _tunda: Node3D
var _ai: Node3D
var _pandu: MeshInstance3D
var _pandu_b: StandardMaterial3D
var _layar: SubViewport
var _gambar: Control
var _t_layar := 0.0
var _gelap: ColorRect
var _teks_kapsul: Label3D
var suara: Suara


func pasang(m, l: Luar) -> void:
	main = m
	luar = l
	pemain = m.player
	p = sandaran(0)[0]
	q = sandaran(0)[1]


static func sandaran(i: int) -> Array:
	var a: float = SUDUT[i]
	var y := Vector3(-cos(a), -sin(a), 0)
	var b := Basis(y.cross(Vector3(0, 0, 1)), y, Vector3(0, 0, 1))
	return [Vector3(84.2 * cos(a), 84.2 * sin(a), RING_Z + (29.5 if i == 2 else -1.0)), b.get_rotation_quaternion()]


# ---------- bangun ----------
func _bangun() -> void:
	siap = true
	var a: Node = load("res://assets/luar/Dermaga.glb").instantiate()
	var ms := {}
	for n in a.find_children("*", "MeshInstance3D", true, false):
		ms[str(n.name)] = n.mesh
	a.free()
	dok = Node3D.new()
	add_child(dok)
	var kaku := {"kaku": true, "warna": Vector3(0.72, 0.73, 0.73)}
	var b := luar.bahan("luar", kaku)
	var d := _pasang(ms["SM_dermaga"], b, dok, Luar.LAPIS_DOK)
	d.position = Vector3(0, 0, RING_Z)
	# batang dan lorong ikut stasiun, bukan dermaga
	for i in range(14):
		_pasang(ms["SM_batang"], b, self, Luar.LAPIS_DOK).position = Vector3(0, 0, -4065.0 - i * 50.0)
	_pasang(ms["SM_cincin"], b, self, Luar.LAPIS_DOK).position = Vector3(0, 0, -4355.0)
	_pasang(ms["SM_lorong"], b, self, Luar.LAPIS_DOK).position = Vector3(0, 0, -4018.0)
	var cincin := MultiMesh.new()
	cincin.transform_format = MultiMesh.TRANSFORM_3D
	var tor := TorusMesh.new()
	tor.inner_radius = 3.08
	tor.outer_radius = 3.32
	tor.rings = 40
	tor.ring_segments = 6
	cincin.mesh = tor
	cincin.instance_count = 29
	for i in range(29):
		cincin.set_instance_transform(i, Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 0, -4035.0 - i * 25.0)))
	var nyala := StandardMaterial3D.new()
	nyala.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	nyala.albedo_color = Color(0.62, 0.85, 1.0) * 1.6
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = cincin
	mi.material_override = nyala
	add_child(mi)
	kapsul = Node3D.new()
	add_child(kapsul)
	_pasang(ms["SM_kapsul"], luar.bahan("luar", kaku), kapsul, Luar.LAPIS_DOK)
	_teks_kapsul = Label3D.new()
	_teks_kapsul.font = load("res://assets/huruf/Inter-Medium.otf")
	_teks_kapsul.font_size = 40
	_teks_kapsul.pixel_size = 0.0009
	_teks_kapsul.modulate = Color(0.44, 0.94, 0.78)
	_teks_kapsul.outline_size = 0
	_teks_kapsul.shaded = false
	_teks_kapsul.position = Vector3(0, 0.22, -1.255)
	kapsul.add_child(_teks_kapsul)
	var lk := OmniLight3D.new()
	lk.light_color = Color(1.0, 0.93, 0.82)
	lk.light_energy = 0.8
	lk.omni_range = 6.0
	lk.light_cull_mask = Luar.LAPIS_DOK
	lk.position = Vector3(0, 0.9, 0.3)
	kapsul.add_child(lk)
	# kapal: pemain di sandaran 1, terjadwal di 2, kargo di 3, cadangan di 4, kapal tunda berpatroli
	var kg := Node3D.new()
	dok.add_child(kg)
	kg.transform = Transform3D(Basis(sandaran(2)[1]), sandaran(2)[0] - Basis(sandaran(2)[1]).y * 5.35)
	_pasang(ms["SM_kargo"], b, kg, Luar.LAPIS_DOK)
	var kt := MultiMesh.new()
	kt.transform_format = MultiMesh.TRANSFORM_3D
	kt.use_colors = true
	kt.use_custom_data = true
	kt.mesh = ms["SM_kontainer"]
	kt.instance_count = 24
	var wr := [Color(0.42, 0.10, 0.05), Color(0.05, 0.13, 0.27), Color(0.62, 0.42, 0.06), Color(0.30, 0.31, 0.33), Color(0.08, 0.22, 0.09)]
	var i := 0
	for k in range(6):
		for xy in [[-2.6, 2.6], [2.6, 2.6], [-2.6, -2.6], [2.6, -2.6]]:
			kt.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(xy[0], xy[1], -17.0 + k * 6.6)))
			kt.set_instance_color(i, wr[(k * 3 + (1 if xy[0] > 0.0 else 0) + (2 if xy[1] > 0.0 else 0)) % 5])
			kt.set_instance_custom_data(i, Color(1, 1, 1, fmod(i * 0.618, 1.0)))
			i += 1
	var km := MultiMeshInstance3D.new()
	km.multimesh = kt
	km.material_override = luar.bahan("luar", {"peran": 0})
	km.layers = Luar.LAPIS_DOK
	kg.add_child(km)
	_tunda = Node3D.new()
	dok.add_child(_tunda)
	_pasang(ms["SM_tunda"], luar.bahan("luar", {"kaku": true, "warna": Vector3(0.70, 0.42, 0.04)}), _tunda, Luar.LAPIS_DOK)
	for k in range(4):                                     # lampu kerja tiap sandaran
		for sg: float in [-1.0, 1.0]:
			var o := OmniLight3D.new()
			o.light_color = Color(1.0, 0.95, 0.86)
			o.light_energy = 3.0
			o.omni_range = 22.0
			o.omni_attenuation = 1.4
			o.light_cull_mask = Luar.LAPIS_DOK
			o.position = Vector3(cos(SUDUT[k]), sin(SUDUT[k]), 0) * 80.5 + Vector3(-sin(SUDUT[k]), cos(SUDUT[k]), 0) * sg * 4.2 + Vector3(0, 0, RING_Z - sg * 8.0)
			dok.add_child(o)
	for k in range(4):                                     # nomor sandaran di cincin
		var t := Label3D.new()
		t.text = "B%d" % (k + 1)
		t.font = load("res://assets/huruf/InterDisplay-SemiBold.otf")
		t.font_size = 160
		t.pixel_size = 0.016
		t.modulate = Color(0.9, 0.42, 0.08)
		t.outline_size = 0
		t.double_sided = false
		t.shaded = false
		var ar := Vector3(cos(SUDUT[k]), sin(SUDUT[k]), 0)
		var tg := Vector3(-sin(SUDUT[k]), cos(SUDUT[k]), 0)
		t.transform = Transform3D(Basis(tg, Vector3(0, 0, -1), -ar) * Basis(Vector3.UP, PI), ar * 74.75 + tg * 7.4 + Vector3(0, 0, RING_Z))
		dok.add_child(t)
	_panduan()
	_layar_kokpit()
	_susun_kapal()
	_gelap = ColorRect.new()
	_gelap.color = Color(0, 0, 0, 0)
	_gelap.set_anchors_preset(Control.PRESET_FULL_RECT)
	_gelap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cl := CanvasLayer.new()
	cl.layer = 5
	add_child(cl)
	cl.add_child(_gelap)


func _pasang(m: Mesh, b: Material, induk: Node, lapis: int) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = b
	n.layers = lapis
	induk.add_child(n)
	return n


## Kapal pilihan di sandaran 1, dua lainnya terjadwal di sandaran 2 dan cadangan di sandaran 4 (urutan armada seperti versi web).
func _susun_kapal() -> void:
	if _kabin.get_parent():
		_kabin.get_parent().remove_child(_kabin)
	for n in [kapal, _ai, _cad]:
		if n:
			n.queue_free()
	var id := susunan()
	_bahan_mesin = luar.bahan("luar", {"kaku": true, "warna": WARNA_KAPAL[id[0]]})
	_bahan_ai = luar.bahan("luar", {"kaku": true, "warna": WARNA_KAPAL[id[1]]})
	kapal = _wahana(id[0], _bahan_mesin)
	dok.add_child(kapal)
	_ai = _wahana(id[1], _bahan_ai)
	dok.add_child(_ai)
	_cad = _wahana(id[2], luar.bahan("luar", {"kaku": true, "warna": WARNA_KAPAL[id[2]]}))
	dok.add_child(_cad)
	_cad.transform = Transform3D(Basis(sandaran(3)[1]), sandaran(3)[0])
	kapal.add_child(_kabin)
	_kabin.position = GESER_KABIN[pilihan]
	for n in _kabin.find_children("Pinjam*", "", false, false):
		_kabin.remove_child(n)
		n.queue_free()
	if pilihan != "ks07":                                  # kokpit KS-07S dipasang di badan kapal lain
		var k := KS07SModel.new()
		k.name = "Pinjam"
		k.transform = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(0, TURUN_KS, 0))
		_kabin.add_child(k)
		for g in k.find_children("*", "GeometryInstance3D", true, false):
			g.layers = Luar.LAPIS_DOK
			g.visible = str(g.name) == "SM_KS07S_Kokpit" or (pilihan == "pr11" and str(g.name) == "SM_KS07S_Kanopi")
		for c in k.find_children("*", "CollisionObject3D", true, false):
			c.queue_free()
		for i in range(2):
			_bahan_mesin.set_shader_parameter(["bak_a", "bak_b"][i], LUBANG[pilihan][i])
			_bahan_mesin.set_shader_parameter(["gel_a", "gel_b"][i], LUBANG[pilihan][i + 2])
	_pandu.scale = KOTAK[pilihan] / KOTAK["ks07"]


func susunan() -> Array:
	return [pilihan] + URUT.filter(func(x): return x != pilihan)


func nama() -> String:
	return NAMA_KAPAL[pilihan][0]


func mata() -> Vector3:
	return MATA + GESER_KABIN[pilihan]


## Ganti kapal pemain; hanya di pandangan sandaran atau saat tidak sedang di kapal.
func pilih_kapal(id: String) -> bool:
	if id == pilihan or not NAMA_KAPAL.has(id) or mode in ["masuk", "sandar", "lepas", "terbang", "auto"]:
		return false
	pilihan = id
	if siap:
		_susun_kapal()
	return true


func roda(naik: bool) -> void:
	if belakang:
		jarak_kejar = clampf(jarak_kejar * (0.9 if naik else 1.11), 12.0, 90.0)


func _wahana(id: String, b: ShaderMaterial) -> Node3D:
	var n := Node3D.new()
	n.set_meta("id", id)
	var f := "res://assets/luar/Wahana_%s.glb" % id
	if id != "ks07" and ResourceLoader.exists(f):
		var a: Node = load(f).instantiate()
		for m in a.find_children("*", "MeshInstance3D", true, false):
			_pasang(m.mesh, b, n, Luar.LAPIS_DOK)
		a.free()
		return n
	var k := KS07SModel.new()
	k.transform = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(0, TURUN_KS, 0))
	n.add_child(k)
	n.ready.connect(func():
		for g in k.find_children("*", "GeometryInstance3D", true, false):
			g.layers = Luar.LAPIS_DOK
		for nm in ["KakiHidung", "KakiL", "KakiR", "Tangga"]:          # kaki dan tangga ditarik di angkasa
			var kk = k.root.find_child("SM_KS07S_" + nm, true, false)
			if kk:
				kk.visible = false
		for c in k.find_children("*", "CollisionObject3D", true, false):
			c.queue_free())
	return n


## Kotak garis seukuran wahana di sandaran 1: hijau berdenyut bila boleh sandar.
func _panduan() -> void:
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_LINES)
	var u := Vector3(5.6, 2.2, 5.6)
	for x in [-1, 1]:
		for y in [-1, 1]:
			for e in [[Vector3(x, y, -1), Vector3(x, y, 1)], [Vector3(x, -1, y), Vector3(x, 1, y)], [Vector3(-1, x, y), Vector3(1, x, y)]]:
				im.surface_add_vertex(e[0] * u)
				im.surface_add_vertex(e[1] * u)
	for e in [[Vector3(-0.3, 1, 0), Vector3(0.3, 1, 0)], [Vector3(0, 1, -0.3), Vector3(0, 1, 0.3)]]:
		im.surface_add_vertex(e[0] * u)
		im.surface_add_vertex(e[1] * u)
	im.surface_end()
	_pandu_b = StandardMaterial3D.new()
	_pandu_b.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_pandu_b.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_pandu = MeshInstance3D.new()
	_pandu.mesh = im
	_pandu.material_override = _pandu_b
	_pandu.transform = Transform3D(Basis(sandaran(0)[1]), sandaran(0)[0])
	_pandu.visible = false
	dok.add_child(_pandu)


func _layar_kokpit() -> void:
	_kabin = Node3D.new()
	_kabin.name = "Kabin"
	_layar = SubViewport.new()
	_layar.size = Vector2i(768, 256)
	_layar.disable_3d = true
	_layar.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_layar)
	_gambar = Control.new()
	_gambar.size = Vector2(768, 256)
	_gambar.draw.connect(_lukis)
	_layar.add_child(_gambar)
	for j in range(3):                                     # kiri, tengah, kanan; ukuran dan miring dari kokpit.py
		var tl := deg_to_rad([-14.0, 0.0, 14.0][j])
		var pj: float = [0.215, 0.30, 0.215][j]
		var tg: float = [0.175, 0.205, 0.175][j]
		var c: Vector3 = [Vector3(2.29, 2.105, -0.305), Vector3(2.318, 2.105, 0), Vector3(2.29, 2.105, 0.305)][j]
		var s := QuadMesh.new()
		s.size = Vector2(pj, tg)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_texture = _layar.get_texture()
		m.albedo_color = Color(1.5, 1.5, 1.5)
		m.uv1_scale = Vector3(1.0 / 3.0, 1, 1)
		m.uv1_offset = Vector3(j / 3.0, 0, 0)
		var n := MeshInstance3D.new()
		n.mesh = s
		n.material_override = m
		n.layers = Luar.LAPIS_DOK
		# kerangka model: hidung +X; muka layar menghadap pilot (-X), lalu miring 24 derajat ke atas
		var B := Basis(Vector3.UP, tl) * Basis(Vector3.BACK, deg_to_rad(24.0)) * Basis(Vector3.UP, -PI * 0.5)
		n.transform = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(0, TURUN_KS, 0)) * Transform3D(B, c + B * Vector3(0, 0.006, 0.0165))
		_kabin.add_child(n)
	var l := OmniLight3D.new()                              # lampu kabin redup
	l.light_color = Color(1.0, 0.86, 0.68)
	l.light_energy = 0.55
	l.omni_range = 2.6
	l.light_cull_mask = Luar.LAPIS_DOK
	l.position = MATA + Vector3(0, 0.12, 0.35)
	_kabin.add_child(l)


# ---------- masuk dan keluar ----------
func aktif() -> bool:
	return mode != ""


func _buka() -> void:
	luar.tampilkan(true)
	if not siap:
		_bangun()
	visible = true


func masuk_kapsul(arah: int) -> void:
	_buka()
	karah = arah
	kz = Z_HUB if arah < 0 else Z_DOK
	kv = 0.0
	mode = "kapsul"
	pernah["kapsul"] = true
	_bas = Stasiun.basis(Hub.S)
	_lihat_kapsul = Vector2.ZERO
	pemain.kendaraan = null
	pemain.mulai_kendara(self, 0.3)
	pemain.camera.near = 0.08
	pemain.camera.far = 120000.0
	pesan.emit("Kapsul terowongan: meluncur 766 m ke dermaga despun (Shift = 5x)." if arah < 0 else "Kembali ke hub nol-g.")


## Gerbang B1 di dinding utara terminal: lift, hub, lalu kapsul, semuanya 5 kali lebih cepat.
func mulai_perjalanan() -> void:
	perjalanan = true
	main.hub.berangkat(true)
	pesan.emit("Gerbang B1: lorong ke lift dermaga, naik 994 m ke hub nol-g, lalu kapsul terowongan ke modul dermaga (5x). E = langsung ke pilihan wahana.")


func ke_dermaga() -> void:
	if main.hub.di_kabin or main.hub.melayang:
		main.hub.lepas()
	_buka()
	pemain.kendaraan = null
	pemain.mulai_kendara(self, 0.3)
	pemain.camera.near = 0.08
	pemain.camera.far = 120000.0
	perjalanan = false
	p = sandaran(0)[0]
	q = sandaran(0)[1]
	v = Vector3.ZERO
	mode = "pilih"
	_t = 0.0
	belakang = false
	_lihat = Vector2(0, -0.05)
	pesan.emit("Modul dermaga: tiga wahana siaga. Panah kiri / kanan atau 1-3 memilih wahana, E naik, L kembali ke terowongan.")


func _duduk() -> void:
	mode = "sandar"
	pernah["kokpit"] = true
	belakang = false
	_lihat = Vector2(0, -0.05)
	_gelap.color.a = 0.0
	pesan.emit("Di kokpit %s. E = lepas sandar, L = keluar ke terowongan." % nama())


## Selesai total: kembali jadi pejalan kaki (dipakai saat pindah tempat).
func batal() -> void:
	perjalanan = false
	if mode == "":
		return
	_tutup()
	pemain.kendaraan = null
	pemain.selesai_kendara(GERBANG.x, GERBANG.y + 8.0, PI, 0.0)


func _tutup() -> void:
	mode = ""
	visible = false
	_gelap.color.a = 0.0
	_layar.render_target_update_mode = SubViewport.UPDATE_DISABLED
	luar.tampilkan(false)
	pemain.camera.near = 0.1
	pemain.camera.far = 9500.0
	p = sandaran(0)[0]
	q = sandaran(0)[1]
	v = Vector3.ZERO
	thr = 0.0
	rcs = 0.0


func aksi() -> Array:
	match mode:
		"kapsul":
			var sisa := kz - Z_DOK if karah < 0 else Z_HUB - kz
			return ["lewati" if karah < 0 else "", "Kapsul terowongan: %.1f m/s, sisa %d m. %s" % [kv, int(sisa), "E langsung ke dermaga, Shift 5x" if karah < 0 else "Shift 5x"]]
		"pilih":
			return ["naik", "Naik ke %s · %d awak · %s m · panah atau 1-3 ganti wahana, L kembali" % [NAMA_KAPAL[pilihan][1], NAMA_KAPAL[pilihan][2], NAMA_KAPAL[pilihan][3]]]
		"masuk":
			return ["duduk_kapal", "Langsung duduk di kursi pilot"]
		"sandar":
			return ["lepas", "Lepas sandar (L keluar ke terowongan, V %s)" % ("kokpit" if belakang else "kamera belakang")]
		"lepas":
			return ["", "Lepas sandar..."]
		"auto":
			return ["", "Sandar otomatis, %s lagi" % _m(p.distance_to(sandaran(0)[0]))]
		"terbang":
			if boleh_sandar():
				return ["sandar_auto", "Sandar otomatis (%s)" % _m(p.distance_to(sandaran(0)[0]))]
			if p.distance_to(sandaran(0)[0]) < JAUH_SANDAR:
				return ["", "Kurangi laju di bawah %d m/s untuk sandar otomatis" % int(LAJU_SANDAR)]
	return []


func lakukan(kunci: String) -> void:
	match kunci:
		"lewati":
			ke_dermaga()
		"naik":
			mode = "masuk"
			_t = 0.0
			_p0 = _kamera_pilih()
			pesan.emit("Melayang lewat cincin sandar ke palka atas wahana.")
		"duduk_kapal":
			if _t > 0.4:
				_duduk()
		"lepas":
			mode = "lepas"
			_t = 0.0
			_bunyi("lepas")
			pesan.emit("Lepas sandar: menjauh 15 m dari cincin, lalu kendali di tanganmu.")
		"sandar_auto":
			_mulai_sandar()
			pesan.emit("Sandar otomatis ke sandaran 1.")


func boleh_sandar() -> bool:
	return mode == "terbang" and p.distance_to(sandaran(0)[0]) < JAUH_SANDAR and v.length() < LAJU_SANDAR


## Jalur sandar otomatis: dari letak sekarang memutari batang dermaga dan tutup stasiun bila perlu, ke gerbang 60 m di luar sandaran, lalu lurus masuk.
func _mulai_sandar() -> void:
	mode = "auto"
	_t = 0.0
	var s1: Vector3 = sandaran(0)[0]
	var u := Vector3(cos(SUDUT[0]), sin(SUDUT[0]), 0)
	var gerbang := s1 + u * 60.0
	var titik: Array[Vector3] = [p]
	if p.distance_to(s1) > 45.0 or (p - s1).normalized().dot(u) < 0.6:
		var a := p
		var r := Vector2(a.x, a.y).length()
		if r > 900.0 and a.z > -4250.0 and a.z < 4250.0:                 # di samping lambung: maju dulu melewati tepi tutup stasiun
			a = Vector3(a.x, a.y, 0.0) * (maxf(r, 1250.0) / r) + Vector3(0, 0, -4300.0)
			titik.append(a)
		var dekat := _dekat_sumbu(a, gerbang)
		if Vector2(dekat.x, dekat.y).length() < 130.0 and dekat.z > -4900.0:
			var n := Vector3(dekat.x, dekat.y, 0)
			if n.length() < 5.0:
				n = Vector3(-u.y, u.x, 0)
			n = (n.normalized() + u * 0.35).normalized()
			titik.append(n * 260.0 + Vector3(0, 0, clampf(dekat.z, -4900.0, -4600.0)))
		titik.append(gerbang)
	titik.append(s1)
	var c := Curve3D.new()
	c.bake_interval = 2.0
	for i in range(titik.size()):
		var t := Vector3.ZERO
		if i > 0 and i < titik.size() - 1:
			t = (titik[i + 1] - titik[i]).normalized() if titik[i] == gerbang else (titik[i + 1] - titik[i - 1]).normalized()
			t *= minf(titik[i].distance_to(titik[i + 1]), titik[i].distance_to(titik[i - 1])) * 0.35
		c.add_point(titik[i], -t, t)
	var L := maxf(c.get_baked_length(), 1.0)
	_dari = {"p": p, "v": v.limit_length(p.distance_to(s1) * 0.15), "q": q, "jalur": c, "L": L, "T": clampf(L / 42.0 + 8.0, 6.0, 48.0)}


static func _dekat_sumbu(a: Vector3, b: Vector3) -> Vector3:              # titik ruas a-b yang paling dekat ke sumbu stasiun
	var d := Vector2(b.x - a.x, b.y - a.y)
	var t := clampf(-Vector2(a.x, a.y).dot(d) / maxf(d.length_squared(), 1e-6), 0.0, 1.0)
	return a.lerp(b, t)


func tombol(k: int) -> bool:
	if mode == "pilih":
		var i: int = URUT.find(pilihan)
		if k in [KEY_RIGHT, KEY_D]:
			pilih_kapal(URUT[(i + 1) % 3])
			return true
		if k in [KEY_LEFT, KEY_A]:
			pilih_kapal(URUT[(i + 2) % 3])
			return true
		if k in [KEY_1, KEY_2, KEY_3]:
			pilih_kapal(URUT[k - KEY_1])
			return true
	match k:
		KEY_E, KEY_ENTER:
			var a := aksi()
			if not a.is_empty():
				lakukan(a[0])
			return true
		KEY_L:
			if mode == "sandar" or mode == "pilih":
				p = sandaran(0)[0]
				masuk_kapsul(1)
			return true
		KEY_V:
			if mode in ["sandar", "terbang", "lepas", "auto"]:
				belakang = not belakang
				_qk_ada = false
				_lihat = Vector2(0, -0.05) if not belakang and mode != "terbang" else Vector2.ZERO
			return true
		KEY_X:
			if mode == "terbang":                              # berhenti total
				gas = 0.0
				rem = true
			return true
	return k in [KEY_Z, KEY_C, KEY_R, KEY_F, KEY_B, KEY_G, KEY_T, KEY_O, KEY_SPACE, KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0]


func tengok(dx: float, dy: float) -> void:
	if mode == "kapsul":
		_lihat_kapsul = Vector2(wrapf(_lihat_kapsul.x + dx, -PI, PI), clampf(_lihat_kapsul.y + dy, -1.4, 1.4))
	elif mode == "terbang" and not (_lihat_bebas or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)):
		_bidik(dx, -dy if Setelan.isi["balik_terbang"] else dy)
	elif mode in ["sandar", "lepas", "terbang", "auto"]:
		_lihat = Vector2(clampf(_lihat.x + dx, -2.6, 2.6), clampf(_lihat.y + dy, -1.2, 1.3))


## Putar kerangka bidik: x ke kiri, y ke atas (radian).
func _bidik(x: float, y: float) -> void:
	arah = (arah * Quaternion(Vector3.UP, x) * Quaternion(Vector3.RIGHT, y)).normalized()


# ---------- langkah ----------
func langkah(dt: float) -> void:
	match mode:
		"kapsul":
			_langkah_kapsul(dt)
		"lepas", "terbang", "auto", "sandar":
			_langkah_kapal(dt)
		_:
			_t += dt
			if mode == "masuk" and _t >= 5.6:
				_duduk()
	if mode == "sandar" and _mode_lalu in ["terbang", "auto"]:
		GamepadPeta.getar(0.8, 0.4, 0.45)
	_mode_lalu = mode
	if mode == "":
		return
	var t := kamera_dunia(dt)
	pemain.global_position = t.origin
	pemain.velocity = Vector3.ZERO
	pemain.camera.global_transform = t
	pemain.camera.fov = 70.0


func _langkah_kapsul(dt: float) -> void:
	var total := Z_HUB - Z_DOK
	var tempuh := Z_HUB - kz if karah < 0 else kz - Z_DOK
	var sisa := maxf(0.0, total - tempuh)
	var cepat := 5.0 if perjalanan or Input.is_physical_key_pressed(KEY_SHIFT) else 1.0
	kv = minf(70.0, minf(sqrt(8.0 * (tempuh + 0.5)), sqrt(8.0 * sisa))) * cepat
	kz += karah * minf(kv * dt, sisa)
	kapsul.transform = Transform3D(_bas * (Basis.IDENTITY if karah < 0 else Basis(Vector3.UP, PI)), Vector3(0, 0, kz))
	_teks_kapsul.text = "%s\n%d m/s · %d m" % ["DERMAGA" if karah < 0 else "HUB", int(kv), int(sisa)]
	if sisa <= 0.01:
		if karah < 0:
			ke_dermaga()
		else:
			_tutup()
			pemain.kendaraan = null
			main.hub.ke_hub()
			main.hub.p = Vector3(0, 0, Z_HUB + 2.5)


static func _h(a: float, b: float, dt: float, tau: float) -> float:
	return a + (b - a) * (1.0 - exp(-dt / tau))


static func _sm(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


func _tekan(k: Array) -> float:
	for x in k:
		if Input.is_physical_key_pressed(x):
			return 1.0
	return 0.0


func masukan() -> Dictionary:
	if not uji.is_empty():
		return uji
	if main.layar.layar != "":
		return {}
	var m := {"f": _tekan([KEY_W]) - _tekan([KEY_S]), "sx": _tekan([KEY_C]) - _tekan([KEY_Z]), "sy": _tekan([KEY_R]) - _tekan([KEY_F]), "roll": _tekan([KEY_D]) - _tekan([KEY_A]),
			"kx": _tekan([KEY_RIGHT]) - _tekan([KEY_LEFT]), "ky": (_tekan([KEY_UP]) - _tekan([KEY_DOWN])) * (-1.0 if Setelan.isi["balik_terbang"] else 1.0), "boost": _tekan([KEY_SHIFT]), "rem": _tekan([KEY_SPACE])}
	for k in pad:
		m[k] = clampf(m.get(k, 0.0) + pad[k], -1.0, 1.0)
	return m


func _langkah_kapal(dt: float) -> void:
	_t += dt
	var s1: Vector3 = sandaran(0)[0]
	var qs: Quaternion = sandaran(0)[1]
	thr = 0.0
	rcs = 0.0
	if mode != "terbang":
		belok *= exp(-8.0 * dt)
		_akel = Vector3.ZERO
	match mode:
		"lepas":
			p = s1 + Vector3(cos(SUDUT[0]), sin(SUDUT[0]), 0) * 15.0 * _sm(_t / 5.0)
			rcs = 0.6 if _t < 4.5 else 0.0
			if _t >= 5.0:
				mode = "terbang"
				pernah["terbang"] = true
				v = Vector3.ZERO
				w = Vector3.ZERO
				geser = Vector3.ZERO
				arah = q
				_lihat = Vector2.ZERO
				_t_terbang = 0.0
				_magnet = false
				mesin = 0.0
				gas = 0.0
				dorong = 1.0
				rem = false
				pesan.emit("Terbang bebas. Mouse mengarahkan hidung, W S mengatur laju, A D guling, Shift cepat, Spasi rem, E sandar otomatis.")
		"auto":
			var T: float = _dari["T"]
			var u := clampf(_t / T, 0.0, 1.0)
			var tempuh := u * u * u * (10.0 + u * (-15.0 + 6.0 * u))                # berangkat dan tiba tanpa sentakan
			var sisa_laju: Vector3 = _dari["v"] * 1.2 * (1.0 - exp(-_t / 1.2)) * (1.0 - _sm(_t / (T * 0.6)))      # laju semula diredam, bukan diputus
			var p1: Vector3 = (_dari["jalur"] as Curve3D).sample_baked(tempuh * float(_dari["L"]), true) + sisa_laju
			v = (p1 - p) / maxf(dt, 1e-4)
			p = p1
			q = (_dari["q"] as Quaternion).slerp(qs, _sm(u / 0.8))
			thr = 0.3 * (1.0 - u)
			rcs = 0.4 if fmod(3.0 * _t, 1.0) < 0.35 else 0.0
			if u >= 1.0:
				p = s1
				q = qs
				v = Vector3.ZERO
				mode = "sandar"
				_bunyi("sandar")
				pesan.emit("Sudah sandar di sandaran 1. E = lepas sandar lagi, L = keluar ke terowongan.")
		"terbang":
			var h := dt
			while h > 1e-6:
				var x := minf(h, 1.0 / 60.0)
				h -= x
				_terbang(x)
	kapal.transform = Transform3D(Basis(q), p)
	_bahan_mesin.set_shader_parameter("semburan", thr)


## Terbang dengan bantuan kendali seperti gim pesawat pada umumnya: hidung mengejar lingkar bidik, laju menuju gas yang dipasang, dan arah gerak
## ikut hidung (hanyutan ke samping diredam sendiri). Susunannya: docs/app/tambahan-di-luar-web.md, bagian kendali pesawat.
func _terbang(dt: float) -> void:
	var m := masukan()
	var sf: Dictionary = SIFAT[pilihan]
	var pt: Vector3 = sf["putar"]
	var f: float = m.get("f", 0.0)
	var ngebut: bool = m.get("boost", 0.0) > 0.5
	_t_terbang += dt
	_lihat_bebas = m.get("lihat", 0.0) > 0.5
	if not _lihat_bebas and not Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		_lihat = _lihat.lerp(Vector2.ZERO, 1.0 - exp(-dt / 0.18))
	# ---- bidik ----
	stk += (Vector2(m.get("kx", 0.0), m.get("ky", 0.0)) - stk) * (1.0 - exp(-9.0 * dt))
	_bidik(-stk.x * pt.y * 0.92 * dt, stk.y * pt.x * 0.92 * dt)
	arah = (arah * Quaternion(Vector3.BACK, -m.get("roll", 0.0) * pt.z * 0.75 * dt)).normalized()
	var hidung := q * Vector3(0, 0, -1)
	var tuju := arah * Vector3(0, 0, -1)
	var batas: float = BATAS_BIDIK.y if belakang else BATAS_BIDIK.x
	var sudut := hidung.angle_to(tuju)
	if sudut > batas and sudut < PI - 1e-3:
		arah = (Quaternion(tuju.cross(hidung).normalized(), sudut - batas) * arah).normalized()
		tuju = arah * Vector3(0, 0, -1)
	# ---- hidung mengejar bidik, badan miring ke arah belokan ----
	var lok := q.inverse() * tuju
	var miring: float = clampf(atan2(lok.x, maxf(-lok.z, 0.2)) * 1.6, -1.0, 1.0) * sf["miring"] * (1.0 if belakang else 0.6)
	var beda := (q.inverse() * arah * Quaternion(Vector3.BACK, -miring)).normalized()
	if beda.w < 0.0:
		beda = -beda
	var e := Vector3(beda.x, beda.y, beda.z) * 2.0
	var mau := Vector3.ZERO
	for i in range(3):
		var ac: float = pt[i] * 4.0
		mau[i] = clampf(signf(e[i]) * minf(absf(e[i]) * 5.0, sqrt(1.6 * ac * absf(e[i]))), -pt[i], pt[i])
		var dw := mau[i] - w[i]
		w[i] += clampf(dw, -ac * dt, ac * dt)
	belok = _h(belok, minf(1.0, (mau - w).length() / 0.5), dt, 0.1)
	var wl := w.length()
	if wl > 1e-6:
		q = (q * Quaternion(w / wl, wl * dt)).normalized()
	hidung = q * Vector3(0, 0, -1)
	# ---- gas dan laju ----
	if f != 0.0:
		var gl := gas + f * 0.45 * dt
		gas = clampf(gl, 0.0 if gas > 0.0 or f > 0.0 and gas >= 0.0 else -0.12, 1.0)       # S berhenti dulu di nol; ditekan lagi baru mundur
		if f < 0.0 and gas == 0.0 and v.length() < 1.0:
			gas = -0.001
	elif gas < 0.0:
		gas = 0.0
	if f > 0.0 or ngebut:
		rem = false
	var rem_kini: bool = rem or m.get("rem", 0.0) > 0.5
	if m.get("rem", 0.0) > 0.5:
		gas = maxf(gas - 1.2 * dt, 0.0)
	var maju := v.dot(hidung)
	laju_tuju = float(sf["laju"]) * (pow(gas, 1.6) if gas >= 0.0 else gas)
	dibatasi = false
	if ngebut and not rem_kini:
		laju_tuju = sf["cepat"]
	else:
		var ks: Vector3 = sandaran(0)[0] - p
		var js := ks.length()
		if js < 700.0 and ks.dot(hidung) > 0.5 * js:                   # mendekati sandaran: gas penuh pun melambat dengan sendirinya
			var lb := 3.0 + 0.16 * js if js < 60.0 else 12.6 + 0.32 * (js - 60.0)
			dibatasi = laju_tuju > lb
			laju_tuju = minf(laju_tuju, lb)
	if rem_kini:
		laju_tuju = 0.0
	geser.x = _h(geser.x, m.get("sx", 0.0), dt, 0.10)
	geser.y = _h(geser.y, m.get("sy", 0.0), dt, 0.10)
	var vt := hidung * laju_tuju + q * Vector3(geser.x, geser.y, 0.0) * 9.0
	var dv := q.inverse() * (vt - v)
	var tarik: float = sf["tarik"] * (6.0 if ngebut else 1.0)
	var samping: float = 35.0 + 1.3 * v.length()                                   # makin cepat makin kuat menahan hanyutan, jadi belokan terasa di semua laju
	var a := Vector3(clampf(dv.x * 2.4, -samping, samping), clampf(dv.y * 2.4, -samping, samping),
			clampf(dv.z * 2.4, -tarik, maxf(sf["rem"] * (1.6 if rem_kini else 1.0), v.length() * 0.8)))
	_akel = Vector3(clampf(a.x, -40.0, 40.0) * 0.3, clampf(a.y, -40.0, 40.0) * 0.3, clampf(a.z, -90.0, 90.0) * 0.35)
	v += q * a * dt
	if rem and v.length() < 0.05:
		rem = false
		v = Vector3.ZERO
	p += v * dt
	geser.z = _h(geser.z, 1.0 if maju > 1.0 and laju_tuju < maju - 3.0 or gas < 0.0 else 0.0, dt, 0.12)
	mesin = _h(mesin, clampf(maxf(gas, 0.0) * 0.55 + clampf(-a.z / float(sf["tarik"]), 0.0, 1.0) * 0.45, 0.0, 1.0), dt, 0.25)
	dorong = _h(dorong, 10.0 if ngebut and not rem_kini else 1.0, dt, 0.7 if ngebut else 0.3)
	thr = mesin * (0.55 + 0.45 * (dorong - 1.0) / 9.0 if dorong > 1.5 else 0.55)
	rcs = minf(1.0, absf(geser.x) + absf(geser.y) + 0.8 * geser.z + belok * 0.8)
	# ---- merapat sendiri ----
	var ds := p.distance_to(sandaran(0)[0])
	if ds > 60.0:
		_magnet = true
	elif _magnet and ds < 24.0 and v.length() < 12.0:
		_mulai_sandar()
		pesan.emit("Merapat ke sandaran 1.")
		return
	# lambung dan batang dermaga tidak bisa ditembus
	var r := Vector2(p.x, p.y).length()
	if absf(p.z) < 4034.0 and r < 1110.0:
		var n := Vector3(p.x, p.y, 0) / maxf(r, 0.01) if 1110.0 - r < 4034.0 - absf(p.z) else Vector3(0, 0, signf(p.z))
		if n.z == 0.0:
			p.x = n.x * 1110.0
			p.y = n.y * 1110.0
		else:
			p.z = n.z * 4034.0
		v -= n * minf(v.dot(n), 0.0)
	elif p.z > -4810.0 and p.z < -4000.0 and r < 26.0:
		var n := Vector3(p.x, p.y, 0) / maxf(r, 0.01)
		p.x = n.x * 26.0
		p.y = n.y * 26.0
		v -= n * minf(v.dot(n), 0.0)


# ---------- kamera ----------
func _kamera_pilih() -> Transform3D:                       # di kerangka dermaga
	var a: float = SUDUT[0]
	var u := Vector3(cos(a), sin(a), 0)
	var tg := Vector3(-sin(a), cos(a), 0)
	var R: float = JAUH_PILIH[pilihan]
	var c: Vector3 = sandaran(0)[0] - u * 0.4
	var ph := 0.5 + 0.55 * sin(_t * 0.32)
	var pos := c + tg * R * 0.85 * cos(ph) - Vector3(0, 0, 1) * R * 0.85 * sin(ph) + u * 0.24 * R
	return Transform3D(Basis.looking_at(c - pos, -u), pos)


func kamera_dunia(dt: float) -> Transform3D:
	var D := Transform3D(luar.inersia(), Vector3.ZERO)
	if mode == "kapsul":
		return Transform3D(_bas * Basis(Vector3.UP, _lihat_kapsul.x + (0.0 if karah < 0 else PI)) * Basis(Vector3.RIGHT, _lihat_kapsul.y), Vector3(0, 0, kz) + _bas.y * 0.72)
	if mode == "pilih":
		_gelap.color.a = maxf(0.0, 1.0 - _t / 0.8)
		return D * _kamera_pilih()
	var S := Transform3D(Basis(q), p)
	if mode == "masuk":
		var kursi := S * mata()
		var atas := S * Vector3(mata().x, 7.0, mata().z)
		var qt := Basis.looking_at(kursi - atas, q * Vector3(0, 0, -1)).get_rotation_quaternion()
		var qd := (S.basis * Basis.from_euler(Vector3(_lihat.y, _lihat.x, 0))).get_rotation_quaternion()
		if _t < 3.2:
			var k := _sm(_t / 3.2)
			return D * Transform3D(Basis(_p0.basis.get_rotation_quaternion().slerp(qt, k)), _p0.origin.lerp(atas, k))
		var u := minf(1.0, (_t - 3.2) / 2.4)
		var k2 := _sm(u)
		_gelap.color.a = clampf(1.0 - absf(u - 0.45) / 0.2, 0.0, 1.0)
		return D * Transform3D(Basis(qt.slerp(qd, k2)), atas.lerp(kursi, k2))
	var tt := Time.get_ticks_msec() * 0.061
	var vib := 0.0012 * mesin * sqrt(dorong) + 0.0006 * belok if mode == "terbang" else 0.0
	_kepala = _kepala.lerp((-0.006 * _akel).limit_length(0.09), 1.0 - exp(-dt / 0.15))
	if mode == "terbang" and not belakang and not ModeVR.hidup:         # kepala pilot sedikit menoleh ke arah belokan
		var lk := q.inverse() * (arah * Vector3(0, 0, -1))
		_toleh = _toleh.lerp(Vector2(atan2(-lk.x, -lk.z), asin(clampf(lk.y, -1.0, 1.0))) * 0.35, 1.0 - exp(-dt / 0.08))
	else:
		_toleh = _toleh.lerp(Vector2.ZERO, 1.0 - exp(-dt / 0.2))
	if not belakang:
		var pos := S * (mata() + _kepala + Vector3(vib * sin(tt), vib * sin(1.37 * tt + 2.0), 0))
		return D * Transform3D(S.basis * Basis.from_euler(Vector3(_lihat.y + _toleh.y + 0.6 * vib * sin(1.7 * tt), _lihat.x + _toleh.x + 0.6 * vib * sin(1.3 * tt + 1.0), 0)), pos)
	if not _qk_ada:
		_qk = q
		_qk_ada = true
	_qk = _qk.slerp(arah if mode == "terbang" else q, 1.0 - exp(-dt / (0.06 if mode == "terbang" else 0.35)))      # terbang: kamera melihat ke bidik, wahana berbelok di depannya
	_samping = lerpf(_samping, 1.0 if mode == "sandar" else 0.0, 1.0 - exp(-dt / 0.9))          # di sandaran kamera menyerong supaya wahana tidak tertutup rangka dok
	var E := Basis.from_euler(Vector3(-0.7 * _lihat.y + 0.14 * _samping, _lihat.x - 0.92 * _samping, 0))
	return D * Transform3D(Basis(_qk) * E * Basis(Vector3.RIGHT, -0.12), p + Basis(_qk) * (E * Vector3(0, 7.0 / 34.0, 1.0) * jarak_kejar * (1.0 if pilihan == "ks07" else 1.5) + 12.0 * _kepala))


func kamera() -> Transform3D:
	return kamera_dunia(0.0)


func fov() -> float:
	return 70.0


func berat() -> float:
	return 0.0


# ---------- kapal lain, layar, papan ----------
## Kapal terjadwal: [fase, sisa detik, terlihat, letak, semburan].
func jadwal(t: float) -> Array:
	var x := fmod(t, 330.0)
	var s: Array = sandaran(1)
	var u := Vector3(cos(SUDUT[1]), sin(SUDUT[1]), 0)
	if x < 120.0:
		return ["sandar", 120.0 - x, true, s[0], 0.0]
	if x >= 210.0 and x < 240.0:
		return ["pergi", 330.0 - x, false, s[0], 0.0]
	var pergi := x < 210.0
	var tau := x - 120.0 if pergi else 330.0 - x
	return ["berangkat" if pergi else "tiba", 330.0 - x, true, s[0] + u * 14.0 * _sm(tau / 8.0) + Vector3(0, 0, -pow(maxf(0.0, tau - 8.0), 2.0)), (1.0 if pergi else 0.8) if tau > 8.0 else 0.0]


func perbarui(dt: float) -> void:
	_T += dt
	if perjalanan and mode == "" and main.hub.melayang:
		masuk_kapsul(-1)
	if siap and not visible and (luar.aktif):
		visible = true
	elif siap and visible and mode == "" and not luar.aktif:
		visible = false
	if luar.aktif and not siap:
		_bangun()
	if not siap or not visible:
		return
	dok.basis = luar.inersia()
	if pilihan != "ks07":
		var dalam := not belakang and (mode in ["sandar", "lepas", "terbang", "auto"] or (mode == "masuk" and _t > 4.2))
		_bahan_mesin.set_shader_parameter("dalam", dalam)
		_kabin.visible = dalam
	else:
		_kabin.visible = true
	var a := TAU * _T / 420.0
	_tunda.transform = Transform3D(Basis.looking_at(Vector3(-sin(a), cos(a), 0), Vector3(0, 0, 1)), Vector3(900.0 * cos(a), 900.0 * sin(a), -4450.0 + 180.0 * sin(a * 0.5)))
	var j := jadwal(_T)
	_ai.visible = j[2]
	_ai.transform = Transform3D(Basis(sandaran(1)[1]), j[3])
	_bahan_ai.set_shader_parameter("semburan", j[4])
	if mode in ["", "kapsul", "pilih", "masuk", "sandar"]:
		kapal.transform = Transform3D(Basis(q), p)
	kapsul.visible = mode == "kapsul"
	_pandu.visible = mode in ["terbang", "auto", "lepas"]
	if _pandu.visible:
		var ok := boleh_sandar() or mode == "auto"
		var c := Color(0.25, 1.0, 0.56) if ok else Color(1.0, 0.65, 0.19)
		c.a = 0.65 + 0.35 * sin(Time.get_ticks_msec() * 0.006)
		_pandu_b.albedo_color = c
	_t_layar += dt
	if mode in ["masuk", "sandar", "lepas", "terbang", "auto"] and not belakang and _t_layar > 0.1:
		_t_layar = 0.0
		_gambar.queue_redraw()
		_layar.render_target_update_mode = SubViewport.UPDATE_ONCE


static func _m(x: float) -> String:
	return "%d m" % int(x) if x < 1000.0 else ("%.2f km" % (x / 1000.0)).replace(".", ",")


func data_sandar() -> Dictionary:
	var d: Vector3 = sandaran(0)[0] - p
	var j := maxf(d.length(), 0.001)
	var dekat := v.dot(d) / j
	return {"jarak": j, "v": v.length(), "dekat": dekat, "geser": sqrt(maxf(0.0, v.length_squared() - dekat * dekat)), "lokal": q.inverse() * d}


func teks_terbang() -> String:
	if mode != "terbang":
		return ""
	var d := data_sandar()
	return "%.0f m/s · sandaran %s%s" % [d["v"], _m(d["jarak"]), " · REM" if rem else (" · laju dibatasi dekat dermaga" if dibatasi else "")]


func _lukis() -> void:
	var g := _gambar
	var f: Font = load("res://assets/huruf/Inter-Medium.otf")
	var hj := Color(0.44, 0.94, 0.78)
	var kn := Color(0.95, 0.76, 0.31)
	var d := data_sandar()
	var ok := boleh_sandar()
	g.draw_rect(Rect2(0, 0, 256, 256), Color(0.012, 0.05, 0.065))
	g.draw_rect(Rect2(256, 0, 256, 256), Color(0.01, 0.045, 0.028))
	g.draw_rect(Rect2(512, 0, 256, 256), Color(0.06, 0.035, 0.012))
	var tl := func(x: float, y: float, s: String, u: int, w_: Color) -> void: g.draw_string(f, Vector2(x, y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, u, w_)
	# kiri: data sandar
	var br := [["JARAK", _m(d["jarak"])], ["LAJU", "%.1f m/s" % d["v"]], ["DEKAT", "%.1f" % d["dekat"]], ["GESER", "%.1f" % d["geser"]]]
	for i in range(4):
		tl.call(16, 46 + i * 44, br[i][0], 20, Color(0.25, 0.55, 0.48))
		tl.call(108, 46 + i * 44, br[i][1], 28, hj)
	g.draw_rect(Rect2(16, 214, 224, 14), Color(0.07, 0.23, 0.20))
	g.draw_rect(Rect2(16, 214, 224.0 * minf(1.0, d["v"] / 300.0), 14), Color(0.17, 0.48, 0.39) if d["v"] < 30.0 else Color(0.66, 0.39, 0.16))
	g.draw_rect(Rect2(16 + 22.4 - 1, 208, 3, 26), Color(0.91, 0.93, 0.95))
	# tengah: arah sandaran dan arah gerak
	var c := Vector2(384, 138)
	var rj := 100.0
	for k in [1.0, 0.33]:
		g.draw_arc(c, rj * k, 0, TAU, 64, Color(0.17, 0.48, 0.39), 2.0, true)
	g.draw_line(c - Vector2(rj, 0), c + Vector2(rj, 0), Color(0.17, 0.48, 0.39), 1.5)
	g.draw_line(c - Vector2(0, rj), c + Vector2(0, rj), Color(0.17, 0.48, 0.39), 1.5)
	var l: Vector3 = d["lokal"]
	var hh := maxf(Vector2(l.x, l.y).length(), 0.001)
	var blk := l.z > 0.0
	var kk := 1.0 if blk else minf(1.0, atan2(hh, -l.z) / (PI * 0.5))
	g.draw_circle(c + Vector2(l.x, -l.y) / hh * kk * rj, 9.0, Color(1.0, 0.31, 0.25) if blk else (Color(0.49, 1.0, 0.60) if ok else kn))
	var vb := q.inverse() * v
	if vb.length() > 0.3:
		var vh := maxf(Vector2(vb.x, vb.y).length(), 0.001)
		var mundur := vb.z > 0.0
		var o := c + Vector2(vb.x, -vb.y) / vh * (-1.0 if mundur else 1.0) * minf(1.0, atan2(vh, absf(vb.z)) / (PI * 0.5)) * rj
		if mundur:
			g.draw_line(o - Vector2(8, 8), o + Vector2(8, 8), kn, 2.5)
			g.draw_line(o - Vector2(8, -8), o + Vector2(8, -8), kn, 2.5)
		else:
			g.draw_arc(o, 8, 0, TAU, 24, Color(0.91, 0.93, 0.95), 2.5, true)
			for e in [[Vector2(-17, 0), Vector2(-8, 0)], [Vector2(8, 0), Vector2(17, 0)], [Vector2(0, -16), Vector2(0, -8)]]:
				g.draw_line(o + e[0], o + e[1], Color(0.91, 0.93, 0.95), 2.5)
	tl.call(266, 26, "SANDARAN 1 · " + _m(d["jarak"]), 18, hj)
	# kanan: keadaan
	var jauh: bool = mode == "terbang" and d["jarak"] < JAUH_SANDAR and d["v"] >= LAJU_SANDAR
	var md: String = "REM" if rem else ("E SANDAR" if ok else ("KURANGI LAJU" if jauh else {"terbang": "TERBANG", "sandar": "SANDAR", "lepas": "LEPAS", "auto": "SANDAR...", "masuk": "SIAP"}.get(mode, "")))
	tl.call(528, 52, md, 30, kn if rem or jauh else hj)
	tl.call(528, 100, "STASIUN  " + _m(p.length()), 21, hj)
	for i in range(2):
		tl.call(528, 142 + i * 38, ["MESIN", "RCS"][i], 19, kn)
		g.draw_rect(Rect2(600, 128 + i * 38, 150, 14), Color(0.20, 0.13, 0.05))
		g.draw_rect(Rect2(600, 128 + i * 38, 150.0 * clampf([thr, rcs][i], 0.0, 1.0), 14), kn)
	tl.call(528, 232, "KAKI NAIK", 18, hj)


func _bunyi(n: String) -> void:
	if suara:
		suara.bunyi(n, pemain.camera.global_position + pemain.camera.global_basis.y * 0.8, -2.0)


## Baris papan keberangkatan: [kapal, tujuan, sandaran, keadaan].
func papan() -> Array:
	var j := jadwal(_T)
	var mm := func(s: float) -> String: return "%d:%02d" % [int(s) / 60, int(s) % 60]
	var st: String = {"sandar": "NAIK · " + mm.call(j[1]), "berangkat": "BERANGKAT", "tiba": "TIBA · " + mm.call(j[1]), "pergi": "DI JALAN"}[j[0]]
	var u := susunan()
	return [[NAMA_KAPAL[u[0]][0], "Orbit %s (bebas)" % main.cahaya.angkasa.nama, "B1", "SIAP · GERBANG B1" if mode in ["", "kapsul", "pilih"] else ("NAIK" if mode in ["masuk", "sandar"] else "TERBANG")], [NAMA_KAPAL[u[1]][0], "Terjadwal · " + main.cahaya.angkasa.BULAN[0][0], "B2", st], ["CG-3", "Kargo · " + main.cahaya.angkasa.BULAN[1][0], "B3", "BONGKAR MUAT"], ["TG-1", "Kapal tunda · patroli", "-", "BERTUGAS"], [NAMA_KAPAL[u[2]][0], "Wahana cadangan · parkir", "B4", "SIAGA"]]
