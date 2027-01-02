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
var _hasil: SubViewport                                   # gambar awan: kiri sisi dekat, kanan sisi seberang
var _bv: ShaderMaterial
var _tempel: ShaderMaterial
var _ujung: MeshInstance3D
var _puf := PackedFloat32Array()                          # u, v, rx, ry, lebat, tinggi dasar tiap gumpalan
var _sejak := 0.0
var skala := 0.5                                          # ukuran gambar awan terhadap layar (setelan)
var _baur: Array = []                                      # [[dua kanvas bergantian], bahan pembaur] untuk peta bayangan (R bayangan, G tutupan) dan peta bentuk (R lebat, G lebat x tinggi dasar)
var _giliran := 0
var pemain := Vector2(0.0, 2000.0)                         # letak pemain (s, za), diisi main tiap bingkai
var peta_lebat: Texture2D                                  # peta bentuk awan yang sudah dibaurkan: R = lebat awan yang tampak
var _hujan: Dictionary                                     # gugus awan hujan di atas pemain saat cuaca mendung dipilih
var _mode_lalu := ""
var _lama_dt := 1.0                                       # jarak waktu antara dua peta terakhir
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
	_hujan = {"th": 0.0, "za": 2000.0, "h": 285.0, "vs": 0.0, "isi": [], "w": 0.0, "hidup": false}
	for i in range(22):                                       # lonjong 620 x 760 m, gumpalannya merata (sudut emas)
		var a := i * 2.39996
		var d := sqrt((i + 0.5) / 22.0)
		_hujan["isi"].append({"ds": cos(a) * d * 165.0, "dz": sin(a) * d * 200.0, "dh": 14.0 * sin(i * 1.7), "uk": 125.0 + 22.0 * sin(i * 2.3), "ph": i * 0.9})
	_susun_volume()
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
	RenderingServer.global_shader_parameter_set("st_awan", _baurkan(false, _gambar_peta))
	peta_lebat = _baurkan(true, _gambar_bentuk)
	_bv.set_shader_parameter("peta", peta_lebat)
	hitung(0.0)
	_perbarui_peta(true)
	_alir()


## Tutupan awan menuju sasaran cuaca lebih cepat (tur dan halaman Langit).
func percepat(w: float) -> void:
	var t: float = SASARAN[keadaan if mode == "auto" else mode]
	tutup += clampf(t - tutup, -w / 120.0, w / 120.0)


## Majukan cuaca `dt` detik nyata; `laju` = jam stasiun per detik nyata (waktu dipercepat, cuaca ikut dipercepat, paling banyak 20 kali).
func perbarui(dt: float, laju: float) -> void:
	var k := clampf(laju * 60.0, 1.0, 20.0)
	_dt += dt * k
	if _dt >= _lama_dt:                                       # selang tampil = jarak dua peta, sisanya dibawa: awan tidak pernah menunggu atau melompat
		_dt = minf(_dt - _lama_dt, 1.0)
		_lama_dt = maxf(1.0, dt * k * 3.0)
		hitung(_lama_dt)
		_perbarui_peta()
	_sejak = _dt
	_alir()


## Awan hanya dihitung sekali sedetik; dulu petanya juga baru berganti saat itu, sehingga awan dan bayangannya melompat 2 m tiap detik. Sekarang dua peta
## terakhir digeser searah hanyut dan dibaurkan tiap bingkai, dan gerigi awannya ikut mengalir dengan jam yang sama.
func _alir() -> void:
	var b := clampf(_sejak / maxf(_lama_dt, 0.01), 0.0, 1.0)
	for q in _baur:
		var m: ShaderMaterial = q[1]
		m.set_shader_parameter("campur", b)
		m.set_shader_parameter("maju", Vector2(1.8 * _sejak, 1.8 * (_sejak - _lama_dt)) / Stasiun.L)
	_bv.set_shader_parameter("waktu", fposmod(_T - _lama_dt + _sejak, 14000.0))


func _kanvas(hdr: bool) -> SubViewport:
	var v := SubViewport.new()
	v.size = PETA
	v.disable_3d = true
	v.use_hdr_2d = hdr
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	v.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS
	add_child(v)
	return v


## Dua kanvas dilukis bergantian (satu tiap peta baru); keduanya dibaurkan ke satu gambar yang dibaca semua shader.
func _baurkan(hdr: bool, gambar: Callable) -> Texture2D:
	var k := []
	for i in range(2):
		var v := _kanvas(hdr)
		var l := Node2D.new()
		var cm := CanvasItemMaterial.new()
		cm.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		l.material = cm
		l.draw.connect(gambar.bind(l))
		v.add_child(l)
		k.append([v, l])
	var hasil := _kanvas(hdr)
	hasil.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var r := ColorRect.new()
	r.size = PETA
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/awan_baur.gdshader")
	r.material = m
	hasil.add_child(r)
	_baur.append([k, m])
	return hasil.get_texture()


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
	if mode != _mode_lalu:
		if mode == "mendung":
			awan_hujan(pemain)
		_mode_lalu = mode
	for g in gugus + ([_hujan] if _hujan["hidup"] else []):
		g["za"] += (1.8 + 0.6 * sin(g["th"] * 3.0 + _T * 0.002)) * w
		g["th"] += (g["vs"] + 0.5 * sin(g["za"] / 1200.0 + _T * 0.001)) / (Stasiun.R - g["h"]) * w
		if g["za"] > 7800.0:
			g["za"] -= 7500.0
		if g.has("hidup"):
			g["w"] = _ss(0.60, 0.88, tutup)
			g["hidup"] = tutup > 0.60 or mode == "mendung"
		else:
			var r: float = 0.65 * g["rank"] + 0.35 * (0.5 + 0.5 * sin(_T * g["rate"] + g["ph"]))
			g["w"] = _ss(r - 0.1, r + 0.1, tutup)
		g["w"] *= _ss(300.0, 700.0, g["za"]) * (1.0 - _ss(7400.0, 7800.0, g["za"]))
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


## semua = kedua peta sekaligus, jadi langsung tampak tanpa peralihan (awal permainan, lompat waktu, dan foto).
func _perbarui_peta(semua := false) -> void:
	_giliran = 1 - _giliran
	for q in _baur:
		for i in range(2):
			if semua or i == _giliran:
				(q[0][i][1] as Node2D).queue_redraw()
				(q[0][i][0] as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE
		q[1].set_shader_parameter("baru", (q[0][_giliran][0] as SubViewport).get_texture())
		q[1].set_shader_parameter("lama", (q[0][1 - _giliran][0] as SubViewport).get_texture())
	if semua:
		_dt = _lama_dt * 0.999
		_sejak = _dt


func _susun_volume() -> void:
	_bv = ShaderMaterial.new()
	_bv.shader = load("res://shaders/awan_volume.gdshader")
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


func _gambar_bentuk(l: Node2D) -> void:
	for i in range(0, _puf.size(), 6):
		var a := _puf[i + 4] * 0.85
		var c := Color(a, a * _puf[i + 5], 0.0)
		var rx := _puf[i + 2]
		var ry := _puf[i + 3]
		for dx in ([0, PETA.x] if _puf[i] - rx < 0.0 else [0, -PETA.x] if _puf[i] + rx > PETA.x else [0]):
			l.draw_texture_rect(_gumpal, Rect2(_puf[i] - rx + dx, _puf[i + 1] - ry, rx * 2.0, ry * 2.0), false, c)


func _gambar_peta(l: Node2D) -> void:
	for i in range(_isi.size()):
		var q := _isi[i]
		var c := Color(_al[i] * 90.0 / 255.0, _al[i], 0.0)          # merah: bayangan (rumus web); hijau: tutupan untuk pantulan
		for dx in ([0, PETA.x] if q.x - q.z < 0.0 else [0, -PETA.x] if q.x + q.z > PETA.x else [0]):
			l.draw_texture_rect(_cakram, Rect2(q.x - q.z + dx, q.y - q.w, q.z * 2.0, q.w * 2.0), false, c)


## Cuaca mendung baru dipilih: satu gugus awan hujan tumbuh di atas pemain, sedikit di hulu angin, lalu ikut hanyut seperti awan lain. Hujan hanya turun di
## bawah awan, jadi tanpa ini pemain yang berdiri di celah awan memilih mendung tetapi tetap kering.
func awan_hujan(k: Vector2) -> void:
	_hujan["th"] = k.x / Stasiun.R
	_hujan["za"] = clampf(k.y - 130.0, 760.0, 7200.0)
	_hujan["hidup"] = true


## Lebat awan yang tampak di atas (s, za), rumus sama dengan peta bentuk.
func lebat(s: float, za: float) -> float:
	var x := fposmod(s, Stasiun.KEL) / Stasiun.KEL * PETA.x
	var y := (1.0 - (za - 1.8 * (_sejak - _lama_dt)) / Stasiun.L) * PETA.y
	var v := 0.0
	for i in range(0, _puf.size(), 6):
		var dy := (y - _puf[i + 1]) / _puf[i + 3]
		if dy * dy >= 1.0:
			continue
		var dx := x - _puf[i]
		dx = (dx - PETA.x * roundf(dx / PETA.x)) / _puf[i + 2]
		var d := dx * dx + dy * dy
		if d < 1.0:
			v += _puf[i + 4] * 0.85 * pow(1.0 - d, 1.5)
	return v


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
