class_name PanasShader
extends RefCounted
## Menyiapkan semua bahan untuk kartu grafis ini di layar muat, sekali sesudah pemasangan atau pembaruan.
## Tanpa ini Godot memakai shader serbabisa (dua sampai tiga kali lebih berat) selama versi khususnya disusun satu per satu di latar, jadi menit-menit
## pertama FPS jatuh, mutu otomatis ikut turun, dan perubahan mutu memaksa semuanya disusun lagi.
## Caranya: tur singkat ke tempat yang bersama-sama memuat semua bahan, digambar kecil di balik layar muat, lalu menunggu antrean penyusunan habis.

const BERKAS := "user://bahan_siap.json"
const TEMPAT := ["cooper", "nyc", "market", "forest", "spaceport"]
const TITIK := [Vector2(-60, 640), Vector2(160, 640), Vector2(-3026, 1005), Vector2(216, 600)]      # cyberpunk, modern future, perumahan, depan deretan toko
const BINGKAI := 5                                        # bingkai tiap arah pandang


## Sidik jari kartu, driver, mesin, shader, dan mutu. Selama sama, hasil susunan lama masih tersimpan di driver.
static func sidik() -> String:
	var b := PackedStringArray([RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_api_version(), " ".join(OS.get_video_adapter_driver_info()), Engine.get_version_info()["string"], kelas(int(Setelan.isi["mutu"]))])
	for f in DirAccess.get_files_at("res://shaders"):
		if f.contains(".gdshader") and not f.ends_with(".uid"):
			b.append(f + FileAccess.get_md5("res://shaders/" + f))
	return "|".join(b).md5_text()


## Mutu yang memakai susunan bahan yang sama. Pindah di dalam satu kelas tidak memaksa penyusunan ulang (setelan.gd).
static func kelas(m: int) -> String:
	return ["ultra", "tinggi", "ringan", "ringan", "ringan"][clampi(m, 0, 4)]


static func perlu() -> bool:
	if DisplayServer.get_name() == "headless" or Setelan.uji:
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(BERKAS)) if FileAccess.file_exists(BERKAS) else null
	return not (d is Dictionary and d.get("sidik", []) is Array and (d["sidik"] as Array).has(sidik()))


static func _catat() -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string(BERKAS)) if FileAccess.file_exists(BERKAS) else null
	var l: Array = d["sidik"] if d is Dictionary and d.get("sidik", []) is Array else []
	l.append(sidik())
	var f := FileAccess.open(BERKAS, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"sidik": l.slice(-6)}))


static func jumlah() -> int:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION)


## Menunggu antrean penyusunan habis: tugas penanda berprioritas rendah baru jalan sesudah semua yang mengantre lebih dulu.
static func tunggu(pohon: SceneTree) -> void:
	var n := maxi(1, OS.get_processor_count())
	var beres := [0]
	var kunci := Mutex.new()
	for i in range(n):
		WorkerThreadPool.add_task(func() -> void:
			kunci.lock()
			beres[0] += 1
			kunci.unlock()
			OS.delay_msec(4), false, "penanda bahan")
	while beres[0] < n:
		await pohon.process_frame


## lapor(k 0..1) dipanggil tiap langkah. main sudah lengkap tersusun; letak pemain dan jam dikembalikan seperti semula.
static func jalankan(main: Node, lapor: Callable) -> void:
	var pohon := main.get_tree()
	var vp: Viewport = main.get_viewport()
	var pemain = main.player
	var k: Vector3 = Stasiun.koord(pemain.global_position)
	var arah := rad_to_deg(pemain.arah)
	var jam_lama: float = GameState.jam_semu
	var skala := vp.scaling_3d_scale
	main.menyiapkan = true
	main.layar.visible = false
	pemain.set_physics_process(false)
	AudioServer.set_bus_mute(0, true)
	vp.scaling_3d_scale = 0.25
	var tempat: Array = TEMPAT + TITIK
	for i in range(tempat.size()):
		GameState.jam_semu = 21.0 if i % 3 == 2 else 13.0
		if tempat[i] is String:
			main.ke_tempat(tempat[i])
		else:
			main.ke_titik(tempat[i].x, tempat[i].y)
		for a in range(4):
			pemain.arah = a * PI * 0.5
			pemain._tegakkan()
			for b in range(BINGKAI):
				await pohon.process_frame
			lapor.call((i * 4.0 + a + 1.0) / (tempat.size() * 4.0) * 0.6)
		await tunggu(pohon)
	# bahan yang baru diminta sesudah gambar terakhir
	var n := -1
	for i in range(6):
		if n == jumlah():
			break
		n = jumlah()
		lapor.call(0.6 + 0.4 * (i + 1) / 6.0)
		for b in range(4):
			await pohon.process_frame
		await tunggu(pohon)
	vp.scaling_3d_scale = skala
	GameState.jam_semu = jam_lama
	pemain.pindah(k.x, k.y, arah, -4.0)
	main.peta.perbarui(pemain.global_position, true)
	pemain.set_physics_process(true)
	main.menyiapkan = false
	main.layar.visible = true
	AudioServer.set_bus_mute(0, float(Setelan.isi["suara"]) < 0.01)
	lapor.call(1.0)
	_catat()
