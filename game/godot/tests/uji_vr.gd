extends Node
## Uji mode headset dengan headset tiruan (Monado, lihat docs/app/vr.md): gambar kedua mata, rig, tombol, menu, dan kenyamanan.
## Argumen: --out folder (simpan gambar mata), --jam N, --titik kunci,kunci (hanya memotret tempat itu; kunci atau nama:x:z:arah:angguk, angguk ke atas positif).

var main
var gagal := 0
var lolos := 0
var tk := TangkapMata.new()
var kosong := true                                         # dunia hanya digambar saat memotret, supaya uji tombol cepat
var kepala := Transform3D(Basis.IDENTITY, Vector3(0.12, 1.52, 0.08))


func cek(nama: String, ya: bool, ket := "") -> void:
	lolos += int(ya)
	gagal += int(not ya)
	print("%s  %s  %s" % ["LOLOS" if ya else "GAGAL", nama, ket])


func masuk(q: Dictionary, bingkai := 2) -> void:
	var d := {"kepala": kepala, "gerak": Vector2.ZERO, "lihat": Vector2.ZERO, "picu": 0.0, "picu_kiri": 0.0, "genggam": 0.0, "genggam_kiri": 0.0, "a": false, "b": false, "x": false, "y": false, "menu": false, "stik_kiri": false, "stik_kanan": false}
	d.merge(q, true)
	if kosong:
		d["kosong"] = true
	ModeVR.tiruan = d
	for i in range(bingkai):
		await get_tree().process_frame


func arg(n: String, b := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(n)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else b


## Tanpa benda pembentuk bayangan selama dunia tidak digambar: di prosesor tanpa GPU bayangan memakan sebagian besar waktu.
func bayangan(ya: bool) -> void:
	for l in main.find_children("*", "Light3D", true, false):
		(l as Light3D).shadow_caster_mask = 0xFFFFFFFF if ya else 0


func potret(nama: String) -> void:
	if arg("--out") == "":
		return
	kosong = false
	ModeVR.tiruan.erase("kosong")
	bayangan(true)
	for i in range(3):
		await get_tree().process_frame
	tk.hasil.clear()
	tk.minta = true
	while tk.hasil.size() < 2:
		await get_tree().process_frame
	var w := tk.hasil[0].get_width()
	var h := tk.hasil[0].get_height()
	var j := Image.create(w * 2 + 8, h, false, Image.FORMAT_RGBAH)
	j.blit_rect(tk.hasil[0], Rect2i(0, 0, w, h), Vector2i.ZERO)
	j.blit_rect(tk.hasil[1], Rect2i(0, 0, w, h), Vector2i(w + 8, 0))
	j.save_exr(arg("--out") + "/" + nama + ".exr")
	print("foto ", nama)
	kosong = true
	ModeVR.tiruan["kosong"] = true
	bayangan(false)


## Berjalan masuk lewat pintu toko terdekat memakai stik headset, lalu menatap ke dalam.
func _masuk_toko() -> void:
	var bl: Belanja = main.belanja
	var pl = main.player
	var T: Dictionary = {}
	for q in main.peta.kota.isi.terpasang():
		if q["kaca"][0]["sisi"] == 0 and (T.is_empty() or q["o"].distance_to(pl.global_position) < T["o"].distance_to(pl.global_position)):
			T = q
	var k: Dictionary = T["kaca"][0]
	var g: Vector3 = T["tr"] * Vector3((k["pintu"][0] + k["pintu"][1]) * 0.5, 0.0, 0.95 / Belanja._skala(T).y)
	var up := Stasiun.atas(g)
	var ar: Vector3 = -(T["tr"] as Transform3D).basis.z.normalized()
	var ks := Stasiun.koord(g)
	pl.pindah(ks.x, ks.y, rad_to_deg(atan2(ar.dot(Vector3(up.y, -up.x, 0.0)), ar.z)))
	kepala.basis = Basis.IDENTITY
	await masuk({}, 5)
	for i in range(40):
		await masuk({"gerak": Vector2(0, 1)}, 3)
		if not bl.kini.is_empty() and Belanja.lokal(T, pl.global_position).y * Belanja._skala(T).y > 1.0:
			break
	cek("stik: masuk toko lewat pintu", not bl.kini.is_empty(), "jenis %d" % T["jenis"])
	await masuk({}, 10)
	kepala.basis = Basis(Vector3.UP, 0.45)                # serong: di Monado dengan penggambar perangkat lunak, menghadap tepat melintang silinder macet (juga di versi sebelum ada toko)
	await masuk({}, 4)


func _ready() -> void:
	ModeVR.tiruan = {"kepala": kepala, "kosong": true}
	Setelan.muat()
	if arg("--mutu") != "":
		Setelan.uji = true
		Setelan.isi["mutu"] = int(arg("--mutu"))
	Setelan.isi["vr_belok"] = 30
	Setelan.isi["vr_vinyet"] = 1
	Setelan.isi["vr_jalan"] = 0
	Setelan.isi["vr_tinggi"] = 0.0
	Setelan.isi["vr_resolusi"] = float(arg("--res", "4"))
	cek("headset ditemukan", ModeVR.siap())
	if not ModeVR.siap():
		get_tree().quit(1)
		return
	main = load("res://scenes/main.tscn").instantiate()
	get_tree().root.add_child.call_deferred(main)
	await get_tree().process_frame
	while not main.siap:
		await get_tree().process_frame
	GameState.station_hours = float(arg("--jam", "12"))
	GameState.speed = 0.0
	var vr: ModeVR = main.vr
	vr.kepala.compositor = Compositor.new()
	vr.kepala.compositor.compositor_effects = [tk]
	bayangan(false)
	await masuk({}, 4)
	if arg("--titik") != "":
		for q in arg("--titik").split(","):
			var u := String(q).split(":")
			if u.size() > 1:
				main.player.pindah(float(u[1]), float(u[2]), float(u[3]))
				main.peta.perbarui(main.player.global_position, true)
				kepala.basis = Basis(Vector3.RIGHT, deg_to_rad(float(u[4])))
				await masuk({}, 20)
				if u[0] == "toko":
					await _masuk_toko()
				if u.size() > 5:                               # nama:x:z:arah:angguk:N = N bingkai lagi sebelum memotret, N negatif sambil berjalan
					await masuk({"gerak": Vector2(0, 1)} if int(u[5]) < 0 else {}, absi(int(u[5])))
				await potret(u[0])
				continue
			main.ke_tempat(q)
			var tg := []
			for sg: float in [-1.0, 1.0]:
				tg.append(Transform3D(Basis(Vector3.UP, sg * -0.25) * Basis(Vector3.RIGHT, 0.75), kepala.origin + Vector3(sg * 0.17, -0.27, -0.42)))
			await masuk({"tangan": tg}, 6)
			await potret(q)
		get_tree().quit()
		return
	var pl = main.player
	cek("dua mata digambar di viewport sendiri", vr.vp.use_xr and main.get_viewport().disable_3d)
	var mata: Vector3 = vr.asal.global_transform * kepala.origin
	cek("mata pemain di tinggi mata game", mata.distance_to(pl.camera.global_position) < 0.02, "beda %.3f m" % mata.distance_to(pl.camera.global_position))
	cek("atas headset = ke sumbu silinder", vr.asal.global_basis.y.dot(Stasiun.atas(pl.global_position)) > 0.999)
	await potret("awal")
	# jalan dan lari
	var k0 := Stasiun.koord(pl.global_position)
	await masuk({"gerak": Vector2(0, 1)}, 2)
	await get_tree().create_timer(1.0).timeout
	cek("stik kiri: jalan 1,9 m/s", absf(pl.velocity.length() - 1.9) < 0.15, "%.2f m/s" % pl.velocity.length())
	await masuk({"gerak": Vector2(0, 1), "genggam": 1.0}, 2)
	await get_tree().create_timer(0.6).timeout
	cek("genggam kanan: lari 5 m/s", absf(pl.velocity.length() - 5.0) < 0.3, "%.2f m/s" % pl.velocity.length())
	cek("vinyet muncul saat bergerak", vr._vig > 0.2, "%.2f" % vr._vig)
	await masuk({}, 2)
	await get_tree().create_timer(0.8).timeout
	cek("vinyet hilang saat diam", vr._vig < 0.05, "%.2f" % vr._vig)
	cek("berpindah tempat", Stasiun.koord(pl.global_position).distance_to(k0) > 1.0)
	# belok patah: sekali per dorongan stik
	var a0: float = pl.arah
	await masuk({"lihat": Vector2(1, 0)}, 6)
	cek("belok patah 30 derajat", absf(rad_to_deg(wrapf(pl.arah - a0, -PI, PI)) + 30.0) < 0.5, "%.1f" % rad_to_deg(wrapf(pl.arah - a0, -PI, PI)))
	await masuk({}, 3)
	Setelan.isi["vr_belok"] = 0
	await masuk({"lihat": Vector2(1, 0)}, 6)
	cek("belok halus berlanjut", rad_to_deg(wrapf(a0 - pl.arah, -PI, PI)) > 31.0, "%.1f" % rad_to_deg(wrapf(pl.arah - a0, -PI, PI)))
	Setelan.isi["vr_belok"] = 30
	await masuk({}, 2)
	# arah jalan = kepala
	Setelan.isi["vr_jalan"] = 1
	var kiri := Transform3D(Basis(Vector3.UP, PI * 0.5), kepala.origin)
	await masuk({"gerak": Vector2(0, 1), "kepala": kiri}, 3)
	var arah_d: Vector3 = pl.arah_tombol()
	cek("arah jalan ikut kepala", arah_d.normalized().dot(Vector3.LEFT) > 0.99, str(arah_d))
	Setelan.isi["vr_jalan"] = 0
	await masuk({}, 2)
	# lompat
	await masuk({"a": true}, 2)
	await get_tree().create_timer(0.15).timeout
	cek("A: lompat", not pl.berpijak)
	await masuk({}, 2)
	await get_tree().create_timer(1.6).timeout
	# menu dengan sinar
	await masuk({"x": true}, 3)
	await masuk({}, 3)
	cek("X: menu VR terbuka", main.layar.layar == "vr")
	var jumlah: int = main.layar._halaman["vr"].find_children("*", "Button", true, false).size()
	cek("isi menu VR", jumlah >= 16, "%d tombol" % jumlah)
	var b0: String = main.awan.mode
	var tb: Button = null
	for b in main.layar._halaman["vr"].find_children("*", "Button", true, false):
		if (b as Button).text.begins_with(Bahasa.t("Cuaca")):
			tb = b
	var pt := tb.get_global_rect().get_center() / Vector2(vr.panel.size)
	var lt := vr._lembar.global_transform
	var sasar := lt * Vector3((pt.x - 0.5) * ModeVR.PANEL.x, (0.5 - pt.y) * ModeVR.PANEL.y, 0)
	var tangan: Vector3 = vr.asal.global_transform * (kepala.origin + Vector3(0.2, -0.35, -0.25))
	var sinar := Transform3D(Basis.looking_at(sasar - tangan, lt.basis.y), tangan)
	await masuk({"sinar": sinar}, 3)
	await potret("menu")
	await masuk({"sinar": sinar, "picu": 1.0}, 2)
	await masuk({"sinar": sinar}, 4)
	cek("sinar dan picu menekan tombol Cuaca", main.awan.mode != b0, "%s ke %s" % [b0, main.awan.mode])
	await masuk({"x": true}, 3)
	await masuk({}, 2)
	cek("X: menu tertutup", main.layar.layar == "")
	# tinggi mata dan pusatkan ulang
	Setelan.isi["vr_tinggi"] = 0.2
	await masuk({}, 2)
	var naik: Vector3 = vr.asal.global_transform * kepala.origin
	cek("tinggi mata +20 cm", absf((naik - pl.camera.global_position).dot(Stasiun.atas(naik)) - 0.2) < 0.02)
	Setelan.isi["vr_tinggi"] = 0.0
	var duduk := Transform3D(Basis(Vector3.UP, 0.7), Vector3(0.6, 1.1, -0.4))
	await masuk({"kepala": duduk, "y": true}, 3)
	await masuk({"kepala": duduk}, 2)
	var m2: Vector3 = vr.asal.global_transform * duduk.origin
	var dp: Vector3 = -(vr.asal.global_basis * duduk.basis).z
	cek("Y: pusatkan ulang dari kursi", m2.distance_to(pl.camera.global_position) < 0.05 and dp.dot(-pl.global_basis.z) > 0.99, "beda %.3f m" % m2.distance_to(pl.camera.global_position))
	await masuk({"y": true}, 3)
	await masuk({}, 2)
	# satu hari bertani dengan kendali tangan: tidur di ranjang, lalu jual di toko
	var tn: HariTani = main.tani
	var tunjuk := func(ke: Vector3) -> Transform3D:             # tangan kanan menunjuk ke titik itu
		var o_: Vector3 = vr.asal.global_transform * (kepala.origin + Vector3(0.2, -0.35, -0.25))
		return Transform3D(Basis.looking_at(ke - o_, Stasiun.atas(o_)), o_)
	var rm := Stasiun.di(300.0, 7300.0, main.peta.tinggi(300.0, 7300.0))
	var rj := tn.tempat_ranjang()
	var dr := rm * Vector3(-3.0, 0.25, -0.4)
	var kd := Stasiun.koord(dr)
	var kr := Stasiun.koord(rj)
	pl.pindah(kd.x, kd.y, rad_to_deg(atan2(Stasiun.bungkus(kr.x - kd.x), kr.y - kd.y)))
	pl.global_position = dr
	main.peta.perbarui(pl.global_position, true)
	await masuk({}, 4)
	var hari := GameState.day()
	await masuk({"sinar": tunjuk.call(rj)}, 3)
	cek("menunjuk ranjang: ajakan tidur", not tn.aksi().is_empty() and tn.aksi()[0] == "tidur", str(tn.aksi()))
	await masuk({"sinar": tunjuk.call(rj), "picu": 1.0}, 3)
	await masuk({}, 2)
	await get_tree().create_timer(8.0).timeout
	cek("picu di ranjang: tidur sampai pagi", GameState.day() == hari + 1 and tn.tidur < 0.0 and absf(fposmod(GameState.station_hours, 24.0) - 7.0) < 1.0, "hari %d ke %d, %s" % [hari, GameState.day(), GameState.clock_text()])
	cek("bangun berdiri di dalam rumah", pl.global_position.distance_to(rj) < 5.0 and pl.is_physics_processing(), "%.1f m dari ranjang" % pl.global_position.distance_to(rj))
	pl.global_position = tn._di(Vector2(0.0, -2.0))
	main.peta.perbarui(pl.global_position, true)
	await masuk({}, 6)
	for T in main.peta.kota.isi.terpasang():
		if (T["o"] as Vector3).distance_to(tn.toko["o"]) < 0.5:
			main.belanja.taruh(T, Vector2(1.2, 2.3))
	GameState.muatan = 36
	var uang0 := GameState.uang
	var ks := tn._di(HariTani.KASIR, 1.25)
	var up := Stasiun.atas(pl.global_position)
	var dk: Vector3 = ks - pl.global_position
	pl.arah = atan2(dk.dot(Vector3(up.y, -up.x, 0.0)), dk.z)
	pl._tegakkan()
	await masuk({}, 3)
	await masuk({"sinar": tunjuk.call(ks)}, 4)
	cek("menunjuk meja kasir: ajakan jual", not tn.aksi().is_empty() and tn.aksi()[0] == "jual_toko", str(tn.aksi()))
	await potret("kasir")
	await masuk({"sinar": tunjuk.call(ks), "picu": 1.0}, 3)
	await masuk({}, 3)
	cek("picu di kasir: panen terjual", GameState.uang == uang0 + 144 and GameState.muatan == 0, "%d kredit" % GameState.uang)
	main.belanja.keluar()
	# mobil
	var mb: Mobil = main.mobil
	var d: PackedFloat32Array = main.peta._set["p_r22carP"]["data"]       # sedan parkir di tengah daftar
	var i0 := d.size() / 32 * 16
	var sp := Stasiun.koord(Vector3(d[i0 + 3], d[i0 + 7], d[i0 + 11]))
	pl.pindah(sp.x - 1.9, sp.y, 90.0)
	main.peta._antre.clear()
	main.peta.perbarui(pl.global_position, true)
	await masuk({}, 8)
	await masuk({"picu": 1.0}, 3)
	await masuk({}, 2)
	if not mb.dikendarai:
		for t in range(3):
			await masuk({"picu": 1.0}, 3)
			await masuk({}, 3)
	cek("picu: masuk mobil", mb.dikendarai)
	for q in mb._spion.find_children("*", "Camera3D", true, false):      # spion menggambar dunia lagi: dimatikan selama uji tombol
		(q as Camera3D).cull_mask = 0
	if mb.dikendarai:
		await get_tree().create_timer(1.5).timeout
		await masuk({"picu": 1.0}, 2)
		await get_tree().create_timer(1.5).timeout
		cek("picu kanan: gas", mb.v > 1.0, "%.1f m/s" % mb.v)
		await potret("mobil")
		await masuk({"picu_kiri": 1.0}, 2)
		await get_tree().create_timer(1.5).timeout
		await masuk({"genggam": 1.0}, 3)
		await masuk({}, 10)
		cek("genggam kanan: keluar mobil", not mb.dikendarai)
	print("SELESAI  lolos %d  gagal %d" % [lolos, gagal])
	get_tree().quit(int(gagal > 0))
