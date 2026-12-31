class_name Mobil
extends Motor
## Mobil parkir yang dikemudikan: E di dekatnya masuk, W gas, S rem dan mundur, A/D setir, Shift sport, Spasi klakson, V kamera belakang, E atau C keluar.
## Gerak memakai rumus stepMoto versi web dengan angka mobilnya (docs/app/inventaris, 36m); model dari game/blender/scripts/mobil.
## Satu simpul ini menjadi mobil mana pun yang sedang dipakai; setelah ditinggal, mobil kembali ke daftar parkir (perabot_kota.gd).

const NAMA := {"sedan": "sedan", "hatch": "hatchback", "suv": "SUV", "van": "van", "pikap": "pikap"}
const V_MOBIL := 33.4
const V_MOBIL_SPORT := 50.0
const V_MOBIL_MUNDUR := 4.2
const GIGI_MOBIL := [9.0, 15.0, 22.0, 29.0, 36.0, 43.0]
const LAPIS := 2                                          # lapis gambar mobil sendiri: tidak masuk kamera spion dan lampu rem

var jenis := ""
var taksi := false
var milik := false                                        # pikap milik pemain (muatan.gd), bukan mobil pinjaman
var mata_isi := Vector3(-0.39, 1.3, 0.0)
var belakang := false                                     # kamera belakang (V)
var _set := ""                                            # nama set perabot asal
var _warna: PackedFloat32Array
var _u := {}                                              # ukuran
var _t := {}                                              # titik
var _wb := 2.7
var _mata := Vector3.ZERO
var _setir: MeshInstance3D
var _jarum := []
var _roda := []                                           # [simpul poros, depan]
var _putar := 0.0
var _bh: ShaderMaterial
var _bh_roda: ShaderMaterial
var _bh_kabin: ShaderMaterial
var _kc: ShaderMaterial
var hujan_k := 0.0                                          # kuat hujan di atas mobil (main.gd)
var _isi: Node3D                                          # semua mesh mobil yang sedang dipakai
var _spion: SubViewport
var _kamera_spion: Camera3D
var _bingkai := 0
var _pindahan := {}                                       # kunci letak -> StaticBody3D mobil yang ditinggal
var _dekat := {}
var _t_dekat := -1


## Setengah panjang, setengah lebar, 1 bila sedang dikemudikan: dipakai tanaman ladang untuk menyingkir.
func badan() -> Vector3:
	return Vector3(float(_u.get("h", 2.2)), 1.0, 1.0 if dikendarai else 0.0)


func pasang(p: Peta, pl) -> void:
	peta = p
	pemain = pl
	folder_suara = MobilAset.F + "suara/"
	SUARA_RPM = [800, 1600, 2600, 4000, 6000]
	_bh = MobilAset.bahan(peta.derau)
	_bh_roda = MobilAset.bahan(peta.derau)
	_bh_roda.set_shader_parameter("roda", 1.0)
	_bh_kabin = MobilAset.bahan(peta.derau)
	_bh_kabin.set_shader_parameter("kabin", 1.0)
	_kc = MobilAset.bahan_kaca(peta.derau)
	_kc.render_priority = 2
	_spion = SubViewport.new()
	_spion.size = Vector2i(640, 224)
	_spion.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_spion.positional_shadow_atlas_size = 0
	add_child(_spion)
	_kamera_spion = Camera3D.new()
	_kamera_spion.fov = 21.0
	_kamera_spion.near = 0.1
	_kamera_spion.far = 900.0
	_kamera_spion.cull_mask = 0xFFFFF & ~(LAPIS | CerminKaca.LAPIS_RINGAN | ModeVR.LAPIS_TANGAN | Awan.LAPIS)
	_spion.add_child(_kamera_spion)
	for q: ShaderMaterial in [_bh, _bh_kabin]:
		q.set_shader_parameter("spion", _spion.get_texture())
	_lampu = SpotLight3D.new()
	_lampu.spot_range = 90.0
	_lampu.spot_angle = 40.0
	_lampu.spot_angle_attenuation = 1.5
	_lampu.spot_attenuation = 1.1
	_lampu.light_color = Color(1.0, 0.96, 0.89)
	_lampu.shadow_enabled = true
	_lampu.shadow_bias = 0.06
	_lampu.light_volumetric_fog_energy = 0.0
	add_child(_lampu)
	_rem = OmniLight3D.new()
	_rem.omni_range = 4.0
	_rem.light_color = Color(1.0, 0.12, 0.06)
	_rem.light_cull_mask = 0xFFFFF & ~LAPIS
	add_child(_rem)
	_pasang_suara()
	_sekali["pintu"] = _pemutar("pintu", false)
	visible = false
	set_physics_process(false)


# ---------- pilih, masuk, keluar ----------
## Dipakai player.gd: mobil parkir yang sedang dihadapi, atau null.
func dekat() -> Node:
	if dikendarai or not pemain.berpijak:
		return null
	if Engine.get_process_frames() - _t_dekat > 5 or _t_dekat < 0:
		_t_dekat = Engine.get_process_frames()
		var k := Stasiun.koord(pemain.global_position)
		_dekat = peta.perabot.mobil_dekat(k.x, k.y, pemain.arah)
	return self if not _dekat.is_empty() else null


func prompt() -> String:
	if _dekat.is_empty():
		return ""
	return "E: kemudikan pikapmu" if pemain.tani and pemain.tani.muatan.adalah_pikap(_dekat["s"], _dekat["za"]) else "E: kemudikan %s" % NAMA[_dekat["jenis"]]


func interact() -> String:
	_t_dekat = -1
	if dekat() == null:
		return ""
	masuk(_dekat)
	return "Mengemudi: W gas, S rem dan mundur, A/D setir, Shift sport, Spasi klakson, V kamera belakang, E atau C keluar."


func masuk(m: Dictionary) -> void:
	_set = m["nm"]
	jenis = m["jenis"]
	var mt: Muatan = pemain.tani.muatan if pemain.tani else null
	milik = mt != null and mt.adalah_pikap(m["s"], m["za"])
	var d: PackedFloat32Array = m["data"]
	_warna = d.slice(12, 16)
	var maju := Vector3(d[2], d[6], d[10])
	var asal := Vector3(d[3], d[7], d[11])
	taksi = peta.perabot.ambil(m)
	var kn := _kunci(asal)
	if _pindahan.has(kn):
		_pindahan[kn].queue_free()
		_pindahan.erase(kn)
	else:
		peta.buang_kolisi(m["s"], m["za"])
	var up := Stasiun.atas(asal)
	arah = atan2(maju.dot(Vector3(up.y, -up.x, 0.0)), maju.z)
	s = m["s"]
	za = m["za"]
	for b in [_bh, _bh_roda, _bh_kabin]:
		b.set_shader_parameter("benih", MobilAset.benih(asal))      # ragam atap dan debunya tetap sama seperti saat terparkir
	_susun()
	mata_isi = _mata
	dikendarai = true
	if milik:
		mt._pikap_lama = []
	terparkir = false
	belakang = false
	v = 0.0; yaw = 0.0; setir = 0.0; miring = 0.0; toleh = 0.0; gas = 0.0; rpm = 300.0; gigi = 0; angguk = 0.0; acc = 0.0
	_sy = 0.0; _svy = 0.0; _vhs = 0.0; guncang = 0.0; _t_permukaan = 0.0; _toleh_diam = 0.0
	lihat = deg_to_rad(-5.0)
	h = peta.tinggi(s, za)
	_h_lalu = h
	visible = true
	pemain.mulai_kendara(self, 0.95)
	pemain.camera.near = 0.05
	for q: String in ["pintu", "starter"]:
		_sekali[q].volume_db = -7.0
		_sekali[q].play()
	_tata()


func turun(paksa := false) -> bool:
	if not dikendarai:
		return true
	if absf(v) > 2.8 and not paksa:
		pesan.emit("Pelankan dulu di bawah 10 km/jam untuk keluar.")
		return false
	parkir()
	var off: float = 0.95 * _u["wx"] + 0.55
	var titik := Vector2(s, za) + Vector2(sin(arah), cos(arah)) * _mata.z + Vector2(cos(arah), -sin(arah)) * -off
	for sisi: float in [-1.0, 1.0]:                           # pintu pengemudi di kanan; bila terhalang lewat kiri
		var q := Vector2(s, za) + Vector2(sin(arah), cos(arah)) * _mata.z + Vector2(cos(arah), -sin(arah)) * off * sisi
		if peta.jenis_tanah(q.x, q.y) != "air" and _lega(q):
			titik = q
			break
	pemain.selesai_kendara(titik.x, titik.y, arah + toleh, 0.0)
	pemain.camera.near = 0.1
	_sekali["pintu"].volume_db = -7.0
	_sekali["pintu"].play()
	visible = false
	_t_dekat = -1
	pesan.emit("Keluar dari mobil. E di dekat mobil: kemudikan lagi.")
	return true


## Ruang untuk berdiri di (s, za)?
func _lega(q: Vector2) -> bool:
	var c := CapsuleShape3D.new()
	c.radius = 0.30
	c.height = 1.6
	var p := PhysicsShapeQueryParameters3D.new()
	p.shape = c
	p.collision_mask = 1
	p.exclude = [pemain.get_rid()]
	p.transform = Stasiun.di(q.x, q.y, peta.tinggi(q.x, q.y) + 1.0)
	return get_world_3d().direct_space_state.intersect_shape(p, 1).is_empty()


## Tinggalkan mobil di tempatnya: kembali jadi mobil parkir dengan kotak tabrakan sendiri.
func parkir() -> void:
	dikendarai = false
	v = 0.0; yaw = 0.0; miring = 0.0; gas = 0.0; _sy = 0.0; angguk = 0.0; acc = 0.0; setir = 0.0
	h = peta.tinggi(s, za)
	var t := kerangka(0.0, _lereng())
	_taruh(_set, t, _warna, taksi, _u)
	if pemain.tani:
		pemain.tani.muatan.turun(milik, s, za, arah)
	PohonNyata.segala_arah = false
	_spion.render_target_update_mode = SubViewport.UPDATE_DISABLED


func _taruh(nm: String, t: Transform3D, warna: PackedFloat32Array, tk: bool, u: Dictionary) -> void:
	peta.perabot.taruh(nm, t, warna, tk)
	var b := StaticBody3D.new()
	b.collision_layer = 1
	var sh := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(1.9 * u["wx"], u["ct"] + 1.0, 2.0 * u["h"] + 0.1)
	sh.shape = bx
	sh.position.y = u["ct"] * 0.5 - 0.5
	b.add_child(sh)
	peta.add_child(b)
	b.global_transform = t
	_pindahan[_kunci(t.origin)] = b


## Mobil terparkir di (s, za) menghadap a, dengan kemiringan tanah di bawahnya.
func rangka_di(s_: float, za_: float, a: float, wb := 3.55) -> Transform3D:
	var p := wb * 0.5
	var l := atan2(peta.tinggi(s_ + sin(a) * p, za_ + cos(a) * p) - peta.tinggi(s_ - sin(a) * p, za_ - cos(a) * p), wb)
	var t := Stasiun.di(s_, za_, peta.tinggi(s_, za_), a)
	return Transform3D(t.basis * Basis(Vector3.RIGHT, -l), t.origin)


func taruh_di(nm: String, s_: float, za_: float, a: float, warna: PackedFloat32Array) -> void:
	_taruh(nm, rangka_di(s_, za_, a), warna, false, MobilAset.ambil(PerabotKota.MOBIL[nm])["ukuran"])


func angkat_di(nm: String, s_: float, za_: float) -> void:
	var o := Stasiun.pos(s_, za_, peta.tinggi(s_, za_))
	var d := PackedFloat32Array()
	d.resize(16)
	d[3] = o.x
	d[7] = o.y
	d[11] = o.z
	peta.perabot.ambil({"nm": nm, "data": d})
	if _pindahan.has(_kunci(o)):
		_pindahan[_kunci(o)].queue_free()
		_pindahan.erase(_kunci(o))


static func _kunci(p: Vector3) -> Vector3i:
	return Vector3i((p * 5.0).round())


func tombol(k: int) -> bool:
	match k:
		KEY_SPACE:
			klakson()
		KEY_V:
			belakang = not belakang
		KEY_E:
			turun()
		_:
			return false
	return true


func huruf_gigi() -> String:
	return "R" if v < -0.1 else ("P" if gigi == 0 else str(gigi))


# ---------- model ----------
func _susun() -> void:
	if _isi:
		_isi.queue_free()
	_isi = Node3D.new()
	add_child(_isi)
	var k := MobilAset.ambil(jenis)
	_u = k["ukuran"]
	_t = {}
	for n in k["titik"]:
		_t[n] = Vector3(k["titik"][n][0], k["titik"][n][1], k["titik"][n][2])
	_mata = _t["mata"]
	_bh.set_shader_parameter("atap", k["atap"] if not taksi else Vector4.ZERO)
	_bh.set_shader_parameter("pelat", k["pelat"])
	_wb = _u["por"][1] - _u["por"][0]
	var c := Color(_warna[0], _warna[1], _warna[2])
	_bh.set_shader_parameter("warna", Vector3(c.r, c.g, c.b))
	_bh_roda.set_shader_parameter("warna", Vector3(c.r, c.g, c.b))
	_pasang(k["badan"], _bh, _isi)
	_pasang(k["kabin"], _bh_kabin, _isi)
	var ky := _pasang(k["kaca"], _kc, _isi)
	ky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var b := _pasang(k["p2"], _bh, _isi)                      # bayangan memakai mesh ringan
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_setir = _pasang(k["setir"], _bh_kabin, _isi)
	_setir.position = _t["setir"]
	_jarum = []
	for sg in [1.0, -1.0]:
		var j := _pasang(k["jarum"], _bh_kabin, _isi)
		j.position = _t["jam"] + Vector3(0.086 * sg, 0, 0)
		_jarum.append(j)
	_roda = []
	for i in range(2):
		for sg in [1, -1]:
			var r := _pasang(k["roda_ki" if sg > 0 else "roda_ka"], _bh_roda, _isi)
			r.position = Vector3(sg * _u["jejak"], _u["rr"], _u["por"][i])
			_roda.append([r, i == 1])
	if taksi:
		var l := _pasang(peta.perabot._mesh[PerabotKota.LAMPU_TAKSI][0], peta.perabot._bahan[PerabotKota.LAMPU_TAKSI], _isi)
		l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var lp: Vector3 = _t["lampu"]
	_lampu.position = Vector3(0, lp.y, _u["h"] + 0.05)
	_lampu.rotation = Vector3(deg_to_rad(-3.4), PI, 0)
	_rem.position = Vector3(0, 0.75, -_u["h"] - 0.25)


func _pasang(m: Mesh, bh: Material, induk: Node3D) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = bh
	n.layers = LAPIS
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	induk.add_child(n)
	return n


# ---------- gerak ----------
func _lereng() -> float:
	var p := _wb * 0.5
	return atan2(peta.tinggi(s + sin(arah) * p, za + cos(arah) * p) - peta.tinggi(s - sin(arah) * p, za - cos(arah) * p), _wb)


func _langkah(dt: float, f: float, b: float) -> void:
	_waktu += dt
	_t_permukaan -= dt
	if _t_permukaan <= 0.0:
		_t_permukaan = 0.25
		permukaan = peta.jenis_tanah(s, za)
	var keras := permukaan == "keras"
	var r := Stasiun.R - h
	var ga := pow(Stasiun.OMEGA * r + v * sin(arah), 2.0) / r
	var mu := 0.85 if keras else 0.55
	var vmax := V_MOBIL_SPORT if sport else V_MOBIL
	var thr := maxf(f, 0.0)
	var brk := maxf(-f, 0.0)
	gas = _halus(gas, thr, dt, 0.12)
	var a := 0.0
	if v >= -0.1:
		a += gas * minf(minf(4.0 if sport else 2.7, 75.0 / maxf(v, 1.0)) * clampf((vmax - v) / 1.5, 0.0, 1.0), mu * ga)
		if brk > 0.0:
			a -= brk * 0.9 * mu * ga if v > 0.3 else brk * 1.2
		if thr < 0.05 and v > 1.0:
			a -= 0.5
	else:
		a += thr * 0.9 * mu * ga - brk * 1.2
	var sg := signf(v)
	a -= sg * ((0.012 if keras else 0.05) * ga + 0.0005 * v * v)
	var v0 := v
	v += a * dt
	if brk < 0.05 and thr < 0.05 and sg != 0.0 and signf(v) != sg:
		v = 0.0
	if v0 > 0.3 and v < 0.0 and brk > 0.0:
		v = 0.0
	v = clampf(v, -V_MOBIL_MUNDUR, V_MOBIL_SPORT * 1.05)
	if thr < 0.05 and brk < 0.05 and absf(v) < 0.15:
		v = 0.0
	acc = (v - v0) / dt
	setir = _halus(setir, b, dt, 0.12)
	var av := absf(v)
	var ym := minf(minf(av / _wb * tan(0.6), 0.75 * mu * ga / maxf(av, 0.5)), 1.4)
	yaw = -setir * ym * (-1.0 if v < 0.0 else 1.0)
	arah += yaw * dt
	miring = _halus(miring, clampf(0.012 * v * yaw, -0.045, 0.045), dt, 0.18)      # badan mobil rebah ke luar tikungan
	var s0 := s
	var z0 := za
	var n := Vector2.ZERO
	if v != 0.0:
		n = _geser(v * sin(arah) * dt, v * cos(arah) * dt)
		if n.length() > 0.01:
			var ke := -(n.x * sin(arah) + n.y * cos(arah)) / n.length() * (-1.0 if v < 0.0 else 1.0)
			if ke > 0.3:
				if av > 3.5 and ke > 0.6:
					_tabrak(av)
				v *= 1.0 - ke
	if za < 3.0 or za > Stasiun.L - 3.0:
		za = clampf(za, 3.0, Stasiun.L - 3.0)
		if av > 3.5:
			_tabrak(av)
		v = 0.0
	if peta.jenis_tanah(s + sin(arah) * 1.4 * signf(v), za + cos(arah) * 1.4 * signf(v)) == "air":
		s = s0
		za = z0
		if av > 1.0 and _waktu - _t_tabrak > 2.0:
			_t_tabrak = _waktu
			pesan.emit("Mobil berhenti di tepi air.")
		v = 0.0
	jarak_tempuh += av * dt
	h = peta.tinggi(s, za)
	var ang := -0.022 * minf(1.0, -acc / 8.0) if acc < 0.0 else 0.012 * minf(1.0, acc / 4.0)
	angguk = _halus(angguk, _lereng() + ang, dt, 0.12)
	var vh := (h - _h_lalu) / dt
	var vhs := _halus(_vhs, vh, dt, 0.08)
	var ag := clampf((vhs - _vhs) / dt, -8.0, 8.0)
	_h_lalu = h
	_vhs = vhs
	_svy += (-180.0 * _sy - 20.0 * _svy - ag) * dt
	_sy = clampf(_sy + _svy * dt, -0.04, 0.04)
	_toleh_diam += dt
	if _toleh_diam > 1.2 and av > 1.5:
		toleh *= exp(-dt / 0.5)
	guncang = maxf(0.0, guncang - dt * 1.5)
	var g := maxi(gigi, 1)
	if av < 0.3 and thr < 0.05:
		g = 0
	else:
		while g < 6 and av > GIGI_MOBIL[g - 1] * 0.95:
			g += 1
		while g > 1 and av < GIGI_MOBIL[g - 2] * 0.7:
			g -= 1
	gigi = g
	rpm = _halus(rpm, 800.0 + 2600.0 * gas if g == 0 else minf(6400.0, 1300.0 + 4800.0 * av / GIGI_MOBIL[g - 1] * (0.85 + 0.15 * gas)), dt, 0.09)
	_putar = fposmod(_putar + v * dt / float(_u["rr"]), TAU)


## Tiga lingkaran berjari-jari 0,95 m sepanjang mobil (depan, tengah, belakang), seperti di web. Hasil: normal dinding (s, za).
func _geser(ds: float, dz: float) -> Vector2:
	var hl := maxf(0.4, float(_u["h"]) - 0.95)
	var d := Vector2(ds, dz)
	var n := Vector2.ZERO
	for o in ([hl, 0.0, -hl] if v > 0.0 else [-hl, 0.0, hl]):
		var p := Vector2(s + sin(arah) * o, za + cos(arah) * o)
		var q: Vector4 = pemain.geser_kendara(p.x, p.y, h, d.x, d.y)
		d = Vector2(Stasiun.bungkus(q.x - p.x), q.y - p.y)
		if absf(q.z) + absf(q.w) > 0.01:
			n = Vector2(q.z, q.w)
	s = fposmod(s + d.x, Stasiun.KEL)
	za += d.y
	return n


func _tabrak(laju: float) -> void:
	guncang = minf(1.0, laju / 12.0)
	if _waktu - _t_tabrak > 1.5:
		_t_tabrak = _waktu
		_sekali["bentur"].volume_db = linear_to_db(minf(1.0, laju / 15.0))
		_sekali["bentur"].play()
		GamepadPeta.getar(0.4, minf(1.0, laju / 12.0), 0.22)
		pesan.emit("Tabrakan pada %d km/jam. Mobil berhenti." % int(laju * 3.6))


# ---------- tampilan ----------
func sudut_setang() -> float:
	return clampf(_wb * yaw / maxf(absf(v), 1.2) * (-1.0 if v < 0.0 else 1.0) - 0.05 * setir, -0.6, 0.6)


func _tata() -> void:
	if _isi == null:
		return
	global_transform = kerangka(miring, angguk)
	_isi.position = Vector3(0, 0.5 * _sy, 0)
	var belok := sudut_setang()
	for q in _roda:                                             # roda tetap di jalan saat badan rebah
		var r: MeshInstance3D = q[0]
		r.basis = (Basis(Vector3.UP, belok) if q[1] else Basis()) * Basis(Vector3.RIGHT, _putar)
		r.position.y = _u["rr"] - 0.5 * _sy - r.position.x * sin(miring)
	_setir.basis = Basis(Vector3.RIGHT, 0.35) * Basis(Vector3.BACK, setir * 2.4)
	_jarum[0].basis = Basis(Vector3.BACK, deg_to_rad(-135.0 + 270.0 * clampf(absf(v) * 3.6 / 200.0, 0.0, 1.0)))
	_jarum[1].basis = Basis(Vector3.BACK, deg_to_rad(-135.0 + 270.0 * clampf(rpm / 8000.0, 0.0, 1.0)))


func _process(delta: float) -> void:
	if not visible:
		if _bunyi.size() > 0 and _bunyi[0].playing or _angin.playing:
			_suara(delta)
		return
	_suara(delta)
	var ngerem := 1.0 if (acc < -1.5 and v > 0.2) or gigi == 0 else 0.0
	var malam: float = pemain.get_parent().cahaya.malam
	for q: ShaderMaterial in [_bh, _bh_kabin]:
		q.set_shader_parameter("hidup", 1.0)
		q.set_shader_parameter("rem", ngerem)
		q.set_shader_parameter("ada_spion", not belakang)
	PohonNyata.segala_arah = not belakang
	_bh_kabin.set_shader_parameter("gigi", 1 if v < -0.1 else (0 if gigi == 0 else gigi + 1))
	_bh_kabin.set_shader_parameter("di_peta", Vector3(s, za, arah))
	_kc.set_shader_parameter("dalam", 0.0 if belakang else 1.0)
	_kc.set_shader_parameter("hujan", hujan_k)
	_kc.set_shader_parameter("laju", absf(v))
	_lampu.visible = kuat_lampu(malam) > 0.02
	_lampu.light_energy = 110.0 * kuat_lampu(malam)
	_rem.visible = malam > 0.02
	_rem.light_energy = (0.5 + 2.5 * ngerem) * malam
	# spion: kamera menghadap ke belakang, digambar tiap empat bingkai dan hanya dari kursi pengemudi
	_bingkai += 1
	if not belakang and _bingkai % 4 == 0:
		var t := global_transform * Transform3D(Basis(), Vector3(0, float(_u["ct"]) - 0.22, -float(_u["h"]) * 0.55))
		_kamera_spion.global_transform = t
		_kamera_spion.environment = null
		_spion.render_target_update_mode = SubViewport.UPDATE_ONCE


## Kamera di mata pengemudi, atau di belakang mobil (V) yang mendekat bila ada dinding.
func kamera() -> Transform3D:
	var kasar := (0.0004 if permukaan == "keras" else 0.0016) * minf(1.0, absf(v) / 10.0)
	var d := jarak_tempuh
	var naik_ := kasar * (0.5 * sin(d * 1.3) + 0.3 * sin(d * 3.1 + 1.3) + 0.2 * sin(d * 6.7 + 2.1))
	var t := kerangka(miring + guncang * 0.04 * sin(_waktu * 37.0), angguk + guncang * 0.03 * sin(_waktu * 29.0 + 1.0))
	var bs := t.basis * Basis(Vector3.UP, toleh) * Basis(Vector3.RIGHT, -(lihat - (0.1 if belakang else 0.0)))
	var b := Basis(-bs.x, bs.y, -bs.z)
	var k := kerangka(miring, angguk)
	if not belakang:
		return Transform3D(b, k * (_mata + Vector3(0, 0.5 * _sy + naik_, 0)))
	var o: Vector3 = k * Vector3(0, float(_u["ct"]) + 0.6, 0)
	var c: Vector3 = o - bs.z * (5.2 + float(_u["h"]))
	var q := PhysicsRayQueryParameters3D.create(o, c, 1, [pemain.get_rid()])
	var kena := get_world_3d().direct_space_state.intersect_ray(q)
	if kena:
		c = o + (kena["position"] - o) * 0.92
	var kk := Stasiun.koord(c)
	c += Stasiun.atas(c) * maxf(0.0, peta.tinggi(kk.x, kk.y) + 0.35 - kk.z)
	return Transform3D(b, c)


func fov() -> float:
	return Setelan.sudut() + 6.0 * pow(clampf((absf(v) - 8.0) / 30.0, 0.0, 1.0), 2.0)


## Untuk uji otomatis dan foto: ambil mobil parkir terdekat dari pemain lalu mulai mengemudi di (s, za).
func taruh_uji(s_: float, za_: float, arah_: float) -> void:
	if not dikendarai:
		var k := Stasiun.koord(pemain.global_position)
		var m := {}
		for i in range(12):
			if m.is_empty():
				m = peta.perabot.mobil_dekat(k.x, k.y, i * PI / 6.0)
		if m.is_empty():
			return
		masuk(m)
	s = s_
	za = za_
	arah = arah_
	h = peta.tinggi(s, za)
	_h_lalu = h
	peta._antre.clear()
	peta.perbarui(Stasiun.pos(s, za, h), true)
	_tata()
