extends Node
## Uji bola dan air: angka acuan versi web (copper3.md 2.2), lempar, jatuh, pantul, berenang, jalan otomatis, gerak kepala.
var gagal := 0


func cek(n: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("  (" + ket + ")" if ket != "" else ""))
	if not ok:
		gagal += 1


func langkah(n: int) -> void:
	for i in range(n):
		await get_tree().physics_frame


func acuan(nm: String, h: float, v: float, sudut: float, arah: float, t: float, d: float) -> void:
	var p := Stasiun.pos(0.0, 4000.0, h)
	var up := Stasiun.atas(p)
	var tg := Vector3(up.y, -up.x, 0.0)
	var b := Bola.lempar_dari(p, up * v * sin(sudut) + tg * v * cos(sudut) * arah)
	var q := Bola.di(b, b["te"])
	var ds := atan2(q.y, q.x) * Stasiun.R
	cek(nm, absf(b["te"] - t) < maxf(0.01 * t, 0.006) and absf(ds - d) < maxf(0.012 * absf(d), 0.02), "%.3f detik, %.2f m" % [b["te"], ds])


func _ready() -> void:
	acuan("tegak 20 m/s", 0.0, 20.0, PI * 0.5, 1.0, 3.92, 10.46)
	acuan("jatuh 10 m", 10.0, 0.0, 0.0, 1.0, 1.439, -0.953)
	acuan("jatuh 100 m", 100.0, 0.0, 0.0, 1.0, 4.89, -33.30)
	acuan("40 m/s 45 derajat searah putaran", 0.0, 40.0, PI * 0.25, 1.0, 3.33, 107.8)
	acuan("40 m/s 45 derajat melawan putaran", 0.0, 40.0, PI * 0.25, -1.0, 9.74, -204.3)
	Setelan.uji = true
	var main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await langkah(6)
	var pl = main.player
	var b: Bola = main.bola
	main.ke_tempat("baseball")
	await langkah(10)
	b.tekan(KEY_B, true)
	await langkah(10)
	cek("garis prediksi tampil selama B ditahan", b._im.get_surface_count() == 2)
	b.tekan(KEY_B, false)
	cek("bola dilempar", b.bola.size() == 1 and b._im.get_surface_count() == 0)
	await langkah(60 * 9)
	cek("bola mendarat dan berhenti", b.terakhir.has("hasil") and b.terakhir["selesai"], str(b.terakhir.get("hasil")))
	cek("penanda biru dan merah", b._tanda.visible_instance_count == 2)
	main.ke_titik(Hub.DEK.x, Hub.DEK.y)
	main.hub.ke_dek(true)
	await langkah(20)
	b.lepas(true)
	await langkah(60 * 9)
	cek("jatuh dari dek 175 m melenceng melawan putaran", b.terakhir.has("hasil") and b.terakhir["hasil"][1] < -20.0, str(b.terakhir.get("hasil")))
	# air
	main.ke_titik(1800.0, 4300.0)
	await langkah(90)
	cek("berenang di danau", pl.berenang and pl.camera.global_position.distance_to(Stasiun.pos(1800.0, 4300.0, 0.3)) < 0.2, "mata %.2f m di atas air" % Stasiun.koord(pl.camera.global_position).z)
	pl.arah = 0.0
	pl.otomatis = true
	var z0: float = Stasiun.koord(pl.global_position).y
	await langkah(120)
	var dz: float = Stasiun.koord(pl.global_position).y - z0
	cek("jalan otomatis sambil berenang 1,7 m/s", dz > 2.6 and dz < 3.8, "%.2f m dalam 2 detik" % dz)
	pl.otomatis = false
	main.ke_titik(1800.0, 4300.0 + 110.0 - 5.0)
	await langkah(20)
	cek("mengarung di tepi", not pl.berenang and pl.arungan > 0.15, "%.2f m" % pl.arungan)
	main.ke_tempat("cooper")
	await langkah(20)
	cek("kering di darat", pl.arungan == 0.0 and not pl.berenang)
	var n0: int = pl.langkah_kaki
	pl.gerak_uji = Vector2(0, -1)
	var ymin := 9.0
	var ymax := -9.0
	for i in range(90):
		await get_tree().physics_frame
		ymin = minf(ymin, pl.camera.position.y)
		ymax = maxf(ymax, pl.camera.position.y)
	pl.gerak_uji = Vector2.ZERO
	cek("kepala berayun saat lari", ymax - ymin > 0.03 and ymax - ymin < 0.12, "%.3f m, %d langkah" % [ymax - ymin, pl.langkah_kaki - n0])
	# pengunjung alun-alun
	var am: AlunOrang = main.alun_orang
	cek("alun-alun dikenali dari untaian lampunya", am._alun.size() >= 2, "%d alun-alun" % am._alun.size())
	main.ke_tempat("fountain")
	GameState.station_hours = 20.0
	await langkah(40)
	var tm: Array = main.orang.tamu_alun
	var js := []
	js.resize(Orang.LARI + 1)
	js.fill(0)
	var nabrak := 0
	for q in tm:
		js[q[3]] += 1
		if q[3] not in [2, Orang.MAKAN, Orang.KETIK] and not am._kosong(q[0], q[1], 0.0):
			nabrak += 1
	cek("alun-alun ramai pada sore hari", tm.size() >= 8, "%d orang: jalan %d, diam %d, duduk %d, bicara %d" % [tm.size(), js[0], js[1], js[2], js[3]])
	cek("pengunjung tidak berdiri di dalam benda", nabrak == 0, str(nabrak))
	GameState.station_hours = 3.0
	await langkah(5)
	cek("dini hari hampir kosong", main.orang.tamu_alun.size() <= maxi(6, tm.size() / 3), str(main.orang.tamu_alun.size()))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
