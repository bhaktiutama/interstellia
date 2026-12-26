class_name ModeVR
extends Node
## Mode headset PC lewat OpenXR bawaan Godot (Quest dengan kabel atau Air Link, Rift, Index, dan headset OpenXR lain). Susunan tombol, menu, dan
## kenyamanannya mengikuti versi web (shared/vr.js). Hanya hidup bila game dijalankan dengan --xr-mode on (tombol "Main dengan headset VR"
## memulai ulang game dengan pilihan itu), jadi main di layar biasa tidak berubah sama sekali.
##
## Kamera game tetap berjalan seperti biasa di viewport utama tanpa menggambar 3D; dua mata digambar di viewport sendiri dari rig yang
## mengikuti kamera itu. Layar 2D (HUD dan semua halaman menu) digambar ke satu panel melayang yang diklik dengan sinar tangan kanan.

const LAPIS_VR := 1 << 18                                  # benda yang hanya terlihat di headset
const LAPIS_TANGAN := 1 << 17                              # sarung tangan: kena cahaya garis, tidak masuk cermin
const TOMBOL := ["ax_button", "by_button", "menu_button", "primary_click"]
const PANEL := Vector2(1.76, 0.99)
const VINYET := [0.0, 0.55, 1.0]

static var satu: ModeVR
static var hidup := false
static var tiruan := {}                                    # uji otomatis: masukan pengganti pengontrol

var main
var antar: XRInterface
var vp: SubViewport
var asal: XROrigin3D
var kepala: XRCamera3D
var kiri: XRController3D
var kanan: XRController3D
var bidik: XRController3D
var panel: SubViewport
var yaw0 := 0.0                                            # pusatkan ulang: yaw dan letak kepala saat kalibrasi
var p0 := Vector3.ZERO
var terkalibrasi := false
var tajam := 1.0                                           # skala gambar otomatis
var titik := Vector2(-1, -1)                               # letak sinar di panel (piksel), -1 = di luar
var _sarung: Array = []
var _sinar: MeshInstance3D
var _bulat: MeshInstance3D
var _lembar: MeshInstance3D
var _tirai: ShaderMaterial
var _putar := 0.0                                          # belok tambahan di kendaraan dan kamera luar
var _patah := false
var _tekan := {}
var _lama := {}
var _dulu := Transform3D.IDENTITY
var _halaman := ""
var _kedip := 0.0
var _vig := 0.0
var _t := 0.0
var _n := 0
var _lambat := 0.0
var _hud_arah := 0.0
var _klik := false
var _pasif: Label


## Apakah game dijalankan untuk headset, dan apakah headsetnya siap.
static func diminta() -> bool:
	var a := OS.get_cmdline_args()
	var i := a.find("--xr-mode")
	return i >= 0 and i + 1 < a.size() and a[i + 1] == "on"


static func siap() -> bool:
	var x := XRServer.find_interface("OpenXR")
	return x != null and x.is_initialized()


## Mulai ulang game dengan atau tanpa headset. Keadaan sudah disimpan pemanggilnya.
static func mulai_ulang(vr: bool, pohon: SceneTree) -> void:
	var a: PackedStringArray = []
	if not OS.has_feature("template"):
		a = ["--path", ProjectSettings.globalize_path("res://")]
	a.append_array(["--xr-mode", "on" if vr else "off"])
	OS.create_process(OS.get_executable_path(), a)
	pohon.quit()


func pasang(m) -> void:
	main = m
	antar = XRServer.find_interface("OpenXR")
	hidup = true
	satu = self
	process_priority = 200                                 # sesudah semua kamera game ditempatkan
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)      # irama gambar ditentukan headset, bukan monitor
	antar.set("render_target_size_multiplier", float(Setelan.isi["vr_resolusi"]))
	_irama()
	vp = SubViewport.new()
	vp.name = "Mata"
	vp.size = Vector2i(antar.get_render_target_size())
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	asal = XROrigin3D.new()
	vp.add_child(asal)
	asal.current = true
	kepala = XRCamera3D.new()
	asal.add_child(kepala)
	for q in [["left_hand", &"grip"], ["right_hand", &"grip"], ["right_hand", &"aim"]]:
		var c := XRController3D.new()
		c.tracker = q[0]
		c.pose = q[1]
		asal.add_child(c)
		_sarung.append(null)
		match _sarung.size():
			1: kiri = c
			2: kanan = c
			3: bidik = c
	_susun_tangan()
	_susun_panel()
	_susun_tirai()
	var akar: Viewport = main.get_viewport()
	akar.disable_3d = true
	akar.audio_listener_enable_3d = false
	vp.audio_listener_enable_3d = true                     # telinga ikut kepala
	kepala.make_current()
	vp.use_xr = true
	antar.connect("pose_recentered", pusatkan)
	antar.connect("session_stopping", func(): main.simpan())


## Langkah gerak seirama gambar headset (72, 80, 90, atau 120 kali per detik) supaya dunia tidak bergetar. Lajunya baru diketahui setelah
## sesi headset berjalan, jadi diperiksa lagi tiap kali kelancaran dihitung.
func _irama() -> void:
	var q = antar.get("display_refresh_rate")
	var hz := int(round(float(q))) if q != null else 0
	if hz >= 60 and hz != Engine.physics_ticks_per_second:
		Engine.physics_ticks_per_second = mini(hz, 144)


func _exit_tree() -> void:
	hidup = false
	satu = null


## Sarung tangan kerja, 0 kiri 1 kanan, titik nol di tengah genggaman (kerangka genggam OpenXR). Dipakai juga di setang motor.
static func sarung(sisi: int, rona := Vector3.ONE, kusam := 1.0) -> MeshInstance3D:
	var a: Node = load("res://assets/vr/Sarung.glb").instantiate()
	var q: MeshInstance3D = a.find_child(["SarungKiri", "SarungKanan"][sisi], true, false)
	var b := ShaderMaterial.new()
	b.shader = load("res://shaders/sarung.gdshader")
	b.set_shader_parameter("dasar", load("res://assets/vr/T_Sarung_Warna.png"))
	b.set_shader_parameter("lekuk", load("res://assets/vr/T_Sarung_Normal.png"))
	b.set_shader_parameter("orm", load("res://assets/vr/T_Sarung_Orm.png"))
	b.set_shader_parameter("rona", rona)
	b.set_shader_parameter("kusam", kusam)
	var n := MeshInstance3D.new()
	n.mesh = q.mesh
	n.material_override = b
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.free()
	return n


func _susun_tangan() -> void:
	if ResourceLoader.exists("res://assets/vr/Sarung.glb"):
		for i in 2:
			var n := sarung(i)
			n.layers = LAPIS_TANGAN
			[kiri, kanan][i].add_child(n)
			_sarung[i] = n
	var s := StandardMaterial3D.new()
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.albedo_color = Color(Antarmuka.AKSEN, 0.55)
	s.no_depth_test = true
	s.disable_fog = true
	s.render_priority = 121
	_sinar = _benda(BoxMesh.new(), s)
	(_sinar.mesh as BoxMesh).size = Vector3(0.003, 0.003, 1.0)
	_bulat = _benda(SphereMesh.new(), s)
	(_bulat.mesh as SphereMesh).radius = 0.007
	(_bulat.mesh as SphereMesh).height = 0.014


func _benda(m: Mesh, b: Material) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = b
	n.layers = LAPIS_VR
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visible = false
	asal.add_child(n)
	return n


## Semua layar 2D pindah ke viewport panel; masukannya tetap lewat viewport utama dengan ukuran yang sama.
func _susun_panel() -> void:
	panel = SubViewport.new()
	panel.name = "Panel"
	panel.transparent_bg = true
	panel.disable_3d = true
	panel.size = Vector2i(main.get_viewport().get_visible_rect().size)
	panel.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(panel)
	for l in [main.layar, main.ukur]:
		(l as CanvasLayer).custom_viewport = panel
	var b := StandardMaterial3D.new()
	b.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	b.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	b.blend_mode = BaseMaterial3D.BLEND_MODE_PREMULT_ALPHA
	b.albedo_texture = panel.get_texture()
	b.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	b.no_depth_test = true
	b.disable_fog = true
	b.render_priority = 120
	var q := QuadMesh.new()
	q.size = PANEL
	_lembar = _benda(q, b)
	_lembar.visible = true
	# layar monitor selama main di headset
	var cl := CanvasLayer.new()
	cl.layer = 90
	add_child(cl)
	var d := ColorRect.new()
	d.color = Color(0.012, 0.017, 0.024)
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(d)
	var t := TextureRect.new()
	t.texture = panel.get_texture()
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(t)
	_pasif = Label.new()
	_pasif.text = Bahasa.t("Sedang di headset. Lepas headset atau pilih Keluar dari VR di menu.")
	_pasif.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_pasif.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_pasif.offset_top = -48
	_pasif.add_theme_color_override("font_color", Antarmuka.REDUP)
	cl.add_child(_pasif)


func _susun_tirai() -> void:
	_tirai = ShaderMaterial.new()
	_tirai.shader = load("res://shaders/tirai_vr.gdshader")
	_tirai.render_priority = 127
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	var n := _benda(q, _tirai)
	n.extra_cull_margin = 16384.0
	n.visible = true


## Setelan gambar untuk dua mata (dipanggil Setelan.terapkan sesudah mutunya dipasang).
func terapkan() -> void:
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	vp.msaa_3d = Viewport.MSAA_4X if int(Setelan.isi["mutu"]) < 2 else (Viewport.MSAA_2X if int(Setelan.isi["mutu"]) < 4 else Viewport.MSAA_DISABLED)
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED                  # tepi dihaluskan MSAA; peredam layar membuat gambar dekat mata kabur
	vp.use_taa = false
	vp.vrs_mode = Viewport.VRS_XR                                             # kartu yang mendukung menggambar tepi pandangan lebih kasar
	tajam = 1.0
	_skala()
	var e: Environment = main.cahaya.env
	e.ssr_enabled = false
	e.ssil_enabled = false
	e.ssao_enabled = int(Setelan.isi["mutu"]) == 0
	e.volumetric_fog_enabled = false


func _skala() -> void:
	vp.scaling_3d_scale = clampf(minf([1.0, 1.0, 1.0, 0.9, 0.75][int(Setelan.isi["mutu"])], 1.0) * tajam, 0.4, 1.0)


# ---------- masukan ----------
func _baca() -> Dictionary:
	if not tiruan.is_empty():
		return tiruan
	var d := {"gerak": kiri.get_vector2("primary"), "lihat": kanan.get_vector2("primary"), "picu": kanan.get_float("trigger"), "picu_kiri": kiri.get_float("trigger"),
		"genggam": kanan.get_float("grip"), "genggam_kiri": kiri.get_float("grip"), "a": kanan.is_button_pressed("ax_button"), "b": kanan.is_button_pressed("by_button"),
		"x": kiri.is_button_pressed("ax_button"), "y": kiri.is_button_pressed("by_button"), "menu": kiri.is_button_pressed("menu_button"),
		"stik_kiri": kiri.is_button_pressed("primary_click"), "stik_kanan": kanan.is_button_pressed("primary_click")}
	return d


func _kunci(k: int, ya: bool) -> void:
	if _tekan.get(k, false) == ya:
		return
	_tekan[k] = ya
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = ya
	Input.parse_input_event(e)


func _baru(d: Dictionary, k: String) -> bool:             # baru ditekan bingkai ini
	return d[k] and not _lama.get(k, false)


func _lepas() -> void:
	for k in _tekan:
		_kunci(k, false)
	main.player.analog = Vector2.ZERO


static func _mati(v: Vector2) -> Vector2:
	var p := v.length()
	return Vector2.ZERO if p < 0.15 else v / p * minf((p - 0.15) / 0.80, 1.0)


func bebas() -> bool:                                      # jalan kaki: badan bisa diputar
	return main.player.kendaraan == null and not main.luar.aktif and not main.di_menu


func _masukan(dt: float) -> void:
	var d := _baca()
	var buka: bool = main.layar.layar != "" or main.di_menu
	var pl = main.player
	if _baru(d, "x") or _baru(d, "menu"):
		_lepas()
		if main.tur.aktif:
			main.tur.tombol(KEY_ESCAPE)
		elif not main.di_menu:
			main.layar.buka("" if buka else ("vr" if d["x"] else "jeda"))
	if _baru(d, "y"):
		pusatkan()
	_arahkan(d, buka)
	if buka:
		_lama = d.duplicate()
		return
	var g := _mati(d["gerak"])
	var l: Vector2 = d["lihat"]
	var terbang: bool = main.pelabuhan.mode == "terbang"
	var darat: bool = pl.kendaraan is Motor                 # mobil turunan motor
	if not terbang and not main.pelabuhan.pad.is_empty():
		main.pelabuhan.pad = {}
	pl.analog = Vector2.ZERO
	if darat:
		var gas: float = d["picu"] - d["picu_kiri"]
		pl.kendaraan.gas_uji = gas if absf(gas) > 0.05 else 0.0
		pl.kendaraan.belok_uji = g.x * absf(g.x)
	elif terbang:
		var gs: bool = d["genggam_kiri"] > 0.5                  # genggam kiri ditahan: stik kiri menggeser badan wahana, untuk merapat
		var lm := _mati(l)
		main.pelabuhan.pad = {"f": 0.0 if gs else g.y, "roll": 0.0 if gs else g.x * absf(g.x), "sx": g.x if gs else 0.0, "sy": g.y if gs else 0.0,
			"kx": lm.x * absf(lm.x), "ky": -lm.y * absf(lm.y) * (-1.0 if Setelan.isi["balik_terbang"] else 1.0), "boost": 1.0 if d["genggam"] > 0.5 else 0.0}
	elif pl.kendaraan == null and not main.luar.aktif:
		pl.analog = Vector2(g.x, -g.y) * (1.0 if d["genggam"] > 0.5 else 0.38)      # 1,9 m/s jalan, 5 m/s lari
	_kunci(KEY_E, d["picu"] > 0.5 and not darat and not terbang or darat and d["genggam"] > 0.7)
	_kunci(KEY_SPACE, d["a"])
	_kunci(KEY_V, d["b"])
	_kunci(KEY_C, d["picu_kiri"] > 0.5 and not darat and not terbang)
	_kunci(KEY_B, d["genggam_kiri"] > 0.5 and bebas())
	_kunci(KEY_G, d["picu"] > 0.5 if terbang else d["stik_kiri"])      # terbang: E = geleng, jadi sandar otomatis di G
	_kunci(KEY_M, d["stik_kanan"])
	# belok
	if not terbang:
		var st := int(Setelan.isi["vr_belok"])
		var a := 0.0
		if st == 0:
			a = -l.x * absf(l.x) * deg_to_rad(100.0) * dt if absf(l.x) > 0.2 else 0.0
		elif absf(l.x) > 0.6 and not _patah:
			a = -signf(l.x) * deg_to_rad(st)
			_patah = true
			_kedip = 0.10
		elif absf(l.x) < 0.35:
			_patah = false
		if a != 0.0:
			if bebas():
				pl.arah += a
			else:
				_putar += a
	_lama = d.duplicate()


## Sinar tangan kanan: ke panel bila menu terbuka, kalau tidak menjadi arah sasaran tombol aksi.
func _arahkan(d: Dictionary, buka: bool) -> void:
	var terlacak := bidik.get_has_tracking_data() or d.has("sinar")
	var s: Transform3D = d["sinar"] if d.has("sinar") else (bidik.global_transform if terlacak else kepala.global_transform)
	_sinar.visible = buka and terlacak
	_bulat.visible = buka
	var pl = main.player
	if pl.kendaraan == null and not main.di_menu:
		pl.ray.global_transform = s if terlacak else kepala.global_transform
	if not buka:
		titik = Vector2(-1, -1)
		return
	var pt := _lembar.global_transform
	var o := s.origin
	var a := -s.basis.z.normalized()
	var ukur := Vector2(panel.size)
	var kena := false
	var nn := pt.basis.z.normalized()
	var sudut := a.dot(nn)
	var j := 1.6
	if absf(sudut) > 0.05:
		var t := (pt.origin - o).dot(nn) / sudut
		var q := pt.affine_inverse() * (o + a * t)
		if t > 0.0:
			j = t
			var uv := Vector2(q.x / PANEL.x + 0.5, 0.5 - q.y / PANEL.y)
			if uv.x >= 0.0 and uv.x <= 1.0 and uv.y >= 0.0 and uv.y <= 1.0:
				kena = true
				_gerak_tikus(uv * ukur)
	_bulat.visible = kena
	_bulat.global_position = o + a * j
	_sinar.global_transform = Transform3D(s.basis.orthonormalized() * Basis.from_scale(Vector3(1, 1, j)), o + a * j * 0.5)
	var klik: bool = d["picu"] > 0.5
	if klik != _klik:
		_klik = klik
		if kena or not klik:
			_tombol_tikus(MOUSE_BUTTON_LEFT, klik)
			if klik:
				getar(0.25, 0.03, true)
	var g: float = d["lihat"].y
	if kena and absf(g) > 0.5 and Engine.get_process_frames() % 6 == 0:       # stik kanan menggulir halaman panjang
		for ya in [true, false]:
			_tombol_tikus(MOUSE_BUTTON_WHEEL_UP if g > 0.0 else MOUSE_BUTTON_WHEEL_DOWN, ya)


func _gerak_tikus(p: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = p
	e.global_position = p
	e.relative = p - titik if titik.x >= 0.0 else Vector2.ZERO
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if _klik else 0
	titik = p
	main.get_viewport().push_input(e, true)


func _tombol_tikus(b: int, ya: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = b
	e.pressed = ya
	e.position = titik
	e.global_position = titik
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if ya and b == MOUSE_BUTTON_LEFT else 0
	main.get_viewport().push_input(e, true)


func getar(kuat: float, lama: float, hanya_kanan := false) -> void:
	for c in ([kanan] if hanya_kanan else [kiri, kanan]):
		c.trigger_haptic_pulse("haptic", 0.0, clampf(kuat, 0.0, 1.0), lama, 0.0)


# ---------- rig ----------
func pose_kepala() -> Transform3D:
	return tiruan["kepala"] if tiruan.has("kepala") else kepala.transform


## Yaw dan letak kepala sekarang menjadi depan; tinggi mata disamakan dengan tinggi mata di game (Y).
func pusatkan() -> void:
	var k := pose_kepala()
	yaw0 = atan2(k.basis.z.x, k.basis.z.z)
	p0 = k.origin
	_putar = 0.0
	_halaman = "?"
	if terkalibrasi:
		_kedip = 0.12
	terkalibrasi = true


## Arah kepala terhadap badan (rad), dipakai bila "arah jalan" = kepala.
func arah_kepala() -> float:
	var z := pose_kepala().basis.z
	return wrapf(atan2(z.x, z.z) - yaw0, -PI, PI)


## Kerangka rig dari kamera game: di dalam stasiun atas = ke sumbu silinder; di mobil dan kapal ikut kabinnya; tanpa anggukan pandangan.
func _rig(kam: Camera3D) -> Transform3D:
	var t := kam.global_transform
	var pl = main.player
	var maju := -t.basis.z
	var up := t.basis.y
	if not (main.luar.aktif or main.pelabuhan.mode == "terbang" or pl.kendaraan is Mobil):
		up = Stasiun.atas(t.origin)
	if absf(maju.normalized().dot(up.normalized())) > 0.98:
		maju = t.basis.y
	return Transform3D(Basis.looking_at(maju - up * maju.dot(up), up), t.origin)


func _process(dt: float) -> void:
	if main == null or not main.siap:
		return
	var akar: Window = main.get_window()
	var hal: String = "mulai" if main.di_menu else main.layar.layar
	var besar := float({"": 1.55, "vr": 1.5, "tujuan": 1.5, "youtube": 1.5, "jeda": 1.3, "mulai": 1.3}.get(hal, 1.0))      # tulisan lebih besar supaya terbaca lewat lensa; halaman yang penuh tetap
	if not is_equal_approx(akar.content_scale_factor, besar):
		akar.content_scale_factor = besar
	var uk := Vector2i(akar.get_visible_rect().size)
	if panel.size != uk:
		panel.size = uk
	if not terkalibrasi and (tiruan.has("kepala") or kepala.transform.origin.length() > 0.01 or _t > 1.0):
		pusatkan()
	_t += dt
	_masukan(dt)
	var pl = main.player
	pl.arah_jalan = arah_kepala() if int(Setelan.isi["vr_jalan"]) == 1 else 0.0
	pl._pitch = 0.0
	if pl.kendaraan is Motor:
		pl.kendaraan.toleh = 0.0
		pl.kendaraan.lihat = 0.0
	var kam := akar.get_camera_3d()
	if kam == null:
		return
	kepala.near = kam.near
	kepala.far = kam.far
	kepala.cull_mask = LAPIS_VR if tiruan.has("kosong") else kam.cull_mask | LAPIS_VR
	var r := _rig(kam)
	if r.origin.distance_to(_dulu.origin) > maxf(8.0, 400.0 * dt) and not main.luar.aktif:
		_kedip = 0.25                                       # pindah tempat: gelap sekejap
		if bebas():
			_putar = 0.0
		_halaman = "?"
	_dulu = r
	var k := Transform3D(Basis(Vector3.UP, yaw0), p0 - Vector3(0, float(Setelan.isi["vr_tinggi"]), 0))
	asal.global_transform = r * Transform3D(Basis(Vector3.UP, _putar), Vector3.ZERO) * k.affine_inverse()
	if tiruan.has("kepala"):
		kepala.transform = tiruan["kepala"]
	for i in 2:
		if _sarung[i]:
			_sarung[i].visible = ([kiri, kanan][i].get_has_tracking_data() or tiruan.has("tangan")) and not (pl.kendaraan is Motor)
			if tiruan.has("tangan"):
				_sarung[i].global_transform = asal.global_transform * (tiruan["tangan"][i] as Transform3D)
	_atur_panel(dt)
	_atur_tirai(dt)
	_pantau(dt)


## HUD melayang mengikuti arah kepala dengan lembut; halaman menu diam di tempat ia dibuka.
func _atur_panel(dt: float) -> void:
	var nama: String = "mulai" if main.di_menu else main.layar.layar
	var h := pose_kepala()
	var a := atan2(h.basis.z.x, h.basis.z.z)
	if nama != _halaman or nama == "":
		if nama != _halaman:
			_hud_arah = a
		_halaman = nama
		_hud_arah = lerp_angle(_hud_arah, a, 1.0 - exp(-dt / 0.35)) if nama == "" else _hud_arah
		var b := Basis(Vector3.UP, _hud_arah)
		var jarak := 1.35 if nama != "" else 1.7
		_lembar.transform = Transform3D(b, h.origin + b * Vector3(0, -0.06 if nama != "" else -0.12, -jarak))
	(_lembar.material_override as StandardMaterial3D).albedo_color = Color.WHITE if nama != "" else Color(0.9, 0.9, 0.9, 0.9)


func _atur_tirai(dt: float) -> void:
	var pl = main.player
	var v := 0.0
	if pl.kendaraan is Motor:
		v = absf(pl.kendaraan.v) * 0.15
	elif pl.kendaraan == null and not main.di_menu and not main.luar.aktif:
		v = pl.velocity.length()
	var mau: float = smoothstep(0.6, 4.0, v) * VINYET[clampi(int(Setelan.isi["vr_vinyet"]), 0, 2)]
	_vig += (mau - _vig) * (1.0 - exp(-dt / 0.18))
	_kedip = maxf(_kedip - dt, 0.0)
	var g := clampf(_kedip / 0.08, 0.0, 1.0)
	for q in [main.pelabuhan._gelap, main.rumah._layar_tidur]:      # gelap saat masuk kapal dan saat tidur
		if q and q.visible:
			g = maxf(g, q.color.a)
	_tirai.set_shader_parameter("kuat", _vig)
	_tirai.set_shader_parameter("gelap", g)


## Ketajaman otomatis: turun bila di bawah 40 gambar per detik (di bawah setengah laju headset), naik lagi bila longgar; pilihan "penuh" hanya
## turun bila di bawah 25. Sama dengan versi web.
func _pantau(dt: float) -> void:
	_n += 1
	_lambat += dt
	if _lambat < 1.5:
		return
	var fps := _n / _lambat
	_irama()
	_n = 0
	_lambat = 0.0
	if DisplayServer.get_name() == "headless" or not tiruan.is_empty():
		return
	var s := tajam
	if fps < (40.0 if Setelan.isi["vr_tajam"] == "otomatis" else 25.0):
		tajam = maxf(tajam - 0.1, 0.5)
		if tajam != s:
			main._say(Bahasa.t("FPS rendah: ketajaman diturunkan ke %d%%") % int(round(tajam * 100.0)))
	elif fps > 66.0 and Setelan.isi["vr_tajam"] == "otomatis":
		tajam = minf(tajam + 0.05, 1.0)
	if tajam != s:
		_skala()
