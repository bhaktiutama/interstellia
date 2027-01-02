class_name Antarmuka
extends CanvasLayer
## Tampilan layar: HUD, kartu paspor, menu jeda, setelan, bantuan, dan peta M dengan hologram.
## Semua dibangun lewat kode dengan satu tema (huruf Inter, panel gelap, aksen kuning gandum). Diproses juga saat permainan dijeda.

const AKSEN := Color("e8b765")
const BIRU := Color("6fe3ff")
const TEKS := Color("e8edf2")
const REDUP := Color("9fb0bf")
const DASAR := Color(0.030, 0.042, 0.058, 0.90)

const BANTUAN := [
	["Dasar", [["Mouse", "Melihat"], ["W A S D", "Lari 5 m/s"], ["Shift", "Tahan: jalan pelan 1,4 m/s"], ["Spasi", "Lompat"], ["E", "Aksi: naik, duduk, buka, baca, panen"], ["M", "Peta stasiun, klik untuk pindah"], ["1 sampai 0", "Pindah ke sepuluh tempat utama"],
		["X", "Tahan: bergerak 50 m/s untuk menjelajah"], ["H", "Sembunyikan keterangan di layar"], ["Esc", "Menu"], ["? atau F1", "Bantuan ini"]]],
	["Jelajah", [["B", "Tahan lalu lepas: lempar bola, roda mengatur laju, Ctrl dan roda mengatur sudut"], ["G", "Jatuhkan bola"], ["O", "Jalan otomatis"], ["R", "Pulang ke Rumah Cooper"], ["V", "Kamera luar stasiun, 1 sampai 5 titik lihat, C orbit otomatis"], ["L", "Langsung naik lift ke sumbu"], ["7 dan 8", "Terminal spaceport, dan langsung ke dermaga wahana"], ["Y", "Tur sinematik 22 titik, panah kanan melompat"], ["F", "Kamera foto: klik memotret, roda fokus, 1 sampai 6 lensa, panah bukaan dan paparan, I ISO, M manual, L film"], ["Gamepad", "Stik kiri jalan, stik kanan melihat, A lompat, B aksi, X bola, Y peta, RT gas, LT rem"]]],
	["Kendaraan", [["C", "Panggil, naik, atau turun motor"], ["E", "Masuk atau keluar mobil yang diparkir, naik trem dan bus"], ["W S A D", "Gas, rem, belok"], ["Shift", "Mode sport"], ["Spasi", "Klakson"], ["V", "Mobil, trem, dan kereta: kamera kursi atau luar"],
		["L", "Lampu depan: otomatis, menyala, atau padam"], ["Lift", "E di lift alun-alun: 1 km naik ke hub tanpa berat, di sana W A S D melayang"]]],
	["Bertani", [["E", "Tanam, siram, panen di petak yang dilihat"], ["Tiga pagi", "Tanah yang basah sampai pagi menaikkan satu tahap; panen setelah tiga kali tidur"], ["Tidur", "E di ranjang Rumah Cooper, langsung ke pukul 07.00"], ["Jual", "E di tumpukan kotak samping ladang: angkat satu, atau muat ke kendaraan yang diparkir di dekatnya. Antar ke toko GROCER di tepi New York"], ["Benih", "E di meja kasir toko itu, satu paket untuk 12 tanaman"], ["P", "Buku usaha: uang, riwayat, sewa lahan, beli kotak, rak motor, dan pikap"], ["G", "Irigasi tetes hidup atau mati"], ["Kotak kendali", "Upgrade dari bahan ekspedisi"], ["KS-07S", "E di pesawat: berangkat ekspedisi"]]],
	["Pesawat", [["E", "Masuk kapsul di gerbang B1, duduk, dan lepas sandar"], ["W S", "Hidung turun, hidung naik"], ["A D", "Guling kiri, kanan"], ["Q E", "Belok kiri, kanan"], ["Shift Ctrl", "Gas naik, turun; laju bertahan sendiri"], ["Tab", "Laju cepat selama ditahan"], ["Spasi", "Rem"], ["X", "Berhenti total"], ["Mouse", "Melihat sekeliling, tidak membelokkan wahana"], ["Klik kanan atau H", "Pandangan lurus ke depan lagi"], ["R F Z C", "Geser halus naik, turun, kiri, kanan"], ["G", "Sandar otomatis dalam 2 km"], ["V", "Kamera kokpit atau belakang"], ["Gamepad", "Stik kiri terbang, stik kanan melihat, RT LT gas, LB RB belok, A cepat, X rem, B sandar"]]],
	["Waktu dan cuaca", [["K", "Halaman langit: jam, cuaca, orbit, gerhana, dan bulan"], ["T dan I", "Laju orbit, lompat ke gerhana"], ["[ dan ]", "Mundur atau maju 1 jam"], ["Z", "Kecepatan waktu"], ["N", "Cuaca: otomatis, cerah, berawan, mendung"], ["Hujan", "Jatuh miring sekitar 8 derajat karena putaran stasiun"]]],
	["Grafik dan suara", [["Q", "Ganti kualitas gambar"], ["U", "Suara nyala atau mati"], ["J", "Musik nyala atau mati"], ["F5 dan F9", "Simpan dan muat"]]]]

var main
var tema: Theme
var hud: Control
var layar := ""                                            # "", jeda, setelan, bantuan, peta
var peta_m: PetaM
var _tirai: ColorRect
var _halaman := {}
var _kini: Dictionary = {}                                 # label HUD
var _pesan: VBoxContainer
var _prompt: PanelContainer
var _kartu: PanelContainer
var _kartu_t := 0.0
var _kolom: Control
var _tab := "tempat"
var _ar: Array = []                                         # label di kaca kereta
var _tujuan: Array = []
var _holo: SubViewport
var _holo_putar: Node3D
var _holo_saya: MeshInstance3D
var _h_reg: Font
var _h_med: Font
var _h_semi: Font
var _h_judul: Font


func pasang(m) -> void:
	main = m
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	_buat_tema()
	_buat_hud()
	_tirai = ColorRect.new()
	_tirai.set_anchors_preset(Control.PRESET_FULL_RECT)
	_tirai.color = Color(0.01, 0.015, 0.022, 0.62)
	_tirai.visible = false
	add_child(_tirai)
	_buat_kartu()
	GameState.message.connect(pesan)


func _exit_tree() -> void:
	get_tree().paused = false


# ---------- tema ----------
func _kotak(w: Color, r := 10, tepi := Color(0, 0, 0, 0), isi := Vector2(14, 9)) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = w
	b.set_corner_radius_all(r)
	b.content_margin_left = isi.x
	b.content_margin_right = isi.x
	b.content_margin_top = isi.y
	b.content_margin_bottom = isi.y
	if tepi.a > 0.0:
		b.set_border_width_all(1)
		b.border_color = tepi
	return b


func _buat_tema() -> void:
	_h_reg = load("res://assets/huruf/Inter-Regular.otf")
	_h_med = load("res://assets/huruf/Inter-Medium.otf")
	_h_semi = load("res://assets/huruf/Inter-SemiBold.otf")
	_h_judul = load("res://assets/huruf/InterDisplay-SemiBold.otf")
	tema = Theme.new()
	tema.default_font = _h_reg
	tema.default_font_size = 16
	for k in ["Label", "Button", "CheckButton", "OptionButton"]:
		tema.set_color("font_color", k, TEKS)
	tema.set_font("font", "Button", _h_med)
	tema.set_stylebox("normal", "Button", _kotak(Color(1, 1, 1, 0.055), 8))
	tema.set_stylebox("hover", "Button", _kotak(Color(0.91, 0.72, 0.40, 0.20), 8, Color(AKSEN, 0.55)))
	tema.set_stylebox("pressed", "Button", _kotak(Color(AKSEN, 0.92), 8))
	tema.set_stylebox("focus", "Button", _kotak(Color(0, 0, 0, 0), 8, Color(AKSEN, 0.8)))
	tema.set_color("font_hover_color", "Button", Color.WHITE)
	tema.set_color("font_pressed_color", "Button", Color(0.05, 0.05, 0.05))
	tema.set_color("font_hover_pressed_color", "Button", Color(0.05, 0.05, 0.05))
	tema.set_color("font_focus_color", "Button", Color.WHITE)
	tema.set_stylebox("panel", "PanelContainer", _kotak(DASAR, 12, Color(1, 1, 1, 0.09), Vector2(16, 12)))
	var g := _kotak(Color(1, 1, 1, 0.16), 3, Color(0, 0, 0, 0), Vector2(0, 3))
	tema.set_stylebox("slider", "HSlider", g)
	var ga := _kotak(AKSEN, 3, Color(0, 0, 0, 0), Vector2(0, 3))
	tema.set_stylebox("grabber_area", "HSlider", ga)
	tema.set_stylebox("grabber_area_highlight", "HSlider", ga)
	tema.set_stylebox("scroll", "VScrollBar", _kotak(Color(1, 1, 1, 0.04), 4, Color(0, 0, 0, 0), Vector2(4, 0)))
	for k in ["grabber", "grabber_highlight", "grabber_pressed"]:
		tema.set_stylebox(k, "VScrollBar", _kotak(Color(1, 1, 1, 0.22), 4, Color(0, 0, 0, 0), Vector2(4, 0)))


func _label(s: String, u := 16, w := TEKS, f: Font = null) -> Label:
	var l := Label.new()
	l.text = Bahasa.t(s)
	l.add_theme_font_size_override("font_size", u)
	l.add_theme_color_override("font_color", w)
	if f:
		l.add_theme_font_override("font", f)
	return l


func _tombol(s: String, aksi: Callable, lebar := 0.0, rata := HORIZONTAL_ALIGNMENT_CENTER) -> Button:
	var b := Button.new()
	b.text = Bahasa.t(s)
	b.alignment = rata
	b.custom_minimum_size = Vector2(lebar, 0)
	b.pressed.connect(aksi)
	return b


# ---------- HUD ----------
func _buat_hud() -> void:
	hud = Control.new()
	hud.theme = tema
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(hud)
	var tepi := VBoxContainer.new()
	tepi.position = Vector2(18, 16)
	tepi.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tepi.add_theme_constant_override("separation", 8)
	hud.add_child(tepi)
	var kiri := PanelContainer.new()
	kiri.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	kiri.mouse_filter = Control.MOUSE_FILTER_IGNORE
	kiri.add_theme_stylebox_override("panel", _kotak(Color(0.03, 0.042, 0.058, 0.66), 12, Color(1, 1, 1, 0.07), Vector2(16, 11)))
	tepi.add_child(kiri)
	_buat_langkah(tepi)
	var ht: Control = load("res://scripts/hud_terbang.gd").new()
	ht.main = main
	ht.huruf = _h_med
	hud.add_child(ht)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 1)
	kiri.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	v.add_child(h)
	_kini["jam"] = _label("", 26, Color.WHITE, _h_judul)
	h.add_child(_kini["jam"])
	_kini["hari"] = _label("", 14, REDUP)
	_kini["hari"].size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(_kini["hari"])
	_kini["tempat"] = _label("", 16, AKSEN, _h_med)
	v.add_child(_kini["tempat"])
	_kini["berat"] = _label("", 14, TEKS)
	v.add_child(_kini["berat"])
	_kini["tani"] = _label("", 14, REDUP)
	v.add_child(_kini["tani"])
	_kini["laju"] = _label("", 40, Color.WHITE, _h_judul)
	var kan := VBoxContainer.new()
	kan.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	kan.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	kan.grow_vertical = Control.GROW_DIRECTION_BEGIN
	kan.position -= Vector2(26, 22)
	kan.add_theme_constant_override("separation", -4)
	hud.add_child(kan)
	_kini["laju"].horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	kan.add_child(_kini["laju"])
	_kini["gigi"] = _label("", 15, REDUP, _h_med)
	_kini["gigi"].horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	kan.add_child(_kini["gigi"])
	for k in ["laju", "gigi"]:
		_bayang(_kini[k])
	var t := Panel.new()                                    # titik bidik
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(1, 1, 1, 0.75)
	sb.set_corner_radius_all(3)
	sb.shadow_color = Color(0, 0, 0, 0.45)
	sb.shadow_size = 2
	t.add_theme_stylebox_override("panel", sb)
	t.set_anchors_preset(Control.PRESET_CENTER)
	t.offset_left = -2
	t.offset_right = 2
	t.offset_top = -2
	t.offset_bottom = 2
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(t)
	_kini["bidik"] = t
	_prompt = PanelContainer.new()
	_prompt.add_theme_stylebox_override("panel", _kotak(Color(0.03, 0.042, 0.058, 0.78), 9, Color(1, 1, 1, 0.08), Vector2(12, 7)))
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_prompt.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_prompt.offset_bottom = -92
	_prompt.offset_top = -92
	_prompt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(_prompt)
	var ph := HBoxContainer.new()
	ph.add_theme_constant_override("separation", 10)
	_prompt.add_child(ph)
	var kp := PanelContainer.new()
	kp.add_theme_stylebox_override("panel", _kotak(AKSEN, 5, Color(0, 0, 0, 0), Vector2(8, 1)))
	kp.add_child(_label("Picu" if ModeVR.siap() else "E", 15, Color(0.05, 0.05, 0.05), _h_semi))
	ph.add_child(kp)
	_kini["kunci"] = kp
	_kini["prompt"] = _label("", 16, Color.WHITE, _h_med)
	ph.add_child(_kini["prompt"])
	_pesan = VBoxContainer.new()
	_pesan.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_pesan.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_pesan.offset_left = 20
	_pesan.offset_bottom = -22
	_pesan.offset_top = -22
	_pesan.add_theme_constant_override("separation", 6)
	_pesan.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(_pesan)


## Langkah berikutnya (hari_tani.gd): judul, keterangan, jarak dan arah ke tujuannya, lalu uang dan bawaan.
func _buat_langkah(tepi: VBoxContainer) -> void:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override("panel", _kotak(Color(0.03, 0.042, 0.058, 0.74), 12, Color(AKSEN, 0.30), Vector2(16, 11)))
	tepi.add_child(p)
	_kini["langkah"] = p
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 16)
	p.add_child(h)
	var v := VBoxContainer.new()
	v.custom_minimum_size.x = 292
	v.add_theme_constant_override("separation", 2)
	h.add_child(v)
	_kini["l_judul"] = _label("", 17, Color.WHITE, _h_semi)
	_kini["l_ket"] = _label("", 14, Color("c4d0da"))
	_kini["l_ket"].autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_kini["l_ket"].custom_minimum_size.x = 292
	_kini["l_punya"] = _label("", 14, AKSEN, _h_med)
	for k in ["l_judul", "l_ket", "l_punya"]:
		v.add_child(_kini[k])
	var a := VBoxContainer.new()
	a.custom_minimum_size.x = 58
	a.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_child(a)
	var pn := Control.new()
	pn.custom_minimum_size = Vector2(58, 34)
	pn.draw.connect(func():
		var s := Vector2(29, 17)
		var u: float = pn.get_meta("arah", 0.0)
		var f := Vector2(sin(u), -cos(u))
		var n := Vector2(-f.y, f.x)
		pn.draw_colored_polygon(PackedVector2Array([s + f * 15.0, s - f * 10.0 + n * 9.5, s - f * 5.0, s - f * 10.0 - n * 9.5]), AKSEN))
	a.add_child(pn)
	_kini["l_panah"] = pn
	_kini["l_jarak"] = _label("", 14, Color.WHITE, _h_med)
	_kini["l_jarak"].horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	a.add_child(_kini["l_jarak"])


func _isi_langkah() -> void:
	var L: Dictionary = main.tani.kini() if main.tani else {}
	var g := GameState
	_kini["langkah"].visible = Setelan.isi["penunjuk"] and not L.is_empty() and not main.pelabuhan.aktif() and not main.luar.aktif and not main.hub.melayang and not main.hub.di_kabin and main.tani.tidur < 0.0
	if not _kini["langkah"].visible:
		return
	_kini["l_judul"].text = Bahasa.t(L["judul"])
	_kini["l_ket"].text = Bahasa.t(L["ket"])
	_kini["l_punya"].text = Bahasa.t("%d kredit") % g.uang + "   " + Bahasa.t("%d paket benih") % _jml_benih() + ("   " + Bahasa.t("%d kotak dibawa") % g.muat.values().reduce(func(n: int, q: Dictionary) -> int: return n + Usaha.jml_kotak(q), 0) if g.muatan > 0 else "")
	var ada: bool = L["tuju"] != Vector3.INF
	var a := Stasiun.koord(main.player.global_position)
	var b := Stasiun.koord(L["tuju"]) if ada else a
	var d := Vector2(Stasiun.bungkus(b.x - a.x), b.y - a.y)
	(_kini["l_panah"].get_parent() as Control).visible = ada and d.length() > 3.0
	var hadap: float = main.player.arah
	if main.player.kendaraan:
		var f: Vector3 = -main.player.camera.global_basis.z
		var up := Stasiun.atas(main.player.global_position)
		hadap = atan2(f.dot(Vector3(up.y, -up.x, 0.0)), f.z)
	var u := snappedf(-wrapf(atan2(d.x, d.y) - hadap, -PI, PI), 0.03)      # +s di kiri pemain yang menghadap +za
	if u != _kini["l_panah"].get_meta("arah", 99.0):
		_kini["l_panah"].set_meta("arah", u)
		_kini["l_panah"].queue_redraw()
	_kini["l_jarak"].text = "%d m" % int(d.length()) if d.length() < 1000.0 else ("%.1f km" % (d.length() / 1000.0)).replace(".", ",")


func _bayang(l: Label) -> void:
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.7))
	l.add_theme_constant_override("shadow_offset_y", 1)
	l.add_theme_constant_override("shadow_outline_size", 5)


func pesan(s: String) -> void:
	if s == "" or _pesan == null:
		return
	s = Bahasa.t(s)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _kotak(Color(0.03, 0.042, 0.058, 0.66), 8, Color(0, 0, 0, 0), Vector2(12, 7)))
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := _label(s, 15)
	if s.length() > 62:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 460
	p.add_child(l)
	_pesan.add_child(p)
	while _pesan.get_child_count() > 4:
		var a := _pesan.get_child(0)
		_pesan.remove_child(a)
		a.queue_free()
	var tw := p.create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.18).from(0.0)
	tw.tween_interval(5.0 + s.length() * 0.05)
	tw.tween_property(p, "modulate:a", 0.0, 0.6)
	tw.tween_callback(p.queue_free)


## Selembar catatan: kertas di tengah bawah layar, menghilang sendiri sesudah sempat dibaca.
var _kertas_kini: Control

func kertas(s: String) -> void:
	if s == "" or _pesan == null:
		return
	if is_instance_valid(_kertas_kini):
		_kertas_kini.queue_free()
	var l := _lembar(Bahasa.t(s), 520.0)
	_kertas_kini = l
	_pesan.get_parent().add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 96)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	l.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var tw := l.create_tween()
	tw.tween_property(l, "modulate:a", 1.0, 0.35).from(0.0)
	tw.tween_interval(4.5 + s.length() * 0.055)
	tw.tween_property(l, "modulate:a", 0.0, 0.8)
	tw.tween_callback(l.queue_free)


## Kertas krem dengan tulisan miring bertinta biru tua.
func _lembar(s: String, lebar: float) -> PanelContainer:
	var p := PanelContainer.new()
	var k := _kotak(Color(0.965, 0.94, 0.87, 0.97), 3, Color(0.78, 0.72, 0.60, 0.8), Vector2(24, 18))
	k.shadow_color = Color(0, 0, 0, 0.35)
	k.shadow_size = 10
	p.add_theme_stylebox_override("panel", k)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var f := FontVariation.new()
	f.variation_transform = Transform2D(Vector2(1, 0), Vector2(0.20, 1), Vector2.ZERO)
	var l := _label(s, 18, Color(0.16, 0.19, 0.36), f)
	for c in ["shadow_offset_x", "shadow_offset_y", "shadow_outline_size", "outline_size"]:
		l.add_theme_constant_override(c, 0)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = lebar
	p.add_child(l)
	return p


func _buat_buku() -> Control:
	var q := _panel_tengah(Bahasa.t("Buku biru"), 640.0)
	var v: VBoxContainer = q[1]
	var g := ScrollContainer.new()
	g.custom_minimum_size = Vector2(620, 430)
	g.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(g)
	var d := VBoxContainer.new()
	d.add_theme_constant_override("separation", 12)
	g.add_child(d)
	for s: String in main.rahasia.buku():
		d.add_child(_lembar(Bahasa.t(s), 540.0))
	if not main.rahasia.lengkap():
		v.add_child(_label(Bahasa.t("Halaman lain masih tersebar di stasiun."), 14, REDUP))
	v.add_child(_tombol(Bahasa.t("Kembali"), func(): buka("jeda"), 180.0))
	return q[0]


func _buat_kartu() -> void:
	_kartu = PanelContainer.new()
	_kartu.theme = tema
	_kartu.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_kartu.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_kartu.offset_right = -20
	_kartu.offset_left = -20
	_kartu.offset_top = 18
	_kartu.visible = false
	_kartu.add_theme_stylebox_override("panel", _kotak(DASAR, 12, Color(AKSEN, 0.55), Vector2(18, 13)))
	add_child(_kartu)
	var v := VBoxContainer.new()
	v.custom_minimum_size.x = 330
	_kartu.add_child(v)
	v.add_child(_label(Bahasa.t("Cap paspor").to_upper(), 12, AKSEN, _h_semi))
	_kini["cap"] = _label("", 19, Color.WHITE, _h_semi)
	v.add_child(_kini["cap"])
	_kini["fakta"] = _label("", 14, REDUP)
	_kini["fakta"].autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_kini["fakta"])
	_kini["cacah"] = _label("", 13, REDUP)
	v.add_child(_kini["cacah"])


func cap(q: Array) -> void:
	_kini["cap"].text = Bahasa.t(q[1])
	_kini["fakta"].text = Bahasa.t(q[2])
	_kini["cacah"].text = Bahasa.t("%d dari %d cap") % [Paspor.dapat.size(), Paspor.DAFTAR.size()]
	_kartu.visible = true
	_kartu.modulate.a = 1.0
	_kartu_t = 7.0


# ---------- tiap bingkai ----------
var sembunyi := false                                      # kamera foto dan tur: tanpa keterangan
var _bln: Control


func perbarui(dt: float, prompt: Array) -> void:
	if sembunyi:
		return
	var k := Stasiun.koord(main.player.global_position)
	var g := GameState
	var j := g.jam()
	_kini["jam"].text = "%02d:%02d" % [int(j), int(fmod(j, 1.0) * 60.0)]
	_kini["hari"].text = "%s %d   %s%s" % [Bahasa.t("Hari"), g.day(), main.awan.teks_layar(), "" if is_equal_approx(g.speed, 1.0) else "   %s" % main.teks_laju()]
	_kini["tempat"].text = main.nama_tempat(k)
	_kini["berat"].text = "%s %.2f g   %.0f m" % [Bahasa.t("Berat"), main.player.berat(), k.z]
	var dekat: bool = Vector2(Stasiun.bungkus(k.x - 231.0), k.y - 7281.0).length() < 260.0
	_kini["tani"].visible = dekat
	if dekat:
		_kini["tani"].text = Bahasa.t("Benih %d   Kotak %d/%d   Air %d/%d   Bahan %d") % [_jml_benih(), g.kotak_pakai(), g.kotak, int(g.water_tank), int(g.tank_cap), g.materials]
	_isi_langkah()
	var l := ""
	var gg := ""
	if main.motor.dikendarai:
		l = "%d" % int(absf(main.motor.v) * 3.6)
		gg = "km/jam   gigi %s%s" % ["N" if main.motor.gigi == 0 else str(main.motor.gigi), "   sport" if main.motor.sport else ""]
	elif main.mobil.dikendarai:
		l = "%d" % int(absf(main.mobil.v) * 3.6)
		gg = "km/jam   gigi %s%s" % [main.mobil.huruf_gigi(), "   sport" if main.mobil.sport else ""]
	elif main.rel.j:
		var q: Array = main.rel.hud()
		l = q[1].get_slice(" ", 0)
		gg = (q[1].get_slice(" ", 1) + "   " if q[1] != "" else "") + "%s\n%s" % [q[0], q[2]]
	elif main.trem.naik:
		l = "%d" % int(absf(main.trem.laju) * 3.6)
		gg = "km/jam   trem"
	elif main.aksi.naik_bus:
		l = "%d" % int(absf(main.aksi.naik_bus.kini[2]) * 3.6)
		gg = "km/jam   bus"
	elif main.pelabuhan.mode == "terbang":
		var q: String = main.pelabuhan.teks_terbang()
		l = "%d" % int(round(main.pelabuhan.v.length()))
		gg = "m/s\n" + q.substr(q.find("·") + 2)
	_kini["laju"].text = l
	_kini["gigi"].text = gg
	_kini["bidik"].visible = main.player.kendaraan == null and not ModeVR.hidup
	_prompt.visible = not prompt.is_empty() and prompt[1] != "" and layar == ""
	if _prompt.visible:
		_kini["kunci"].visible = prompt[0] != ""
		if not ModeVR.siap():
			(_kini["kunci"].get_child(0) as Label).text = "G" if prompt[0] == "sandar_auto" else "E"
		_kini["prompt"].text = Bahasa.t(prompt[1])
	elif main.papan_halte and main.papan_halte.hud != "" and layar == "" and main.player.kendaraan == null:      # menunggu bus di halte
		_prompt.visible = true
		_kini["kunci"].visible = false
		_kini["prompt"].text = main.papan_halte.hud
	if _kartu_t > 0.0:
		_kartu_t -= dt
		_kartu.modulate.a = clampf(_kartu_t / 0.6, 0.0, 1.0)
		_kartu.visible = _kartu_t > 0.0


func _process(dt: float) -> void:
	_label_kaca()
	if _bln == null:
		_bln = Control.new()
		_bln.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_bln.draw.connect(func():
			_bln.draw_arc(Vector2.ZERO, 17.0, 0.0, TAU, 40, AKSEN, 1.6, true)
			_bln.draw_string(_h_med, Vector2(24, 5), main.cahaya.angkasa.BULAN[mini(maxi(main.luar.bulan, 0), main.cahaya.angkasa.BULAN.size() - 1)][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, AKSEN))
		add_child(_bln)
	var tb: Vector2 = main.luar.titik_bulan() if main.luar and not ModeVR.hidup else Vector2.INF
	_bln.visible = tb != Vector2.INF and layar == ""
	if _bln.visible:
		_bln.position = tb
		_bln.queue_redraw()
	if layar == "peta" and _holo_putar:
		_holo_putar.rotate_object_local(Vector3(0, 0, 1), 0.18 * dt)
		var k := Stasiun.koord(main.player.global_position)
		var a := k.x / Stasiun.R
		_holo_saya.position = Vector3(sin(a), -cos(a), 0.0) * 0.985 + Vector3(0, 0, (k.y - 4000.0) / 1000.0)


## Label tempat di kaca kereta Ekspres: 60 m sampai 6,5 km.
func _label_kaca() -> void:
	var a: Array = main.rel.label_kaca() if main.rel and hud.visible and layar == "" and not ModeVR.hidup else []
	while _ar.size() < a.size():
		var l := _label("", 13, Color(0.75, 0.97, 1.0))
		l.add_theme_stylebox_override("normal", _kotak(Color(0, 0.16, 0.21, 0.42), 3, Color(0.5, 0.91, 1.0, 0.5), Vector2(7, 3)))
		hud.add_child(l)
		_ar.append(l)
	var km: Camera3D = main.player.camera
	for i in range(_ar.size()):
		var l: Label = _ar[i]
		l.visible = false
		if i >= a.size() or km.is_position_behind(a[i][1]):
			continue
		var d: float = km.global_position.distance_to(a[i][1])
		var p := km.unproject_position(a[i][1])
		var u := hud.size
		if d < 60.0 or d > 6500.0 or p.x < u.x * 0.03 or p.x > u.x * 0.97 or p.y < u.y * 0.05 or p.y > u.y * 0.92:
			continue
		l.text = "%s   %s" % [a[i][0], "%d m" % int(d) if d < 1000.0 else ("%.1f km" % (d / 1000.0)).replace(".", ",")]
		l.position = p - Vector2(l.size.x * 0.5, l.size.y)
		l.visible = true


## Layar tujuan di kaki lift stasiun rel.
func tujuan(l, i: int) -> void:
	_tujuan = [l, i, main.rel.pilihan(l, i)]
	buka("tujuan")


func _pilih_tujuan(k: int) -> void:
	if _tujuan.is_empty() or k < 0 or k >= _tujuan[2].size():
		return
	var o: Array = _tujuan[2][k]
	if o[4] == "horizon":
		main.rel.ikut_miring = not main.rel.ikut_miring
		tujuan(_tujuan[0], _tujuan[1])
		return
	buka("")
	main.rel.mulai(_tujuan[0], _tujuan[1], o)


func _buat_tujuan() -> Control:
	var l = _tujuan[0]
	var q := _panel_tengah("%s, %s" % [l.nama, l.st[_tujuan[1]]["nama"]], 620.0)
	var k := _label(Bahasa.t("Maglev dalam tabung kaca, 12 m di atas jendela Skyway. Pilih tujuan (1 sampai 4, E = pilihan pertama)." if l.id == "sx" else "Kapsul maglev melawan arah putaran. Di 351 km/jam kapsul diam terhadap bintang dan berat terasa nol. Pilih perjalanan (1 sampai 4, E = pilihan pertama)."), 16, REDUP)
	k.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	k.custom_minimum_size.x = 620.0
	q[1].add_child(k)
	for n in range(_tujuan[2].size()):
		q[1].add_child(_tombol("%d   %s" % [n + 1, Bahasa.t(_tujuan[2][n][0])], _pilih_tujuan.bind(n), 0.0, HORIZONTAL_ALIGNMENT_LEFT))
	q[1].add_child(_tombol(Bahasa.t("Tutup"), kembali))
	return q[0]


# ---------- layar ----------
func buka(nama: String) -> void:
	for q in _halaman.values():
		q.queue_free()
	_halaman.clear()
	peta_m = null
	_holo_putar = null
	layar = nama
	_tirai.visible = nama != "" and not ModeVR.hidup              # di headset tepi panelnya akan terlihat seperti papan gelap
	hud.visible = Setelan.isi["hud"] and nama != "peta" and nama != "mulai" and not sembunyi and not (ModeVR.hidup and nama != "")
	get_tree().paused = nama in ["jeda", "setelan", "bantuan"] and not main.di_menu
	main.player.kunci = nama != ""
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if nama == "" and not ModeVR.hidup else Input.MOUSE_MODE_VISIBLE
	match nama:
		"jeda": _halaman[nama] = _buat_jeda()
		"setelan": _halaman[nama] = _buat_setelan()
		"langit": _halaman[nama] = _buat_langit()
		"fisika": _halaman[nama] = _buat_fisika()
		"bantuan": _halaman[nama] = _buat_bantuan()
		"peta": _halaman[nama] = _buat_peta()
		"tujuan": _halaman[nama] = _buat_tujuan()
		"mulai": _halaman[nama] = _buat_mulai()
		"youtube": _halaman[nama] = _buat_youtube()
		"vr": _halaman[nama] = _buat_vr()
		"usaha": _halaman[nama] = _buat_usaha()
		"buku": _halaman[nama] = _buat_buku()


## Saat permainan dijeda main.gd ikut berhenti, jadi Esc dan F1 di menu, setelan, dan bantuan ditangani di sini.
func _input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo or not get_tree().paused:
		return
	if k.physical_keycode == KEY_ESCAPE:
		kembali()
		get_viewport().set_input_as_handled()
	elif k.physical_keycode in [KEY_F1, KEY_SLASH] and layar == "bantuan":
		buka("")
		get_viewport().set_input_as_handled()


func kembali() -> void:
	if main.di_menu:
		buka("mulai")
	elif layar in ["setelan", "bantuan"] or (layar in ["langit", "fisika", "usaha", "buku"] and get_tree().paused):
		buka("jeda")
	else:
		buka("")


func _dasar_halaman() -> Control:
	var c := Control.new()
	c.theme = tema
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(c)
	return c


func _panel_tengah(judul: String, lebar: float) -> Array:
	var c := _dasar_halaman()
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.add_child(cc)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _kotak(DASAR, 16, Color(1, 1, 1, 0.10), Vector2(28, 24)))
	cc.add_child(p)
	var v := VBoxContainer.new()
	v.custom_minimum_size.x = lebar
	v.add_theme_constant_override("separation", 10)
	p.add_child(v)
	v.add_child(_label(judul, 28, Color.WHITE, _h_judul))
	return [c, v]


func _buat_jeda() -> Control:
	var q := _panel_tengah(Bahasa.t("Jeda"), 300.0)
	var v: VBoxContainer = q[1]
	var daftar := [["Kembali bermain", func(): buka("")], ["Peta", func(): buka("peta")], ["Buku usaha", func(): buka("usaha")], ["Langit dan waktu", func(): buka("langit")], ["Lab fisika", func(): buka("fisika")], ["Menu VR", func(): buka("vr")] if main.vr else ["Tur sinematik", func(): buka(""); main.tur.ganti()], ["Simpan", func(): main.simpan(); buka("")], ["Setelan", func(): buka("setelan")], ["Bantuan", func(): buka("bantuan")], ["Keluar", func(): main.simpan(); get_tree().quit()]]
	if main.rahasia.jumlah_halaman() > 0:
		daftar.insert(3, ["Buku biru", func(): buka("buku")])
	for b in daftar:
		v.add_child(_tombol(Bahasa.t(b[0]), b[1], 300.0))
	(v.get_child(1) as Button).grab_focus()
	return q[0]


## Halaman Langit (K): jam, laju waktu, cuaca, orbit, gerhana, dan lompat ke tiap bulan.
## Panel link YouTube untuk TV rumah: Enter = putar, Esc = tutup.
func _buat_youtube() -> Control:
	var q := _panel_tengah(Bahasa.t("YouTube di TV"), 520.0)
	var v: VBoxContainer = q[1]
	var yt: TvYoutube = main.rumah.youtube
	var isi := LineEdit.new()
	isi.placeholder_text = Bahasa.t("Tempel link YouTube")
	isi.text = "https://youtu.be/" + yt.video if yt.video != "" else ""
	isi.custom_minimum_size.y = 40
	v.add_child(isi)
	var kabar := _label(Bahasa.t("Enter = putar. Suaranya memudar bila kamu menjauh." if TvYoutube.ada_pengaya() else "Pengaya TV belum terpasang, jadi video dibuka di peramban PC. Jalankan game/pasang_tv.bat untuk memutarnya di layar TV."), 14, REDUP)
	kabar.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	kabar.custom_minimum_size.x = 520
	v.add_child(kabar)
	var putar := func(_s := "") -> void:
		if not yt.ganti(isi.text):
			kabar.text = Bahasa.t("Link YouTube tidak dikenali.")
			return
		if TvYoutube.ada_pengaya():
			main.rumah.putar_video()
		else:
			yt.buka_di_peramban()
		buka("")
	isi.text_submitted.connect(putar)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	h.add_child(_tombol(Bahasa.t("Putar"), putar, 254.0))
	h.add_child(_tombol(Bahasa.t("Tutup"), func(): buka(""), 254.0))
	v.add_child(h)
	isi.ready.connect(func(): isi.grab_focus(); isi.select_all())
	return q[0]


## Menu headset (tombol X): tempat dan jam, kualitas, cuaca, suara, pindah tempat, lalu setelan kenyamanan. Isinya sama dengan menu VR versi web.
var _pindah := 0


func _buat_vr() -> Control:
	var q := _panel_tengah(Bahasa.t("Menu VR"), 760.0)
	var v: VBoxContainer = q[1]
	var k := Stasiun.koord(main.player.global_position)
	var j := GameState.jam()
	v.add_child(_label("%s   %02d:%02d" % [main.nama_tempat(k), int(j), int(fmod(j, 1.0) * 60.0)], 17, REDUP))
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 8)
	v.add_child(g)
	var S := Setelan.isi
	var isi := func(nama: String, nilai: Array, tulis: Array, kunci: String) -> void:      # tombol yang berganti nilai tiap ditekan
		var i := nilai.find(S[kunci])
		if i < 0:
			for n in range(nilai.size()):
				if nilai[n] is float and is_equal_approx(float(S[kunci]), nilai[n]) or nilai[n] is int and int(S[kunci]) == nilai[n]:
					i = n
		g.add_child(_tombol("%s: %s" % [Bahasa.t(nama), Bahasa.t(tulis[maxi(i, 0)])], func():
			S[kunci] = nilai[(i + 1) % nilai.size()]
			Setelan.simpan()
			Setelan.terapkan(main)
			buka.call_deferred("vr"), 375.0, HORIZONTAL_ALIGNMENT_LEFT))
	var aksi := func(tulis: String, f: Callable, ke := "vr") -> void:      # ke = halaman sesudahnya
		g.add_child(_tombol(tulis, func():
			f.call()
			buka.call_deferred(ke), 375.0, HORIZONTAL_ALIGNMENT_LEFT))
	isi.call("Kualitas gambar", [0, 1, 2, 3, 4], Setelan.MUTU, "mutu")
	aksi.call("%s: %s" % [Bahasa.t("Cuaca"), main.awan.teks_layar()], func(): main.awan.ganti())
	aksi.call(Bahasa.t("Jam %02d:%02d (tambah 1 jam)") % [int(j), int(fmod(j, 1.0) * 60.0)], func(): GameState.jump(1.0, "waktu maju"))
	aksi.call("%s: %s" % [Bahasa.t("Suara"), Bahasa.t("mati" if main._bisu else "nyala")], func():
		main._bisu = not main._bisu
		AudioServer.set_bus_mute(0, main._bisu))
	var tuju: Array = main.TOMBOL.values()
	aksi.call(Bahasa.t("Pindah ke: %s") % Bahasa.t(main.nama_spot(tuju[_pindah % tuju.size()])), func():
		main.ke_tempat(tuju[_pindah % tuju.size()])
		_pindah += 1, "")
	aksi.call(Bahasa.t("Peta"), func(): pass, "peta")
	isi.call("Belok", [30, 45, 0], ["30 derajat", "45 derajat", "halus"], "vr_belok")
	isi.call("Gelap di tepi saat bergerak", [0, 1, 2], ["mati", "tipis", "kuat"], "vr_vinyet")
	isi.call("Arah jalan", [0, 1], ["badan", "kepala"], "vr_jalan")
	isi.call("Ketajaman", ["penuh", "otomatis"], ["penuh", "otomatis"], "vr_tajam")
	isi.call("Resolusi headset (mulai ulang)", [0.7, 0.85, 1.0, 1.2], ["70%", "85%", "100%", "120%"], "vr_resolusi")
	isi.call("Tinggi mata", [0.0, 0.1, 0.2, 0.3, -0.3, -0.2, -0.1], ["bawaan", "+10 cm", "+20 cm", "+30 cm", "-30 cm", "-20 cm", "-10 cm"], "vr_tinggi")
	aksi.call(Bahasa.t("Pusatkan ulang (Y)"), func(): main.vr.pusatkan())
	aksi.call(Bahasa.t("Jeda dan simpan"), func(): main.simpan(), "jeda")
	aksi.call(Bahasa.t("Keluar dari VR, main di layar"), func(): main.ganti_vr(false), "")
	aksi.call(Bahasa.t("Tutup (X)"), func(): pass, "")
	return q[0]


func _buat_langit() -> Control:
	var q := _panel_tengah(Bahasa.t("Langit dan waktu"), 600.0)
	var v: VBoxContainer = q[1]
	var A: Angkasa = main.cahaya.angkasa
	var baris := func(nama: String, isi: Array) -> void:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 4)
		var l := _label(Bahasa.t(nama), 16)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		for x in isi:
			if x is Control:
				h.add_child(x)
				continue
			var b := _tombol(Bahasa.t(x[0]), func(): x[1].call(); buka.call_deferred("langit"))
			b.toggle_mode = true
			b.set_pressed_no_signal(x[2])
			b.add_theme_font_size_override("font_size", 14)
			h.add_child(b)
		v.add_child(h)
	var jl := _label("%02d:%02d" % [int(GameState.jam()), int(fmod(GameState.jam(), 1.0) * 60.0)], 16, AKSEN)
	jl.custom_minimum_size.x = 52
	var g := HSlider.new()
	g.min_value = 0.0
	g.max_value = 23.75
	g.step = 0.25
	g.value = GameState.jam()
	g.custom_minimum_size = Vector2(300, 26)
	g.value_changed.connect(func(x: float):                # jam hanya maju, supaya tanaman dan panen tetap jujur
		jl.text = "%02d:%02d" % [int(x), int(fmod(x, 1.0) * 60.0)])
	g.drag_ended.connect(func(_u):
		var d := fposmod(g.value - GameState.jam(), 24.0)
		if d > 0.02:
			GameState.jump(d, "waktu maju"))
	baris.call("Jam", [g, jl])
	var w: Array = []
	for i in range(main.LAJU.size()):
		w.append([main.LAJU[i][1].get_slice(",", 0).capitalize(), func(): main._laju_i = i; GameState.speed = main.LAJU[i][0], main._laju_i == i])
	baris.call("Laju waktu", w)
	w = []
	for m in main.awan.MODE:
		w.append([m[1], func(): main.awan.mode = m[0]; main.awan.percepat(60.0), main.awan.mode == m[0]])
	baris.call("Cuaca", w)
	w = []
	for i in range(4):
		w.append([["1x", "100x", "1.000x", "10.000x"][i], func(): A.laju_i = i, A.laju_i == i])
	baris.call("Laju orbit", w)
	baris.call("Planet", [["Saturnus", func(): main.ganti_planet("saturnus"), A.planet == "saturnus"], ["Jupiter", func(): main.ganti_planet("jupiter"), A.planet == "jupiter"]])
	v.add_child(_tombol(Bahasa.t("Lompat ke gerhana"), func(): buka(""); main._say(A.ke_gerhana())))
	v.add_child(_label(Bahasa.t("Lompat ke bulan, dilihat dari kamera luar"), 14, REDUP))
	var gr := GridContainer.new()
	gr.columns = 4
	gr.add_theme_constant_override("h_separation", 6)
	gr.add_theme_constant_override("v_separation", 6)
	for i in range(A.BULAN.size()):
		gr.add_child(_tombol(A.BULAN[i][0], func(): buka(""); main._say(main.luar.ke_bulan(i)), 145.0))
	v.add_child(gr)
	v.add_child(_tombol(Bahasa.t("Tutup"), kembali))
	return q[0]


## Lab fisika: atur lemparan dan tinggi jatuh, lalu lihat bola membelok oleh Coriolis (panel uji versi web).
func _buat_fisika() -> Control:
	var q := _panel_tengah(Bahasa.t("Lab fisika"), 560.0)
	var v: VBoxContainer = q[1]
	var B = main.bola
	var ket := _label(Bahasa.t("Di stasiun yang berputar, bola yang jatuh atau dilempar tidak mendarat tepat di bawahnya. Penanda biru = titik lepas, penanda merah = titik jatuh."), 14, REDUP)
	ket.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(ket)
	for x in [["Laju lempar", 1.0, 100.0, 1.0, "laju", "%d m/s"], ["Sudut naik", 0.0, 90.0, 1.0, "naik", "%d°"], ["Tinggi jatuh", 1.0, 500.0, 1.0, "tinggi_jatuh", "%d m"]]:
		var h := HBoxContainer.new()
		var l := _label(Bahasa.t(x[0]), 16)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		var g := HSlider.new()
		g.min_value = x[1]
		g.max_value = x[2]
		g.step = x[3]
		g.value = B.get(x[4])
		g.custom_minimum_size = Vector2(290, 26)
		h.add_child(g)
		var n := _label(x[5] % int(g.value), 16, AKSEN)
		n.custom_minimum_size.x = 74
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(n)
		g.value_changed.connect(func(w: float): B.set(x[4], w); n.text = x[5] % int(w))
		v.add_child(h)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 8)
	hb.add_child(_tombol(Bahasa.t("Lempar"), func(): buka(""); B.lepas(false), 180.0))
	hb.add_child(_tombol(Bahasa.t("Jatuhkan"), func(): buka(""); B.lepas(true), 180.0))
	hb.add_child(_tombol(Bahasa.t("Bersihkan bola"), func(): B.bersihkan(), 180.0))
	v.add_child(hb)
	v.add_child(_tombol(Bahasa.t("Tutup"), kembali))
	return q[0]


func _buat_mulai() -> Control:
	_tirai.visible = false
	var c := _dasar_halaman()
	var gr := TextureRect.new()                             # gelap di kiri supaya tulisan terbaca
	var gt := GradientTexture2D.new()
	gt.gradient = Gradient.new()
	gt.gradient.set_color(0, Color(0.01, 0.015, 0.022, 0.86))
	gt.gradient.set_color(1, Color(0.01, 0.015, 0.022, 0.0))
	gt.fill_to = Vector2(0.62, 0)
	gr.texture = gt
	gr.stretch_mode = TextureRect.STRETCH_SCALE
	gr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	gr.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.add_child(gr)
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_CENTER_LEFT)
	v.grow_vertical = Control.GROW_DIRECTION_BOTH
	v.offset_left = 92
	v.add_theme_constant_override("separation", 10)
	c.add_child(v)
	v.add_child(_label("INTERSTELLIA", 60, Color.WHITE, _h_judul))
	v.add_child(_label("Copper Corn Station", 21, AKSEN, _h_med))
	var s := Control.new()
	s.custom_minimum_size.y = 26
	v.add_child(s)
	var isi: Array = [["Lanjutkan", func(): main.mulai(true)]] if main.ada_simpanan() else []
	isi.append_array([["Mulai baru" if main.ada_simpanan() else "Mulai", func(): main.mulai(false)], ["Keluar dari VR, main di layar" if main.vr else "Main dengan headset VR", func(): main.ganti_vr(main.vr == null)], ["Setelan", func(): buka("setelan")], ["Bantuan", func(): buka("bantuan")], ["Keluar", func(): get_tree().quit()]])
	var satu: Button = null
	for b in isi:
		var t := _tombol(Bahasa.t(b[0]), b[1], 300.0, HORIZONTAL_ALIGNMENT_LEFT)
		t.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		t.add_theme_font_size_override("font_size", 19)
		v.add_child(t)
		if satu == null:
			satu = t
	satu.grab_focus()
	var pl: String = main.cahaya.angkasa.planet            # pilihan awal: planet dan kapal pemain, seperti layar mulai versi web
	for q in [["Planet", [["Saturnus", "saturnus"], ["Jupiter", "jupiter"]], pl, func(x): main.ganti_planet(x)], ["Wahana", Pelabuhan.URUT.map(func(x): return [Pelabuhan.NAMA_KAPAL[x][0], x]), main.pelabuhan.pilihan, func(x): main.pelabuhan.pilih_kapal(x)]]:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 6)
		var l := _label(Bahasa.t(q[0]), 14, REDUP)
		l.custom_minimum_size.x = 72
		h.add_child(l)
		for o in q[1]:
			var b := _tombol(o[0], func(): q[3].call(o[1]); buka("mulai"), 100.0)
			if o[1] == q[2]:
				b.add_theme_color_override("font_color", AKSEN)
			h.add_child(b)
		v.add_child(h)
	return c


func _buat_setelan() -> Control:
	var q := _panel_tengah(Bahasa.t("Setelan"), 560.0)
	var v: VBoxContainer = q[1]
	var S := Setelan.isi
	var ubah := func(k: String, x) -> void:
		S[k] = x
		Setelan.simpan()
		Setelan.terapkan(main)
		if k == "bahasa":
			buka.call_deferred("setelan")
	var baris := func(nama: String, n: Control) -> void:
		var h := HBoxContainer.new()
		var l := _label(Bahasa.t(nama), 16)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		h.add_child(n)
		v.add_child(h)
	var pilih := func(nilai: Array, tulis: Array, k: String) -> HBoxContainer:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 4)
		for i in range(nilai.size()):
			var b := _tombol(Bahasa.t(tulis[i]), func(): ubah.call(k, nilai[i]); buka.call_deferred("setelan"))
			b.toggle_mode = true
			b.set_pressed_no_signal(S[k] == nilai[i])
			b.add_theme_font_size_override("font_size", 14)
			h.add_child(b)
		return h
	var geser := func(k: String, a: float, b: float) -> HSlider:
		var s := HSlider.new()
		s.min_value = a
		s.max_value = b
		s.step = 0.05
		s.value = S[k]
		s.custom_minimum_size = Vector2(230, 22)
		s.value_changed.connect(func(x: float): ubah.call(k, x))
		return s
	S["mutu"] = int(S["mutu"])
	S["sudut"] = int(S["sudut"])
	baris.call("Kualitas gambar", pilih.call([0, 1, 2, 3, 4], Setelan.MUTU, "mutu"))
	for k in [["Skala gambar menyesuaikan", "skala_dinamis"], ["Turun otomatis bila berat", "otomatis"], ["Layar penuh", "layar_penuh"], ["Keterangan di layar", "hud"], ["Penunjuk langkah berikutnya", "penunjuk"]]:
		baris.call(k[0], pilih.call([true, false], ["Ya", "Tidak"], k[1]))
	baris.call("Sudut pandang", pilih.call([55, 60, 65, 70, 80, 90], ["55°", "60°", "65°", "70°", "80°", "90°"], "sudut"))
	baris.call("Garis tepi halus (TAA)", pilih.call([true, false], ["Ya", "Tidak"], "taa"))
	baris.call("Rona warna", pilih.call(["auto", "netral", "hangat", "film", "bw", "mati"], ["Otomatis", "Netral", "Hangat", "Film", "Hitam putih", "Mati"], "rona"))
	baris.call("Burung", pilih.call([true, false], ["Ada", "Tidak ada"], "burung"))
	baris.call("Suasana daun", pilih.call(["hijau", "campur", "gugur"], ["Hijau", "Campur", "Gugur"], "daun"))
	baris.call("Orang di jalan", pilih.call([1.0, 0.4, 0.0], ["Ramai", "Sedikit", "Tidak ada"], "pejalan"))
	baris.call("Suara", geser.call("suara", 0.0, 1.0))
	baris.call("Musik", geser.call("musik", 0.0, 1.0))
	baris.call("Langkah kaki", geser.call("langkah", 0.0, 2.0))
	baris.call("Kepekaan mouse", geser.call("tikus", 0.3, 2.5))
	baris.call("Balik naik turun saat terbang", pilih.call([true, false], ["Ya", "Tidak"], "balik_terbang"))
	baris.call("Gerak kepala saat jalan", geser.call("kepala", 0.0, 1.5))
	baris.call("Bahasa", pilih.call(["id", "en"], ["Indonesia", "English"], "bahasa"))
	v.add_child(_tombol(Bahasa.t("Keluar dari VR, main di layar" if main.vr else "Main dengan headset VR"), func(): main.ganti_vr(main.vr == null)))
	if not main.di_menu:
		v.add_child(_tombol(Bahasa.t("Ukur kelancaran di PC ini (1,5 menit)"), func(): buka(""); main.ukur.uji()))
	v.add_child(_tombol(Bahasa.t("Kembali"), kembali))
	return q[0]


# ---------- buku usaha ----------
const KODE_BUKU := {"jual_toko": "Jual ke toko GROCER", "jual_pasar": "Jual ke New York Market", "jual_tani": "Jual ke Nile Park Farmers Market", "jual_pabrik": "Jual ke Harvest Mill", "benih_jagung": "Benih jagung", "benih_gandum": "Benih gandum", "benih_kedelai": "Benih kedelai", "benih_sorgum": "Benih sorgum", "kotak": "Kotak panen", "rak": "Rak motor", "lahan": "Sewa lahan", "pikap": "Pikap", "armada": "Pikap dengan sopir", "sopir": "Upah sopir"}


static func _jml_benih() -> int:
	return GameState.benih.values().reduce(func(a, b): return a + int(b), 0)


func _buat_usaha() -> Control:
	var q := _panel_tengah(Bahasa.t("Buku usaha"), 900.0)
	var v: VBoxContainer = q[1]
	var g := GameState
	var ringkas := HBoxContainer.new()
	ringkas.add_theme_constant_override("separation", 36)
	v.add_child(ringkas)
	var angka := func(judul: String, isi: String, w: Color) -> void:
		var c := VBoxContainer.new()
		c.add_theme_constant_override("separation", 0)
		c.add_child(_label(judul, 14, REDUP))
		c.add_child(_label(isi, 24, w, _h_semi))
		ringkas.add_child(c)
	var hari := 0
	for b in g.buku:
		if b[0] == g.day():
			hari += b[3]
	angka.call("Uang", Bahasa.t("%d kredit") % g.uang, AKSEN)
	angka.call("Hari ini", ("+%d" if hari > 0 else "%d") % hari, Color.WHITE)
	angka.call("Kotak terisi", "%d / %d" % [g.kotak_pakai(), g.kotak], Color.WHITE)
	angka.call("Lahan sewa", "%d / %d" % [g.lahan_milik, Usaha.LAHAN.size()], Color.WHITE)
	angka.call("Terjual", Bahasa.t("%d kotak") % (g.terjual / Usaha.KOTAK), Color.WHITE)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 26)
	v.add_child(h)
	var kiri := VBoxContainer.new()
	kiri.custom_minimum_size.x = 520
	kiri.add_theme_constant_override("separation", 8)
	h.add_child(kiri)
	kiri.add_child(_label("Beli dan sewa", 17, Color.WHITE, _h_semi))
	for b in Usaha.daftar_beli():
		var baris := HBoxContainer.new()
		baris.add_theme_constant_override("separation", 14)
		var t := VBoxContainer.new()
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t.add_theme_constant_override("separation", 0)
		t.add_child(_label(b["nama"], 16, TEKS, _h_med))
		var k := _label(b["ket"], 14, REDUP)
		k.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		k.custom_minimum_size.x = 360
		t.add_child(k)
		baris.add_child(t)
		var tb := _tombol(Bahasa.t("%d kredit") % int(b["harga"]) if int(b["harga"]) > 0 else Bahasa.t("Gratis"), func(): main.tani.beli(b["id"]); buka("usaha"), 130.0)
		tb.disabled = g.uang < int(b["harga"]) or b["bisa"] != ""
		tb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		tb.modulate.a = 0.45 if tb.disabled else 1.0
		baris.add_child(tb)
		kiri.add_child(baris)
	for i in range(g.armada.size()):
		var bs := HBoxContainer.new()
		bs.add_theme_constant_override("separation", 14)
		var tk := VBoxContainer.new()
		tk.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tk.add_theme_constant_override("separation", 0)
		tk.add_child(_label(Bahasa.t("Pikap %d dan sopir") % (i + 2), 16, TEKS, _h_med))
		var isi: int = Usaha.jml_kotak(g.armada[i]["muat"])
		tk.add_child(_label(main.armada.keadaan(i) + ((", " + Bahasa.t("%d kotak") % isi) if isi > 0 else ""), 14, REDUP))
		bs.add_child(tk)
		var tj: String = g.armada[i]["tujuan"]
		bs.add_child(_tombol(Bahasa.t("Antar ke %s") % Bahasa.t(Usaha.PEMBELI[tj]["nama"]) if tj != "" else Bahasa.t("Tidak mengantar"), func(): main.armada.ganti_tujuan(i); buka("usaha"), 250.0))
		kiri.add_child(bs)
	kiri.add_child(_label("Benih dan harga jual", 17, Color.WHITE, _h_semi))
	var hb := GridContainer.new()
	hb.columns = 6
	hb.add_theme_constant_override("h_separation", 16)
	hb.add_theme_constant_override("v_separation", 3)
	kiri.add_child(hb)
	for x in ["Tanaman", "Benihmu", "Harga benih", "Toko", "Pasar", "Pabrik"]:
		hb.add_child(_label(x, 13, REDUP))
	for x: String in Usaha.terbuka():
		var td: Dictionary = Usaha.TANAMAN[x]
		hb.add_child(_label(String(td["nama"]).capitalize(), 14, TEKS, _h_med))
		for y in [int(g.benih.get(x, 0)), td["benih"], Usaha.PEMBELI["toko"]["harga"][x], Usaha.PEMBELI["pasar"]["harga"][x], Usaha.PEMBELI["pabrik"]["harga"][x]]:
			hb.add_child(_label(str(y), 14))
	if Usaha.berikut() != "":
		kiri.add_child(_label(Bahasa.t("Benih %s dijual setelah %d kotak terjual.") % [Bahasa.t(Usaha.TANAMAN[Usaha.berikut()]["nama"]), int(Usaha.TANAMAN[Usaha.berikut()]["buka"])], 14, REDUP))
	var kanan := VBoxContainer.new()
	kanan.custom_minimum_size.x = 350
	kanan.add_theme_constant_override("separation", 6)
	h.add_child(kanan)
	kanan.add_child(_label("Riwayat", 17, Color.WHITE, _h_semi))
	var sc := ScrollContainer.new()
	sc.custom_minimum_size.y = 330
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	kanan.add_child(sc)
	var d := GridContainer.new()
	d.columns = 3
	d.add_theme_constant_override("h_separation", 14)
	d.add_theme_constant_override("v_separation", 6)
	sc.add_child(d)
	if g.buku.is_empty():
		d.add_child(_label("Belum ada jual beli.", 14, REDUP))
	for i in range(g.buku.size() - 1, -1, -1):
		var b: Array = g.buku[i]
		d.add_child(_label(Bahasa.t("Hari %d") % b[0], 14, REDUP))
		var n: String = Bahasa.t(KODE_BUKU.get(b[1], b[1]))
		var lb := _label("", 14)
		lb.text = n if b[2] <= 1 else "%s, %s" % [n, (Bahasa.t("%d kotak") % ceili(float(b[2]) / Usaha.KOTAK)) if String(b[1]).begins_with("jual") else "%d" % b[2]]
		lb.custom_minimum_size.x = 190
		lb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		d.add_child(lb)
		var u := _label("", 14, AKSEN if b[3] > 0 else TEKS, _h_med)
		u.text = ("+%d" if b[3] > 0 else "%d") % b[3]
		u.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		u.custom_minimum_size.x = 56
		d.add_child(u)
	v.add_child(_tombol(Bahasa.t("Kembali"), kembali))
	return q[0]


func _buat_bantuan() -> Control:
	var q := _panel_tengah(Bahasa.t("Bantuan"), 720.0)
	var v: VBoxContainer = q[1]
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	v.add_child(h)
	var sc := ScrollContainer.new()
	sc.custom_minimum_size.y = 430
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(sc)
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 26)
	g.add_theme_constant_override("v_separation", 11)
	sc.add_child(g)
	var isi := func(i: int) -> void:
		for c in g.get_children():
			c.queue_free()
		for r in BANTUAN[i][1]:
			var l := _label(r[0], 15, AKSEN, _h_semi)
			l.custom_minimum_size.x = 130
			g.add_child(l)
			var t := _label(r[1], 15)
			t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			t.custom_minimum_size.x = 530
			g.add_child(t)
	var gr := ButtonGroup.new()
	for i in range(BANTUAN.size()):
		var b := _tombol(Bahasa.t(BANTUAN[i][0]), func(): isi.call(i))
		b.toggle_mode = true
		b.button_group = gr
		b.set_pressed_no_signal(i == 0)
		h.add_child(b)
	isi.call(0)
	v.add_child(_tombol(Bahasa.t("Kembali"), kembali))
	return q[0]


# ---------- peta ----------
func _buat_peta() -> Control:
	var c := _dasar_halaman()
	var p := PanelContainer.new()
	p.set_anchors_preset(Control.PRESET_FULL_RECT)
	p.offset_left = 34
	p.offset_right = -34
	p.offset_top = 28
	p.offset_bottom = -28
	p.add_theme_stylebox_override("panel", _kotak(DASAR, 16, Color(1, 1, 1, 0.10), Vector2(20, 16)))
	c.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	p.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	v.add_child(h)
	h.add_child(_label("Copper Corn Station", 22, Color.WHITE, _h_judul))
	var ket := _label(Bahasa.t("Klik di peta untuk pindah. Roda mouse memperbesar, seret untuk menggeser."), 13, REDUP)
	ket.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ket.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	h.add_child(ket)
	h.add_child(_tombol("-", func(): peta_m.perbesar(1.0 / 1.6), 38.0))
	h.add_child(_tombol("+", func(): peta_m.perbesar(1.6), 38.0))
	h.add_child(_tombol(Bahasa.t("Kamu di sini"), func(): peta_m.ke_saya()))
	h.add_child(_tombol(Bahasa.t("Kembali"), func(): buka("")))
	var b := HBoxContainer.new()
	b.add_theme_constant_override("separation", 16)
	b.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(b)
	peta_m = PetaM.new()
	peta_m.main = main
	peta_m.huruf = _h_med
	peta_m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	peta_m.pindah.connect(func(s: float, za: float): buka(""); main.ke_titik(s, za))
	peta_m.ke.connect(func(k: String): buka(""); main.ke_tempat(k))
	b.add_child(peta_m)
	var kn := VBoxContainer.new()
	kn.custom_minimum_size.x = 330
	kn.add_theme_constant_override("separation", 10)
	b.add_child(kn)
	kn.add_child(_hologram())
	var ht := HBoxContainer.new()
	ht.add_theme_constant_override("separation", 3)
	kn.add_child(ht)
	var gr := ButtonGroup.new()
	for q in [["tempat", "Tempat"], ["fisika", "Fisika"], ["distrik", "Distrik"], ["legenda", "Legenda"], ["paspor", "Paspor"]]:
		var t := _tombol(Bahasa.t(q[1]), func(): _isi_kolom(q[0]))
		t.toggle_mode = true
		t.button_group = gr
		t.set_pressed_no_signal(q[0] == _tab)
		t.add_theme_font_size_override("font_size", 12)
		for st in ["normal", "hover", "pressed"]:
			var sb: StyleBoxFlat = tema.get_stylebox(st, "Button").duplicate()
			sb.content_margin_left = 8
			sb.content_margin_right = 8
			t.add_theme_stylebox_override(st, sb)
		ht.add_child(t)
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	kn.add_child(sc)
	_kolom = VBoxContainer.new()
	_kolom.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_kolom.add_theme_constant_override("separation", 5)
	sc.add_child(_kolom)
	_isi_kolom(_tab)
	return c


func _butir(kunci: String, nama: String, ket: String, w: Color, aksi: Callable, masuk := Callable()) -> void:
	var b := Button.new()
	b.custom_minimum_size.y = 34.0 if ket == "" else 54.0
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if aksi.is_valid():
		b.pressed.connect(aksi)
	else:
		b.disabled = true
	if masuk.is_valid():
		b.mouse_entered.connect(masuk)
	var h := HBoxContainer.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 8
	h.offset_right = -8
	h.add_theme_constant_override("separation", 10)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	var p := PanelContainer.new()
	p.custom_minimum_size = Vector2(30, 22)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_theme_stylebox_override("panel", _kotak(w, 11, Color(0, 0, 0, 0), Vector2(4, 1)))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := _label(kunci, 12, Color(0.04, 0.05, 0.06), _h_semi)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p.add_child(l)
	h.add_child(p)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(v)
	v.add_child(_label(nama, 14, TEKS if aksi.is_valid() else REDUP, _h_med))
	if ket != "":
		var k := _label(ket, 12, REDUP)
		k.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		k.max_lines_visible = 2
		v.add_child(k)
	_kolom.add_child(b)


func _isi_kolom(t: String) -> void:
	_tab = t
	for c in _kolom.get_children():
		c.queue_free()
	match t:
		"tempat", "fisika":
			for i in range(PetaM.TANDA.size()):
				var q: Array = PetaM.TANDA[i]
				if (q[5] == 1) == (t == "fisika"):
					var ket := ""
					if q[5] == 1:
						for p in Paspor.DAFTAR:
							if p[1] == q[1] or (p[0] == "capB" and q[0] == "B"):
								ket = p[2]
					_butir(q[0], Bahasa.t(q[1]), Bahasa.t(ket), BIRU if q[5] else AKSEN, func(): peta_m.pilih(i), func(): peta_m.sorot = i)
		"distrik":
			for d in main.peta.h["distrik"]:
				if d.get("c") is Dictionary:
					_butir(" ", d["name"], "", Color("8fae6a") if d["kind"] in ["tani", "farm", "taman"] else Color("a9b8c8"), func(): peta_m.pindah.emit(d["c"]["s"], d["c"]["za"]))
		"legenda":
			for q in [["Trem", AKSEN], ["Ekspres Skyway", Color("3fc6ff")], ["Lingkar Nol-G", Color("f2994a")], ["Bus kota 1", LaluLintas.JALUR_BUS[0][1]], ["Bus kota 2", LaluLintas.JALUR_BUS[1][1]], ["Bus kota 3", LaluLintas.JALUR_BUS[2][1]], ["Kamu di sini", Color("ff5a3c")]]:
				_butir(" ", Bahasa.t(q[0]), "", Color(q[1]), Callable())
			for q in [["Nama distrik", "distrik"], ["Fasilitas", "fasilitas"]]:
				var b := CheckButton.new()
				b.text = Bahasa.t(q[0])
				b.button_pressed = peta_m.get(q[1])
				b.toggled.connect(func(x: bool): peta_m.set(q[1], x))
				_kolom.add_child(b)
		"paspor":
			_kolom.add_child(_label(Bahasa.t("%d dari %d cap") % [Paspor.dapat.size(), Paspor.DAFTAR.size()], 15, AKSEN, _h_semi))
			for q in Paspor.DAFTAR:
				var ada := Paspor.dapat.has(q[0])
				_butir("ok" if ada else " ", Bahasa.t(q[1]), Bahasa.t(q[2]) if ada else "", AKSEN if ada else Color(1, 1, 1, 0.12), (func(): peta_m.ke.emit(q[3])) if q[3] != "" else Callable())


## Hologram kecil: silinder lahan yang berputar, dibelah supaya dalamnya terlihat, dengan titik pemain.
func _hologram() -> Control:
	var sc := SubViewportContainer.new()
	sc.stretch = true
	sc.custom_minimum_size = Vector2(330, 190)
	_holo = SubViewport.new()
	_holo.own_world_3d = true
	_holo.transparent_bg = true
	_holo.msaa_3d = Viewport.MSAA_4X
	sc.add_child(_holo)
	var cam := Camera3D.new()
	cam.fov = 34.0
	cam.position = Vector3(12.2, 5.4, 0.0)
	_holo.add_child(cam)
	cam.look_at_from_position(cam.position, Vector3.ZERO)
	var e := Node3D.new()
	e.rotation = Vector3(0.0, 0.28, 0.0)
	_holo.add_child(e)
	_holo_putar = Node3D.new()
	e.add_child(_holo_putar)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 96
	for i in range(n):
		for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
			var a: float = TAU * (i + q[0]) / n
			st.set_uv(Vector2(a / TAU, q[1]))
			st.set_normal(Vector3(-sin(a), cos(a), 0))
			st.add_vertex(Vector3(sin(a), -cos(a), q[1] * 8.0 - 4.0))
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	var b := ShaderMaterial.new()
	b.shader = load("res://shaders/hologram.gdshader")
	m.material_override = b
	_holo_putar.add_child(m)
	_holo_saya = MeshInstance3D.new()
	var bola := SphereMesh.new()
	bola.radius = 0.09
	bola.height = 0.18
	_holo_saya.mesh = bola
	var bb := StandardMaterial3D.new()
	bb.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bb.albedo_color = Color("ff5a3c")
	bb.no_depth_test = true
	_holo_saya.material_override = bb
	_holo_putar.add_child(_holo_saya)
	return sc
