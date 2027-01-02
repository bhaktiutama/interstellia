extends Node
## Foto pembanding dengan versi web dari titik kamera yang sama (lokasi SPOTS, mata 1,7 m, FOV 70, jam 10).
##   godot --path game/godot --resolution 1280x720 res://tests/foto_peta.tscn -- --out <folder> --titik cooper,nyc --jam 10


var _no_masuk := 0

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(k: String, d: String) -> String:
		var i := a.find(k)
		return a[i + 1] if i >= 0 else d
	var out: String = ambil.call("--out", "user://")
	var jam := float(ambil.call("--jam", "10"))
	var t0 := Time.get_ticks_msec()
	Setelan.uji = true
	Setelan.isi["otomatis"] = false                      # mutu dikunci: tanpa ini mesin foto yang lambat menurunkan mutu dan skala gambar sendiri
	Setelan.isi["skala_dinamis"] = false
	Setelan.isi["mutu"] = int(ambil.call("--mutu", "1"))
	if OS.get_cmdline_user_args().has("--benih"):           # letak benda acak yang tetap, untuk foto
		GameState.benih_rahasia = int(OS.get_cmdline_user_args()[OS.get_cmdline_user_args().find("--benih") + 1])
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	print("muat ", Time.get_ticks_msec() - t0, " ms")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	main.mesin.beku = true
	if a.has("--skala"):                                 # --skala 1.0:0  atau 0.85:2 = skala gambar dan MSAA (0, 2, 4), untuk membandingkan tepi benda
		var qs := String(ambil.call("--skala", "1:0")).split(":")
		get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if float(qs[0]) < 1.0 else Viewport.SCALING_3D_MODE_BILINEAR
		get_viewport().scaling_3d_scale = float(qs[0])
		get_viewport().msaa_3d = {0: Viewport.MSAA_DISABLED, 2: Viewport.MSAA_2X, 4: Viewport.MSAA_4X}[int(qs[1])]
	if a.has("--tanpa-ssao"):
		main.cahaya.env.ssao_enabled = false
	if a.has("--dekat"):                                 # --dekat 30:22 = jangkauan bingkai jendela bervolume dan batas model rincinya
		KotaDekat.jangkau = float(String(ambil.call("--dekat", "")).get_slice(":", 0))
		KotaDekat.lod0 = float(String(ambil.call("--dekat", "")).get_slice(":", 1))
		RumahDekat.faktor = float(String(ambil.call("--dekat", "")).get_slice(":", 2))
	GameState.speed = 0.0
	GameState.station_hours = jam
	if a.has("--tanpa-hud"):
		for c in main.get_children():
			if c is CanvasLayer and not a.has("--layar"):
				c.visible = false
	# --petak a,b,c: umur tiap petak dalam jam tumbuh (k = mati kering, b = busuk, 0 = kosong); --panen n: isi gudang
	var umur := String(ambil.call("--petak", "")).split(",", false)
	for i in range(mini(umur.size(), main.plots.size())):
		var p = main.plots[i]
		p.water = 0.8
		if umur[i] == "k" or umur[i] == "b":
			p.state = 3
			p.death_reason = "kering" if umur[i] == "k" else "busuk"
		elif float(umur[i]) > 0.0:
			p.growth_h = float(umur[i])
			p.state = 2 if p.growth_h >= 144.0 else 1
	GameState.harvested = int(ambil.call("--panen", "0"))
	if a.has("--robot"):                            # robot panen sudah dibeli, sedang memetik di petak ke-2
		GameState.has_robot = true
		main.ladang.robot.letak = Vector2(RobotPanen.DEPAN, LadangTani.PUSAT.y)
		main.ladang.robot.hadap = -PI / 2
		main.ladang.robot._antre = [[60.0, RobotPanen.RAIH]]
	for k in String(ambil.call("--titik", "cooper")).split(","):
		var hal := ""                          # nama@halaman: buka halaman itu (setelan, bantuan, peta, langit, fisika, jeda, mulai) di titik ini
		if k.contains("@") and not k.begins_with("@"):
			hal = k.get_slice("@", 1)
			k = k.get_slice("@", 0)
		if k.contains("#"):                    # titik#21: jam untuk titik ini saja
			jam = float(k.get_slice("#", 1))
			k = k.get_slice("#", 0)
			GameState.station_hours = jam
		var pakai := ""                        # titik!sedan: kemudikan mobil itu di titik ini saja
		if k.contains("!"):
			pakai = k.get_slice("!", 1)
			k = k.get_slice("!", 0)
		if main.motor.dikendarai and not a.has("--motor"):
			main.motor.turun(true)
		if main.mobil.dikendarai and not a.has("--mobil"):
			main.mobil.turun(true)
		if main.luar.aktif:
			main.luar.tutup()
		if k == "halaman":                     # petak tani di tepi ladang (tidak ada di web)
			main.player.pindah(231.3, 7280.2, 270.0, -4.0)
			main.peta.perbarui(main.player.global_position, true)
		elif k.contains(":R:"):                # nama:R:apt|tapak:lantai:x:z:arah:angguk, di dalam rumah pemain
			var rq := k.split(":")
			k = rq[0]
			for HH in main.rumah.daftar:
				if HH.id == rq[2]:
					main.rumah.masuk_ke(HH, int(rq[3]), float(rq[4]), float(rq[5]))
					HH.tv = int(ambil.call("--tv", "1"))
			main.player.arah = deg_to_rad(float(rq[6]))
			main.player._tegakkan()
			main.player.angguk(deg_to_rad(float(rq[7])))
			main.peta._antre.clear()
			main.peta.perbarui(main.player.global_position, true)
		elif k.contains(":P:"):                # nama:P:i, landasan helikopter rumah sakit ke-i dari atap sebelahnya
			var rs: Array = main.sipil.rumah_sakit[int(k.get_slice(":", 2))]
			k = k.get_slice(":", 0)
			main.player.pindah(rs[0] + 24.0, rs[1] - 9.0, 303.0, -22.0)
			main.player.set_physics_process(false)
			main.player.global_position += Stasiun.atas(main.player.global_position) * 31.0
			main.peta.perbarui(main.player.global_position, true)
		elif k.contains(":T:"):                # nama:T:ds:dz:h:arah:angguk, dari trem yang berhenti di halte New York
			var qt := k.split(":")
			k = qt[0]
			main.trem.za = 625.0
			main.player.pindah(float(qt[2]), 625.0 + float(qt[3]), float(qt[5]), float(qt[6]))
			main.player.set_physics_process(false)
			main.player.global_position += Stasiun.atas(main.player.global_position) * float(qt[4])
			main.peta.perbarui(main.player.global_position, true)
		elif k.contains(":H:"):                # nama:H:i:ds:dz:h:arah:angguk:detik, di halte bus ke-i dengan bus yang baru berhenti (ds searah laju, dz ke jalan)
			var qh := k.split(":")
			k = qh[0]
			var lj: LaluLintas.Lajur
			var hi := int(qh[2])
			for l in main.lalu.lajur:
				if hi >= 0 and hi < l.halte.size():
					lj = l
					break
				hi -= l.halte.size()
			var ht: Array = lj.halte[hi]
			main.player.pindah(ht[2] + float(qh[3]) * lj.dir, ht[3] + float(qh[4]) * lj.dir, float(qh[6]) + (0.0 if lj.dir > 0.0 else 180.0), float(qh[7]))
			main.player.set_physics_process(false)
			main.player.global_position += Stasiun.atas(main.player.global_position) * float(qh[5])
			main.peta.perbarui(main.player.global_position, true)
			for j: int in lj.bus:
				var bb: LaluLintas.Bus = lj.bus[j]
				lj.u[j] = ht[0]
				lj.v[j] = 0.0
				bb.si = hi
				bb.tunggu = 20.0
				bb.lat = 10.38
				break
			RenderingServer.render_loop_enabled = false
			var lama := 0.0
			while lama < float(qh[8]):
				await get_tree().process_frame
				lama += get_process_delta_time()
		elif k.contains(":L:"):                # nama:L:yaw:pitch:jarak:z, kamera luar
			var ql := k.split(":")
			k = ql[0]
			main.luar.buka()
			main.luar.yaw = deg_to_rad(float(ql[2]))
			main.luar.pitch = deg_to_rad(float(ql[3]))
			main.luar.jarak = float(ql[4])
			main.luar.jarak_t = main.luar.jarak
			main.luar.sasaran = Vector3(0, 0, float(ql[5]))
			main.luar.sasaran_t = main.luar.sasaran
			main.luar.otomatis = false
		elif k.contains(":"):                  # nama:s:za:h:arah:angguk, titik kamera bebas
			var q := k.split(":")
			main.player.pindah(float(q[1]), float(q[2]), float(q[4]), float(q[5]))
			main.player.set_physics_process(false)
			main.player.global_position += Stasiun.atas(main.player.global_position) * float(q[3])
			main.player.camera.fov = float(ambil.call("--fov", "70"))      # --fov 20: teropong, melihat bentuk jarak menengah pada tingkat rinci yang sebenarnya
			main.peta.perbarui(main.player.global_position, true)
			k = q[0]
		else:
			main.ke_tempat(k)
		if a.has("--motor") or pakai == "motor":                   # naik motor di titik itu; --laju m/s dan --belok hanya untuk foto
			main.motor.terparkir = false
			main.player.berpijak = true
			main.motor.naik()
			main.player.set_physics_process(true)
			main.motor.v = float(ambil.call("--laju", "0"))
			main.motor.belok_uji = float(ambil.call("--belok", "0"))
			main.motor.gas_uji = 0.6 if main.motor.v > 1.0 else 0.0
		if a.has("--mobil") or pakai not in ["", "motor"]:    # --mobil sedan|hatch|suv|van|pikap|taksi: kemudikan dari titik itu; --belakang kamera V; --toleh derajat
			var jn := String(ambil.call("--mobil", pakai))
			var nmx := PerabotKota.LAMPU_TAKSI if jn == "taksi" else String(PerabotKota.MOBIL.find_key(jn))
			var kp := Stasiun.koord(main.player.global_position)
			var ah: float = main.player.arah
			var dt: PackedFloat32Array = main.peta._set[nmx]["data"]
			var km2 := Stasiun.koord(Vector3(dt[3], dt[7], dt[11]))
			main.player.pindah(km2.x - 1.9, km2.y, 90.0)
			main.peta._antre.clear()
			main.peta.perbarui(main.player.global_position, true)
			main.mobil.taruh_uji(kp.x, kp.y, ah)
			main.player.set_physics_process(true)
			main.mobil.belakang = a.has("--belakang")
			main.mobil.v = float(ambil.call("--laju", "0"))
			main.mobil.belok_uji = float(ambil.call("--belok", "0"))
			main.mobil.gas_uji = 0.6 if main.mobil.v > 1.0 else 0.0
			main.mobil.toleh = deg_to_rad(float(ambil.call("--toleh", "0")))
			main.mobil.lihat = deg_to_rad(float(ambil.call("--lihat", "-5")))
		if a.has("--masuk"):                   # --masuk 22:0.6:1.2:180:-8 = di dalam toko terpasang terdekat berjenis itu: x, z model, arah terhadap ruangan, angguk
			var qa := String(ambil.call("--masuk", "0")).split(";")      # satu per titik, dipisah titik koma
			var qm := qa[mini(_no_masuk, qa.size() - 1)].split(":")
			_no_masuk += 1
			var bl: Belanja = main.belanja
			var pilih: Dictionary = {}
			for T in main.peta.kota.isi.terpasang():
				if T["jenis"] == int(qm[0]) and (pilih.is_empty() or T["o"].distance_to(main.player.global_position) < pilih["o"].distance_to(main.player.global_position)):
					pilih = T
			if not pilih.is_empty():
				bl.taruh(pilih, Vector2(float(qm[1]), float(qm[2])))
				var bs: Basis = pilih["tr"].basis
				var ar2 := -bs.z.normalized() * cos(deg_to_rad(float(qm[3]))) + bs.x.normalized() * sin(deg_to_rad(float(qm[3])))
				print("MASUK ", pilih["jenis"], " ", pilih["kaca"].map(func(q): return q["modul"]), " d ", bs.z.length(), " lokal ", Belanja.lokal(pilih, main.player.global_position), " balik ", bs.determinant() < 0.0, " kata ", main.peta.kota.isi.data(pilih["jenis"])["nama"])
				var up2 := Stasiun.atas(main.player.global_position)
				main.player.arah = atan2(ar2.dot(Vector3(up2.y, -up2.x, 0.0)), ar2.z)
				main.player._tegakkan()
				main.player.angguk(deg_to_rad(float(qm[4]) if qm.size() > 4 else -6.0))
		if a.has("--lobi"):                    # --lobi 1:0:1.5:180:-8 = di dalam gedung berlobi terdekat: perhentian lift, x dan z di kerangka lantai (x 999 = depan lift), arah (0 = menghadap ke dalam), angguk
			var qa := String(ambil.call("--lobi", "0")).split(";")
			var qm := qa[mini(_no_masuk, qa.size() - 1)].split(":")
			_no_masuk += 1
			var gd: GedungDalam = main.peta.kota.dalam
			main.peta.kota.perbarui(main.player.global_position, true)
			gd.perbarui(0.0, main.player.global_position, KotaDekat.jarak_toko, main.peta.kota._aktif.keys(), main.peta.kota._lobi)
			var g := gd._dekat(main.player.global_position, 60.0)
			if not g.is_empty():
				var tr_: Transform3D = g["L"]["tr"]
				var continue_ := false
				if int(qm[0]) < 0:                                # -1:x:jarak = berdiri di luar pintu
					gd.keluar()
					var kl := Stasiun.koord(tr_ * Vector3(g["r"]["px"] + float(qm[1]), 0, float(qm[2])))
					var ke := -tr_.basis.z
					var at := Stasiun.atas(tr_.origin)
					main.player.pindah(kl.x, kl.y, rad_to_deg(atan2(ke.dot(Vector3(at.y, -at.x, 0.0)), ke.z)))
					gd.lantai = g["L"]
				else: gd.taruh(g, mini(int(qm[0]), gd.perhentian(g).size() - 1), Vector2(float(qm[1]), float(qm[2])) if float(qm[1]) < 900.0 else Vector2(1e9, 0))
				var bs: Basis = gd.lantai["tr"].basis
				var ar2 := -bs.z * cos(deg_to_rad(float(qm[3]))) + bs.x * sin(deg_to_rad(float(qm[3])))
				var up2 := Stasiun.atas(main.player.global_position)
				main.player.arah = atan2(ar2.dot(Vector3(up2.y, -up2.x, 0.0)), ar2.z)
				main.player._tegakkan()
				main.player.angguk(deg_to_rad(float(qm[4]) if qm.size() > 4 else -6.0))
				if int(qm[0]) < 0:
					gd.lantai = {}
					continue_ = true
				if not continue_: print("LOBI ", gd.lantai["tema"], " ", gd.lantai["nx"], "x", gd.lantai["nz"], " W ", gd.lantai["W"] * 2.0, " D ", gd.lantai["D"], " ", gd.lantai["sel"], " henti ", gd.perhentian(g).map(func(h): return [h["nama"], h.get("nomor", 1)]))
		if a.has("--ruang"):                   # SPOILER: --ruang x:z:arah:angguk;...
			var qr := String(ambil.call("--ruang", "0")).split(";")
			var qs := qr[mini(_no_masuk, qr.size() - 1)].split(":")
			_no_masuk += 1
			if not main.rahasia.di_ruang:
				main.rahasia._masuk_ruang()
			main.player.global_position = Rahasia.kerangka_ruang() * Vector3(float(qs[0]), 0, -float(qs[1]))
			main.player.arah = PI - deg_to_rad(float(qs[2]))
			main.player._tegakkan()
			main.player.angguk(deg_to_rad(float(qs[3])))
		if a.has("--dek"):                     # --dek 0:3.0:1.6:0:180:-4 = aula di bawah Skyway: dek, x, z ke dalam, lantai (1 = galeri), arah (0 = menghadap ke dalam), angguk
			var qa := String(ambil.call("--dek", "0")).split(";")
			var qm := qa[mini(_no_masuk, qa.size() - 1)].split(":")
			_no_masuk += 1
			var dk: DekSkyway = main.dek
			dk.taruh(int(qm[0]), float(qm[1]), float(qm[2]), int(qm[3]))
			var bs: Basis = dk._T[int(qm[0])].basis
			var ar2 := -bs.z * cos(deg_to_rad(float(qm[4]))) + bs.x * sin(deg_to_rad(float(qm[4])))
			var up2 := Stasiun.atas(main.player.global_position)
			main.player.arah = atan2(ar2.dot(Vector3(up2.y, -up2.x, 0.0)), ar2.z)
			main.player._tegakkan()
			main.player.angguk(deg_to_rad(float(qm[5])))
		if a.has("--parkir"):                  # motor terparkir di depan kamera, --jarak meter
			var pm = main.player
			var arah0: float = pm.arah
			var km := Stasiun.koord(pm.global_position)
			main.motor.s = km.x + sin(arah0) * float(ambil.call("--jarak", "2.35"))
			main.motor.za = km.y + cos(arah0) * float(ambil.call("--jarak", "2.35"))
			main.motor.arah = arah0 + deg_to_rad(float(ambil.call("--sudut", "110")))
			main.motor.h = main.peta.tinggi(main.motor.s, main.motor.za)
			main.motor.visible = true
			main.motor.parkir()
		if a.has("--layar"):                   # jeda, setelan, bantuan, peta; peta:tab atau peta:tab:zoom
			var ql := String(ambil.call("--layar", "peta")).split(":")
			if ql.size() > 1:
				main.layar._tab = ql[1]
			if ql[0] == "mulai":
				main.buka_menu()
			else:
				main.layar.buka(ql[0])
			if ql.size() > 2:
				main.layar.peta_m.ke_saya()
				main.layar.peta_m.zoom = float(ql[2])
			k += "-" + ql[0]
		if hal != "":
			if hal == "mulai":
				main.buka_menu()
			else:
				main.layar.buka(hal)
			k += "-" + hal
		main.serangga._ada = 1.0
		Penutup.aktif = not a.has("--tanpa-penutup")
		if a.has("--basah"):                       # --basah 0.95 = jalan sesudah hujan
			main.hujan.paksa_basah(float(ambil.call("--basah", "0.95")))
		if a.has("--hujan"):                       # --hujan 0.9 = hujan sedang turun dari awan di atas titik foto; --awan-hujan ds,dza menggeser awannya
			var gs: PackedStringArray = String(ambil.call("--awan-hujan", "0,0")).split(",")
			var kh := Stasiun.koord(main.player.global_position)
			main.awan.mode = "mendung"
			main.awan._mode_lalu = "mendung"
			main.awan.tutup = 0.93
			main.awan.awan_hujan(Vector2(kh.x + float(gs[0]), kh.y + 130.0 + float(gs[1])))
			main.awan.hitung(0.0)
		if a.has("--nora"):                        # --nora baju,ekspresi,klip,jarak,putar,bidik,fov[,lirik];... satu per titik: Nora berdiri di depan kamera, kamera membidik tinggi itu
			_nora(main, String(ambil.call("--nora", "")).split(";"))
		RenderingServer.render_loop_enabled = false        # bingkai pemanasan tidak digambar: di prosesor tanpa GPU tiap gambar makan belasan detik
		for i in range(int(ambil.call("--bingkai", "8"))):
			await get_tree().process_frame
			if i == 1:                                   # orang di tempat baru dipilih sekali sedetik: tidak menunggu
				main.alun_orang._t = 0.0
				main.peta.kota.dalam._t_orang = 0.0
			if i < 5:                                    # bingkai tanpa gambar hanya beberapa milidetik: beri waktu untuk utas kerja orang dan lalu lintas
				OS.delay_msec(130)
		main.cahaya.perbarui(GameState.jam(), main.player.global_position, 0.0, main.awan.tutup, main.awan.pekat)      # mata sudah terbiasa dan kabut hutan sudah penuh, seperti sesudah beberapa detik di tempat itu
		RenderingServer.render_loop_enabled = true
		if a.has("--hujan") or a.has("--basah"):    # peta awan, hujan, dan basah dilukis dulu beberapa bingkai tanpa menggambar dunianya
			var hj: Hujan = main.hujan
			var kuat := float(ambil.call("--hujan", "0.0"))
			get_viewport().disable_3d = true
			main.awan._perbarui_peta(true)
			for i in range(6):
				await get_tree().process_frame
				hj.kuat = kuat
				hj._lukis_peta(GameState.jam())
				hj._kanvas[hj._giliran][1].set_shader_parameter("naik", 1.0)
			hj.basah = maxf(kuat, float(ambil.call("--basah", "0.0")))
			hj.lokal = hj.di(Stasiun.koord(main.player.global_position).x, Stasiun.koord(main.player.global_position).y) / maxf(kuat, 0.01)
			hj.alas(main.peta, Stasiun.koord(main.player.global_position))
			print("HUJAN kuat %.2f di sini %.2f lebat %.2f" % [hj.kuat, hj.lokal, main.awan.lebat(Stasiun.koord(main.player.global_position).x, Stasiun.koord(main.player.global_position).y)])
			get_viewport().disable_3d = false
		if a.has("--ambil"):                       # ambil barang yang sedang dilihat di toko dan pegang di depan mata
			print("AMBIL ", main.belanja.aksi(), " ", main.belanja.lakukan())
			main.belanja._t_tangan = 0.4
		for i in range(int(ambil.call("--gambar", "2"))):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(out.path_join("gd-%s%s.png" % [k, "" if jam < 18.0 else "-malam"]))
		var r := RenderingServer
		if a.has("--bedah"):                       # --bedah = segitiga tiap kelompok yang benar-benar digambar (terlihat dan bayangan)
			await _bedah(main)
		if a.has("--banding"):
			await _banding(String(ambil.call("--banding", "")))
		if a.has("--gpu-bedah"):                   # bersama --gpu-profile: waktu GPU tanpa benda bershader itu, satu per satu (ringkasan /tmp/ring.py)
			await _gpu_bedah()
		if a.has("--cari"):                        # --cari p_planter: letak benda peta itu yang terdekat dari kamera
			var bd: PackedFloat32Array = main.peta._set[String(ambil.call("--cari", ""))]["data"]
			var dk := []
			for i in range(0, bd.size(), 16):
				var o := Vector3(bd[i + 3], bd[i + 7], bd[i + 11])
				dk.append([o.distance_to(main.player.global_position), Stasiun.koord(o)])
			dk.sort_custom(func(u, v) -> bool: return u[0] < v[0])
			print("CARI ", k, " ", dk.slice(0, 6))
		if a.has("--toko"):                        # daftar toko berisi sungguhan di sekitar kamera: jenis, modul, s, za, arah menghadapnya, jarak
			for sel in main.peta.kota._aktif:
				for t in main.peta.kota._toko.get(sel, []):
					var kt := Stasiun.koord(t["o"])
					var kn := Stasiun.koord(t["o"] + t["tr"].basis.z.normalized())
					var ps := Vector2(Stasiun.bungkus(kn.x - kt.x), kn.y - kt.y)
					print("TOKO %s %d %s s %.1f za %.1f arah %.0f jarak %.0f buka %.2f" % [k, t["jenis"], "/".join(t["kaca"].map(func(q): return q["modul"])), Stasiun.bungkus(kt.x), kt.y, rad_to_deg(atan2(-ps.x, -ps.y)), t["o"].distance_to(get_viewport().get_camera_3d().global_position), t["buka"]])
		if a.has("--kupas"):
			await _kupas(k, String(ambil.call("--kupas", "")).split(","))
		if a.has("--lod"):                         # --lod 1,2,4 = gambar yang sama dengan ambang tingkat rinci itu (piksel)
			for q in String(ambil.call("--lod", "1")).split(","):
				get_viewport().mesh_lod_threshold = float(q)
				for i in range(3):
					await get_tree().process_frame
				get_viewport().get_texture().get_image().save_png(out.path_join("lod%s-%s.png" % [q, k]))
				print("LOD %s %s " % [q, k], await _prim())
		if a.has("--pangkas"):                     # bersama --gpu-profile: waktu gambar saat satu hal dikurangi (jarak pandang, resolusi, bayangan), ringkasan /tmp/ring.py
			await _pangkas(main)
		if a.has("--boros"):
			_boros()
		if a.has("--rincian"):
			_rincian()
		if a.has("--tunjuk"):                      # --tunjuk 320:190 = benda apa saja yang dilewati sinar dari titik layar itu
			_tunjuk(String(ambil.call("--tunjuk", "0:0")))
		print(k, " panggilan gambar ", r.get_rendering_info(r.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " segitiga ", r.get_rendering_info(r.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " vram MB ", r.get_rendering_info(r.RENDERING_INFO_VIDEO_MEM_USED) / 1048576)
		if hal != "":
			main.mulai(false) if hal == "mulai" else main.layar.buka("")
	get_tree().quit()



func _tunjuk(xy: String) -> void:
	var kam := get_viewport().get_camera_3d()
	var px := Vector2(float(xy.get_slice(":", 0)), float(xy.get_slice(":", 1)))
	var o := kam.project_ray_origin(px)
	var d := kam.project_ray_normal(px)
	var hasil := []
	for n: Node in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if not g.is_visible_in_tree():
			continue
		var bb := g.get_aabb()
		var inv := g.global_transform.affine_inverse()
		var kena = bb.intersects_ray(inv * o, (inv.basis * d).normalized())
		if kena != null:
			hasil.append([(g.global_transform * (kena as Vector3)).distance_to(o), bb.size.length(), str(g.get_path()).right(110)])
	hasil.sort()
	for q in hasil.slice(0, 14):
		print("TUNJUK %.1f m, ukuran %.1f, %s" % q)


func _pangkas(main: Node) -> void:
	var vp := get_viewport()
	var kam := vp.get_camera_3d()
	var jauh := kam.far
	var sk := vp.scaling_3d_scale
	for v: String in ["asli", "lod2", "lod4", "asli2", "skala07", "skala05", "tanpabayang", "asli3"]:
		if v.begins_with("jauh"):
			kam.far = float(v.trim_prefix("jauh"))
		elif v.begins_with("lod"):
			vp.mesh_lod_threshold = float(v.trim_prefix("lod"))
		elif v.begins_with("skala"):
			vp.scaling_3d_scale = sk * float(v.trim_prefix("skala")) / 10.0
		elif v == "tanpabayang":
			main.cahaya.matahari.shadow_enabled = false
		for i in range(5):
			await get_tree().process_frame
		print("%s panggilan gambar %d segitiga %d vram MB 0" % [v, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		kam.far = jauh
		vp.mesh_lod_threshold = 1.0
		vp.scaling_3d_scale = sk
		main.cahaya.matahari.shadow_enabled = true


## Menunggu sampai antrean penyusunan pipeline khusus habis: tugas penanda berprioritas rendah baru jalan sesudah semua yang mengantre lebih dulu.
func _tenang() -> void:
	for k in range(2):
		for i in range(3):
			await get_tree().process_frame
		var beres := [false]
		WorkerThreadPool.add_task(func() -> void: beres[0] = true, false, "penanda")
		while not beres[0]:
			await get_tree().process_frame


## --boros: segitiga yang terlalu rapat. Tiap instans dibandingkan dengan luasnya di layar (sasaran 8 piksel per segitiga); yang dicetak = segitiga berlebih.
func _boros() -> void:
	var kam := get_viewport().get_camera_3d()
	var f := get_viewport().get_visible_rect().size.y * get_viewport().scaling_3d_scale * 0.5 / tan(deg_to_rad(kam.fov) * 0.5)
	var bid := kam.get_frustum()
	var jml := {}
	for n: Node in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if not g.is_visible_in_tree() or g.cast_shadow == 3 or (g.layers & kam.cull_mask) == 0:
			continue
		var m: Mesh = g.mesh if g is MeshInstance3D else g.multimesh.mesh if g is MultiMeshInstance3D and g.multimesh else null
		if not m is ArrayMesh:
			continue
		var bb := g.global_transform * g.get_aabb()
		var jg := maxf(kam.global_position.distance_to(bb.get_center()) - bb.size.length() * 0.5, 0.0)
		if g.visibility_range_end > 0.0 and kam.global_position.distance_to(bb.get_center()) > g.visibility_range_end or bid.any(func(b: Plane) -> bool: return b.distance_to(bb.get_support(-b.normal)) > 0.0):
			continue
		var tri := 0
		for i in range(m.get_surface_count()):
			tri += (m.surface_get_array_index_len(i) if m.surface_get_array_index_len(i) > 0 else m.surface_get_array_len(i)) / 3
		var tr: Array[Transform3D] = []
		if g is MultiMeshInstance3D:
			for i in range(g.multimesh.visible_instance_count if g.multimesh.visible_instance_count >= 0 else g.multimesh.instance_count):
				tr.append(g.global_transform * g.multimesh.get_instance_transform(i))
		else:
			tr.append(g.global_transform)
		var nm := "%s %s" % [_shader(g), m.resource_name if m.resource_name != "" else String(g.get_path()).split("/")[-1]]
		var e: Array = jml.get(nm, [0.0, 0, 0, 1e9, 0.0, tri])
		for t in tr:
			var q := t * m.get_aabb()
			var d := maxf(kam.global_position.distance_to(q.get_center()) - q.size.length() * 0.25, 0.5)
			var sz := q.size
			var luas := maxf(sz.x * sz.y, maxf(sz.y * sz.z, sz.x * sz.z)) * f * f / (d * d)
			if bid.any(func(b: Plane) -> bool: return b.distance_to(q.get_support(-b.normal)) > 0.0):
				e[4] += tri
				continue
			e[0] += maxf(tri - luas / 8.0, 0.0)
			e[1] += tri
			e[2] += 1
			e[3] = minf(e[3], d)
		jml[nm] = e
	var ks := jml.keys()
	ks.sort_custom(func(x, y) -> bool: return jml[x][0] + jml[x][4] > jml[y][0] + jml[y][4])
	for k in ks.slice(0, 50):
		var e: Array = jml[k]
		print("BOROS %-44s berlebih %7d di luar layar %7d dari %7d, %4d contoh x %5d, terdekat %.0f m" % [k, e[0], e[4], e[1] + e[4], e[2], e[5], e[3]])


func _prim() -> Vector3i:
	for i in range(3):
		await get_tree().process_frame
	var r := get_viewport().get_viewport_rid()
	return Vector3i(RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
		RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
		RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME) + RenderingServer.viewport_get_render_info(r, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))


func _shader(g: GeometryInstance3D) -> String:
	var m: Material = g.material_override
	if m == null:
		var ms: Mesh = g.multimesh.mesh if g is MultiMeshInstance3D and g.multimesh != null else g.mesh if g is MeshInstance3D else null
		if ms != null and ms.get_surface_count() > 0:
			m = g.get_surface_override_material(0) if g is MeshInstance3D and g.get_surface_override_material(0) != null else ms.surface_get_material(0)
	return (m as ShaderMaterial).shader.resource_path.get_file().get_basename() if m is ShaderMaterial else "standar"


func _gpu_bedah() -> void:
	var kel := {}
	for n: Node in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		if (n as Node3D).is_visible_in_tree():
			var s := _shader(n)
			if not kel.has(s):
				kel[s] = []
			kel[s].append(n)
	var ar := OS.get_cmdline_user_args()
	var pilih := ar[ar.find("--gpu-bedah") + 1]              # --gpu-bedah tanah,gedung = hanya shader yang namanya memuat kata itu
	print("KELOMPOK ", kel.keys())
	for s: String in [""] + kel.keys():
		if s != "" and not pilih.begins_with("--") and not Array(pilih.split(",")).any(func(q: String) -> bool: return s.contains(q)):
			continue
		var lama := []
		for n: GeometryInstance3D in kel.get(s, []):
			lama.append(n.layers)
			n.layers = 0
		for i in range(3):
			await get_tree().process_frame
		print("-%s panggilan gambar %d segitiga %d vram MB 0" % [s, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		var i := 0
		for n: GeometryInstance3D in kel.get(s, []):
			n.layers = lama[i]
			i += 1


func _bedah(main: Node) -> void:
	var d := await _prim()
	print("BEDAH semua: terlihat %.2f jt, bayangan %.2f jt, %d gambar" % [d.x / 1e6, d.y / 1e6, d.z])
	var daftar := []
	for n in main.get_children():
		if n is Node3D and n.name in ["Peta", "Tumbuhan"] or (n is Node3D and str(n.name).contains("eta")):
			for c in n.get_children():
				if c is Node3D:
					daftar.append(c)
		elif n is Node3D:
			daftar.append(n)
	for n: Node3D in daftar:
		if not n.visible:
			continue
		var pos := n.position
		n.position.y += 1e6
		var q := await _prim()
		n.position = pos
		if d.x - q.x > 20000 or d.y - q.y > 20000 or d.z - q.z > 15:
			print("BEDAH %-34s terlihat %6.2f jt  bayangan %6.2f jt  %4d gambar" % [str(main.get_path_to(n)).left(34), (d.x - q.x) / 1e6, (d.y - q.y) / 1e6, d.z - q.z])


## Segitiga menurut asal benda: yang kotaknya masuk pandangan, dan yang kotaknya di luar atau di luar jangkauan tidak dihitung.
func _rincian() -> void:
	var kam := get_viewport().get_camera_3d()
	var bid := kam.get_frustum()
	var jml := {}
	for n: Node in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if not g.is_visible_in_tree():
			continue
		var bb := g.global_transform * g.get_aabb()
		var luar := false
		for b: Plane in bid:
			var q := bb.get_support(-b.normal)
			if b.distance_to(q) > 0.0:
				luar = true
		var jr := kam.global_position.distance_to(bb.get_center())
		if luar or jr < g.visibility_range_begin or (g.visibility_range_end > 0.0 and jr > g.visibility_range_end):
			continue
		var m: Mesh = null
		var c := 1
		if g is MeshInstance3D:
			m = g.mesh
		elif g is MultiMeshInstance3D and g.multimesh:
			m = g.multimesh.mesh
			c = g.multimesh.visible_instance_count if g.multimesh.visible_instance_count >= 0 else g.multimesh.instance_count
		if m == null or c == 0:
			continue
		var tri := 0
		if m is ArrayMesh:
			for i in range(m.get_surface_count()):
				var l: int = m.surface_get_array_index_len(i)
				tri += (l if l > 0 else m.surface_get_array_len(i)) / 3
		else:
			tri = m.get_faces().size() / 3
		var pt := String(g.get_path()).split("/")
		var nm := "/".join(pt.slice(4, 7)).left(46) + (" BAYANG" if g.cast_shadow == 3 else "")
		if OS.get_cmdline_user_args().has("--menurut"):    # --menurut bahan: dijumlah per shader, jaring, dan jarak
			nm = "%s %s" % [_shader(g), (m.resource_name if m.resource_name != "" else m.resource_path.get_file()).left(26)] + (" BAYANG" if g.cast_shadow == 3 else " +bayang" if g.cast_shadow == 1 else "")
			nm = "%-44s <%4d m" % [nm, [30, 90, 200, 500, 9999][[30, 90, 200, 500, 9999].find_custom(func(q: int) -> bool: return maxf(jr - bb.size.length() * 0.5, 0.0) < q)]]
		var e: Array = jml.get(nm, [0, 0, 0])
		jml[nm] = [e[0] + tri * c, e[1] + 1, e[2] + c]
	var ks := jml.keys()
	ks.sort_custom(func(x, y) -> bool: return jml[x][0] > jml[y][0])
	for k in ks.slice(0, 45):
		print("RINCI %-52s segitiga %8d gambar %4d contoh %7d" % [k, jml[k][0], jml[k][1], jml[k][2]])


## Harga tiap kelompok benda di pandangan ini: kelompoknya disembunyikan sebentar, lalu waktu gambar (--gpu-profile) dibandingkan dengan sebelum dan sesudahnya.
func _kupas(titik: String, _pilih: PackedStringArray) -> void:
	var main: Node = get_tree().root.find_child("Peta", true, false).get_parent()
	var klp := {"orang": [main.orang], "perabot": [main.peta.perabot], "kota": [main.peta.kota], "toko": [main.peta.kota.isi], "pohon": [main.tumbuhan.pohon], "rumput": [], "jauh": [main.peta.get_node("Jauh")], "dasar": [main.peta.get_node("Dasar")], "mobil": [], "bayangan": []}
	for n in main.tumbuhan.get_children():
		if n != main.tumbuhan.pohon:
			klp["rumput"].append(n)
	for c in main.get_children():
		if c is LaluLintas:
			klp["mobil"].append(c)
	var ukur := func(nama: String) -> void:
		for i in range(4):
			await RenderingServer.frame_post_draw
		print("%s|%s panggilan" % [titik, nama])
	await ukur.call("asli")
	for k in klp:
		var tadi := []
		if k == "bayangan":
			main.cahaya.matahari.shadow_enabled = false
		for n in klp[k]:
			if n is Node3D and n.visible:
				tadi.append(n)
				n.visible = false
		await ukur.call(k)
		for n in tadi:
			n.visible = true
		if k == "bayangan":
			main.cahaya.matahari.shadow_enabled = true
		if k in ["perabot", "pohon"]:
			await ukur.call("asli")
	await ukur.call("asli")


## --banding FOLDER: tiap shader di folder itu dipasang bergantian dengan yang sekarang dalam adegan yang sama, supaya bebannya bisa dibandingkan berpasangan.
func _banding(folder: String) -> void:
	var bahan := {}
	for n: Node in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		var daftar := [g.material_override]
		if g is MeshInstance3D and g.mesh:
			for i in range(g.mesh.get_surface_count()):
				daftar.append(g.get_active_material(i))
		if g is MultiMeshInstance3D and g.multimesh and g.multimesh.mesh:
			for i in range(g.multimesh.mesh.get_surface_count()):
				daftar.append(g.multimesh.mesh.surface_get_material(i))
		for m in daftar:
			if m is ShaderMaterial and m.shader:
				var nm: String = m.shader.resource_path.get_file()
				if not bahan.has(nm):
					bahan[nm] = {}
				bahan[nm][m] = m.shader
	if OS.get_cmdline_user_args().has("--serentak"):      # semua shader di folder itu berganti bersama; tiap subfolder satu versi lagi, dibandingkan dengan yang sekarang
		var versi := {"baru": {}}
		for q in (DirAccess.get_directories_at(folder) if not DirAccess.get_directories_at(folder).is_empty() else PackedStringArray(["."])):
			var sg := {}
			for f in DirAccess.get_files_at(folder.path_join(q)):
				if bahan.has(f):
					sg[f] = Shader.new()
					sg[f].code = FileAccess.get_file_as_string(folder.path_join(q).path_join(f))
			versi["lama" if q == "." else q] = sg
		var ar := OS.get_cmdline_user_args()
		for r in range(int(ar[ar.find("--ulang") + 1]) if ar.has("--ulang") else 5):
			for v: String in versi:
				for f: String in bahan:
					for m: ShaderMaterial in bahan[f]:
						m.shader = versi[v].get(f, bahan[f][m])
				if r == 0:                                # tunggu versi khususnya selesai disusun: sebelum itu Godot memakai shader serbabisa yang 2 sampai 3 kali lebih berat
					await _tenang()
				for i in range(3):
					print("VAR semua %s %d" % [v, i])
					await get_tree().process_frame
		return
	for f in DirAccess.get_files_at(folder):
		if not bahan.has(f):
			continue
		var sh := Shader.new()
		sh.code = FileAccess.get_file_as_string(folder.path_join(f))
		for r in range(5):
			for v in ["lama", "baru"]:
				for m: ShaderMaterial in bahan[f]:
					m.shader = sh if v == "lama" else bahan[f][m]
				for i in range(3):
					print("VAR %s %s %d" % [f, v, i])
					await get_tree().process_frame


var _ke_nora := 0
var _kam_nora: Camera3D
var _tokoh
func _nora(main: Node, daftar: PackedStringArray) -> void:
	var q := daftar[mini(_ke_nora, daftar.size() - 1)].split(",")
	_ke_nora += 1
	if _tokoh == null:
		_tokoh = load("res://scripts/nora.gd").new(main.peta.derau)
		main.add_child(_tokoh)
		_tokoh.set_process(false)
	var kam: Camera3D = main.player.camera
	var up := Stasiun.atas(main.player.global_position)
	var maju := -kam.global_basis.z
	maju = (maju - up * maju.dot(up)).normalized()
	var kaki: Vector3 = main.player.global_position + maju * float(q[3])
	var hadap := (-maju).rotated(up, deg_to_rad(float(q[4])))
	_tokoh.global_transform = Transform3D(Basis(up.cross(hadap).normalized(), up, hadap), kaki)
	_tokoh.pakai(q[0])
	_tokoh.ekspresi = q[1]
	_tokoh.main_klip(q[2], 0.0)
	main.tani._tanda.layers = 0             # penunjuk tujuan tidak boleh menutupi wajah di foto
	_tokoh._terapkan(0.4)
	var dalam_ := String(OS.get_cmdline_user_args()[OS.get_cmdline_user_args().find("--ruang") + 1]).split_floats(",") if OS.get_cmdline_user_args().has("--ruang") else PackedFloat64Array()
	if dalam_.size() > 2:                          # --ruang r,g,b: di dalam ruangan dengan cahaya rata itu
		_tokoh.ruang(Color(dalam_[0], dalam_[1], dalam_[2]), 0.0)
	if _kam_nora == null:                         # kamera sendiri: kamera pemain digerakkan game tiap bingkai
		_kam_nora = kam.duplicate(0)
		main.add_child(_kam_nora)
	for c in _kam_nora.get_children():
		c.queue_free()
	kam = _kam_nora
	kam.global_position = kaki - maju * float(q[3]) + up * (float(q[5]) + (0.03 if float(q[3]) < 1.5 else 0.25))
	kam.look_at(kaki + up * float(q[5]), up)
	kam.fov = float(q[6])
	kam.near = 0.05
	kam.make_current()
	_tokoh.tujuan_pandang = kam.global_position + kam.global_basis.x * (float(q[7]) if q.size() > 7 else 0.0)
	_tokoh.langsung()
