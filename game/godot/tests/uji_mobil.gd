extends Node
## Uji mobil parkir yang dikemudikan: masuk, gerak, tabrakan, spion, keluar, dan ditinggal di tempat baru (tanpa layar):
##   godot --headless --path game/godot res://tests/uji_mobil.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func langkah(n: int) -> void:
	for i in range(n):
		await get_tree().physics_frame


## Semua mobil parkir satu jenis di kota (versi web).
func daftar(pt: Peta, nm: String) -> Array:
	var r := []
	var d: PackedFloat32Array = pt._set[nm]["data"]
	var baru := {}                                            # mobil perumahan (mobil_rumah.gd) menghadap ke segala arah; ujinya di uji_sebar_mobil
	var q := MobilRumah.data()
	for i in range(0, q.size(), 7):
		baru[Vector2i(Vector2(Stasiun.bungkus(q[i + 1]), q[i + 2]).round())] = true
	for i in range(0, d.size(), 16):
		var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
		if not baru.has(Vector2i(Vector2(Stasiun.bungkus(k.x), k.y).round())):
			r.append(Vector2(k.x, k.y))
	return r


## Berdiri di sisi kanan mobil parkir terdekat dari titik itu, menghadapnya.
func datangi(main: Node, p: Vector2, geser := 1.9) -> void:
	main.player.pindah(p.x - geser, p.y, 90.0)
	main.peta._antre.clear()
	main.peta.perbarui(main.player.global_position, true)
	await langkah(6)


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	var pl = main.player
	var pt: Peta = main.peta
	var m: Mobil = main.mobil
	# enam jenis bisa dimasuki; ukuran model sama dengan versi web
	var ukur := {"p_r22carP": [2.2, 1.45], "p_r24carP1": [2.0, 1.48], "p_r24carP2": [2.3, 1.80], "p_r24carP3": [2.5, 2.08], "p_r24carP4": [2.65, 1.78]}
	for nm in PerabotKota.MOBIL:
		var q: Dictionary = MobilAset.ambil(PerabotKota.MOBIL[nm])
		var kt: AABB = q["badan"].get_aabb()
		cek("ukuran %s sesuai web" % PerabotKota.MOBIL[nm], absf(kt.size.z * 0.5 - ukur[nm][0]) < 0.10 and absf(kt.end.y - ukur[nm][1]) < 0.06, "panjang %.2f m, tinggi %.2f m, lebar %.2f m" % [kt.size.z, kt.end.y, kt.size.x])
	var masuk := 0
	for nm in PerabotKota.MOBIL:
		var l := daftar(pt, nm)
		await datangi(main, l[l.size() / 2])
		var t = pl.target()
		if t == m and m._dekat["jenis"] == PerabotKota.MOBIL[nm]:
			t.interact()
			masuk += 1 if m.dikendarai and pl.kendaraan == m and m.visible else 0
			await langkah(5)
			m.turun(true)
		await langkah(3)
	cek("lima bentuk mobil bisa dimasuki", masuk == 5, "%d dari 5" % masuk)
	var tx := daftar(pt, PerabotKota.LAMPU_TAKSI)
	await datangi(main, tx[tx.size() / 2])
	if pl.target() == m:
		m.interact()
	cek("taksi terbaca sebagai taksi", m.dikendarai and m.taksi)
	m.turun(true)
	await langkah(3)
	# membelakangi mobil: tidak ditawari
	var l1 := daftar(pt, "p_r22carP")
	var p0: Vector2 = l1[l1.size() / 3]
	await datangi(main, p0)
	pl.pindah(p0.x - 1.9, p0.y, 270.0)
	await langkah(8)
	cek("membelakangi mobil tidak ditawari", pl.target() == null)
	# masuk, mobil hilang dari daftar parkir dan kotaknya terbuka
	await datangi(main, p0)
	pl.target()
	var d0: Dictionary = m._dekat
	m.interact()
	await langkah(4)
	var ada: Dictionary = pt.perabot.mobil_dekat(p0.x - 1.9, p0.y, PI / 2.0)
	cek("mobil yang dipakai hilang dari tempat parkir", m.dikendarai and (ada.is_empty() or Vector2(ada["s"], ada["za"]).distance_to(p0) > 0.5))
	var cm: Transform3D = pl.camera.global_transform
	var lk := m.global_transform.affine_inverse() * cm.origin
	cek("kamera di kursi kanan, menghadap ke depan", lk.x < -0.3 and lk.x > -0.45 and lk.y > 1.1 and lk.y < 1.3 and (-cm.basis.z).dot(m.global_basis.z) > 0.95, "mata %.2f, %.2f, %.2f m" % [lk.x, lk.y, lk.z])
	m.turun(true)
	await langkah(3)
	# jalan aspal lurus: gas, rem, mundur, belok
	var sj := 4.0
	m.taruh_uji(sj, 1100.0, 0.0)
	await langkah(10)
	cek("mobil dipindah ke jalan uji", m.dikendarai and pt.jenis_tanah(sj, 1100.0) == "keras")
	m.gas_uji = 1.0
	var t0 := 0.0
	var t100 := 0.0
	for i in range(60 * 24):
		await get_tree().physics_frame
		t0 += 1.0 / 60.0
		if t100 == 0.0 and m.v >= 100.0 / 3.6:
			t100 = t0
	cek("laju biasa mendekati 33,4 m/s", m.v > 31.0 and m.v <= 33.4, "%.1f m/s, 0 ke 100 km/jam %.1f s, gigi %d" % [m.v, t100, m.gigi])
	cek("jalan lurus tetap lurus", absf(Stasiun.bungkus(m.s - sj)) < 0.4, "geser %.2f m" % Stasiun.bungkus(m.s - sj))
	var z0 := m.za
	var v0 := m.v
	m.gas_uji = -1.0
	var n := 0
	while m.v > 0.0 and n < 500:
		await get_tree().physics_frame
		n += 1
	cek("rem penuh berhenti wajar", m.za - z0 > v0 * v0 / (2.0 * 8.4) and m.za - z0 < v0 * v0 / (2.0 * 7.0), "%.1f m dari %.0f km/jam" % [m.za - z0, v0 * 3.6])
	await langkah(260)
	cek("mundur paling cepat 4,2 m/s", m.v < -3.0 and m.v >= -4.21, "%.2f m/s" % m.v)
	m.gas_uji = 0.0
	await langkah(150)
	m.arah = 0.0
	m.gas_uji = 1.0
	await langkah(160)
	m.belok_uji = 1.0
	await langkah(40)
	var up := Stasiun.atas(m.global_position)
	var kanan := Vector3(0, 0, 1).rotated(up, m.arah).rotated(up, -PI / 2.0)
	cek("belok kanan, badan rebah ke kiri", m.yaw < -0.1 and m.global_basis.y.dot(kanan) < -0.01, "laju belok %.2f rad/s, rebah %.1f derajat" % [m.yaw, rad_to_deg(m.miring)])
	var st: Vector3 = m._setir.basis.y
	cek("setir berputar searah belokan", st.x < -0.3, "puncak setir ke x %.2f" % st.x)
	m.belok_uji = 0.0
	m.gas_uji = -1.0
	while m.v > 0.05:
		await get_tree().physics_frame
	m.gas_uji = 0.0
	# kamera belakang
	m.tombol(KEY_V)
	await langkah(2)
	lk = m.global_transform.affine_inverse() * pl.camera.global_transform.origin
	cek("V: kamera di belakang mobil", lk.z < -5.0 and lk.y > 1.5, "%.1f m di belakang, tinggi %.1f m" % [-lk.z, lk.y])
	m.tombol(KEY_V)
	# keluar di kanan mobil, lalu mobil jadi mobil parkir di tempat baru
	m.v = 6.0
	cek("tidak bisa keluar saat melaju", not m.turun() and m.dikendarai)
	m.v = 0.0
	var tinggal := Vector2(m.s, m.za)
	var arah_m := m.arah
	m.tombol(KEY_E)
	await langkah(20)
	var k := Stasiun.koord(pl.global_position)
	var dd := Vector2(Stasiun.bungkus(k.x - tinggal.x), k.y - tinggal.y)
	var ke_kanan := dd.dot(Vector2(-cos(arah_m), sin(arah_m)))
	cek("keluar lewat pintu kanan", not m.dikendarai and pl.kendaraan == null and ke_kanan > 1.2 and ke_kanan < 1.8, "%.2f m di kanan" % ke_kanan)
	pl.pindah(k.x, k.y, rad_to_deg(atan2(-dd.x, -dd.y)))
	await langkah(8)
	cek("mobil yang ditinggal bisa dikemudikan lagi", pl.target() == m and Vector2(m._dekat["s"], m._dekat["za"]).distance_to(tinggal) < 0.05)
	pl.gerak_uji = Vector2(0, -1)
	await langkah(90)
	pl.gerak_uji = Vector2.ZERO
	k = Stasiun.koord(pl.global_position)
	cek("mobil yang ditinggal menahan pemain", Vector2(Stasiun.bungkus(k.x - tinggal.x), k.y - tinggal.y).length() > 0.9)
	# tetap ada setelah pemain pergi jauh lalu kembali
	main.ke_tempat("cooper")
	await langkah(5)
	pl.pindah(tinggal.x - cos(arah_m) * 1.6, tinggal.y + sin(arah_m) * 1.6, rad_to_deg(atan2(cos(arah_m), -sin(arah_m))))
	pt.perbarui(pl.global_position, true)
	await langkah(8)
	cek("mobil masih di sana setelah pemain pergi dan kembali", pl.target() == m)
	await datangi(main, p0)
	ada = pt.perabot.mobil_dekat(p0.x - 1.9, p0.y, PI / 2.0)
	cek("tempat parkir asal tetap kosong", ada.is_empty() or Vector2(ada["s"], ada["za"]).distance_to(p0) > 0.5)
	# menabrak mobil parkir lain
	var pa: Vector2
	var sisi := 0.0
	for i in range(l1.size() / 2 + 3, l1.size()):              # mobil parkir yang lorong di depan atau belakangnya kosong
		pa = l1[i]
		await datangi(main, pa)
		var bebas := {1.0: true, -1.0: true}
		var ada_dia := false
		for x in pt._kol_aktif:
			for c in pt._kol_aktif[x].get_children():
				var kc := Stasiun.koord(c.global_position)
				var dx := Stasiun.bungkus(kc.x - pa.x)
				ada_dia = ada_dia or (absf(kc.y - pa.y) < 0.3 and absf(dx) < 0.3)
				if absf(kc.y - pa.y) < 2.2 and absf(dx) > 0.5 and absf(dx) < 16.0:
					bebas[signf(dx)] = false
		sisi = 0.0 if not ada_dia else 1.0 if bebas[1.0] else -1.0 if bebas[-1.0] else 0.0
		if sisi != 0.0:
			break
	await datangi(main, l1[l1.size() / 2 - 40])                   # mobil yang dikemudikan harus mobil lain, bukan yang akan ditabrak
	if not m.dikendarai:
		m.taruh_uji(l1[l1.size() / 2 - 40].x, l1[l1.size() / 2 - 40].y, 0.0)
	m.taruh_uji(pa.x + 14.0 * sisi, pa.y, -PI / 2.0 * sisi)
	m.gas_uji = 1.0
	var tb := 0.0
	for i in range(240):
		await get_tree().physics_frame
		tb = maxf(tb, m.guncang)
	m.gas_uji = 0.0
	var jr := absf(Stasiun.bungkus(m.s - pa.x))
	cek("mobil parkir lain menghentikan mobil", tb > 0.2 and jr > 3.4 and jr < 7.0, "berhenti %.2f m dari pusatnya, guncang %.2f" % [jr, tb])
	# C keluar, lalu C memanggil motor seperti biasa
	m.v = 0.0
	main.mobil.turun()
	await langkah(20)
	main.motor.ganti()
	cek("motor tetap bisa dipakai sesudahnya", main.motor.dikendarai and not m.dikendarai)
	main.motor.turun(true)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
