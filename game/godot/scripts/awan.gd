class_name Awan
extends Node3D
## Awan dan cuaca: gugus, hanyut, dan mesin cuaca memakai angka acak dan rumus versi web (docs/app/inventaris/copper3.md 2.11), jadi letak awannya sama.
## Gambarnya volume sungguhan: tiap piksel menelusuri lapisan awan (shaders/awan_volume.gdshader, setengah ukuran layar), lalu ditempel ke layar menurut
## jarak benda (awan_tempel.gdshader). Peta tutupan awan dipakai untuk bayangan di tanah, pantulan, dan hujan.

const MODE := [["auto", "Otomatis"], ["cerah", "Cerah"], ["berawan", "Berawan"], ["mendung", "Mendung"]]
const SASARAN := {"cerah": 0.14, "berawan": 0.5, "mendung": 0.93}
const PETA := Vector2i(512, 1024)
static var rendah: Array[Material] = []                   # benda tembus pandang di bawah awan (hologram, uap, hujan): digambar sesudah awan, kecuali bila kamera di atas awan
static var _di_atas := false
const LAPIS := 1 << 16                                    # gambar awan yang ditempel ke layar: tidak masuk cermin dan spion

var mode := "auto"
var keadaan := "berawan"
var tutup := 0.5
var pekat := 0.0                                          # 0 berawan biasa, 1 mendung penuh (ov di web)
var gugus: Array = []
var jumlah := 0
var _tunggu := 300.0
var _T := 0.0
var _bentuk: SubViewport                                  # peta bentuk awan: R lebat, G lebat x tinggi dasar
var _lukis_b: Node2D
var _hasil: SubViewport                                   # gambar awan: kiri sisi dekat, kanan sisi seberang
var _bv: ShaderMaterial
var _tempel: ShaderMaterial
var _ujung: MeshInstance3D
var _puf := PackedFloat32Array()                          # u, v, rx, ry, lebat, tinggi dasar tiap gumpalan
var _sejak := 0.0
var skala := 0.5                                          # ukuran gambar awan terhadap layar (setelan)
var _layar: SubViewport
var _lukis: Node2D
var _cakram: Texture2D
var _gumpal: Texture2D
var main_vr = null                                        # mode_vr.gd bila game dijalankan untuk headset
var _dt := 0.0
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
	_susun_volume()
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
	var im := Image.create_empty(64, 64, false, Image.FORMAT_RGBAF)           # gumpalan bentuk: puncak bulat, tepi landai
	for y in range(64):
		for x in range(64):
			var d := Vector2(x - 31.5, y - 31.5).length() / 31.5
			var v := pow(maxf(0.0, 1.0 - d * d), 1.5)
			im.set_pixel(x, y, Color(v, v, v, 1.0))
	_gumpal = ImageTexture.create_from_image(im)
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
	_sejak += dt * k
	if _dt < 1.0:
		return
	hitung(_dt)
	_dt = 0.0
	_perbarui_peta()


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
	_isi.clear()
	_al.clear()
	_puf.clear()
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
			var hh: float = g["h"] + p["dh"]
			_isi.append(Vector4(fposmod(th / TAU, 1.0) * PETA.x, (1.0 - za / Stasiun.L) * PETA.y, 0.35 * uk / Stasiun.KEL * PETA.x, 0.35 * uk * (1.0 + hh / 300.0) / Stasiun.L * PETA.y))
			_al.append(minf(1.0, g["w"] * a))
			_puf.append_array([fposmod(th / TAU, 1.0) * PETA.x, (1.0 - za / Stasiun.L) * PETA.y, 0.78 * uk / Stasiun.KEL * PETA.x, 0.78 * uk / Stasiun.L * PETA.y, minf(1.0, g["w"] * a), clampf((hh - 240.0) / 200.0, 0.0, 1.0)])
	_bv.set_shader_parameter("mendung", pekat)
	_bv.set_shader_parameter("waktu", fposmod(_T, 14000.0))


func _perbarui_peta() -> void:
	_lukis.queue_redraw()
	_layar.render_target_update_mode = SubViewport.UPDATE_ONCE
	_lukis_b.queue_redraw()
	_bentuk.render_target_update_mode = SubViewport.UPDATE_ONCE
	_sejak = 0.0


func _susun_volume() -> void:
	_bentuk = SubViewport.new()
	_bentuk.size = PETA
	_bentuk.disable_3d = true
	_bentuk.use_hdr_2d = true
	_bentuk.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_bentuk.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS
	add_child(_bentuk)
	_lukis_b = Node2D.new()
	var cm := CanvasItemMaterial.new()
	cm.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_lukis_b.material = cm
	_bentuk.add_child(_lukis_b)
	_lukis_b.draw.connect(_gambar_bentuk)
	_bv = ShaderMaterial.new()
	_bv.shader = load("res://shaders/awan_volume.gdshader")
	_bv.set_shader_parameter("peta", _bentuk.get_texture())
	_bv.set_shader_parameter("derau3", _derau3())
	_hasil = SubViewport.new()
	_hasil.disable_3d = true
	_hasil.use_hdr_2d = true
	_hasil.transparent_bg = true
	_hasil.size = Vector2i(1280, 400)
	_hasil.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_hasil)
	var kr := ColorRect.new()
	kr.set_anchors_preset(Control.PRESET_FULL_RECT)
	kr.material = _bv
	_hasil.add_child(kr)
	_tempel = ShaderMaterial.new()
	_tempel.shader = load("res://shaders/awan_tempel.gdshader")
	_tempel.render_priority = 5
	_tempel.set_shader_parameter("awan", _hasil.get_texture())
	_ujung = MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2.ONE
	_ujung.mesh = qm
	_ujung.material_override = _tempel
	_ujung.extra_cull_margin = 16384.0
	_ujung.layers = LAPIS
	_ujung.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ujung)
	RenderingServer.frame_pre_draw.connect(_ikut_kamera)


## Letak dan arah pandang gambar awan disamakan dengan kamera tepat sebelum bingkai digambar.
func _ikut_kamera() -> void:
	var k := get_viewport().get_camera_3d()
	if k == null:
		return
	var ukur := get_viewport().get_visible_rect().size
	var t := k.global_transform
	var b := Vector2.ONE
	if ModeVR.siap() and main_vr:                         # dua mata memakai satu gambar: awan terdekat 215 m, bedanya tidak terlihat
		t = main_vr.kepala.global_transform
		b = Vector2(1.45, 1.35)
		ukur = Vector2(1500, 1400)
	else:
		var tg := tan(deg_to_rad(k.fov) * 0.5)
		b = Vector2(tg * ukur.x / ukur.y, tg) if k.keep_aspect == Camera3D.KEEP_HEIGHT else Vector2(tg, tg * ukur.y / ukur.x)
		b *= 1.03
	var u := Vector2i(maxi(int(ukur.x * skala), 160), maxi(int(ukur.y * skala), 90))
	if _hasil.size != Vector2i(u.x * 2, u.y):
		_hasil.size = Vector2i(u.x * 2, u.y)
		_tempel.set_shader_parameter("ukuran", Vector2(u))
	for m: ShaderMaterial in [_bv, _tempel]:
		m.set_shader_parameter("arah", t.basis.orthonormalized())
		m.set_shader_parameter("bidang", b)
	_bv.set_shader_parameter("mata", t.origin)
	_bv.set_shader_parameter("geser", 1.8 * _sejak)
	var tinggi := Stasiun.R - Vector2(t.origin.x, t.origin.y).length()
	if (tinggi > 200.0) != _di_atas:
		_di_atas = tinggi > 200.0
		for m in rendah:
			m.render_priority = 0 if _di_atas else 6


## Daftarkan bahan tembus pandang yang selalu lebih rendah daripada awan. Awan ditempel ke layar tanpa menulis kedalaman, jadi urutannya ditentukan di sini.
static func bawah_awan(m: Material) -> void:
	rendah.append(m)
	m.render_priority = 0 if _di_atas else 6


func _derau3() -> ImageTexture3D:
	var d := FileAccess.get_file_as_bytes("res://data/awan_derau.bin")
	var im: Array[Image] = []
	var n := 96
	var o := 0
	while n >= 1:
		for i in range(n):
			im.append(Image.create_from_data(n, n, false, Image.FORMAT_RG8, d.slice(o, o + n * n * 2)))
			o += n * n * 2
		n /= 2
	var t := ImageTexture3D.new()
	t.create(Image.FORMAT_RG8, 96, 96, 96, true, im)
	return t


## Mutu gambar awan: ukuran terhadap layar, panjang langkah, dan jumlah langkah terbanyak (setelan.gd).
func atur(mutu: int) -> void:
	skala = [0.75, 0.55, 0.5, 0.42, 0.34][mutu]
	_bv.set_shader_parameter("langkah", [0.024, 0.030, 0.036, 0.046, 0.06][mutu])
	_bv.set_shader_parameter("batas", [190, 150, 120, 92, 70][mutu])


func _gambar_bentuk() -> void:
	for i in range(0, _puf.size(), 6):
		var a := _puf[i + 4] * 0.85
		var c := Color(a, a * _puf[i + 5], 0.0)
		var rx := _puf[i + 2]
		var ry := _puf[i + 3]
		for dx in ([0, PETA.x] if _puf[i] - rx < 0.0 else [0, -PETA.x] if _puf[i] + rx > PETA.x else [0]):
			_lukis_b.draw_texture_rect(_gumpal, Rect2(_puf[i] - rx + dx, _puf[i + 1] - ry, rx * 2.0, ry * 2.0), false, c)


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


## Nama cuaca untuk layar, dalam bahasa yang dipilih: "Otomatis (berawan)" atau "Automatic (cloudy)".
func teks_layar() -> String:
	var k := Bahasa.t(keadaan.capitalize())
	return "%s (%s)" % [Bahasa.t("Otomatis"), k.to_lower()] if mode == "auto" else k


func teks() -> String:
	var nama := func(k: String) -> String:
		for x in MODE:
			if x[0] == k:
				return x[1]
		return ""
	return "Otomatis (%s)" % nama.call(keadaan) if mode == "auto" else nama.call(mode)
