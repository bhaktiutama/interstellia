extends Node
## Uji usaha antar panen tahap demi tahap: satu kotak, beberapa kotak, satu pikap penuh; uang, riwayat, lahan sewa, dan simpanan.
##   godot --headless --fixed-fps 60 --path game/godot res://tests/uji_usaha.tscn

var gagal := 0
var main: Node
var pl
var t: HariTani
var g


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


var kata := {}                                            # semua tulisan yang sempat tampil, untuk diperiksa terjemahannya


func _bingkai(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame
		if t and i % 5 == 0:
			var L := t.kini()
			for x in [L.get("judul", ""), L.get("ket", "")]:
				kata[x] = 1
			var a := t.aksi()
			if not a.is_empty():
				kata[a[1]] = 1
			var q = pl.target()
			if q and q.has_method("prompt"):
				kata[q.prompt()] = 1


func _periksa_kata() -> void:
	for b in Usaha.daftar_beli():
		kata[b["nama"]] = 1
		kata[b["ket"]] = 1
	for k in Armada.TULIS.values() + ["Pikap %d berangkat membawa %d kotak ke %s.", "Pikap %d menjual %d kotak ke %s: %d kredit, upah sopir %d.", "Pikap %d dan sopirnya siap di samping ladang. Tujuannya dipilih di buku usaha.", "Pikap dengan sopir", "Mengantar sendiri, sampai 16 kotak sekali jalan. Upah sopir 40 kredit tiap antaran.", "Pikap 2 dan sopir", "Antar ke Harvest Mill", "Tidak mengantar"]:
		kata[k] = 1
	for k in Antarmuka.KODE_BUKU.values():
		kata[k] = 1
	Setelan.isi["bahasa"] = "en"
	var indo := RegEx.create_from_string("(?i)\\b(kotak|lahan|ladang|kredit|benih|beli|jual|muat|panen|tekan|paket|sisa|pagi|dengan|sudah|untuk|yang|ke|di|dan|uangmu|jagung|gandum|kedelai|sorgum|pikapmu|toko|pasar|pabrik|sopir|satu|lagi|siram|petak)\\b")
	var sisa := []
	for k: String in kata:
		if indo.search(Bahasa.t(k)):
			sisa.append(Bahasa.t(k))
	Setelan.isi["bahasa"] = "id"
	cek("semua tulisan usaha punya bahasa Inggris", kata.size() > 40 and sisa.is_empty(), "%d tulisan, tertinggal %s" % [kata.size(), sisa])


func _hadap(ke: Vector3) -> void:
	var up := Stasiun.atas(pl.global_position)
	var d: Vector3 = ke - (pl.global_position + up * 1.7)
	pl.arah = atan2(d.dot(Vector3(up.y, -up.x, 0.0)), d.z)
	pl._tegakkan()
	pl.angguk(clampf(asin(d.normalized().dot(up)), -1.4, 1.4))


func _tekan(k := KEY_E) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = true
	pl._unhandled_input(e)
	await _bingkai(3)


func _ke_tumpukan() -> void:
	pl.pindah(230.2, 7286.9, 0.0)
	await _bingkai(3)
	_hadap(t.tempat_peti() - Stasiun.atas(pl.global_position) * 0.4)
	await _bingkai(3)


func _ke_lahan(h: Lahan) -> void:
	pl.pindah(h.ukuran["s1"] + 1.2, (h.ukuran["za0"] + h.ukuran["za1"]) * 0.5, 270.0)
	_hadap(Stasiun.pos(h.ukuran["s1"] - 0.6, (h.ukuran["za0"] + h.ukuran["za1"]) * 0.5, 0.1))
	for i in 3:
		await get_tree().physics_frame
	await _bingkai(2)


## Berdiri di depan meja kasir toko GROCER.
func _ke_kasir() -> void:
	pl.global_position = t._di(Vector2(0.0, -2.0))
	main.peta.perbarui(pl.global_position, true)
	await _bingkai(6)
	for T in main.peta.kota.isi.terpasang():
		if (T["o"] as Vector3).distance_to(t.toko["o"]) < 0.5:
			main.belanja.taruh(T, Vector2(1.2, 2.35))
	pl.global_position = t._di(Vector2(1.2, 2.35), 0.012)
	_hadap(t._di(HariTani.KASIR, 1.25))
	await _bingkai(12)


func _ke_titik(o: Transform3D) -> void:
	pl.global_position = o * Vector3(-0.4, 0.05, 2.4)
	main.peta.perbarui(pl.global_position, true)
	await _bingkai(3)
	_hadap(o * (TitikJual.PAPAN + Vector3(0, 0.6, 0)))
	await _bingkai(4)


func _malam(n: int) -> void:
	for i in range(n):
		g.tidur()
		for p in main.plots:
			if not p is Lahan:
				p.water = 1.0
		await _bingkai(2)


func _riwayat() -> int:
	return g.buku.reduce(func(a: int, q: Array) -> int: return a + q[3], 0)


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _bingkai(3)
	pl = main.player
	t = main.tani
	g = GameState
	for s in [g.message, t.pesan, pl.interacted]:
		s.connect(func(x: String) -> void: kata[x] = 1)
	# ---------- hitungan ----------
	cek("lahan 1 sampai 4: 3, 6, 12, 24 kotak", range(4).map(func(i): return Usaha.tanaman_lahan(i) / 48) == [3, 6, 12, 24], str(range(4).map(func(i): return Usaha.tanaman_lahan(i))))
	var a := {"jagung": 100}
	var b := {}
	cek("pindah isi antar wadah tidak menambah atau menghilangkan", Usaha.pindah(a, b, 1) == 48 and a["jagung"] == 52 and b["jagung"] == 48 and Usaha.pindah(a, b, 3) == 52 and a.is_empty() and b["jagung"] == 100)
	# ---------- tahap 1: satu kotak ----------
	cek("mulai dengan satu kotak dan tanpa lahan sewa", g.kotak == 1 and g.lahan_milik == 0 and main.plots.size() == 3)
	for p in main.plots:
		p.interact()
		p.interact()
	await _malam(3)
	for p in main.plots:
		p.interact()
	cek("panen petak halaman: 36 tongkol, satu kotak", g.stok == {"jagung": 36} and g.kotak_pakai() == 1)
	await _ke_tumpukan()
	cek("ajakan angkat satu kotak", t.aksi() == ["angkat", "Angkat satu kotak (1 di sini)"], str(t.aksi()))
	await _tekan()
	await _ke_kasir()
	await _tekan()
	cek("satu kotak terjual 144 kredit", g.uang == 144 and g.muatan == 0, "%d" % g.uang)
	await _tekan()
	cek("benih untuk tiga petak", g.seeds == 3 and g.uang == 114)
	# ---------- buku usaha ----------
	main.layar.buka("usaha")
	await _bingkai(2)
	var tb: Array = main.layar.find_children("*", "Button", true, false).filter(func(q): return q.text == "60 kredit" and not q.disabled)
	cek("buku usaha: rak dan lahan 1 bisa dibeli, pikap belum", tb.size() == 2 and main.layar.find_children("*", "Button", true, false).any(func(q): return q.text == "900 kredit" and q.disabled), "%d" % tb.size())
	main.layar.buka("")
	t.beli("lahan")
	cek("lahan 1 disewa", g.lahan_milik == 1 and g.uang == 54 and main.plots.size() == 4)
	t.beli("pikap")
	cek("uang kurang: pikap tidak terbeli", g.pikap == 0 and g.uang == 54)
	cek("riwayat sama dengan uang", _riwayat() == g.uang, str(g.buku))
	# ---------- tahap 2: beberapa kotak ----------
	var h: Lahan = main.ladang.lahan[0]
	g.seeds = 15
	await _ke_lahan(h)
	cek("melihat lahan 1", pl.target() == h, str(pl.target()))
	await _tekan()
	cek("lahan 1 ditanami 12 paket", h.state == 1 and g.seeds == 3 and h.sisa == 144)
	await _bingkai(3)
	var d: PackedVector4Array = main.tumbuhan._lahan_d
	cek("shader ladang tahu lahan 1", d.size() == 1 and absf(d[0].x - 0.784) < 0.01 and d[0].y < 0.2, str(d))
	for p in main.plots:
		if not p is Lahan:
			p.interact()
			p.interact()
	await _malam(2)
	cek("dua pagi: belum siap, tinggi bertambah", h.state == 1 and h.sisa_pagi() == 1 and h.data_peta().y > 0.6)
	await _malam(1)
	cek("tiga pagi: siap panen", h.state == 2)
	await _ke_lahan(h)
	await _tekan()
	await _bingkai(60 * 8)
	cek("kotak kurang: panen berhenti, sisanya tetap di ladang", h.state == 2 and not h.memotong and g.stok["jagung"] == 48 and h.sisa == 96, "stok %s sisa %d" % [g.stok, h.sisa])
	g.uang = 200
	g.buku = [[1, "uji", 1, 200]]
	t.beli("kotak6")
	t.beli("rak")
	cek("kotak dan rak terbeli", g.kotak == 7 and g.rak_motor and g.uang == 98)
	await _tekan()
	await _bingkai(60 * 6)
	for p in main.plots:
		if not p is Lahan:
			p.interact()
	cek("panen lengkap: 180 tongkol dalam 4 kotak", g.stok["jagung"] == 180 and g.kotak_pakai() == 4 and h.state == 0, str(g.stok))
	await _bingkai(2)
	cek("tumpukan di samping ladang menggambar 7 kotak", main.ladang.tumpukan.jumlah() == 7)
	pl.pindah(233.0, 7288.0, 180.0)
	main.motor.ganti()
	await _bingkai(3)
	cek("dari jok motor: ajakan muat", main.motor.dikendarai and not t.aksi().is_empty() and t.aksi()[0] == "muat_motor", str(t.aksi()))
	await _tekan()
	cek("motor dengan rak memuat 3 kotak", Usaha.jml_kotak(g.muat["motor"]) == 3 and t.muatan.tumpuk["motor"].jumlah() == 3 and main.motor.dikendarai)
	main.motor.s = 24.0
	main.motor.za = 872.0
	main.motor.v = 0.0
	await _bingkai(2)
	main.motor.turun(true)
	await _ke_kasir()
	cek("toko hanya mau 2 kotak sehari", t.aksi()[1] == "Jual 2 kotak ke toko GROCER, 384 kredit", str(t.aksi()))
	var u0: int = g.uang
	await _tekan()
	cek("terjual 96, sisa 48 tetap di motor", g.uang == u0 + 384 and g.muatan == 48, "%d %s" % [g.uang, g.muat])
	cek("toko sudah cukup hari ini", t.aksi()[1].begins_with("Pembelian hari ini sudah penuh"), str(t.aksi()))
	await _malam(1)
	await _bingkai(20)
	cek("besok toko membeli lagi", t.aksi()[0] == "jual_toko", str(t.aksi()))
	await _tekan()
	cek("semua terjual, riwayat sama dengan uang", g.muatan == 0 and _riwayat() == g.uang and g.uang == u0 + 576)
	# ---------- mobil pinjaman ----------
	g.stok = {"jagung": 200}
	main.mobil.taruh_di("p_r22carP", 233.0, 7287.0, 0.0, PackedFloat32Array([0.4, 0.05, 0.05, 0.0]))
	pl.pindah(234.6, 7287.0, 270.0)
	await _bingkai(8)
	await _tekan()
	cek("masuk mobil pinjaman", main.mobil.dikendarai and not main.mobil.milik and main.mobil.jenis == "sedan")
	await _tekan()
	cek("mobil pinjaman memuat 4 kotak tanpa turun", main.mobil.dikendarai and Usaha.jml_kotak(g.muat["mobil"]) == 4, str(g.muat))
	await _tekan()
	await _bingkai(3)
	cek("E sekali lagi: keluar, kotak tetap di mobil", not main.mobil.dikendarai and g.mobil_pos.size() == 3 and t.muatan.tumpuk["mobil"].visible)
	await _ke_tumpukan()
	cek("turunkan lagi dari mobil", t.aksi()[0] in ["turun_mobil", "muat_motor", "angkat"], str(t.aksi()))
	Usaha.pindah(g.muat["mobil"], g.stok, 99)
	# ---------- tahap 3: satu pikap ----------
	g.uang = 5000
	g.buku = [[1, "uji", 1, 5000]]
	for q in ["lahan", "lahan", "lahan", "pikap", "kotak6", "kotak6", "kotak6"]:
		t.beli(q)
	cek("empat lahan dan pikap", g.lahan_milik == 4 and g.pikap == 1 and main.plots.size() == 7 and g.pikap_pos.size() == 3 and _riwayat() == g.uang, "%d" % g.uang)
	g.seeds = 999
	for q: Lahan in main.ladang.lahan:
		q.interact()
	await _malam(3)
	g.kotak = 60
	for q: Lahan in main.ladang.lahan:
		q.interact()
	var lama := 0
	while main.ladang.lahan.any(func(q): return q.memotong) and lama < 60 * 40:
		await _bingkai(30)
		lama += 30
	cek("empat lahan: 45 kotak lebih dalam %d detik" % (lama / 60), g.stok["jagung"] == 200 + 2160, str(g.stok))
	await _ke_tumpukan()
	cek("pikap di dekat tumpukan: ajakan muat 16", t.aksi() == ["muat_pikap", "Muat 16 kotak ke pikap"], str(t.aksi()))
	await _tekan()
	await _bingkai(2)
	cek("bak pikap menggambar 16 kotak", t.muatan.tumpuk["pikap"].jumlah() == 16 and t.muatan.tumpuk["pikap"].visible)
	pl.pindah(236.2, 7291.5, 270.0)
	await _bingkai(8)
	await _tekan()
	cek("mengemudikan pikap sendiri", main.mobil.dikendarai and main.mobil.milik, str(main.mobil.jenis))
	main.mobil.s = 20.0
	main.mobil.za = 880.0
	main.mobil.v = 0.0
	await _bingkai(3)
	cek("kotak ikut pikap", t.muatan.tumpuk["pikap"].global_position.distance_to(main.mobil.global_position) < 1.0)
	main.mobil.turun(true)
	await _bingkai(3)
	cek("pikap terparkir di dekat toko, kotak terlihat", t.muatan.jarak("pikap", t._titik("toko")) < 60.0 and t.muatan.tumpuk["pikap"].visible, "%.0f m" % t.muatan.jarak("pikap", t._titik("toko")))
	await _ke_kasir()
	u0 = g.uang
	await _tekan()
	cek("menjual langsung dari bak pikap", g.uang == u0 + 384 and Usaha.jml_kotak(g.muat["pikap"]) == 14, "%d %s" % [g.uang - u0, g.muat])
	# ---------- pasar dan pabrik ----------
	for q in [["pasar", 8, 1152], ["tani", 6, 864]]:
		var ox: Transform3D = t.titik.titik[q[0]]["o"]
		if q[0] == "tani":
			g.muat["pikap"] = {"jagung": 6 * 48}
		else:
			g.muat["pikap"] = {"jagung": 14 * 48}
		var kq: Vector2 = t._titik(q[0])
		t.muatan._angkat_pikap()
		g.pikap_pos = [kq.x - 9.0, kq.y, 0.0]
		t.muatan._taruh_pikap()
		await _ke_titik(ox)
		cek("%s: ajakan jual %d kotak" % [q[0], q[1]], t.aksi()[0] == "jual_" + q[0] and t.aksi()[1].begins_with("Jual %d kotak" % q[1]), str(t.aksi()))
		u0 = g.uang
		await _tekan()
		cek("%s membayar %d" % [q[0], q[2]], g.uang == u0 + q[2], "%d" % (g.uang - u0))
		await _bingkai(20)
		cek("%s: kotak yang diantar terlihat, penerima ada" % q[0], t.titik.titik[q[0]]["tumpukan"].jumlah() == q[1] and main.orang.tamu_toko.size() > 0)
	g.muat["pikap"] = {"jagung": 16 * 48}
	t.muatan._angkat_pikap()
	var kp: Vector2 = t._titik("pabrik")
	g.pikap_pos = [kp.x - 8.0, kp.y, 0.0]
	t.muatan._taruh_pikap()
	await _ke_titik(t.titik.titik["pabrik"]["o"])
	u0 = g.uang
	await _tekan()
	cek("pabrik menerima satu pikap penuh, 1.536 kredit", g.uang == u0 + 1536 and g.muatan == 0, "%d" % (g.uang - u0))
	# ---------- tanaman lain ----------
	var lh: Array = main.ladang.lahan
	g.terjual = 5 * 48
	for q: Lahan in lh:
		q.from_dict({})
	cek("awalnya jagung saja", Usaha.terbuka() == ["jagung"] and lh[0].toggle_irrigation().begins_with("Baru jagung") and not t.ganti_benih(), str(Usaha.terbuka()))
	g.muat["pikap"] = {"jagung": 48}
	await _tekan()
	cek("gandum terbuka setelah 6 kotak terjual", Usaha.terbuka() == ["jagung", "gandum"] and t._kabar_benih == "", str(Usaha.terbuka()))
	g.terjual = 40 * 48
	cek("empat tanaman setelah 40 kotak", Usaha.terbuka() == Usaha.URUT)
	g.benih = {"jagung": 999}
	for i in range(1, 4):
		for _k in range(i):
			lh[i].toggle_irrigation()
	cek("G di lahan memilih tanaman", lh.map(func(q): return q.pilihan) == Usaha.URUT, str(lh.map(func(q): return q.pilihan)))
	g.uang = 3000
	g.stok = {}
	for i in range(1, 4):
		var kb: String = Usaha.URUT[i]
		cek("meja menawarkan benih %s" % kb, t.aksi()[0] == "benih" and t.aksi()[1].begins_with("Beli %d paket benih %s" % [lh[i].paket(), kb]), str(t.aksi()))
		u0 = g.uang
		await _tekan()
		cek("benih %s terbayar" % kb, g.benih[kb] == lh[i].paket() and g.uang == u0 - lh[i].paket() * int(Usaha.TANAMAN[kb]["benih"]))
	cek("G di meja mengganti benih", t.ganti_benih() and t.aksi()[1].contains("benih gandum"), str(t.aksi()))
	t.benih_pilih = ""
	for q: Lahan in lh:
		q.interact()
	await _malam(3)
	for q: Lahan in lh:
		q.interact()
	lama = 0
	while lh.any(func(q): return q.memotong) and lama < 60 * 40:
		await _bingkai(30)
		lama += 30
	cek("panen empat tanaman tidak tercampur", g.stok == {"jagung": 144, "gandum": 288, "kedelai": 576, "sorgum": 1152}, str(g.stok))
	g.jual_hari = {}
	g.muat["pikap"] = {}
	Usaha.pindah({"gandum": 192, "kedelai": 288, "sorgum": 288}, g.muat["pikap"], 16)
	await _bingkai(3)
	cek("isi campuran digambar di pikap", t.muatan.tumpuk["pikap"].jumlah() == 16 and t.muatan.tumpuk["pikap"]._mi.size() >= 3)
	u0 = g.uang
	await _tekan()
	cek("pabrik membeli biji-bijian, 3 kredit", g.uang == u0 + 768 * 3, "%d" % (g.uang - u0))
	g.muat["pikap"] = {"jagung": 14 * 48}
	# ---------- simpanan ----------
	var simpan := [g.uang, g.kotak, g.lahan_milik, g.stok.duplicate(), g.muat["pikap"].duplicate(), g.pikap_pos.duplicate(), g.buku.size(), main.ladang.lahan[2].state]
	main.simpan()
	g.uang = 0; g.kotak = 1; g.lahan_milik = 0; g.stok = {}; g.pikap = 0; g.buku = []
	main.ladang.atur_lahan()
	main.muat()
	await _bingkai(5)
	cek("simpanan: uang, kotak, lahan, muatan, pikap, riwayat", [g.uang, g.kotak, g.lahan_milik, g.stok, g.muat["pikap"]] == simpan.slice(0, 5) and absf(g.pikap_pos[1] - simpan[5][1]) < 0.01 and g.buku.size() == simpan[6] and main.plots.size() == 7, str([g.uang, g.kotak, g.lahan_milik, g.stok, g.muat]))
	var n := 0
	for id in main.peta.perabot._isi[Muatan.SET_PIKAP].get(PerabotKota.PINDAHAN, {}).values():
		n += id[1].size()
	cek("pikap tidak berlipat setelah dimuat ulang", n == 1, "%d" % n)
	t.beli("pulang")
	await _bingkai(3)
	cek("pikap dibawa pulang beserta isinya", t.muatan.jarak("pikap", LadangTani.PETI) < 14.0 and Usaha.jml_kotak(g.muat["pikap"]) == 14)
	g.from_dict({"station_hours": 100.0, "seeds": 2, "harvested": 30, "muatan": 24, "uang": 55, "storage_cap": 72, "terjual": 36})
	cek("simpanan lama terbaca", g.seeds == 2 and g.harvested == 30 and g.muatan == 24 and g.uang == 55 and g.kotak == 3 and g.lahan_milik == 0, "%d %d %d" % [g.harvested, g.muatan, g.kotak])
	_periksa_kata()
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
