class_name Setelan
## Pilihan pemain: kualitas gambar, suara, bahasa, gerak kepala, tampilan layar. Disimpan di user://setelan.json.

const BERKAS := "user://setelan.json"
const MUTU := ["Ultra", "Tinggi", "Sedang", "Rendah", "Hemat"]
## Skala gambar, ukuran bayangan, SSAO, cahaya mekar, MSAA, kepadatan mobil, jarak rumput dan pohon (pengali).
const PRESET := [[1.0, 4096, true, true, 2, 1.0, 1.0], [1.0, 4096, true, true, 1, 1.0, 1.0], [0.85, 2048, true, true, 0, 0.6, 0.85], [0.75, 2048, false, true, 0, 0.35, 0.7], [0.6, 1024, false, false, 0, 0.25, 0.55]]

static var isi := {"youtube": "", "mutu": 1, "otomatis": true, "skala_dinamis": true, "suara": 0.9, "musik": 0.5, "bahasa": "id", "kepala": 1.0, "tikus": 1.0, "hud": true, "pejalan": 1.0, "burung": true, "daun": "campur", "rona": "auto", "taa": false, "layar_penuh": false,
	"mutu_vr": 3, "vr_belok": 30, "vr_vinyet": 1, "vr_resolusi": 1.0, "vr_tajam": "otomatis", "vr_tinggi": 0.0, "vr_jalan": 0}
static var skala := 1.0                                   # skala dinamis saat ini
static var _t_turun := 0.0
static var _t_jendela := 0.0
static var _n := 0
static var _jeda := 0.0
static var _mutu_layar := 1                               # mutu untuk layar biasa, disimpan selama main di headset


static var _atap := 1.0
static var _t_atap := 0.0
static var _lancar := 0


static var uji := false                               # adegan uji dan foto: berkas setelan pemain tidak dibaca dan tidak ditulis


static func muat() -> void:
	if uji:
		return
	if FileAccess.file_exists(BERKAS):
		var d = JSON.parse_string(FileAccess.get_file_as_string(BERKAS))
		if d is Dictionary:
			for k in d:
				if isi.has(k):
					isi[k] = d[k]
	isi["mutu"] = clampi(int(isi["mutu"]), 0, 4)
	if ModeVR.siap():                                    # headset punya mutu sendiri yang lebih ringan
		_mutu_layar = isi["mutu"]
		isi["mutu"] = clampi(int(isi["mutu_vr"]), 0, 4)


static func simpan() -> void:
	if uji:
		return
	var f := FileAccess.open(BERKAS, FileAccess.WRITE)
	if f:
		var d := isi.duplicate()
		if ModeVR.siap():
			d["mutu_vr"] = isi["mutu"]
			d["mutu"] = _mutu_layar
		f.store_string(JSON.stringify(d, "\t"))


static func baris() -> Array:
	return PRESET[int(isi["mutu"])]


static func terapkan(main) -> void:
	var q := baris()
	var vp: Viewport = main.get_viewport()
	skala = 1.0
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if q[0] < 1.0 else Viewport.SCALING_3D_MODE_BILINEAR
	vp.scaling_3d_scale = q[0]
	vp.fsr_sharpness = 1.1                              # 0 paling tajam; bawaan 0,2 membuat garis gelap di tepi daun, rumput, dan genteng
	var m := clampi(int(isi["mutu"]), 0, 4)             # tanpa MSAA kusen 4 cm di jarak 35 m jadi titik-titik hitam; lukisannya di shader lebih bersih dan separuh segitiganya
	KotaDekat.jangkau = [72.0, 72.0, 34.0, 28.0, 22.0][m]
	KotaDekat.lod0 = [46.0, 46.0, 22.0, 16.0, 12.0][m]
	RumahDekat.faktor = [1.0, 0.8, 0.3, 0.25, 0.2][m]
	vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q[4]]
	RenderingServer.directional_shadow_atlas_set_size(q[1], true)
	RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_SOFT_HIGH, RenderingServer.SHADOW_QUALITY_SOFT_HIGH, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW][int(isi["mutu"])])
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if int(isi["mutu"]) < 3 else Viewport.SCREEN_SPACE_AA_FXAA
	vp.use_taa = bool(isi["taa"]) and q[0] >= 1.0
	main.cahaya.mode_rona = String(isi["rona"])
	main.cahaya.mutu = int(isi["mutu"])
	main.awan.atur(int(isi["mutu"]))
	main.awan.main_vr = main.vr
	main.cahaya.env.ssao_enabled = q[2]
	main.cermin.atur(int(isi["mutu"]), Vector2(vp.get_visible_rect().size))
	main.cahaya.env.ssr_enabled = int(isi["mutu"]) == 0      # pantulan layar hanya di Ultra; mutu lain memakai pantulan yang dihitung per bahan
	main.cahaya.env.ssr_max_steps = 48
	main.cahaya.env.ssr_fade_in = 0.1
	main.cahaya.env.ssr_fade_out = 1.5
	main.cahaya.env.glow_enabled = q[3]
	if main.vr:
		main.vr.terapkan()
	main.lalu.pengali = q[5]
	main.burung.pengali = 1.0 if isi["burung"] else 0.0
	main.orang.pengali = [1.0, 1.0, 0.85, 0.6, 0.3][int(isi["mutu"])] * float(isi["pejalan"])
	main.orang.radius = [300.0, 250.0, 180.0, 120.0, 80.0][int(isi["mutu"])]
	main.tumbuhan.musim(String(isi["daun"]))
	main.tumbuhan.atur(q[6])
	main.tumbuhan.gugur.jumlah([3000, 2200, 1500, 900, 0][int(isi["mutu"])])
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(float(isi["suara"]), 0.0001)))
	AudioServer.set_bus_mute(0, float(isi["suara"]) < 0.01)
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if isi["layar_penuh"] else DisplayServer.WINDOW_MODE_WINDOWED)


## Skala gambar turun bila di bawah 50 FPS dan naik lagi di atas 57; preset turun satu bila di bawah 30 FPS selama 4 detik.
static func pantau(main, dt: float) -> String:
	if DisplayServer.get_name() == "headless" or dt <= 0.0 or ModeVR.hidup:      # di headset: mode_vr.gd
		return ""
	_jeda -= dt
	_n += 1
	_t_jendela += dt
	if _t_jendela < 2.0:
		return ""
	var fps := _n / _t_jendela
	_n = 0
	_t_jendela = 0.0
	if isi["skala_dinamis"]:
		var s := skala
		_t_atap += 2.0
		if fps < 50.0:
			skala = maxf(0.6, skala - 0.08)
			_atap = skala                                  # batas atas sementara: tanpa ini skala naik turun terus dan gambar berkedip tiap beberapa detik
			_t_atap = 0.0
			_lancar = 0
		elif fps > 57.0:
			_lancar += 1
			if _lancar >= 3 and (skala + 0.04 <= _atap + 0.001 or _t_atap > 90.0):
				skala = minf(1.0, skala + 0.04)
				_atap = maxf(_atap, skala)
				_lancar = 0
		if s != skala:
			main.get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if baris()[0] * skala < 0.999 else Viewport.SCALING_3D_MODE_BILINEAR
			main.get_viewport().scaling_3d_scale = baris()[0] * skala
	if isi["otomatis"] and fps < 30.0 and _jeda <= 0.0 and int(isi["mutu"]) < 4:
		_t_turun += 2.0
		if _t_turun >= 4.0:
			_t_turun = 0.0
			_jeda = 6.0
			isi["mutu"] = int(isi["mutu"]) + 1
			terapkan(main)
			return Bahasa.t("Kualitas diturunkan ke %s supaya tetap lancar.") % Bahasa.t(MUTU[isi["mutu"]])
	else:
		_t_turun = 0.0
	return ""
