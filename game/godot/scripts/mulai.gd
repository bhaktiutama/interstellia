extends Control
## Layar pertama: gambar stasiun dan garis kemajuan selama adegan disusun, lalu menu mulai di atas adegan yang hidup.

var _garis: ColorRect
var _teks: Label


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var d := ColorRect.new()
	d.color = Color(0.012, 0.017, 0.024)
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(d)
	if ResourceLoader.exists("res://assets/muat.jpg"):
		var g := TextureRect.new()
		g.texture = load("res://assets/muat.jpg")
		g.set_anchors_preset(Control.PRESET_FULL_RECT)
		g.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		g.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		g.modulate = Color(0.55, 0.57, 0.6)
		add_child(g)
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	v.grow_vertical = Control.GROW_DIRECTION_BEGIN
	v.offset_left = 92
	v.offset_bottom = -84
	v.add_theme_constant_override("separation", 8)
	add_child(v)
	for q in [["INTERSTELLIA", 60, Color.WHITE, "InterDisplay-SemiBold"], ["Copper Corn Station", 21, Antarmuka.AKSEN, "Inter-Medium"], ["Memuat stasiun", 15, Antarmuka.REDUP, "Inter-Regular"]]:
		var l := Label.new()
		l.text = Bahasa.t(q[0])
		l.add_theme_font_override("font", load("res://assets/huruf/%s.otf" % q[3]))
		l.add_theme_font_size_override("font_size", q[1])
		l.add_theme_color_override("font_color", q[2])
		v.add_child(l)
		_teks = l
	var lt := ColorRect.new()
	lt.color = Color(1, 1, 1, 0.14)
	lt.custom_minimum_size = Vector2(420, 3)
	v.add_child(lt)
	_garis = ColorRect.new()
	_garis.color = Antarmuka.AKSEN
	_garis.size = Vector2(6, 3)
	lt.add_child(_garis)
	await get_tree().process_frame
	await get_tree().process_frame
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	main.bertahap = true
	main.kemajuan.connect(func(k: float): _garis.size.x = 420.0 * k)
	main.selesai.connect(_sesudah.bind(main))
	get_tree().root.add_child(main)
	get_tree().current_scene = main


## Sekali sesudah pembaruan: bahan disusun untuk kartu grafis ini dulu, supaya permainan langsung lancar.
func _sesudah(main: Node) -> void:
	if PanasShader.perlu() and not ModeVR.hidup:
		_teks.text = Bahasa.t("Menyiapkan gambar untuk kartu grafismu, hanya sekali sesudah pembaruan")
		await PanasShader.jalankan(main, func(k: float): _garis.size.x = 420.0 * k)
	main.buka_menu()
	queue_free()
