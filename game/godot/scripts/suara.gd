class_name Suara
extends Node
## Suara suasana stasiun: angin, kota, hujan, keramaian, burung, jangkrik, langkah kaki, bel, wahana, dan musik. Aturan volumenya dari
## versi web (copper5.md 2.9); bunyinya disintesis lewat game/blender/scripts/suara/suasana.py. Musik tema karya Bhakti.

const D := "res://assets/suara/"
var main
var _g := {}                                               # gelung: nama -> AudioStreamPlayer
var _v := {}                                               # volume sekarang
var _satu: Array = []                                      # pemutar sekali bunyi berposisi
var _pakai := 0
var _s := {}
var _kaki: Array[AudioStreamPlayer] = []                  # dua pemutar bergantian: ekor tapak kiri tidak dipotong tapak kanan
var _kaki_i := 0
var _kaki_urut := {}                                       # jenis -> sisa giliran, supaya satu berkas tidak berulang berdekatan
var _tapak := 0
var _t := {"burung": 2.0, "sinyal": 0.0, "palang": 0.0, "musik": 25.0}
var _musik: AudioStreamPlayer
var _udara := false
var _air := false
var _lagu := 0
var mati := false
var _gema: AudioEffectReverb                               # gema ruang untuk langkah, bel, dan bunyi sekali


static func gelung(nama: String) -> AudioStreamWAV:
	var w: AudioStreamWAV = load(D + nama + ".wav")
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_begin = 0
	w.loop_end = int(w.get_length() * w.mix_rate)
	return w


func pasang(m) -> void:
	main = m
	if DisplayServer.get_name() == "headless":
		mati = true
	if AudioServer.get_bus_index("Ruang") < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, "Ruang")
		AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
		_gema = AudioEffectReverb.new()
		_gema.wet = 0.03
		_gema.dry = 1.0
		_gema.hipass = 0.12
		AudioServer.add_bus_effect(AudioServer.bus_count - 1, _gema)
	else:
		_gema = AudioServer.get_bus_effect(AudioServer.get_bus_index("Ruang"), 0)
	for nama in ["angin", "daun", "kota", "dengung", "hujan", "hujan_deras", "hujan_teduh", "hujan_logam", "hujan_air", "ramai", "sungai", "jangkrik", "air_mancur", "mesin_wahana", "rcs", "kabin"]:
		var p := AudioStreamPlayer.new()
		p.stream = gelung(nama)
		p.volume_db = -80.0
		p.name = nama
		add_child(p)
		_g[nama] = p
		_v[nama] = 0.0
	for i in range(8):
		var q := AudioStreamPlayer3D.new()
		q.unit_size = 6.0
		q.max_distance = 320.0
		q.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		q.bus = "Ruang"
		q.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_PHYSICS_STEP
		add_child(q)
		_satu.append(q)
	for i in range(2):
		var ka := AudioStreamPlayer.new()
		ka.bus = "Ruang"
		add_child(ka)
		_kaki.append(ka)
	_musik = AudioStreamPlayer.new()
	add_child(_musik)
	_musik.finished.connect(func(): _t["musik"] = 60.0)


func ambil(nama: String) -> AudioStream:
	if not _s.has(nama):
		_s[nama] = load(D + nama + ".wav")
	return _s[nama]


## Bunyikan sekali di satu titik dunia.
func bunyi(nama: String, p: Vector3, db := 0.0, nada := 1.0) -> void:
	if mati:
		return
	var q: AudioStreamPlayer3D = _satu[_pakai]
	_pakai = (_pakai + 1) % _satu.size()
	q.stream = ambil(nama)
	q.global_position = p
	q.volume_db = db
	q.pitch_scale = nada
	q.play()


## Mesin ladang terdekat: satu gelung diesel berposisi. q = [letak, jenis] atau kosong.
var _ladang: AudioStreamPlayer3D

func mesin_ladang(q: Array) -> void:
	if q.is_empty() or mati:
		if _ladang:
			_ladang.stop()
		return
	if _ladang == null:
		_ladang = AudioStreamPlayer3D.new()
		_ladang.stream = gelung("mesin_ladang")
		_ladang.unit_size = 12.0
		_ladang.max_distance = 220.0
		add_child(_ladang)
	_ladang.global_position = q[0]
	_ladang.pitch_scale = 0.92 if q[1] == "panen" else 1.12
	if not _ladang.playing:
		_ladang.play()


func _atur(nama: String, v: float, dt: float, tau := 0.8) -> void:
	_v[nama] = lerpf(_v[nama], v, 1.0 - exp(-dt / tau))
	var p: AudioStreamPlayer = _g[nama]
	if _v[nama] < 0.0008:
		if p.playing:
			p.stop()
		return
	p.volume_db = linear_to_db(_v[nama])
	if not p.playing and not mati:
		p.play(randf() * p.stream.get_length() * 0.9)


static func _ss(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)


func perbarui(dt: float) -> void:
	var pl = main.player
	var kam: Vector3 = get_viewport().get_camera_3d().global_position if get_viewport().get_camera_3d() else pl.global_position
	var k := Stasiun.koord(kam)
	var luar: bool = main.luar.aktif or main.pelabuhan.aktif()
	var bawah := DekSkyway.dalam(k)                        # aula di bawah Skyway: suara luar hilang, tinggal dengung mesin dan orang
	var dalam: float = 0.0 if luar or bawah else 1.0
	var teduh := 1.0 if pl.kendaraan and not (pl.kendaraan is Motor and not pl.kendaraan is Mobil) else 0.0
	var di_rumah: float = 0.18 if (main.rumah.kini or not main.peta.kota.di_jalan(main)) else 1.0
	var aula := TerminalDalam.dalam(k) or bawah
	if aula:                                              # aula terminal: hujan teredam, gema panjang
		teduh = 1.0
	var gm: Array = [0.34, 0.92, 0.35] if aula else ([0.42, 0.85, 0.30] if main.pelabuhan.mode == "kapsul" else ([0.10, 0.25, 0.7] if main.rumah.kini else [0.03, 0.5, 0.6]))   # kuat, ukuran, redam
	var h := GameState.jam()
	var siang := _ss(5.5, 7.5, h) * (1.0 - _ss(17.5, 19.5, h))
	var tinggi := clampf(1.0 - k.z / 420.0, 0.0, 1.0)
	var ss := absf(Stasiun.bungkus(k.x - PI * 1000.0))
	var padat := _ss(100.0, 420.0, k.y) * (1.0 - _ss(2350.0, 2650.0, k.y)) * _ss(20.0, 160.0, ss)
	var kota := minf(1.0, 1.15 * padat) * tinggi
	var alam := 1.0 if k.y > 2550.0 and not (k.y > 6400.0 and k.y < 6900.0) else 0.25
	var buka := 1.0 if k.y > 2550.0 else 0.15
	if not aula and main.rumah.kini == null and main.peta.kota.di_jalan(main) and main.pelabuhan.mode != "kapsul":
		gm = [0.03 + 0.11 * kota, 0.5 + 0.3 * kota, 0.6]     # pantulan ngarai gedung
	_gema.wet = move_toward(_gema.wet, gm[0], dt * 0.25)
	_gema.room_size = move_toward(_gema.room_size, gm[1], dt * 0.6)
	_gema.damping = move_toward(_gema.damping, gm[2], dt * 0.6)
	var tt := Time.get_ticks_msec() * 0.001
	var gust := 0.5 + 0.35 * sin(tt * 0.23) + 0.25 * sin(tt * 0.61 + 1.3) * sin(tt * 0.11)
	_atur("angin", dalam * di_rumah * (0.10 * buka * maxf(0.12, gust - 0.2) + 0.12 * (1.0 - tinggi)), dt)
	_atur("daun", dalam * di_rumah * buka * tinggi * 0.07 * maxf(0.05, gust - 0.2), dt)
	_atur("kota", dalam * di_rumah * kota * kota * (0.10 + 0.24 * siang), dt)
	_atur("dengung", 0.035 if bawah and not luar else dalam * (0.05 if k.y < 150.0 or k.y > 7850.0 or (k.y > 6400.0 and k.y < 6900.0) else 0.0), dt)
	var rk: float = main.hujan.k * dalam * tinggi
	# hujan: rintik lalu lapisan deras di luar, ketukan tumpul di atap rumah, ketukan rapat di pelat mobil dan aula, desis di permukaan air
	var ruang: float = 0.0 if main.rumah.kini == null and main.peta.kota.di_jalan(main) else 1.0
	var terbuka := (1.0 - teduh) * di_rumah
	_atur("hujan", rk * 0.42 * terbuka, dt)
	_atur("hujan_deras", rk * rk * 0.34 * terbuka, dt)
	_atur("hujan_logam", rk * 0.30 * teduh, dt)
	_atur("hujan_teduh", rk * 0.30 * ruang * (1.0 - teduh), dt)
	_atur("ramai", (0.9 if bawah and not luar else dalam * di_rumah) * 0.16 * minf(1.0, main.orang.sekitar.size() / 24.0) * (0.35 + 0.65 * siang), dt)
	var ds := absf(k.y - Peta.sungai(k.x))
	_atur("sungai", dalam * tinggi * 0.28 * pow(clampf(1.0 - ds / 90.0, 0.0, 1.0), 2.0), dt)
	_atur("hujan_air", rk * 0.22 * terbuka * clampf(1.0 - ds / 45.0, 0.0, 1.0), dt)
	_atur("jangkrik", dalam * di_rumah * alam * tinggi * 0.07 * maxf(0.0, 1.0 - siang * 2.5) * (1.0 - main.hujan.k), dt)
	var dm := Vector2(Stasiun.bungkus(k.x - 40.7), k.y - 647.39).length()
	_atur("air_mancur", dalam * tinggi * 0.42 * pow(clampf(1.0 - dm / 60.0, 0.0, 1.0), 2.0), dt)
	# wahana
	var pb: Pelabuhan = main.pelabuhan
	var naik: bool = pb.mode in ["sandar", "lepas", "terbang", "auto"]
	_atur("mesin_wahana", (0.55 * pb.thr) if naik else 0.0, dt, 0.12)
	_g["mesin_wahana"].pitch_scale = 1.0 + 0.41 * pb.thr
	_atur("rcs", (0.16 * pb.rcs) if naik else 0.0, dt, 0.04)
	_atur("kabin", 0.06 if pb.aktif() else 0.0, dt)
	if mati:
		return
	_kejadian(dt, k, siang, alam, dalam * di_rumah)
	_langkah(pl)
	_musiknya(dt)


func _kejadian(dt: float, k: Vector3, siang: float, alam: float, dalam: float) -> void:
	for q in _t:
		_t[q] -= dt
	if _t["burung"] <= 0.0:
		_t["burung"] = (1.5 + 5.0 * randf() / maxf(siang, 0.2)) * (1.0 if alam > 0.5 else 2.6)
		if siang > 0.3 and dalam > 0.5 and k.z < 60.0 and main.hujan.k < 0.4:
			var a := randf() * TAU
			var r := randf_range(6.0, 26.0)
			bunyi("burung_%d" % randi_range(0, 9), Stasiun.pos(k.x + sin(a) * r, k.y + cos(a) * r, k.z + randf_range(3.0, 11.0)), -15.0, randf_range(0.92, 1.1))


## Bunyi tapak menurut permukaan, mengikuti hitungan langkah di player.gd.
func _langkah(pl) -> void:
	if pl.kendaraan:
		return
	var mendarat: bool = pl.berpijak and _udara and pl.ayun["vy"] < -0.2
	var basah: bool = pl.arungan > 0.15 or pl.berenang
	if basah and not _air:
		bunyi("ceblung", pl.global_position, -8.0)
	_air = basah
	_udara = not pl.berpijak
	if pl.langkah_kaki == _tapak and not mendarat:
		return
	_tapak = pl.langkah_kaki
	var k := Stasiun.koord(pl.global_position)
	var jn: String = "kayu" if main.rumah.kini or not main.peta.kota.di_jalan(main) else ("air" if basah else {"keras": "keras", "rumput": "rumput", "tanah": "tanah", "air": "keras"}[main.peta.jenis_tanah(k.x, k.y)])
	if k.z > 100.0:
		jn = "ubin"
	var lari: bool = pl.ayun["lari"] > 0.5 or mendarat
	var nm := "langkah_%s_%s" % [jn, "lari" if lari else "jalan"]
	if _kaki_urut.get(nm, []).is_empty():
		var u := range(10)
		u.shuffle()
		_kaki_urut[nm] = u
	var kuat: float = float(Setelan.isi["langkah"])
	if kuat < 0.02:
		return
	_kaki_i = 1 - _kaki_i
	var p := _kaki[_kaki_i]
	p.stream = ambil("%s_%d" % [nm, _kaki_urut[nm].pop_back()])
	p.volume_db = (-12.0 if mendarat else (-15.5 if lari else -20.0)) + linear_to_db(kuat) + randf_range(-2.0, 1.0)
	p.pitch_scale = randf_range(0.95, 1.05) * (1.015 if _kaki_i else 0.985)
	p.play()


func _musiknya(_dt: float) -> void:
	var v: float = float(Setelan.isi.get("musik", 0.5))
	if v <= 0.01:
		if _musik.playing:
			_musik.stop()
		return
	_musik.volume_db = linear_to_db(v * 0.35)
	if not _musik.playing and _t["musik"] <= 0.0:
		_musik.stream = load("res://assets/musik/tema%d.mp3" % (_lagu + 1))
		_lagu = 1 - _lagu
		_musik.play()
		_t["musik"] = 1e9
