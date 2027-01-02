extends Node3D
## Stasiun Copper Corn seukuran aslinya. Bertani di tepi ladang jagung sebelah halaman Rumah Cooper (ladang_tani.gd).
## Adegan dibangun lewat kode supaya mudah dibaca dan diubah bersama Claude; aset dari game/blender (.glb).

signal kemajuan(k: float)
signal selesai

const PlayerScript := preload("res://scripts/player.gd")
const ShuttleScript := preload("res://scripts/shuttle.gd")

const CahayaScript := preload("res://scripts/waktu_cahaya.gd")
## Tempat KS-07S diparkir (s, za) di halaman Rumah Cooper; sementara, di web pesawat ada di spaceport.
const PARKIR := Vector2(252.0, 7282.0)
## Tempat mulai: di halaman, menghadap ladang.
const MULAI := Vector3(231.3, 7280.2, 270.0)
const TOMBOL := {KEY_1: "cooper", KEY_2: "hill", KEY_3: "corn", KEY_4: "wheat", KEY_5: "skyway", KEY_6: "baseball",
		KEY_7: "spaceport", KEY_8: "@wahana", KEY_9: "fountain", KEY_0: "forest"}

var peta: Peta
var tumbuhan: Tumbuhan
var cahaya: Node3D
var ladang: LadangTani
var plots: Array = []
var player  # CharacterBody3D dengan player.gd
var motor: Motor
var mobil: Mobil
var rumah: RumahPemain
var dek: DekSkyway
var belanja: Belanja
var tani: HariTani
var armada: Armada
var rahasia: Rahasia
var awan: Awan
var trem: Trem
var lalu: LaluLintas
var hub: Hub
var orang: Orang
var rel: Rel
var burung: Burung
var luar: Luar
var suara: Suara
var foto: KameraFoto
var tur: Tur
var gamepad: GamepadPeta
var mesin: MesinLadang
var lapangan: LapanganMain
var terminal: TerminalDalam
var bendera: Bendera
var papan_halte: PapanHalte
var bola: Bola
var pelabuhan: Pelabuhan
var sipil: Sipil
var aksi: AksiStasiun
var penumpang: PenumpangBus
var lampu_lapak: LampuLapak
var alun_orang := AlunOrang.new()
var kawasan_orang := KawasanOrang.new()
var serangga := Serangga.new()
var _hijau := false
var _hijau_t := 0.0
var hujan: Hujan
var cooper: DistrikCooper
var layar: Antarmuka
var cermin: CerminKaca
var ukur: UkurFps
var vr: ModeVR                                              # hanya ada bila game dijalankan untuk headset
var bertahap := false                                     # diisi layar muat
var siap := false
var di_menu := false
var menyiapkan := false                                  # panas_shader.gd sedang berkeliling di balik layar muat
var _kamera_menu: Camera3D
var _menu_t := 0.0
var _simpan_t := 0.0
var _bisu := false


## Penyusunan adegan bertahap: layar muat (mulai.gd) menampilkan kemajuannya; uji dan foto menyusun sekaligus.
func _ready() -> void:
	Setelan.muat()
	Setelan.saringan(get_viewport())
	Paspor.muat()
	var langkah := [_susun_peta, _susun_kota, _susun_tumbuhan, _susun_ladang, _susun_pemain, _susun_langit, _susun_angkutan, _susun_layar]
	for i in range(langkah.size()):
		langkah[i].call()
		if bertahap:
			kemajuan.emit(float(i + 1) / langkah.size())
			await get_tree().process_frame
			await get_tree().process_frame
	JaringLod.pasang(self)
	siap = true
	selesai.emit()


func _susun_peta() -> void:
	peta = Peta.new()
	peta.name = "Peta"
	add_child(peta)
	peta.muat()


func _susun_kota() -> void:
	cahaya = Node3D.new()
	cahaya.set_script(CahayaScript)
	cahaya.name = "Cahaya"
	add_child(cahaya)
	cahaya.derau = peta.derau
	cahaya.pasang_lampu(peta._set["i415"]["data"], peta._set["i415"]["mesh"].get_aabb().get_center())
	var kecil := peta.lahan_cpu.duplicate() as Image
	while kecil.get_width() > 96:
		kecil.shrink_x2()
	kecil.resize(24, 16, Image.INTERPOLATE_BILINEAR)
	cahaya.lahan_kecil = kecil
	cooper = DistrikCooper.new()
	cooper.name = "DistrikCooper"
	add_child(cooper)
	cooper.pasang(peta, cahaya)


func _susun_tumbuhan() -> void:
	tumbuhan = Tumbuhan.new()
	tumbuhan.name = "Tumbuhan"
	add_child(tumbuhan)
	tumbuhan.kosong = cooper.kosong
	tumbuhan.kosong.append_array(LadangTani.kosong())
	tumbuhan.pasang(peta)


func _susun_ladang() -> void:
	ladang = LadangTani.new()
	ladang.name = "LadangTani"
	add_child(ladang)
	ladang.pasang(peta, cooper)
	plots = ladang.plots
	ladang.peta_lahan.connect(tumbuhan.lahan)
	var ship := Node3D.new()
	ship.set_script(ShuttleScript)
	ship.name = "KS07S"
	add_child(ship)
	ship.global_transform = Stasiun.di(PARKIR.x, PARKIR.y, peta.tinggi(PARKIR.x, PARKIR.y), PI * 0.15)


func _susun_pemain() -> void:
	player = CharacterBody3D.new() as CharacterBody3D
	player.set_script(PlayerScript)
	player.peta = peta
	add_child(player)
	player.pindah(MULAI.x, MULAI.y, MULAI.z, -4.0)
	player.interacted.connect(_say)
	motor = Motor.new()
	motor.name = "Motor"
	add_child(motor)
	motor.pasang(peta, player)
	motor.pesan.connect(_say)
	mobil = Mobil.new()
	mobil.name = "Mobil"
	add_child(mobil)
	mobil.pasang(peta, player)
	mobil.pesan.connect(_say)
	player.mobil = mobil


func _susun_langit() -> void:
	add_child(GarisSumbu.new())
	awan = Awan.new()
	awan.name = "Awan"
	awan.add_to_group("awan")
	add_child(awan)
	hujan = Hujan.new()
	hujan.name = "Hujan"
	add_child(hujan)
	rumah = peta.rumah_pemain
	rumah.name = "RumahPemain"
	add_child(rumah)
	rumah.pasang(peta, player)
	rumah.pesan.connect(_say)
	rumah.minta_link.connect(func(): layar.buka("youtube"))
	player.rumah = rumah
	belanja = Belanja.new()
	belanja.name = "Belanja"
	add_child(belanja)
	belanja.pasang(peta, player)
	belanja.pesan.connect(_say)
	peta.kota.dalam.pemain = player
	peta.kota.dalam.pesan.connect(_say)
	player.gedung = peta.kota.dalam
	dek = DekSkyway.new()
	dek.name = "DekSkyway"
	add_child(dek)
	dek.pasang(peta, player)
	dek.pesan.connect(_say)
	dek.feri.connect(func() -> void: ke_tempat("@wahana"))
	dek.buat_kapal = func(id: String) -> Node3D: return pelabuhan._wahana(id, luar.bahan("luar", {"kaku": true, "warna": Pelabuhan.WARNA_KAPAL[id]}))
	player.dek = dek
	rahasia = Rahasia.new()
	rahasia.name = "Rahasia"
	add_child(rahasia)
	rahasia.hijau = tumbuhan._hijau
	rahasia.pasang(peta, player)
	rahasia.pesan.connect(_say)
	rahasia.halaman.connect(func(s: String) -> void: layar.kertas(s))
	rahasia.dek = dek
	dek.teropong.connect(rahasia.teropong)


func _susun_angkutan() -> void:
	trem = Trem.new()
	trem.name = "Trem"
	add_child(trem)
	trem.pasang(peta)
	rel = Rel.new()
	rel.name = "Rel"
	add_child(rel)
	rel.pasang(peta, player)
	rel.pesan.connect(_say)
	luar = Luar.new()
	luar.name = "Luar"
	add_child(luar)
	luar.pasang(self)
	burung = Burung.new()
	burung.name = "Burung"
	add_child(burung)
	serangga.name = "Serangga"
	add_child(serangga)
	burung.pasang(peta, player)
	peta.set_meta("burung", burung)
	hub = Hub.new()
	hub.name = "Hub"
	add_child(hub)
	hub.pasang(peta, player)
	hub.pesan.connect(_say)
	lalu = LaluLintas.new()
	lalu.name = "LaluLintas"
	add_child(lalu)
	lalu.pasang(peta, player, trem)
	bola = Bola.new()
	bola.name = "Bola"
	add_child(bola)
	bola.pasang(peta, player)
	bola.pesan.connect(_say)
	player.bola = bola
	orang = Orang.new()
	orang.name = "Orang"
	add_child(orang)
	orang.pasang(peta, player)
	lalu.orang = orang
	player.orang = orang
	aksi = AksiStasiun.new()
	aksi.name = "Aksi"
	add_child(aksi)
	aksi.pasang(peta, player, trem, lalu, hub)
	aksi.rel = rel
	penumpang = PenumpangBus.new()
	penumpang.name = "Penumpang"
	add_child(penumpang)
	penumpang.pasang(self)
	alun_orang.pasang(peta, orang)
	kawasan_orang.pasang(peta, orang)
	lampu_lapak = LampuLapak.new()
	lampu_lapak.name = "LampuLapak"
	add_child(lampu_lapak)
	lampu_lapak.pasang(peta, peta.monumen.lapak)
	pelabuhan = Pelabuhan.new()
	pelabuhan.name = "Pelabuhan"
	add_child(pelabuhan)
	pelabuhan.pasang(self, luar)
	pelabuhan.pesan.connect(_say)
	aksi.pelabuhan = pelabuhan
	suara = Suara.new()
	suara.name = "Suara"
	add_child(suara)
	suara.pasang(self)
	bola.suara = suara
	pelabuhan.suara = suara
	trem.suara = suara
	mesin = MesinLadang.new()
	mesin.name = "MesinLadang"
	add_child(mesin)
	mesin.pasang(peta, player)
	mesin.suara = suara
	mesin.tumbuhan = tumbuhan
	papan_halte = PapanHalte.new()
	papan_halte.name = "PapanHalte"
	add_child(papan_halte)
	papan_halte.pasang(peta, lalu, player)
	sipil = Sipil.new()                                    # sekolah dan rumah sakit
	sipil.name = "Sipil"
	add_child(sipil)
	sipil.pasang(peta)
	terminal = TerminalDalam.new()
	terminal.name = "TerminalDalam"
	add_child(terminal)
	terminal.pasang(peta)
	if FileAccess.file_exists("res://data/bendera.bin"):
		bendera = Bendera.new()
		bendera.name = "Bendera"
		add_child(bendera)
		bendera.pasang(peta)
	lapangan = LapanganMain.new()
	lapangan.name = "LapanganMain"
	add_child(lapangan)
	lapangan.pasang(peta, player, orang)
	lapangan.suara = suara
	aksi.buka_tujuan.connect(func(l, i): layar.tujuan(l, i))
	aksi.pesan.connect(_say)
	player.aksi = aksi


func _susun_layar() -> void:
	tani = HariTani.new()
	tani.name = "HariTani"
	add_child(tani)
	tani.pasang(self)
	tani.pesan.connect(_say)
	player.tani = tani
	armada = Armada.new()
	armada.name = "Armada"
	add_child(armada)
	armada.pasang(self)
	armada.pesan.connect(_say)
	cahaya.perbarui(GameState.station_hours, player.global_position, 0.0)
	peta.perbarui(player.global_position, true)
	cermin = CerminKaca.new()
	cermin.name = "CerminKaca"
	add_child(cermin)
	cermin.pasang(cahaya.env)
	layar = Antarmuka.new()
	layar.name = "Layar"
	add_child(layar)
	layar.pasang(self)
	ukur = UkurFps.new()
	ukur.name = "UkurFps"
	add_child(ukur)
	ukur.pasang(self)
	foto = KameraFoto.new()
	foto.name = "Foto"
	add_child(foto)
	foto.pasang(self)
	foto.pesan.connect(_say)
	tur = Tur.new()
	tur.name = "Tur"
	add_child(tur)
	tur.pasang(self)
	tur.pesan.connect(_say)
	gamepad = GamepadPeta.new()
	gamepad.name = "Gamepad"
	gamepad.main = self
	add_child(gamepad)
	if ModeVR.siap():
		vr = ModeVR.new()
		vr.name = "ModeVR"
		add_child(vr)
		vr.pasang(self)
	elif ModeVR.diminta():
		_say("Headset tidak ditemukan. Nyalakan Quest Link, Air Link, atau SteamVR dulu, lalu pilih lagi Main dengan headset VR.")
	Setelan.terapkan(self)
	GameState.time_jumped.connect(_on_jump)
	_say("Stik kiri jalan, stik kanan belok, genggam kanan lari, picu kanan aksi, A lompat, X menu, Y pusatkan ulang." if vr else "Selamat datang di Copper Corn Station. Ladang kecil di depanmu milikmu. Ikuti penanda kuning, atau jelajahi dulu sesukamu: M untuk peta, ? untuk bantuan.")


## Cap paspor yang bergantung pada kejadian, bukan tempat.
func syarat_paspor(id: String) -> bool:
	match id:
		"skyex", "pindah", "nol":
			return rel.get_meta(id, false)
		"gerhana":
			return cahaya.angkasa.pernah
		"luar":
			return luar.pernah
		"kapsul", "kokpit", "terbang":
			return pelabuhan.pernah[id]
		"tur":
			return get_meta("tur", false)
		"nolg":
			return rel.get_meta("nol", false)
	return false


func nama_spot(kunci: String) -> String:
	for q in peta.h["spots"]:
		if q["k"] == kunci:
			return q["name"]
	return kunci


## Pindah ke lokasi versi web (kunci SPOTS).
func ke_tempat(kunci: String) -> void:
	if kunci.begins_with("@"):                            # penanda peta tanpa SPOTS: dek menara dan hub
		ke_titik(Hub.DEK.x, Hub.DEK.y)
		if kunci == "@dek":
			hub.ke_dek(true)
		elif kunci == "@wahana":                             # tombol 8 di versi web: langsung ke dermaga, memilih wahana
			ke_titik(Pelabuhan.GERBANG.x, Pelabuhan.GERBANG.y + 1.5)
			pelabuhan.ke_dermaga()
		else:
			ke_titik(Hub.S, 7.0)
			hub.ke_hub()
		return
	for q in peta.h["spots"]:
		if q["k"] == kunci:
			if motor.dikendarai:                          # motor ditinggal di tempat, seperti di web
				motor.turun(true)
			if mobil.dikendarai:
				mobil.turun(true)
			rumah._keluar()
			belanja.keluar()
			peta.kota.dalam.keluar()
			dek.keluar()
			rahasia.keluar_ruang()
			aksi.lepas()
			player.pindah(q["s"], q["za"], q["hd"], q["pt"])
			peta._antre.clear()
			peta.perbarui(player.global_position, true)
			_say(Bahasa.t("Pindah ke %s.") % Bahasa.t(q["name"]))
			return


## Klik di peta atau halte: pindah ke titik bebas, mata ke arah semula.
func ke_titik(s: float, za: float) -> void:
	if motor.dikendarai:
		motor.turun(true)
	if mobil.dikendarai:
		mobil.turun(true)
	rumah._keluar()
	belanja.keluar()
	peta.kota.dalam.keluar()
	dek.keluar()
	rahasia.keluar_ruang()
	aksi.lepas()
	player.pindah(s, clampf(za, 2.0, 7998.0), rad_to_deg(player.arah), 0.0)
	peta._antre.clear()
	peta.perbarui(player.global_position, true)


func _say(text: String) -> void:
	if layar and not menyiapkan:
		layar.pesan(text)


func _on_jump(_hours: float, _place: String) -> void:
	# plot memproses lompatan lebih dulu (tersambung lebih awal); laporan robot dikumpulkan setelahnya
	await get_tree().process_frame
	var parts: Array = []
	for p in plots:
		var r: String = p.take_report()
		if r != "":
			parts.append(r)
	if parts.size() > 0:
		_say("Selama pergi: " + ", ".join(parts) + ".")


func _input(event: InputEvent) -> void:
	if siap and not di_menu and layar.layar == "" and foto.aktif:
		var mb := event as InputEventMouseButton
		if mb and mb.pressed:
			if mb.button_index == MOUSE_BUTTON_LEFT and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
				foto.potret()
				get_viewport().set_input_as_handled()
			elif mb.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
				foto.roda(mb.button_index == MOUSE_BUTTON_WHEEL_UP)
				get_viewport().set_input_as_handled()
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo or not siap or di_menu:
		return
	if tur.aktif:
		tur.tombol(k.physical_keycode)
		get_viewport().set_input_as_handled()
		return
	if foto.aktif and layar.layar == "":
		if foto.tombol(k.physical_keycode):
			get_viewport().set_input_as_handled()
		return
	if layar.layar == "tujuan" and k.physical_keycode != KEY_ESCAPE:
		if k.physical_keycode >= KEY_1 and k.physical_keycode <= KEY_4:
			layar._pilih_tujuan(k.physical_keycode - KEY_1)
		elif k.physical_keycode in [KEY_E, KEY_ENTER, KEY_KP_ENTER]:
			layar._pilih_tujuan(0)
		get_viewport().set_input_as_handled()
		return
	match k.physical_keycode:
		KEY_ESCAPE:
			if layar.layar == "":
				layar.buka("jeda")
			else:
				layar.kembali()
			get_viewport().set_input_as_handled()
		KEY_M:
			if layar.layar in ["", "peta"]:
				layar.buka("peta" if layar.layar == "" else "")
				get_viewport().set_input_as_handled()
		KEY_P:
			if layar.layar in ["", "usaha"]:
				layar.buka("usaha" if layar.layar == "" else "")
				get_viewport().set_input_as_handled()
		KEY_F1, KEY_SLASH:
			if layar.layar in ["", "bantuan"]:
				layar.buka("bantuan" if layar.layar == "" else "")
				get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	var rd := event as InputEventMouseButton
	if siap and rd and rd.pressed and rd.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and pelabuhan.aktif() and layar.layar == "":
		pelabuhan.roda(rd.button_index == MOUSE_BUTTON_WHEEL_UP)
		return
	if siap and rd and rd.pressed and rd.button_index == MOUSE_BUTTON_RIGHT and pelabuhan.mode in ["sandar", "lepas", "terbang", "auto"] and layar.layar == "":
		pelabuhan.lurus()
		return
	if luar and luar.aktif and siap and layar.layar == "":
		var mm := event as InputEventMouseMotion
		if mm and (mm.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT) or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED):
			luar.putar(mm.relative.x, mm.relative.y)
			return
		var mb := event as InputEventMouseButton
		if mb and mb.pressed and mb.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			luar.roda(mb.button_index == MOUSE_BUTTON_WHEEL_UP)
			return
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo or not siap or di_menu or layar.layar != "":
		return
	if pelabuhan.aktif() and pelabuhan.tombol(k.physical_keycode):
		return
	if luar.aktif:
		if k.physical_keycode == KEY_V:
			luar.tutup()
			return
		if luar.tombol(k.physical_keycode):
			return
	if TOMBOL.has(k.physical_keycode):
		if luar.aktif:
			luar.tutup()
		ke_tempat(TOMBOL[k.physical_keycode])
		return
	match k.physical_keycode:
		KEY_F:
			if vr:
				_say("Kamera foto tidak dipakai di headset.")
			elif not luar.aktif:
				foto.ganti()
		KEY_Y:
			if vr:
				_say("Tur sinematik tidak dipakai di headset.")
			else:
				tur.ganti()
		KEY_K:
			layar.buka("langit")
		KEY_C:
			if mobil.dikendarai:
				mobil.turun()
			else:
				motor.ganti()
		KEY_V:
			if (player.kendaraan == null or motor.dikendarai) and rumah.kini == null:
				luar.buka()
				_say(luar.hud())
		KEY_L:                                               # di darat: langsung naik lift ke sumbu; di motor dan mobil: lampu depan
			if mobil.dikendarai or motor.dikendarai:
				_say((mobil if mobil.dikendarai else motor).ganti_lampu())
			elif hub.melayang:
				hub.turun()
			elif player.kendaraan == null and rumah.kini == null:
				ke_titik(Hub.S, 7.0)
				hub.berangkat(true)
		KEY_N:
			_say(awan.ganti())
		KEY_Z:
			_laju_i = (_laju_i + 1) % LAJU.size()
			GameState.speed = LAJU[_laju_i][0]
			_say("Waktu: " + LAJU[_laju_i][1])
		KEY_T:
			_say(cahaya.angkasa.ganti_laju())
		KEY_I:
			_say(cahaya.angkasa.ke_gerhana())
		KEY_BRACKETRIGHT:
			GameState.jump(1.0, "waktu maju")
		KEY_BRACKETLEFT:
			GameState.station_hours = maxf(GameState.station_hours - 1.0, 0.0)
		KEY_H:
			Setelan.isi["hud"] = not Setelan.isi["hud"]
			Setelan.simpan()
			layar.hud.visible = Setelan.isi["hud"]
		KEY_Q:
			Setelan.isi["mutu"] = (int(Setelan.isi["mutu"]) + 1) % 5
			Setelan.simpan()
			Setelan.terapkan(self)
			_say("%s: %s" % [Bahasa.t("Kualitas gambar"), Bahasa.t(Setelan.MUTU[Setelan.isi["mutu"]])])
		KEY_U:
			_bisu = not _bisu
			AudioServer.set_bus_mute(0, _bisu)
			_say("Suara mati." if _bisu else "Suara nyala.")
		KEY_J:
			Setelan.isi["musik"] = 0.0 if float(Setelan.isi["musik"]) > 0.01 else 0.5
			Setelan.simpan()
			_say("Musik nyala." if float(Setelan.isi["musik"]) > 0.01 else "Musik mati.")
		KEY_R:
			if player.kendaraan == null and rumah.kini == null:
				ke_tempat("cooper")
		KEY_F3:
			ukur.ganti()
		KEY_F4:
			ukur.uji()
		KEY_F5:
			simpan()
			_say("Tersimpan.")
		KEY_F9:
			muat()


## Kecepatan jam stasiun, sama dengan versi web: bawaan 1 jam = 1 menit.
const LAJU := [[1.0, "biasa, 1 jam = 1 menit"], [6.0, "1 jam = 10 detik"], [60.0, "1 jam = 1 detik"], [0.0, "berhenti"]]
var _laju_i := 0


func teks_laju() -> String:
	return "waktu berhenti" if GameState.speed == 0.0 else "waktu %.1fx" % GameState.speed


func nama_tempat(k: Vector3) -> String:
	var b := ""
	var bd := 60.0
	for q in peta.h["spots"]:
		var d := Vector2(Stasiun.bungkus(k.x - q["s"]), k.y - q["za"]).length()
		if d < bd:
			bd = d
			b = q["name"]
	var ds: String = Nama.t(peta.distrik(k.x, k.y))
	return ds if b == "" else "%s, %s" % [Nama.t(b), ds] if ds != "" else Nama.t(b)


# ---------- menu mulai, simpan, muat ----------
## Viewport yang menggambar dunia: layar utama, atau dua mata bila di headset.
func vp_3d() -> Viewport:
	return vr.vp if vr else get_viewport()


## Mulai ulang game untuk headset atau kembali ke layar biasa; permainan disimpan dulu.
func ganti_vr(ya: bool) -> void:
	if not di_menu:
		simpan()
	ModeVR.mulai_ulang(ya, get_tree())


func ada_simpanan() -> bool:
	return FileAccess.file_exists(GameState.SAVE_PATH)


## Layar mulai: kamera melayang pelan di atas Rumah Cooper sampai pemain memilih.
func buka_menu() -> void:
	di_menu = true
	_kamera_menu = Camera3D.new()
	_kamera_menu.fov = 52.0
	_kamera_menu.near = 0.3
	_kamera_menu.far = 9500.0
	_kamera_menu.cull_mask = 0xFFFFF & ~CerminKaca.LAPIS_RINGAN
	add_child(_kamera_menu)
	_kamera_menu.make_current()
	player.set_physics_process(false)
	layar.buka("mulai")


func mulai(lanjut: bool) -> void:
	di_menu = false
	_kamera_menu.queue_free()
	player.camera.make_current()
	player.set_physics_process(true)
	layar.buka("")
	if lanjut:
		muat()


func simpan() -> void:
	if tur and tur.aktif:                                 # selama tur keadaan pemain disimpan dulu
		return
	if mobil.dikendarai and mobil.milik:
		GameState.pikap_pos = [mobil.s, mobil.za, mobil.arah]
	var d := {"planet": cahaya.angkasa.planet, "wahana": pelabuhan.pilihan, "orbit": cahaya.angkasa.t, "cuaca": awan.mode, "keadaan": awan.keadaan}
	if (player.kendaraan == null or motor.dikendarai or mobil.dikendarai) and rumah.kini == null and not hub.di_dek:
		var k := Stasiun.koord(player.global_position)
		d["pos"] = [k.x, k.y, rad_to_deg(player.arah)]
	d["temuan"] = rahasia.data_simpan()
	GameState.save_game(plots, rumah, d)


func muat() -> void:
	var d := GameState.load_game(plots, rumah)
	rahasia.pulihkan(d.get("temuan", {}))
	if d.has("cuaca"):
		awan.mode = d["cuaca"]
		awan.keadaan = d["keadaan"]
	pelabuhan.pilih_kapal(d.get("wahana", "ks07"))
	if d.get("planet", "saturnus") != cahaya.angkasa.planet:
		cahaya.angkasa.pilih(d["planet"])
	if d.has("orbit"):
		cahaya.angkasa.t = d["orbit"]
	if d.has("pos") and rumah.kini == null:
		ke_titik(d["pos"][0], d["pos"][1])
		player.arah = deg_to_rad(d["pos"][2])
		player._tegakkan()


func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST and siap and not di_menu:
		simpan()


## Planet yang dikelilingi stasiun: saturnus atau jupiter (halaman Langit).
func ganti_planet(k: String) -> void:
	if cahaya.angkasa.planet == k:
		return
	luar.bulan = -1
	cahaya.angkasa.pilih(k)
	_say("Stasiun kini mengorbit %s, %s." % [cahaya.angkasa.nama, "260.000 km, sekali putar 37,6 jam" if k == "saturnus" else "82.550 km, sekali putar 3,7 jam"])


func _process(delta: float) -> void:
	if not siap:
		return
	var p: Vector3 = player.global_position
	if di_menu:
		_menu_t += delta
		var a := 0.55 + 0.10 * sin(_menu_t * 0.045)
		_kamera_menu.global_transform = Stasiun.di(268.0 + 6.0 * sin(_menu_t * 0.03), 7246.0, peta.tinggi(268.0, 7246.0) + 9.0 + 1.2 * sin(_menu_t * 0.05), a + PI) * Transform3D(Basis(Vector3.RIGHT, 0.05), Vector3.ZERO)
		p = _kamera_menu.global_position
	var di_sini := Stasiun.koord(p)
	awan.pemain = Vector2(di_sini.x, di_sini.y)
	awan.perbarui(delta, GameState.speed * 24.0 / GameState.DAY_REAL_S)
	cahaya.hujan = hujan.k
	cahaya.hujan_jauh = hujan.kuat
	cahaya.di_rumah = rumah.kini != null
	mobil.hujan_k = hujan.k
	RenderingServer.global_shader_parameter_set("st_mobil", Vector4(mobil.s, mobil.za, sin(mobil.arah), cos(mobil.arah)))
	RenderingServer.global_shader_parameter_set("st_mobil_b", mobil.badan())
	cahaya.perbarui(GameState.jam(), p, delta, awan.tutup, awan.pekat)
	if cahaya.kabar != "":
		_say(cahaya.kabar)
		cahaya.kabar = ""
	hujan.perbarui(delta, awan, player, GameState.jam())
	trem.perbarui(delta)
	trem.sinari(cahaya.malam)
	hub.perbarui(delta)
	rel.perbarui(delta)
	burung.perbarui(delta, hujan.k)
	mesin.perbarui(delta, hujan.k, cahaya.malam)
	ladang.perbarui(delta, cahaya.malam, player.global_position)
	lapangan.perbarui(delta, hujan.k, cahaya.malam)
	luar.perbarui(delta)
	bola.perbarui(delta)
	tur.perbarui(delta)
	suara.perbarui(delta)
	foto.perbarui(delta)
	hub.cepat = pelabuhan.perjalanan
	pelabuhan.perbarui(delta)
	if bendera:
		bendera.perbarui(delta, awan.pekat)
	terminal.perbarui(delta, pelabuhan.papan(), player.global_position.distance_squared_to(Stasiun.pos(110.0, 196.0)) < 40000.0)
	orang.hujan_k = hujan.k
	lalu.perbarui(delta)
	armada.perbarui()
	penumpang.perbarui(delta)
	alun_orang.perbarui(delta, Stasiun.koord(player.global_position), GameState.jam(), hujan.k)
	kawasan_orang.perbarui(delta, Stasiun.koord(player.global_position), GameState.jam(), hujan.k)
	peta.mahkota.perbarui(cahaya.malam)
	_hijau_t -= delta
	var kp := Stasiun.koord(player.global_position)
	if _hijau_t <= 0.0:
		_hijau_t = 0.7
		_hijau = peta.jenis_tanah(kp.x, kp.y) != "keras" and rumah.kini == null and not luar.aktif
	serangga.perbarui(delta, kp, peta.tinggi(kp.x, kp.y), hujan.k, _hijau)
	player.segarkan_kamera()
	lampu_lapak.perbarui(delta, player.camera.global_position, cahaya.malam, cahaya.mutu)
	if papan_halte:
		papan_halte.perbarui(delta)
	peta.perbarui(p)
	tumbuhan.perbarui(p)
	rumah.sudut_putar = cahaya._sudut
	rumah.perbarui(delta)
	belanja.perbarui(delta)
	peta.kota.dalam.detak(delta)
	dek.perbarui(delta)
	dek.jam = GameState.jam()
	orang.tamu_gedung = peta.kota.dalam.orang(delta, orang.pengali) + dek.orang(delta, orang.pengali)
	peta.kota.dalam.jam = GameState.jam()
	tani.perbarui(delta)
	rahasia.malam = cahaya.malam
	if not menyiapkan:
		rahasia.perbarui(delta)
	cermin.perbarui(player.camera if player.camera.current else null, vr == null and not di_menu and rumah.kini == null and not motor.dikendarai and not mobil.dikendarai and not foto.aktif, delta)
	if di_menu or menyiapkan:
		return
	var t = player.target()
	var ar := rumah.aksi()
	if ar.is_empty():
		ar = tani.aksi()
	if ar.is_empty():
		ar = dek.aksi()
	if ar.is_empty():
		ar = peta.kota.dalam.aksi()
	if ar.is_empty():
		ar = belanja.aksi()
	if ar.is_empty():
		ar = rahasia.aksi()
	if ar.is_empty():
		ar = aksi.aksi()
	if ar.is_empty() and t and t.has_method("prompt"):
		ar = ["", t.prompt()]
	layar.perbarui(delta, ar)
	var c := Paspor.periksa(self, delta)
	if not c.is_empty():
		layar.cap(c)
		GamepadPeta.getar(0.2, 0.35, 0.14)
	_say(Setelan.pantau(self, delta))
	if bertahap:
		_simpan_t += delta
		if _simpan_t > 10.0:
			_simpan_t = 0.0
			simpan()
