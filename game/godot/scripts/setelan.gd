class_name Setelan
## Pilihan pemain: kualitas gambar, suara, bahasa, gerak kepala, tampilan layar. Disimpan di user://setelan.json.

const BERKAS := "user://setelan.json"
const MUTU := ["Ultra", "Tinggi", "Sedang", "Rendah", "Hemat"]
## Skala gambar, ukuran bayangan, SSAO, cahaya mekar, MSAA, kepadatan mobil, jarak rumput dan pohon (pengali).
const PRESET := [[1.0, 4096, true, true, 2, 1.0, 1.0], [1.0, 4096, true, true, 1, 1.0, 1.0], [0.85, 2048, false, true, 0, 0.6, 0.85], [0.75, 2048, false, true, 0, 0.35, 0.7], [0.6, 1024, false, false, 0, 0.25, 0.55]]

static var isi := {"versi_gambar": 0, "penunjuk": true, "youtube": "", "mutu": 1, "sudut": 70, "otomatis": true, "skala_dinamis": true, "suara": 0.9, "musik": 0.5, "langkah": 1.0, "bahasa": "id", "kepala": 1.0, "tikus": 1.0, "balik_terbang": false, "hud": true, "pejalan": 1.0, "burung": true, "daun": "campur", "rona": "auto", "taa": false, "layar_penuh": false,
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


## Naik bila biaya tiap mutu berubah besar: pilihan otomatis lama dibuang sekali, lalu mutu dipilih lagi menurut kartu grafis.
const VERSI_GAMBAR := 2
static var _gagal := {}                                    # mutu yang pernah terlalu berat di sesi ini, tidak dicoba lagi
static var _t_longgar := 0.0
static var _t_seret := 0.0
static var _pipa := -1                                     # jumlah bahan khusus yang sudah diminta; berubah = kartu masih menyusun
static var _t_susun := 0.0
static var _saring := RenderingServer.SHADOW_QUALITY_SOFT_LOW      # bawaan proyek


## Mutu awal menurut nama kartu grafis. GTX 1060 dan sekelasnya mulai di Sedang.
static func mutu_awal(nama: String) -> int:
	var n := nama.to_upper()
	for q in [["RTX 50", 1], ["RTX 40", 1], ["RTX 30", 1], ["RTX 20", 1], ["RX 9", 1], ["RX 7", 1], ["RX 68", 1], ["RX 69", 1], ["ARC", 2], ["GTX", 2], ["RX ", 2], ["INTEL", 4], ["RADEON", 4], ["GEFORCE MX", 4], ["LLVMPIPE", 4]]:
		if n.contains(q[0]):
			if q[1] == 2 and (n.contains("GTX 9") or n.contains("GTX 1050") or n.contains("GTX 1630") or n.contains("RX 4") or n.contains("RX 550") or n.contains("RX 560")):
				return 3
			return q[1]
	return 2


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
	if int(isi["versi_gambar"]) < VERSI_GAMBAR:
		isi["versi_gambar"] = VERSI_GAMBAR
		isi["mutu"] = mutu_awal(RenderingServer.get_video_adapter_name())
		isi["otomatis"] = true
		isi["skala_dinamis"] = true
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


## Sudut pandang tegak (derajat) saat jalan kaki dan berkendara, dipilih pemain. 70 = sekitar 102 mendatar di layar 16:9. Di headset lensanya yang menentukan.
static func sudut() -> float:
	return clampf(float(isi["sudut"]), 50.0, 95.0)


static func baris() -> Array:
	return PRESET[int(isi["mutu"])]


## Dua setelan yang tertanam di susunan semua bahan. Dipasang sebelum adegan disusun (main.gd), supaya kartu tidak menyusun semuanya dua kali.
## Jumlah cuplikan bayangan: bila berbeda, kartu menyusun ulang sekitar 170 bahan sambil bermain dan FPS jatuh berkali lipat. Karena itu Sedang ke bawah
## memakai nilai yang sama, dan fungsinya hanya dipanggil bila nilainya berubah: memanggilnya dengan nilai yang sama pun memaksa penyusunan ulang.
static func saringan(vp: Viewport) -> void:
	vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][baris()[4]]
	var s := RenderingServer.SHADOW_QUALITY_SOFT_HIGH if int(isi["mutu"]) < 2 else RenderingServer.SHADOW_QUALITY_SOFT_LOW
	if s != _saring:
		_saring = s
		RenderingServer.directional_soft_shadow_filter_set_quality(s)


static func terapkan(main) -> void:
	var q := baris()
	var vp: Viewport = main.get_viewport()
	skala = 1.0
	RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), true)
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if q[0] < 1.0 else Viewport.SCALING_3D_MODE_BILINEAR
	vp.scaling_3d_scale = q[0]
	vp.fsr_sharpness = 1.1                              # 0 paling tajam; bawaan 0,2 membuat garis gelap di tepi daun, rumput, dan genteng
	var m := clampi(int(isi["mutu"]), 0, 4)             # tanpa MSAA kusen 4 cm di jarak 35 m jadi titik-titik hitam; lukisannya di shader lebih bersih dan separuh segitiganya
	KotaDekat.jangkau = [72.0, 72.0, 34.0, 28.0, 22.0][m]
	KotaDekat.jarak_toko = [44.0, 36.0, 26.0, 18.0, 9.0][m]
	KotaDekat.lod0 = [46.0, 46.0, 22.0, 16.0, 12.0][m]
	RumahDekat.faktor = [1.0, 0.8, 0.3, 0.25, 0.2][m]
	RenderingServer.global_shader_parameter_set("st_hemat", [0, 0, 1, 2, 2][m])
	PerabotKota.faktor = [1.0, 0.85, 0.55, 0.45, 0.35][m]
	PerabotKota.faktor_jauh = [1.0, 0.9, 0.55, 0.42, 0.3][m]
	main.peta.atur_mutu()
	main.cahaya.matahari.directional_shadow_max_distance = [200.0, 150.0, 90.0, 70.0, 50.0][m]
	main.cahaya.matahari.directional_shadow_blend_splits = m < 2
	RenderingServer.directional_shadow_atlas_set_size(q[1], true)
	saringan(vp)
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if int(isi["mutu"]) < 3 else Viewport.SCREEN_SPACE_AA_FXAA
	vp.use_taa = bool(isi["taa"]) and q[0] >= 1.0
	if main.vr == null and main.player and main.player.kendaraan == null:
		main.player.camera.fov = sudut()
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
	main.tumbuhan.atur(q[6], [1.0, 0.85, 0.6, 0.52, 0.45][int(isi["mutu"])])
	main.tumbuhan.gugur.jumlah([3000, 2200, 1500, 900, 0][int(isi["mutu"])])
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(float(isi["suara"]), 0.0001)))
	AudioServer.set_bus_mute(0, float(isi["suara"]) < 0.01)
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if isi["layar_penuh"] else DisplayServer.WINDOW_MODE_WINDOWED)


## Skala gambar turun bila di bawah 50 FPS dan naik lagi di atas 57. Preset turun satu bila di bawah 30 FPS selama 4 detik, atau di bawah 48 FPS selama
## 8 detik padahal skala sudah di batas bawah; naik satu bila kartu grafis bekerja di bawah 8 ms per bingkai selama 24 detik.
static func pantau(main, dt: float) -> String:
	if DisplayServer.get_name() == "headless" or dt <= 0.0 or ModeVR.hidup:      # di headset: mode_vr.gd
		return ""
	if PanasShader.jumlah() != _pipa or main.menyiapkan:      # bahan masih disusun: FPS saat ini bukan ukuran yang benar, menurunkan mutu hanya memperparah
		_pipa = PanasShader.jumlah()
		_jeda = maxf(_jeda, 5.0)
		_t_jendela = 0.0
		_n = 0
		_t_turun = 0.0
		_t_seret = 0.0
		_t_susun = 5.0
	_t_susun -= dt
	if _t_susun > 0.0:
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
			skala = maxf(maxf(0.6, 0.5 / baris()[0]), skala - 0.08)      # hasil akhir tidak pernah di bawah separuh layar: lebih kecil dari itu gambarnya buram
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
	if not isi["otomatis"] or _jeda > 0.0:
		return ""
	var m := int(isi["mutu"])
	_t_turun = _t_turun + 2.0 if fps < 30.0 else 0.0
	_t_seret = _t_seret + 2.0 if fps < 48.0 and (not isi["skala_dinamis"] or skala <= maxf(0.6, 0.5 / baris()[0]) + 0.01) else 0.0
	var gpu := RenderingServer.viewport_get_measured_render_time_gpu(main.get_viewport().get_viewport_rid())
	_t_longgar = _t_longgar + 2.0 if fps > 57.0 and gpu > 0.1 and gpu < 8.0 and skala > 0.99 else 0.0
	var tuju := m
	if m < 4 and (_t_turun >= 4.0 or _t_seret >= 8.0):
		_gagal[m] = true
		tuju = m + 1
	elif _t_longgar >= 24.0 and m > mutu_awal(RenderingServer.get_video_adapter_name()) and not _gagal.has(m - 1):
		tuju = m - 1
	if tuju != m:
		_t_turun = 0.0
		_t_seret = 0.0
		_t_longgar = 0.0
		_jeda = 6.0
		isi["mutu"] = tuju
		terapkan(main)
		return Bahasa.t("Kualitas diturunkan ke %s supaya tetap lancar." if tuju > m else "Kualitas dinaikkan ke %s.") % Bahasa.t(MUTU[tuju])
	return ""
