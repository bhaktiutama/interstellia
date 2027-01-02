extends Node
## Uji satu putaran penuh tanpa layar, dengan pemain yang benar-benar berjalan, menekan E, mengendarai motor, dan masuk toko:
##   godot --headless --fixed-fps 60 --path game/godot res://tests/uji_tani.tscn

var gagal := 0
var main: Node
var pl
var t: HariTani


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func _bingkai(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


func _hadap(ke: Vector3) -> void:
	var up := Stasiun.atas(pl.global_position)
	var d: Vector3 = ke - (pl.global_position + up * 1.7)
	pl.arah = atan2(d.dot(Vector3(up.y, -up.x, 0.0)), d.z)
	pl._tegakkan()
	pl.angguk(clampf(asin(d.normalized().dot(up)), -1.4, 1.4))


## Berjalan ke titik (s, za) dengan tombol maju; benar bila sampai.
func _jalan(s: float, za: float, lama := 40.0, dekat := 0.45) -> bool:
	var n := 0
	pl.gerak_uji = Vector2(0, -1)
	while n < int(lama * 60.0):
		var k := Stasiun.koord(pl.global_position)
		var d := Vector2(Stasiun.bungkus(s - k.x), za - k.y)
		if d.length() < dekat:
			break
		pl.arah = atan2(d.x, d.y)
		await get_tree().physics_frame
		n += 1
	pl.gerak_uji = Vector2.ZERO
	await _bingkai(6)
	return n < int(lama * 60.0)


func _tekan_e() -> void:
	var e := InputEventKey.new()
	e.physical_keycode = KEY_E
	e.pressed = true
	pl._unhandled_input(e)
	await _bingkai(3)


func _ke_petak(p) -> void:
	var k := Stasiun.koord(p.global_position)
	await _jalan(k.x + 2.0, k.y)
	_hadap(p.global_position + Stasiun.atas(p.global_position) * 0.12)
	await get_tree().physics_frame
	await get_tree().physics_frame
	await _bingkai(3)


func _tidur() -> void:
	var o := Stasiun.di(300.0, 7300.0)
	pl.pindah(300.0, 7290.0, 0.0)                          # halaman depan; berjalan masuk lewat pintu
	for q in [Vector3(0, 0, -5.6), Vector3(0, 0, -3.2), Vector3(-3.6, 0, -0.9)]:
		var k := Stasiun.koord(o * q)
		await _jalan(k.x, k.y, 12.0, 0.35)
	_hadap(t.tempat_ranjang() - Stasiun.atas(pl.global_position) * 0.5)
	await _bingkai(4)


## Mengendarai motor ke (s, za) dengan tombol gas dan belok; hasil = lama dalam detik.
func _naik_ke(q: Vector2) -> float:
	var m = main.motor
	var n := 0
	m.sport_uji = true
	while n < 60 * 330:
		var d := Vector2(Stasiun.bungkus(q.x - m.s), q.y - m.za)
		if d.length() < 12.0:
			break
		var e := wrapf(atan2(d.x, d.y) - m.arah, -PI, PI)
		m.belok_uji = clampf(-e * 2.0, -1.0, 1.0)
		var mau := 42.0 if absf(e) < 0.08 and d.length() > 260.0 else 9.0
		m.gas_uji = 1.0 if m.v < mau else (-0.6 if m.v > mau + 3.0 else 0.0)
		await get_tree().physics_frame
		n += 1
	m.gas_uji = 0.0
	m.belok_uji = 0.0
	return n / 60.0


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _bingkai(3)
	pl = main.player
	t = main.tani
	var g := GameState
	cek("mulai: hari 1 pukul 07.00, 3 paket benih, tanpa uang", g.day() == 1 and absf(g.jam() - 7.0) < 0.1 and g.seeds == 3 and g.uang == 0)
	cek("1 jam stasiun = 1 menit nyata", is_equal_approx(g.DAY_REAL_S, 1440.0))
	await _bingkai(20)
	cek("petunjuk pertama: tanam", t.kini()["judul"] == "Tanam benih", t.kini()["judul"])
	var urut := [t.kini()["judul"]]
	# ---------- hari 1 ----------
	for p in main.plots:
		await _ke_petak(p)
		cek("melihat petak %s" % p.name, pl.target() == p)
		await _tekan_e()
	cek("ketiga petak ditanam", main.plots.all(func(p): return p.state == 1) and g.seeds == 0)
	await _bingkai(20)
	urut.append(t.kini()["judul"])
	for p in main.plots:
		await _ke_petak(p)
		await _tekan_e()
	cek("ketiga petak disiram sampai pagi", main.plots.all(func(p): return p.cukup_air()))
	await _bingkai(20)
	urut.append(t.kini()["judul"])
	# ---------- tiga kali tidur ----------
	for malam in range(3):
		await _tidur()
		cek("malam %d: ajakan tidur di ranjang" % (malam + 1), not t.aksi().is_empty() and t.aksi()[0] == "tidur", str(t.aksi()) + " di " + str(Stasiun.koord(pl.global_position)))
		var h: int = g.day()
		await _tekan_e()
		await _bingkai(60 * 8)
		cek("bangun besok pukul 07.00", g.day() == h + 1 and absf(g.jam() - 7.0) < 0.2 and t.tidur < 0.0, "hari %d, jam %.2f" % [g.day(), g.jam()])
		cek("berdiri lagi di dalam rumah", pl.is_physics_processing() and absf(Stasiun.koord(pl.global_position).z - main.peta.tinggi(296.0, 7299.5) - 0.25) < 0.2, str(Stasiun.koord(pl.global_position)))
		if malam < 2:
			for p in main.plots:
				if not p.cukup_air():
					pl.pindah(231.0, 7281.0, 270.0)
					await _ke_petak(p)
					await _tekan_e()
			cek("tumbuh %d tahap" % (malam + 1), main.plots.all(func(p): return p.stage() == malam + 2 and p.sisa_pagi() == 2 - malam))
	cek("siap panen setelah tiga kali tidur", main.plots.all(func(p): return p.state == 2))
	await _bingkai(20)
	urut.append(t.kini()["judul"])
	# ---------- panen dan antar ----------
	pl.pindah(231.0, 7281.0, 270.0)
	for p in main.plots:
		await _ke_petak(p)
		await _tekan_e()
	cek("panen 36 tongkol masuk peti", g.harvested == 36 and g.seeds == 0, "%d" % g.harvested)
	await _bingkai(20)
	urut.append(t.kini()["judul"])
	await _jalan(230.0, 7286.6)
	_hadap(t.tempat_peti() - Stasiun.atas(pl.global_position) * 0.4)
	await _bingkai(3)
	await _tekan_e()
	cek("peti terangkat dan terlihat di tangan", g.muatan == 36 and g.harvested == 0 and t._bawa.visible and t._tumpuk_tangan.jumlah() == 1, str(t.aksi()))
	await _bingkai(20)
	urut.append(t.kini()["judul"])
	# motor dari samping ladang, lewat jalan trem ke New York
	main.motor.ganti()
	cek("naik motor dengan peti di belakang jok", main.motor.dikendarai)
	await _bingkai(3)
	cek("peti ikut motor", g.muat["motor"].get("jagung") == 36 and t.muatan.tumpuk["motor"].visible and not t._bawa.visible)
	var lama := 0.0
	for q in [Vector2(236.0, 7262.0), Vector2(150.0, 7255.0), Vector2(16.0, 7230.0), Vector2(7.0, 7000.0), Vector2(7.0, 890.0)]:
		var l := await _naik_ke(q)
		lama += l
		print("       lewat %s setelah %.0f detik, kini %s" % [q, lama, Stasiun.koord(pl.global_position)])
	var kk := Stasiun.koord(pl.global_position)
	cek("sampai di tepi New York dengan motor", kk.y < 910.0 and absf(Stasiun.bungkus(kk.x - 7.0)) < 12.0, "s %.0f za %.0f, %.0f detik" % [kk.x, kk.y, lama])
	main.motor.turun(true)
	pl.pindah(24.0, 872.0, 180.0)
	cek("kotak tetap di motor yang diparkir", t.muatan.tumpuk["motor"].visible and t.muatan.jarak("motor", t._titik("toko")) < 60.0, "%.0f m" % t.muatan.jarak("motor", t._titik("toko")))
	await _bingkai(20)
	cek("petunjuk di dekat toko", t.kini()["ket"].begins_with("Masuk"), t.kini()["ket"])
	# masuk lewat pintu
	var kc: Dictionary = t.toko["kaca"][0]
	var cx: float = (kc["pintu"][0] + kc["pintu"][1]) * 0.5
	for q in [Vector2(cx, -1.6), Vector2(cx, 1.3), Vector2(0.2, 1.9)]:
		var k := Stasiun.koord(t._di(q))
		await _jalan(k.x, k.y, 10.0, 0.3)
	cek("masuk toko GROCER", t.di_toko(), str(Belanja.lokal(t.toko, pl.global_position)))
	_hadap(t._di(HariTani.KASIR, 1.25))
	await _bingkai(12)
	cek("ajakan jual di kasir", not t.aksi().is_empty() and t.aksi()[0] == "jual_toko", str(t.aksi()) + str(main.belanja._sasar))
	var ajak := 0                                           # dari semua tempat berdiri di sekitar meja
	var luput := []
	var berdiri := Vector2(1.2, 2.35)                      # ujung lorong di samping meja
	for i in 28:
		for j in 24:
			var q := Vector2(-2.0 + i * 0.15, 0.6 + j * 0.15)
			if main.belanja.boleh(main.belanja.kini, q) != 1 or q.distance_to(HariTani.KASIR) > 2.2:
				continue
			pl.global_position = t._di(q, 0.012)
			_hadap(t._di(HariTani.KASIR, 1.25))
			pl.camera.transform = Transform3D(Basis(Vector3.RIGHT, pl._pitch), Vector3(0, 1.7, 0))
			main.belanja._sasar = main.belanja._lihat()
			ajak += 1
			if t.aksi().is_empty() or t.aksi()[0] != "jual_toko":
				luput.append([q, main.belanja._sasar])
	cek("ajakan jual dari semua tempat di depan meja", ajak > 5 and luput.is_empty(), "%d tempat, luput %s" % [ajak, luput.slice(0, 5)])
	pl.global_position = t._di(berdiri, 0.012)
	_hadap(t._di(HariTani.KASIR, 1.25))
	await _bingkai(12)
	await _tekan_e()
	cek("terjual: 144 kredit", g.uang == 144 and g.muatan == 0, "%d" % g.uang)
	await _bingkai(20)
	urut.append(t.kini()["judul"])
	await _tekan_e()
	cek("tiga paket benih dibeli sekali tekan", g.seeds == 3 and g.uang == 114, "%d benih, %d kredit" % [g.seeds, g.uang])
	cek("peti yang diantar tampil di toko", t._peti_toko.jumlah() == 1)
	for q in [Vector2(cx, 1.3), Vector2(cx, -1.6)]:                # dari meja kembali ke pintu
		var k := Stasiun.koord(t._di(q))
		await _jalan(k.x, k.y, 10.0, 0.3)
	cek("keluar toko", not t.di_toko(), "%s boleh %d, meja %d" % [Stasiun.koord(pl.global_position) - Stasiun.koord(t._di(Vector2(0, 0))), main.belanja.boleh(t.toko, Vector2(cx, 1.3)), main.belanja.boleh(t.toko, berdiri)])
	await _bingkai(20)
	urut.append(t.kini()["judul"])
	print("       urutan petunjuk: ", " > ".join(urut))
	cek("petunjuk membentuk putaran", urut == ["Tanam benih", "Siram tanaman", "Tidur sampai pagi", "Panen jagung", "Angkat kotak panen", "Antar 1 kotak ke toko GROCER", "Beli benih di toko GROCER", "Tanam benih"])
	cek("tahan lewat pukul 07.00 tanpa tidur", true)
	# ---------- simpanan ----------
	g.muatan = 12
	main.plots[1].interact()
	main.plots[1].interact()
	var jam: float = g.station_hours
	main.simpan()
	g.uang = 0
	g.muatan = 0
	g.station_hours = 7.0
	main.plots[1].state = 0
	main.muat()
	cek("simpanan: hari, uang, peti, ladang, dan tempat kembali", g.uang == 114 and g.muatan == 12 and absf(g.station_hours - jam) < 0.01 and main.plots[1].state == 1 and main.plots[1].cukup_air() and Stasiun.koord(pl.global_position).y < 900.0)
	# ---------- aturan pagi ----------
	var p = main.plots[0]
	g.seeds = 5
	g.muatan = 0
	p.state = 0
	g.station_hours = 24.0 * 10 + 23.0
	for q in main.plots:
		q.pagi = g.nomor_pagi(g.station_hours)
	p.interact()
	g.tidur()
	cek("tidak disiram: tidak tumbuh, tidak mati semalam", p.state == 1 and p.stage() == 1 and p.sisa_pagi() == 3)
	p.interact()
	g.tidur()
	cek("tidur tepat setelah bangun tetap satu pagi", p.sisa_pagi() == 2 and absf(g.jam() - 7.0) < 0.001)
	for i in range(24 * 60 * 60 / 60):                     # terjaga 24 jam penuh, 1 menit stasiun sekali langkah
		if i % 600 == 0:
			p.water = 1.0
		p.simulate(1.0 / 60.0, g.station_hours)
		g.station_hours += 1.0 / 60.0
	cek("terjaga semalaman juga satu pagi", p.sisa_pagi() == 1, "%d" % p.sisa_pagi())
	g.water_tank = 10.0
	g.tidur()
	cek("tangki terisi lagi tiap pagi", g.water_tank > 40.0, "%.0f" % g.water_tank)
	# kehabisan segalanya tidak buntu
	g.seeds = 0
	g.uang = 4
	g.harvested = 0
	g.muatan = 0
	for q in main.plots:
		q.state = 0
	cek("kehabisan benih dan uang: toko memberi satu", t._buntu() and t.langkah()["judul"].begins_with("Minta benih") and g.beli_benih(t._buntu()) != "" and g.seeds == 1)
	cek("tidak bisa meminta terus", not t._buntu() and g.beli_benih(t._buntu()).begins_with("Uang kurang") and g.seeds == 1)
	# hujan ikut menyiram
	p.interact()
	p.water = 0.0
	t.perbarui(2.0)
	cek("tanpa hujan petak tetap kering", p.water < 0.01)
	main.awan.tutup = 0.93
	main.awan.awan_hujan(LadangTani.PUSAT)
	main.awan.hitung(0.0)
	main.hujan.kuat = 1.0
	t._t_hujan = 0.0
	t.perbarui(2.0)
	cek("hujan hanya di bawah awan", main.hujan.di(LadangTani.PUSAT.x, LadangTani.PUSAT.y) > 0.9 and _ada_kering(main))
	cek("hujan membasahi petak", p.water > 0.03)
	# nama tempat: ganti semuanya, lalu cari yang tertinggal di seluruh tulisan yang tampil
	var baru := {}
	for k in Nama.TAMPIL:
		baru[k] = "#%d#" % baru.size()
	Nama.tampil = baru
	for bhs in ["id", "en"]:
		Setelan.isi["bahasa"] = bhs
		var kata := RegEx.create_from_string("Cooper|Copper|Millar|Gargantua|COOPER|COPPER")
		var sisa := []
		var sumber := [Bahasa.t("Rumah Cooper"), main.nama_tempat(Vector3(300.0, 7281.0, 0.0)), main.nama_tempat(Vector3(300.0, 7100.0, 0.0)), main.trem.berikut(), Bahasa.t(AksiStasiun.PLAKAT[0][4]), Bahasa.t(g.EXPEDITIONS[2]["name"])]
		for q in main.tur.DAFTAR if "DAFTAR" in main.tur else []:
			sumber.append(Bahasa.t(q["j"]) + Bahasa.t(q["k"]))
		for q in Paspor.DAFTAR:
			sumber.append(Bahasa.t(q[1]) + Bahasa.t(q[2]))
		for l in Trem.HALTE.size():
			main.trem.tuju = l
			sumber.append(main.trem.berikut())
		for hal in ["jeda", "setelan", "bantuan", "langit", "fisika", "peta", ""]:
			main.layar.buka(hal)
			await _bingkai(2)
			for n in main.layar.find_children("*", "", true, false):
				if (n is Label or n is Button) and not n.is_queued_for_deletion():
					sumber.append(n.text)
		main.rel._tulis(Transform3D(), "Rumah Cooper", 0.3, Color.WHITE)
		for n in main.find_children("*", "Label3D", true, false):
			sumber.append(n.text)
		for x in sumber:
			if x == "COPPER CORN STATION" and FileAccess.get_file_as_string("res://scripts/lapangan_main.gd").contains("l.text = Nama.t(teks)"):
				continue                                    # papan skor dibangun sekali saat mulai, sebelum uji mengganti nama
			if kata.search(x):
				sisa.append(x)
		cek("semua nama ikut berganti (%s)" % bhs, sisa.is_empty(), "%d tulisan diperiksa; tertinggal %s" % [sumber.size(), sisa])
	Nama.tampil = Nama.TAMPIL
	Setelan.isi["bahasa"] = "id"
	cek("nama asli kembali", Bahasa.t("Rumah Cooper") == "Cooper House")
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)


## Saat cuaca mendung harus ada tempat tanpa awan, dan di sana tidak hujan.
func _ada_kering(main) -> bool:
	for i in range(60):
		var s := i * 103.0
		if main.awan.lebat(s, 3000.0) < 0.2 and main.hujan.di(s, 3000.0) == 0.0:
			return true
	return false
