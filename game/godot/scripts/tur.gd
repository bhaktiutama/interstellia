class_name Tur
extends CanvasLayer
## Tur sinematik (Y): 22 titik versi web dengan jam, cuaca, dan keterangan yang sama (copper8.md 2.12).
## Jam dan cuaca tur hanya semu: ladang, simpanan, dan jam pemain tidak ikut berubah.

signal pesan(teks: String)

const H := 4000.0
const RI := 1000.0
const AIR := Vector2(40.70, 657.39)                      # air mancur
const HUTAN := Vector4(2424.6, 2891.9, 4260.0, 4940.0)
const JALAN_BUS := 500.0
const ARTERI := 241.66

var main
var aktif := false
var i := 0
var t := 0.0
var fase := "terbang"                                      # terbang, diam
var titik: Array = []
var _dari := {}
var _ke := {}
var _lama := 4.0
var _simpan := {}
var _pose := {}
var _gelap: ColorRect
var _jdl: Label
var _ket: Label
var _bil: Array = []
var _kawan := {}
var _potong := 0.0


static func jejak(za: float) -> float:
	return (HUTAN.x + HUTAN.y) * 0.5 + 55.0 * sin((za - HUTAN.z) / 680.0 * TAU * 1.1) + 16.0 * sin((za - HUTAN.z) / 95.0)


func pasang(m) -> void:
	main = m
	layer = 9
	visible = false
	for a in [0.0, 1.0]:
		var r := ColorRect.new()
		r.color = Color.BLACK
		r.set_anchors_preset(Control.PRESET_TOP_WIDE if a == 0.0 else Control.PRESET_BOTTOM_WIDE)
		r.custom_minimum_size.y = 64
		r.grow_vertical = Control.GROW_DIRECTION_END if a == 0.0 else Control.GROW_DIRECTION_BEGIN
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(r)
		_bil.append(r)
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	v.grow_vertical = Control.GROW_DIRECTION_BEGIN
	v.offset_left = 72
	v.offset_bottom = -92
	add_child(v)
	_jdl = main.layar._label("", 34, Color.WHITE, main.layar._h_judul)
	_ket = main.layar._label("", 18, Color(0.90, 0.93, 0.96))
	for l: Label in [_jdl, _ket]:
		l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.75))
		l.add_theme_constant_override("shadow_offset_y", 1)
		l.add_theme_constant_override("shadow_outline_size", 6)
		v.add_child(l)
	_ket.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ket.custom_minimum_size.x = 760
	_gelap = ColorRect.new()
	_gelap.color = Color(0, 0, 0, 0)
	_gelap.set_anchors_preset(Control.PRESET_FULL_RECT)
	_gelap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_gelap)


func _spot(k: String) -> Dictionary:
	for q in main.peta.h["spots"]:
		if q["k"] == k:
			return q
	return {}


func _susun() -> void:
	var sk := _spot("skyway")
	var bk := _spot("hill")
	var kt := _spot("nyc")
	var gd := _spot("wheat")
	var dn := _spot("lake")
	var bb := _spot("baseball")
	var ck := _spot("cooper")
	var jg := _spot("corn")
	var m := Vector2(Stasiun.bungkus(Hub.DEK.x - kt["s"]), Hub.DEK.y - kt["za"])
	titik = [
		{"luar": "kulit", "diam": 9.0, "jam": 12.0, "cu": "cerah", "j": "Kulit luar Copper", "k": "Lambung setebal 80 m berputar 107 m/s, sekali tiap 63,4 detik. Di dalamnya ada gravitasi 1 g."},
		{"luar": "masuk", "diam": 16.0, "jam": 12.0, "cu": "cerah", "j": "Menuju Copper Corn Station", "k": "Silinder 8 km mengorbit Saturnus dan berputar sekali tiap 63,4 detik. Kita masuk perlahan lewat kaca end cap A."},
		{"mulai": "kaca", "za": 760.0, "h": 230.0, "a": 0.0, "n": -6.0, "terbang": 7.0, "diam": 4.0, "jam": 12.3, "cu": "cerah", "j": "Ukuran stasiun", "k": "Radius 1 km, panjang 8 km. Tanah di seberang ada 2 km di atas kepala."},
		{"s": ck["s"], "za": 700.0, "h": 900.0, "a": 0.0, "n": 0.0, "diam": 4.0, "jam": 12.6, "cu": "cerah", "j": "Dekat sumbu: gravitasi mengecil", "k": "Gravitasi sebanding jarak ke sumbu: 100 m dari sumbu hanya 0,1 g. Awan terlihat dari atas."},
		{"s": bb["s"], "za": bb["za"] - 260.0, "h": 0.0, "a": 0.0, "n": 26.0, "diam": 5.0, "jam": 12.9, "cu": "cerah", "j": "Gravitasi dari putaran", "k": "Putaran memberi 1 g: lantai terus mendorong kita ke arah sumbu. Tanah melengkung naik di kiri dan kanan."},
		{"s": kt["s"], "za": kt["za"], "h": 24.0, "a": rad_to_deg(atan2(m.x, m.y)), "n": 20.0, "diam": 4.0, "jam": 13.1, "cu": "cerah", "j": "Menara ikon New York", "k": "Menara 180 m di pusat kota. Di puncaknya gravitasi tinggal 0,82 g, karena lebih dekat ke sumbu."},
		{"jalur": "kolam", "h": 0.0, "n": 6.0, "diam": 8.0, "jam": 13.3, "cu": "cerah", "j": "Air mancur Coriolis", "k": "Air naik lurus 10 m/s tetapi mendarat 1,37 m searah putaran: efek Coriolis. Merpati mencari makan di plaza."},
		{"s": bb["s"] + 45.0, "za": bb["za"], "h": 0.0, "a": -90.0, "n": 4.0, "diam": 6.0, "jam": 13.7, "cu": "cerah", "bola": true, "j": "Lempar bola melawan putaran", "k": "Lempar 80 m/s, 10 derajat, melawan putaran. Lantai di bawah bola terus berputar 99 m/s."},
		{"s": sk["s"], "za": sk["za"] + 25.0, "h": 0.0, "a": sk["hd"], "n": sk["pt"], "diam": 4.0, "jam": 14.2, "cu": "cerah", "j": "Skyway: jendela ke angkasa", "k": "Di bawah kaca ini ruang hampa. Bintang dan Saturnus lewat tiap 63,4 detik; tepi silinder bergerak 99 m/s."},
		{"jalur": "hutan", "h": 0.0, "n": 4.0, "diam": 22.0, "jam": 14.8, "cu": "berawan", "j": "Hutan lebat", "k": "Pohon 22 sampai 35 m. Di pucuk pohon 30 m gravitasi 3% lebih ringan daripada di akarnya."},
		{"s": bk["s"], "za": bk["za"], "h": 0.0, "a": bk["hd"], "n": 2.0, "diam": 5.0, "jam": 15.3, "cu": "berawan", "j": "Angin di bukit", "k": "Rumput tinggi di bukit merunduk tertiup angin. Awan mulai menebal."},
		{"s": bk["s"], "za": bk["za"], "h": 190.0, "a": bk["hd"], "n": -10.0, "kawan": true, "diam": 9.0, "jam": 15.7, "cu": "berawan", "j": "Burung di bawah awan", "k": "Sekawanan burung terbang rendah di bawah awan. Udara ikut berputar bersama stasiun, jadi burung terbang seperti biasa."},
		{"s": gd["s"], "za": gd["za"], "h": 0.0, "a": gd["hd"], "n": 2.0, "diam": 4.0, "jam": 16.2, "cu": "mendung", "j": "Ladang dan siklus tanam", "k": "Satu siklus tanam 96 jam: gandum tumbuh, menguning, lalu dipanen. Langit mulai mendung."},
		{"s": 334.0, "za": 7254.0, "h": 6.0, "a": rad_to_deg(atan2(-34.0, 46.0)), "n": -3.0, "diam": 4.0, "jam": 16.6, "cu": "mendung", "j": "Rumah Cooper", "k": "Di sini \"atas\" selalu ke arah sumbu, jadi rumah dan pohon berdiri tegak ke pusat silinder."},
		{"s": 890.0, "za": JALAN_BUS + 9.5, "h": 0.0, "a": -90.0, "n": -8.0, "potong": true, "terbang": 0.8, "diam": 5.0, "jam": 17.2, "cu": "mendung", "hujan": true, "j": "Hujan miring", "k": "Hujan jatuh miring sekitar 8 derajat karena Coriolis, efek yang sama dengan air mancur."},
		{"motor": true, "diam": 60.0, "jam": 18.3, "cu": "berawan", "j": "Naik motor ke New York", "k": "Jalan lingkar rute bus merah ke New York, melawan arah putaran. Makin cepat makin ringan: di 150 km/jam berat tinggal 0,62 g."},
		{"jalur": "genangan", "h": 0.0, "n": -7.0, "terbang": 1.0, "diam": 16.0, "jam": 19.0, "cu": "berawan", "j": "Genangan di jalan kota", "k": "Hujan reda. Genangan di jalan memantulkan gedung dan lampu kota."},
		{"jalur": "malam", "terbang": 0.1, "diam": 16.0, "jam": 21.0, "cu": "cerah", "j": "Lampu kota malam", "k": "Naik dari jalan: lampu kota di seberang silinder tergantung di atas kepala. Kita menuju rumah Cooper."},
		{"gerhana": true, "s": jg["s"], "za": jg["za"], "h": 4.5, "a": 0.0, "n": 18.0, "terbang": 8.0, "diam": 9.0, "jam": 23.0, "cu": "cerah", "j": "Gerhana Saturnus", "k": "Lihat ke end cap B: Saturnus menutup Matahari sekali tiap orbit. Sinar Matahari di dalam stasiun padam."},
		{"s": dn["s"], "za": dn["za"], "h": 0.0, "a": dn["hd"], "n": 2.0, "diam": 10.0, "jam": 6.6, "cu": "cerah", "j": "Pagi berkabut", "k": "Pagi: kabut tipis menempel di tanah dan burung kembali terbang."},
		{"jalur": "langit", "terbang": 0.1, "diam": 14.0, "jam": 9.6, "cu": "cerah", "j": "Langit pagi", "k": "Naik ke langit pagi di atas danau, lalu turun ke jendela Skyway."},
		{"luar": "pergi", "diam": 18.0, "jam": 10.0, "cu": "cerah", "j": "Meninggalkan stasiun", "k": "Kita keluar lewat celah jendela Skyway dan menjauh. Saturnus di belakang. Sampai jumpa di Copper Corn Station."},
	]


func ganti() -> void:
	if aktif:
		selesai()
	else:
		mulai()


func mulai() -> void:
	var pl = main.player
	if pl.kendaraan != null or main.rumah.kini != null or main.pelabuhan.aktif() or main.hub.di_dek:
		pesan.emit("Tur bisa dimulai saat berjalan di dalam stasiun.")
		return
	if main.luar.aktif:
		main.luar.tutup()
	var k := Stasiun.koord(pl.global_position)
	var mo: Motor = main.motor
	_simpan = {"s": k.x, "za": k.y, "a": pl.arah, "n": pl._pitch, "laju": GameState.speed, "mode": main.awan.mode, "ke": main.awan.keadaan, "orbit": main.cahaya.angkasa.t, "laju_o": main.cahaya.angkasa.laju_i,
			"motor": [mo.terparkir, mo.s, mo.za, mo.arah]}
	_susun()
	aktif = true
	main.set_meta("tur", true)
	GameState.speed = 0.0
	main.cahaya.angkasa.laju_i = 0
	pl.kunci = true
	pl.set_physics_process(false)
	main.layar.hud.visible = false
	main.layar.sembunyi = true
	visible = true
	_dari = {"s": k.x, "za": k.y, "h": k.z, "a": pl.arah, "n": pl._pitch}
	_pose = _dari.duplicate()
	i = -1
	_maju()


func selesai() -> void:
	if not aktif:
		return
	aktif = false
	visible = false
	var pl = main.player
	if main.motor.dikendarai:
		main.motor.turun(true)
	main.motor.gas_uji = 0.0
	if main.luar.aktif:
		main.luar.pose = null
		main.luar.tutup()
	var mo: Motor = main.motor
	mo.terparkir = _simpan["motor"][0]
	mo.s = _simpan["motor"][1]
	mo.za = _simpan["motor"][2]
	mo.arah = _simpan["motor"][3]
	mo.visible = mo.terparkir
	mo._tata()
	GameState.jam_semu = -1.0
	GameState.speed = _simpan["laju"]
	main.awan.mode = _simpan["mode"]
	main.awan.keadaan = _simpan["ke"]
	main.cahaya.angkasa.t = _simpan["orbit"]
	main.cahaya.angkasa.laju_i = _simpan["laju_o"]
	pl.kunci = false
	pl.set_physics_process(true)
	pl.pindah(_simpan["s"], _simpan["za"], rad_to_deg(_simpan["a"]), rad_to_deg(_simpan["n"]))
	pl.camera.make_current()
	main.layar.sembunyi = false
	main.layar.hud.visible = Setelan.isi["hud"]
	main.peta._antre.clear()
	main.peta.perbarui(pl.global_position, true)


func tombol(k: int) -> bool:
	match k:
		KEY_Y, KEY_ESCAPE:
			selesai()
		KEY_RIGHT, KEY_ENTER, KEY_SPACE:
			_maju()
	return true


static func _ss(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)


func _maju() -> void:
	var L: Dictionary = titik[i] if i >= 0 else {}
	if L.has("motor") and main.motor.dikendarai:
		main.motor.gas_uji = 0.0
		main.motor.turun(true)
		main.player.set_physics_process(false)
		var k := Stasiun.koord(main.player.global_position)
		_pose = {"s": k.x, "za": k.y, "h": main.peta.tinggi(k.x, k.y), "a": -PI / 2.0, "n": 0.0}
	i += 1
	if i >= titik.size():
		selesai()
		pesan.emit("Tur selesai.")
		return
	var K: Dictionary = titik[i]
	t = 0.0
	fase = "terbang"
	_dari = _pose.duplicate()
	main.awan.mode = K["cu"]
	main.awan.keadaan = K["cu"]
	var beda: bool = L.has("luar") != K.has("luar") and not K.has("mulai") and K.get("luar", "") != "pergi"
	_potong = 1.0 if K.has("potong") or beda or i == 0 else 0.0
	if K.has("luar"):
		if not main.luar.aktif:
			main.luar.buka()
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		fase = "diam"
	else:
		if main.luar.aktif:
			main.luar.pose = null
			main.luar.tutup()
			main.player.set_physics_process(false)
	if K.has("mulai"):                                      # tepat di posisi kamera luar yang sudah menembus kaca
		var th: float = -PI / 2.0 - main.cahaya._sudut
		_dari = {"s": fposmod(th * RI, TAU * RI), "za": 20.0, "h": RI - 400.0, "a": 0.0, "n": 0.0}
		K["s"] = _dari["s"]
	if K.has("gerhana"):
		_gerhana(K)
	if K.has("motor"):
		fase = "diam"
		var pl = main.player
		pl.pindah(890.0, JALAN_BUS + 9.5, -90.0)
		pl.berpijak = true
		pl.set_physics_process(true)
		main.motor.terparkir = false
		main.motor.naik()
		main.motor.v = 4.0
		_potong = 0.0
	_ke = _tuju(K, 0.0)
	var j := Vector2(Stasiun.bungkus(_ke["s"] - _dari["s"]), _ke["za"] - _dari["za"]).length() if not K.has("luar") else 0.0
	_lama = K.get("terbang", clampf(2.5 + j / 420.0, 3.0, 9.0))
	if _potong > 0.0:
		_dari = _ke.duplicate()
		_lama = minf(_lama, 0.8)
	_jdl.text = Bahasa.t(K["j"])
	_ket.text = Bahasa.t(K["k"])


## Letak kamera titik K pada bagian u (0 sampai 1) dari waktu diam.
func _tuju(K: Dictionary, u: float) -> Dictionary:
	if K.has("jalur"):
		var A: Dictionary = K.get("awal", _pose)
		match K["jalur"]:
			"kolam":
				var a := 0.4 + 2.2 * u
				return _isi(AIR.x + 12.0 * sin(a), AIR.y + 12.0 * cos(a), 0.0, a + PI - 0.5, 6.0)
			"hutan":
				var z := HUTAN.w - 60.0 + 64.0 * u
				return _isi(jejak(z), z, 0.0, atan2(jejak(z + 0.5) - jejak(z - 0.5), 1.0), 4.0)
			"genangan":
				var sw: float = round(float(A["s"]) / ARTERI) * ARTERI + 15.2
				var z1 := JALAN_BUS + 14.5
				var d1 := Vector2(sw - float(A["s"]), z1 - float(A["za"]))
				var d := u * (d1.length() + 30.0)
				if d < d1.length():
					var q := d / maxf(d1.length(), 0.01)
					return _isi(A["s"] + d1.x * q, A["za"] + d1.y * q, 0.0, lerp_angle(-PI / 2.0, -0.14, _ss(0.0, 1.0, q * 1.4)), -7.0)
				return _isi(sw, z1 + d - d1.length(), 0.0, -0.14, -7.0)
			"malam":
				var up := _ss(0.0, 0.45, u)
				var mv := _ss(0.2, 1.0, u)
				var q := _isi(A["s"] + Stasiun.bungkus(300.0 - float(A["s"])) * mv, lerpf(A["za"], 6650.0, mv), 0.0, lerp_angle(lerp_angle(A["a"], PI, _ss(0.0, 0.4, u)), 0.0, _ss(0.55, 1.0, u)), 0.0)
				q["h"] = float(A["h"]) + 420.0 * up
				q["n"] = lerpf(A["n"], deg_to_rad(-14.0), up) + deg_to_rad(22.0) * _ss(0.55, 1.0, u)
				return q
			"langit":
				var sk := _spot("skyway")
				var mv := _ss(0.06, 0.9, u)
				var dn := _ss(0.5, 1.0, u)
				var q := _isi(A["s"] + Stasiun.bungkus(sk["s"] - float(A["s"])) * mv, lerpf(A["za"], sk["za"] + 25.0, mv), 0.0, lerp_angle(A["a"], PI / 2.0, _ss(0.08, 0.8, u)), 0.0)
				q["h"] = lerpf(lerpf(A["h"], 480.0, _ss(0.0, 0.4, u)), 2.0, dn)
				q["n"] = lerpf(lerpf(A["n"], deg_to_rad(-18.0), _ss(0.0, 0.3, u)), deg_to_rad(-80.0), _ss(0.62, 1.0, u))
				return q
	if K.has("luar") or K.has("motor"):
		return _pose
	return _isi(K["s"], K["za"], K["h"], deg_to_rad(K["a"]), K["n"])


func _isi(s: float, za: float, h: float, a: float, n: float) -> Dictionary:
	s = fposmod(s, TAU * RI)
	return {"s": s, "za": za, "h": main.peta.tinggi(s, za) + h if h < 60.0 else h, "a": a, "n": deg_to_rad(n)}


## Gerhana di tengah waktu diam, di tempat yang Mataharinya sedang tinggi saat itu.
func _gerhana(K: Dictionary) -> void:
	var o: Angkasa = main.cahaya.angkasa
	var bd := 1e9
	var T := 8.0
	var bs: float = K["s"]
	for a in range(12, 61):
		for ds in range(-1200, 1201, 60):
			var th := (float(K["s"]) + ds) / RI
			var e := absf(angle_difference(th + main.cahaya._sudut + Stasiun.OMEGA * (a * 0.5 + 4.5), -PI / 2.0))
			var c := e + 0.004 * a * 0.5 + 0.0002 * absf(ds)
			if c < bd and main.peta.air(float(K["s"]) + ds, K["za"]) == Vector2.ZERO:
				bd = c
				T = a * 0.5
				bs = float(K["s"]) + ds
	K["s"] = fposmod(bs, TAU * RI)
	K["terbang"] = T
	o.t += o.gerhana_dalam() + 900.0
	o._ingat = true
	var w: float = main.cahaya._sudut + Stasiun.OMEGA * (T + 4.5)
	var d := Basis(Vector3(0, 0, 1), -w) * Angkasa.SURYA
	var th := float(K["s"]) / RI
	var up := Vector3(-cos(th), -sin(th), 0.0)
	var tg := Vector3(up.y, -up.x, 0.0)
	K["a"] = rad_to_deg(atan2(d.dot(tg), d.z))
	K["n"] = rad_to_deg(asin(clampf(d.dot(up), -1.0, 1.0))) - 4.0


func _pasang_pose(q: Dictionary) -> void:
	_pose = q
	var pl = main.player
	pl.global_position = Stasiun.pos(q["s"], q["za"], q["h"])
	pl.arah = q["a"]
	pl.velocity = Vector3.ZERO
	pl._tegakkan()
	pl.angguk(q["n"])


func _luar(K: Dictionary, u: float) -> void:
	var L: Luar = main.luar
	var e := _ss(0.0, 1.0, u)
	var v := 1.0 - e
	match K["luar"]:
		"kulit":
			var p := Vector3(0, 1340.0, -H + 850.0 + 90.0 * u)
			L.pose = Transform3D(Basis.looking_at(Vector3(0, 1080.0, -H + 1150.0 + 60.0 * u) - p, Vector3.UP), p)
		"masuk":
			var p := Vector3(0, 1340.0 * v * v * v + 3.0 * 1340.0 * v * v * e - 3.0 * 400.0 * v * e * e - 400.0 * e * e * e,
					(-H + 940.0) * v * v * v + 3.0 * (-H - 1600.0) * v * v * e + 3.0 * (-H - 1600.0) * v * e * e + (-H + 20.0) * e * e * e)
			var b := Vector3(0, 1080.0 * v * v - 400.0 * e * e, (-H + 1210.0) * v * v + 2.0 * -H * v * e + (-H + 420.0) * e * e)
			L.pose = Transform3D(Basis.looking_at(b - p, Vector3.UP), p)
		"pergi":                                               # menembus celah Skyway ikut berputar, lalu menjauh di kerangka inersia
			var tt := u * float(K["diam"])
			var th: float = float(_pose["s"]) / RI
			if not K.has("w0"):
				K["w0"] = main.cahaya._sudut
			var ke := Vector3(cos(th), sin(th), 0.0)
			var sg := Vector3(-ke.y, ke.x, 0.0)                   # +s
			var kel := 70.0 * tt * tt / 6.0 if tt < 3.0 else 70.0 * (tt - 1.5)
			var jauh := pow(maxf(tt - 6.0, 0.0) / 12.0, 2.2) * 9000.0
			var p: Vector3 = ke * (RI - 3.7 + kel) + Vector3(0, 0, float(_pose["za"]) - H)
			var q := deg_to_rad(80.0)
			var f0 := (sg * cos(q) + ke * sin(q)).normalized()
			var bp := _ss(3.0, 9.0, tt)
			p += (ke * 0.72 + sg * 0.25 + Vector3(0, 0, -0.55)) * jauh
			var tj := (Vector3(0, 0, lerpf(float(_pose["za"]) - H, 0.0, bp)) - p).normalized()
			var f := f0.slerp(tj, bp) if f0.dot(tj) > -0.98 else (f0 + sg * bp * 1.5).normalized().slerp(tj, bp)
			# ikut putaran stasiun penuh sampai lewat lambung, lalu lepas pelan ke kerangka inersia
			var w: float = K["w0"] + Stasiun.OMEGA * (tt if tt < 6.0 else 6.0 + 2.0 * (1.0 - exp((6.0 - tt) * 0.5)))
			var atas := (sg * sin(q) - ke * cos(q)).normalized()        # atas kamera saat menunduk ke kaca, menghadap +s
			if absf(f.dot(atas)) > 0.97:
				atas = Vector3(0, 0, 1)
			L.pose = Transform3D(Basis(Vector3(0, 0, 1), w), Vector3.ZERO) * Transform3D(Basis.looking_at(f, atas), p)


func perbarui(dt: float) -> void:
	if not aktif:
		return
	var K: Dictionary = titik[i]
	t += dt
	# jam tur berjalan halus ke jam titik ini
	var ja: float = GameState.jam()
	GameState.jam_semu = fposmod(ja + fposmod(float(K["jam"]) - ja, 24.0) * (1.0 - exp(-dt * 1.6)) if _potong <= 0.0 else float(K["jam"]), 24.0) if fposmod(float(K["jam"]) - ja, 24.0) < 23.5 else ja
	main.awan.percepat(dt * 12.0)
	var gl := 0.0
	if _potong > 0.0:
		gl = 1.0 - clampf(t / 0.7, 0.0, 1.0)
	if fase == "terbang":
		var u := clampf(t / _lama, 0.0, 1.0)
		var e := _ss(0.0, 1.0, u)
		var A := _dari
		var B := _ke
		var d := Vector2(Stasiun.bungkus(B["s"] - A["s"]), B["za"] - A["za"])
		var q := {"s": fposmod(A["s"] + d.x * e, TAU * RI), "za": A["za"] + d.y * e, "a": lerp_angle(A["a"], B["a"], e), "n": lerpf(A["n"], B["n"], e)}
		var naik := minf(240.0, d.length() * 0.10) * 4.0 * e * (1.0 - e)
		q["h"] = maxf(lerpf(A["h"], B["h"], e) + naik, main.peta.tinggi(q["s"], q["za"]) + (minf(A["h"], B["h"]) if d.length() < 3.0 else 0.0))
		_pasang_pose(q)
		if u >= 1.0:
			fase = "diam"
			t = 0.0
			K["awal"] = _pose.duplicate()
			if K.has("bola"):
				var bl: Bola = main.bola
				bl.laju = 80.0
				bl.naik = 10.0
				var bb2 := bl.lepas(false)
				bb2["tur"] = true
				main.suara.bunyi("pukul_kayu", main.player.global_position + Stasiun.atas(main.player.global_position) * 1.6, 2.0)
	else:
		var lama: float = K["diam"]
		var u := clampf(t / lama, 0.0, 1.0)
		if K.has("luar"):
			_luar(K, u)
			if K["luar"] == "pergi":
				gl = maxf(gl, _ss(0.93, 1.0, u))
		elif K.has("motor"):
			var mo: Motor = main.motor
			var sisa := Stasiun.bungkus(mo.s - (ARTERI + 24.0))
			mo.gas_uji = -0.8 if sisa < mo.v * mo.v / 13.0 + 4.0 else 1.0
			mo.belok_uji = 0.0
			if (sisa < 30.0 and mo.v < 0.6) or sisa < -30.0:
				_maju()
				return
		elif K.has("jalur"):
			_pasang_pose(_tuju(K, u))
		elif K.has("kawan"):
			var kw: Vector3 = main.burung.pusat(_pose["s"], _pose["za"])
			if kw != Vector3.INF:
				var p: Vector3 = main.player.camera.global_position
				var dd := kw - p
				var up := Stasiun.atas(p)
				var tg := Vector3(up.y, -up.x, 0.0)
				var q := _pose.duplicate()
				q["a"] = lerp_angle(q["a"], atan2(dd.dot(tg), dd.z), 1.0 - exp(-dt * 1.2))
				q["n"] = lerpf(q["n"], asin(clampf(dd.normalized().dot(up), -1.0, 1.0)), 1.0 - exp(-dt * 1.2))
				_pasang_pose(q)
		else:                                                # diam: maju sangat pelan supaya gambar hidup
			var q := _ke.duplicate()
			q["a"] = float(q["a"]) + deg_to_rad(2.2) * u
			_pasang_pose(q)
		if t >= lama:
			_maju()
			return
	_gelap.color.a = gl
	var tk := _ss(0.3, 1.2, t) if fase == "terbang" or K.has("luar") or K.has("motor") else 1.0
	_jdl.modulate.a = tk
	_ket.modulate.a = tk
