class_name UkurFps
extends CanvasLayer
## Alat ukur kelancaran di PC pemain (versi web ?ukur=1). F3 = panel langsung, F4 atau tombol di Setelan = uji lengkap.
## Uji lengkap: mutu dikunci, sembilan tempat berat dikunjungi bergantian (3 detik menetap, 6 detik diukur, kamera menoleh pelan),
## lalu tiap kelompok benda disembunyikan bergantian di alun-alun New York untuk melihat biayanya. Laporan: user://laporan_fps.txt.

const TEMPAT := ["cooper", "nyc", "market", "forest", "rsdepan", "corn", "fountain", "spaceport", "aerial"]
const TETAP := 3.0
const UKUR := 6.0
const KATEGORI := [["Orang", "orang"], ["Mobil dan bus", "lalu"], ["Pohon dan tanaman", "tumbuhan"], ["Awan", "awan"], ["Peta dan gedung", "peta"], ["Cermin kaca", "cermin"]]

var berjalan := false
var main
var _isi: Label
var _t := 0.0
var _sampel := PackedFloat32Array()                       # jarak antar bingkai (ms)
var _gpu := PackedFloat32Array()
var _cpu := PackedFloat32Array()
var _hasil: Array = []
var _lama := {}


func pasang(m) -> void:
	main = m
	layer = 60
	var p := PanelContainer.new()
	p.theme = main.layar.tema
	p.position = Vector2(12, 12)
	p.name = "Panel"
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)
	_isi = Label.new()
	_isi.add_theme_font_size_override("font_size", 14)
	p.add_child(_isi)
	visible = false


func ganti() -> void:
	if berjalan:
		return
	visible = not visible
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), visible)
	_kosong()


func _kosong() -> void:
	_sampel.clear()
	_gpu.clear()
	_cpu.clear()


func _process(dt: float) -> void:
	if not visible:
		return
	var r := get_viewport().get_viewport_rid()
	_sampel.append(dt / maxf(Engine.time_scale, 0.001) * 1000.0)
	_gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(r))
	_cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(r) + RenderingServer.get_frame_setup_time_cpu())
	_t += dt
	if not berjalan and _t > 0.5:
		_t = 0.0
		var q := ringkas()
		_isi.text = "%s: %.0f FPS   (1%% terburuk %.0f)\nGPU %.1f ms   CPU %.1f ms   skala %d%%\n%.2f juta segitiga   %d gambar   %d MB" % [Bahasa.t(Setelan.MUTU[int(Setelan.isi["mutu"])]), q["fps"], q["buruk"], q["gpu"], q["cpu"], int(round(get_viewport().scaling_3d_scale * 100.0)), _info(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6, _info(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576)]
		if _sampel.size() > 240:
			_sampel = _sampel.slice(_sampel.size() - 120)
			_gpu = _gpu.slice(_gpu.size() - 120)
			_cpu = _cpu.slice(_cpu.size() - 120)


func _info(jenis: int) -> int:
	var r := get_viewport().get_viewport_rid()
	return RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, jenis) + RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, jenis)


static func _rata(a: PackedFloat32Array) -> float:
	var n := 0.0
	for x in a:
		n += x
	return n / maxf(a.size(), 1.0)


## FPS rata-rata, FPS pada 1 persen bingkai terlama, waktu GPU dan CPU, jumlah bingkai di atas 50 ms.
func ringkas() -> Dictionary:
	var a := _sampel.duplicate()
	a.sort()
	var n := a.size()
	if n == 0:
		return {"fps": 0.0, "buruk": 0.0, "gpu": 0.0, "cpu": 0.0, "lambat": 0}
	var lambat := 0
	for x in a:
		lambat += 1 if x > 50.0 else 0
	return {"fps": 1000.0 / maxf(_rata(a), 0.01), "buruk": 1000.0 / maxf(_rata(a.slice(maxi(0, n - maxi(1, n / 100)))), 0.01), "gpu": _rata(_gpu), "cpu": _rata(_cpu), "lambat": lambat}


func uji(tetap := TETAP, ukur := UKUR) -> String:
	if berjalan or main.di_menu:
		return ""
	berjalan = true
	visible = true
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	for k in ["otomatis", "skala_dinamis"]:
		_lama[k] = Setelan.isi[k]
		Setelan.isi[k] = false
	Setelan.terapkan(main)
	var vs := DisplayServer.window_get_vsync_mode() if DisplayServer.get_name() != "headless" else 0
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var asal := Stasiun.koord(main.player.global_position)
	var arah: float = main.player.arah
	_hasil = []
	for k in TEMPAT:
		main.ke_tempat(k)
		_hasil.append(await _satu(k, tetap, ukur, true))
	main.ke_tempat("nyc")
	var dasar := await _satu("nyc", tetap, ukur * 0.5, false)
	var biaya: Array = []
	for q in KATEGORI:
		var n: Node = main.get(q[1])
		if n is CerminKaca:
			n.paksa_mati = true
		elif n is Node3D:
			n.process_mode = Node.PROCESS_MODE_DISABLED
			n.position.y += 1e6                             # keluar dari pandangan tanpa mengubah tampak/sembunyi milik tiap bagian
		var r := await _satu(q[0], tetap * 0.3, ukur * 0.5, false)
		if n is CerminKaca:
			n.paksa_mati = false
		elif n is Node3D:
			n.process_mode = Node.PROCESS_MODE_INHERIT
			n.position.y -= 1e6
		biaya.append([q[0], dasar["gpu"] - r["gpu"], 1000.0 / maxf(dasar["fps"], 0.1) - 1000.0 / maxf(r["fps"], 0.1)])
	for k in _lama:
		Setelan.isi[k] = _lama[k]
	Setelan.terapkan(main)
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(vs)
	main.ke_titik(asal.x, asal.y)
	main.player.arah = arah
	berjalan = false
	return _tulis(biaya)


func _satu(nama: String, tetap: float, ukur: float, toleh: bool) -> Dictionary:
	_isi.text = Bahasa.t("Mengukur kelancaran, jangan sentuh apa pun: %s") % nama
	var t := 0.0
	while t < tetap:
		await get_tree().process_frame
		t += get_process_delta_time()
	_kosong()
	t = 0.0
	var a0: float = main.player.arah
	while t < ukur:
		await get_tree().process_frame
		t += get_process_delta_time()
		if toleh:
			main.player.arah = a0 + sin(t / ukur * TAU) * 0.6
	main.player.arah = a0
	var r := ringkas()
	r["nama"] = nama
	r["segitiga"] = _info(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6
	r["gambar"] = _info(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
	return r


func _tulis(biaya: Array) -> String:
	var b: Array = ["Laporan kelancaran Interstellia", "%s   mutu %s   %s   %s" % [Time.get_datetime_string_from_system().replace("T", " "), Setelan.MUTU[int(Setelan.isi["mutu"])], str(DisplayServer.window_get_size()), RenderingServer.get_video_adapter_name()], "%s, %s, memori gambar %d MB" % [OS.get_processor_name(), OS.get_distribution_name() + " " + OS.get_version(), int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576)], "", "%-12s %6s %9s %8s %8s %8s %10s %7s" % ["tempat", "FPS", "terburuk", "GPU ms", "CPU ms", ">50 ms", "juta segi", "gambar"]]
	for r in _hasil:
		b.append("%-12s %6.0f %9.0f %8.1f %8.1f %8d %10.2f %7d" % [r["nama"], r["fps"], r["buruk"], r["gpu"], r["cpu"], r["lambat"], r["segitiga"], r["gambar"]])
	b.append_array(["", "Biaya tiap kelompok di New York (GPU ms, seluruh bingkai ms):"])
	for q in biaya:
		b.append("%-20s %6.1f %6.1f" % q)
	var teks := "\n".join(PackedStringArray(b))
	var f := FileAccess.open("user://laporan_fps.txt", FileAccess.WRITE)
	if f:
		f.store_string(teks)
	_isi.text = teks + "\n\n" + Bahasa.t("Tersimpan di %s   (F3 menutup)") % ProjectSettings.globalize_path("user://laporan_fps.txt")
	DisplayServer.clipboard_set(teks)
	return teks
