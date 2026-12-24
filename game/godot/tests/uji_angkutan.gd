extends Node
## Uji lalu lintas, trem, bus, lift, hub, dek, dan bangku: godot --headless --path game/godot --fixed-fps 60 res://tests/uji_angkutan.tscn

var gagal := 0
var main


func cek(nama: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + nama + ("  (%s)" % ket if ket != "" else ""))
	if not ok:
		gagal += 1


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	var l: LaluLintas = main.lalu
	var t: Trem = main.trem
	var pl = main.player
	cek("jumlah mobil dan bus sama dengan web", l.jumlah == 3479, str(l.jumlah))
	cek("132 lajur", l.lajur.size() == 132, str(l.lajur.size()))
	var nh := 0
	for q in l.lajur:
		nh += q.halte.size()
	cek("72 halte bus terpasang di lajurnya", nh == 72, str(nh))
	var mulai := Time.get_ticks_msec()
	# simulasi langsung 4 menit, 10 kali per detik, tanpa utas
	await get_tree().process_frame
	main.set_process(false)
	if l._tugas >= 0:
		WorkerThreadPool.wait_for_task_completion(l._tugas)
		l._tugas = -1
	var tumpang := 0
	var langgar := 0
	var tabrak_trem := 0
	var berhenti := 0
	var lama := 0
	l._titik = Vector4(300.0, 6000.0, 0, 0)                      # pemain jauh dari jalan
	for i in range(2000):
		l.waktu += 0.12
		t.perbarui(0.12)
		l.tutup = t.tutup.duplicate()
		var a := Time.get_ticks_usec()
		l._langkah_semua(0.12, l.waktu, true)
		lama += Time.get_ticks_usec() - a
		if i % 20 != 0:
			continue
		l._jam = fposmod(5.0 + i * 0.008, 24.0)                    # jumlah mobil ikut berubah dari pagi ke malam
		l._kepadatan(false)
		for q in l.lajur:
			var us: Array = []
			for j in range(q.n):
				if q.ada[j]:
					us.append([q.u[j], q.pan[j]])
			us.sort_custom(func(a1, b1): return a1[0] < b1[0])
			for j in range(1, us.size()):
				if us[j][0] - us[j - 1][0] < (us[j][1] + us[j - 1][1]) * 0.5 - 0.9:
					tumpang += 1
			if q.tipe == 1:                                       # di atas rel saat trem lewat?
				for j in range(q.n):
					var p := l._s_za(q, q.u[j], q.lat)
					if q.ada[j] and absf(Stasiun.bungkus(p.x)) < 3.5 and absf(p.y - t.za) < 11.0:
						tabrak_trem += 1
		for B in l.bus:
			if B.tunggu > 0.0:
				berhenti += 1
	cek("tidak ada mobil bertumpuk dalam 4 menit", tumpang == 0, str(tumpang))
	cek("tidak ada mobil di rel saat trem lewat", tabrak_trem == 0, str(tabrak_trem))
	cek("bus berhenti di halte", berhenti > 30, str(berhenti))
	print("biaya satu langkah semua lajur: %.1f ms" % (lama / 2000.0 / 1000.0))
	# mobil berhenti untuk pemain di lajurnya
	var q2 = l.lajur[8]
	var no := 0
	for j in range(q2.n - 1):
		var d1 := j + 1
		while d1 < q2.n and not q2.ada[d1]:
			d1 += 1
		if q2.ada[j] and q2.v[j] > 6.0 and d1 < q2.n and q2.u[d1] - q2.u[j] > 70.0:
			no = j
	var dp := l._s_za(q2, fposmod(q2.u[no] + 45.0, q2.pj), q2.lat)
	l._titik = Vector4(dp.x, dp.y, 0, 0)
	var dekat := 1e9
	for i in range(100):
		l._langkah_semua(0.12, l.waktu, true)
		var p := l._s_za(q2, q2.u[no], q2.lat)
		dekat = minf(dekat, Vector2(p.x - dp.x, p.y - dp.y).length())
	cek("mobil berhenti sebelum pemain", dekat > 2.4 and dekat < 9.0, "%.2f m" % dekat)
	var a0 := Time.get_ticks_usec()
	l._titik = Vector4(40.0, 657.0, 0, 0)
	var h := l._susun()
	var nt := 0
	for k in h["buf"]:
		nt += h["buf"][k].size() / 20
	print("susun %d mobil: %.1f ms" % [nt, (Time.get_ticks_usec() - a0) / 1000.0])
	cek("ada mobil berjalan di sekitar alun-alun", nt > 100, str(nt))
	main.set_process(true)
	# trem
	while t.diam < 8.0:
		t.perbarui(0.1)
	pl.pindah(4.0, t.za, 270.0)
	await get_tree().physics_frame
	cek("tawaran naik trem", main.aksi.aksi()[0] == "trem", str(main.aksi.aksi()))
	main.aksi.lakukan()
	var z0 := t.za
	cek("duduk di trem", t.naik and pl.kendaraan != null)
	while t.diam > 0.0:
		t.perbarui(0.1)
	var lama_t := 0.0
	while t.diam <= 0.0 and lama_t < 200.0:
		t.perbarui(0.1)
		lama_t += 0.1
	pl.kendaraan.langkah(0.016)
	var kk := Stasiun.koord(pl.global_position)
	cek("trem membawa pemain ke halte berikutnya", absf(kk.y - t.za) < 9.0 and absf(t.za - z0) > 100.0, "%.0f m dalam %.1f s" % [absf(t.za - z0), lama_t])
	cek("tawaran turun di halte", main.aksi.aksi()[0] == "turun_trem")
	main.aksi.lakukan()
	kk = Stasiun.koord(pl.global_position)
	cek("turun ke peron", pl.kendaraan == null and absf(kk.x - 3.6) < 0.1)
	# bus: tunggu satu bus berhenti
	var B: LaluLintas.Bus = null
	for i in range(1500):
		l._langkah_semua(0.12, l.waktu, true)
		for b in l.bus:
			if b.tunggu > 12.0:
				B = b
		if B:
			break
	l._hasil = l._susun()
	l._catat_bus()
	pl.pindah(B.kini[0] + 4.75 * B.dir, B.kini[1] - 2.4 * B.dir)
	await get_tree().physics_frame
	cek("tawaran naik bus", not main.aksi.aksi().is_empty() and main.aksi.aksi()[0] == "bus", str(main.aksi.aksi()))
	main.aksi.lakukan()
	cek("duduk di bus", main.aksi.naik_bus == B)
	var s0: float = B.kini[0]
	for i in range(320):
		await get_tree().process_frame
	pl.kendaraan.langkah(0.016)
	pl.kendaraan.tombol(KEY_V)
	pl.kendaraan.langkah(0.016)
	cek("kamera luar bus 20 m", pl.camera.global_position.distance_to(B.simpul.global_position) > 14.0, "%.1f m" % pl.camera.global_position.distance_to(B.simpul.global_position))
	pl.kendaraan.tombol(KEY_V)
	main.aksi.lepas()
	cek("turun dari bus", pl.kendaraan == null)
	# penumpang lain: penunggu halte naik, yang sampai tujuan turun, lalu bus jalan lagi
	var pb: PenumpangBus = main.penumpang
	GameState.station_hours = 8.0
	l.orang.pengali = 1.0
	for hl in pb.halte:
		hl["wr"] = 1.0
	B = null
	var naik0: int = pb.pernah["naik"]
	for i in range(3000):
		l._langkah_semua(0.12, l.waktu, true)
		for b in l.bus:
			if b.tunggu > 14.0:
				B = b
		if B:
			break
	l._hasil = l._susun()
	l._catat_bus()
	var hq: Array = B.lajur.halte[B.si]
	pb._ganti(null)
	pl.pindah(hq[2] - 12.0 * B.dir, hq[3] - 1.5 * B.dir)
	pb.perbarui(0.0)
	pb._ganti(B)
	for q in pb.isi[B]:
		q["ke"] = B.si if pb.isi[B].find(q) < 3 else q["ke"] + 2
	var isi0: int = pb.isi[B].size()
	var tunggu0 := 0
	var hd: Dictionary = pb.halte[pb._halte_bus[B.lajur][B.si]]
	while hd["w"].size() < 3:
		var q := pb._baru()
		pb._tunggu(hd, q)
		hd["w"].append(q)
	tunggu0 = hd["w"].size()
	B.pintu = 1.0
	var sisi := true
	for i in range(1500):
		B.kini[4] = 5.0
		pb._halte(hd, 1.0 / 30.0)
		pb._bus(B, 1.0 / 30.0)
		for q in pb.isi[B]:
			if q["f"] == "b" and (absf(q["x"]) > 2.6 or absf(q["z"]) > 6.0):
				sisi = false
		if i > 60 and not B.sibuk:
			break
	cek("bus berisi penumpang dan sopir", isi0 >= 8 and pb._sopir["simpul"] != null, str(isi0))
	cek("penunggu naik satu per satu ke kursi", pb.pernah["naik"] - naik0 >= mini(tunggu0 - 1, 2), "%d dari %d" % [pb.pernah["naik"] - naik0, tunggu0])
	cek("tiga penumpang turun lalu pergi", pb.pernah["turun"] >= 3, str(pb.pernah["turun"]))
	cek("semua tetap di dalam badan bus atau trotoar", sisi)
	var kotor := {}
	for q in pb.isi[B]:
		kotor[q["kursi"]] = kotor.get(q["kursi"], 0) + 1
	cek("tidak ada dua orang di satu kursi", kotor.values().all(func(x): return x == 1), str(kotor.size()))
	pb._ganti(null)
	# lift dan hub
	pl.pindah(Hub.S, 14.0 - 4.0, 180.0)
	await get_tree().physics_frame
	cek("tawaran lift", not main.aksi.aksi().is_empty() and main.aksi.aksi()[0] == "lift", str(main.aksi.aksi()))
	main.aksi.lakukan()
	var w := 0.0
	while main.hub.di_kabin and w < 200.0:
		main.hub.perbarui(0.05)
		w += 0.05
	cek("lift sampai sumbu dalam sekitar 69 s", absf(w - 69.0) < 1.2, "%.1f s" % w)
	cek("melayang di hub", main.hub.melayang and pl.berat() == 0.0)
	var p0: Vector3 = main.hub.p
	pl.gerak_uji = Vector2(0, -1)
	for i in range(60):
		await get_tree().physics_frame
	pl.gerak_uji = Vector2.ZERO
	cek("mendorong diri di hub", main.hub.p.distance_to(p0) > 0.2, "%.2f m" % main.hub.p.distance_to(p0))
	main.hub.p = main.hub.kabin.transform * Vector3(0, 1.5, 2.0)
	cek("tawaran turun dengan lift", not main.aksi.aksi().is_empty() and main.aksi.aksi()[0] == "lift_turun")
	main.aksi.lakukan()
	w = 0.0
	while main.hub.di_kabin and w < 200.0:
		main.hub.perbarui(0.05)
		w += 0.05
	kk = Stasiun.koord(pl.global_position)
	cek("lift kembali ke tanah", pl.kendaraan == null and kk.z < 1.0, "h %.2f" % kk.z)
	# dek menara
	pl.pindah(Hub.DEK.x, Hub.PINTU_DEK - 2.0, 0.0)
	await get_tree().physics_frame
	cek("tawaran naik menara", not main.aksi.aksi().is_empty() and main.aksi.aksi()[0] == "dek", str(main.aksi.aksi()))
	main.aksi.lakukan()
	for i in range(60):
		await get_tree().physics_frame
	kk = Stasiun.koord(pl.global_position)
	cek("berdiri di dek 175 m", absf(kk.z - 175.0) < 0.3, "h %.2f" % kk.z)
	cek("berat di dek 0,825 g", absf(pl.berat() - 0.825) < 0.02, "%.3f" % pl.berat())
	pl.global_position = Stasiun.pos(Hub.DEK.x, Hub.DEK.y - 7.4, Hub.DEK.z + 0.05)
	pl.arah = PI
	pl.angguk(-0.9)
	for i in range(120):
		await get_tree().process_frame
	var cd := Stasiun.koord(pl.camera.global_position)
	cek("condong 0,85 m di pagar dek", absf(Hub.DEK.y - 7.4 - 0.85 - cd.y) < 0.15, "%.2f m" % (Hub.DEK.y - 7.4 - cd.y))
	main.aksi.lakukan()
	# bangku
	var d: PackedFloat32Array = main.peta._set["p_bench"]["data"]
	var ok := false
	for i in range(0, 1600, 16):
		var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
		pl.pindah(k.x, k.y + 0.5)
		main.peta.perbarui(pl.global_position, true)
		if not main.aksi.bangku(Stasiun.koord(pl.global_position)).is_empty():
			ok = true
			break
	await get_tree().physics_frame
	cek("tawaran duduk di bangku", ok and main.aksi.aksi()[0] == "duduk", str(main.aksi.aksi()))
	main.aksi.lakukan()
	cek("duduk, mata 1,15 m", main.aksi.duduk != null and absf(Stasiun.koord(pl.camera.global_position).z - 1.15) < 0.35, "%.2f" % Stasiun.koord(pl.camera.global_position).z)
	pl.kendaraan.tombol(KEY_W)
	cek("berdiri dengan tombol gerak", main.aksi.duduk == null and pl.kendaraan == null)
	print("waktu uji %.0f s" % ((Time.get_ticks_msec() - mulai) / 1000.0))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal > 0 else 0)
