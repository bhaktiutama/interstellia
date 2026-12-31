class_name Motor
extends Node3D
## Motor pribadi: C naik dan turun, W gas, S rem dan mundur pelan, A/D belok, Shift sport, Spasi klakson.
## Gerak, gigi, miring, dan suspensi memakai rumus stepMoto versi web (docs/app/inventaris/copper3.md 2.7); modelnya dari game/blender/scripts/motor.

const F := "res://assets/motor/"
const WB := 1.474
const V_BIASA := 16.9
const V_SPORT := 42.3
const V_MUNDUR := 1.6
const GIGI := [11.0, 17.0, 24.0, 31.0, 37.0, 43.5]
const MATA := Vector3(0, 1.381, -0.253)
const PARKIR_MIRING := -0.10

var SUARA_RPM := [1100, 1900, 3000, 4500, 6500]
var folder_suara := F + "suara/"

signal pesan(teks: String)

var peta: Peta
var pemain                                                # CharacterBody3D dengan player.gd
var dikendarai := false
var lampu := 0                                           # tombol L: 0 otomatis menurut gelap, 1 menyala terus, 2 padam
var terparkir := false
var s := 0.0
var za := 0.0
var h := 0.0
var arah := 0.0
var v := 0.0
var yaw := 0.0
var setir := 0.0
var miring := 0.0
var angguk := 0.0
var gas := 0.0
var acc := 0.0
var gigi := 0
var rpm := 0.0
var sport := false
var permukaan := "rumput"
var guncang := 0.0
var jarak_tempuh := 0.0
var toleh := 0.0
var lihat := 0.0                                          # angguk kepala (rad)
var gas_uji := 0.0                                        # dipakai uji otomatis: -1 rem .. 1 gas
var belok_uji := 0.0
var sport_uji := false

var _toleh_diam := 0.0
var _sy := 0.0
var _svy := 0.0
var _vhs := 0.0
var _h_lalu := 0.0
var _t_permukaan := 0.0
var _t_getar := 0.0
var _t_tabrak := -10.0
var _waktu := 0.0
var _putar_d := 0.0
var _putar_b := 0.0
const LAPIS_BADAN := 1 << 6                                # badan dan helm pengendara: tidak digambar oleh mata pemain sendiri

var _badan: Node3D
var _depan: Node3D
var _mesh := {}                                           # nama -> Array[MeshInstance3D]
var _titik := {}                                          # nama -> Vector3
var _sumbu: Vector3
var _jam_n: Vector3
var _mat := {}
var _lampu: SpotLight3D
var _rem: OmniLight3D
var _bunyi := []
var _angin: AudioStreamPlayer
var _sekali := {}


func pasang(p: Peta, pl) -> void:
	peta = p
	pemain = pl
	var g: Node3D = load(F + "Motor.glb").instantiate()
	for n in g.find_children("T_*", "", true, false):
		_titik[String(n.name).substr(2)] = (n as Node3D).position
	_sumbu = (_titik["kemudi_atas"] - _titik["kemudi"]).normalized()
	_jam_n = (_titik["jam_n"] - _titik["jam"]).normalized()
	_badan = Node3D.new()
	add_child(_badan)
	_depan = Node3D.new()
	_badan.add_child(_depan)
	_depan.position = _titik["kemudi"]
	var induk := {"depan": _depan, "roda_depan": _depan, "kaca": _depan, "jarum": _depan, "tangan": _depan}
	for n: MeshInstance3D in g.find_children("SM_*", "MeshInstance3D", true, false):
		var nm := String(n.name).substr(3).get_slice("_LOD", 0)
		var l := int(String(n.name).get_slice("_LOD", 1))
		if not _mesh.has(nm):
			_mesh[nm] = []
		var mi := MeshInstance3D.new()
		mi.mesh = mesh_custom(n.mesh)
		mi.layers = 2
		mi.material_override = _bahan(nm, n.position)
		if nm == "tangan":                                       # sarung tangan yang lebih rinci menggantikan yang dari Motor.glb
			mi.free()
			_mesh[nm] = _sarung()
			continue
		var orang: bool = nm in ["tangan", "lengan_atas", "lengan_bawah", "kaki"]
		if nm in ["badan", "depan", "roda_depan", "roda_belakang", "standar"]:
			mi.visibility_range_begin = [0.0, 6.0, 32.0][l]
			mi.visibility_range_end = [6.0, 32.0, 420.0][l]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if l == 0 or nm == "kaca" else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if nm == "orang_bayang":
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		mi.set_meta("orang", orang or nm == "orang_bayang")
		if nm.begins_with("lengan"):                             # satu mesh dipakai kiri dan kanan
			for sg in [1, -1]:
				var q: MeshInstance3D = mi.duplicate()
				q.set_meta("orang", true)
				_badan.add_child(q)
				_mesh[nm].append(q)
			mi.free()
			continue
		var pr: Node3D = induk.get(nm, _badan)
		pr.add_child(mi)
		mi.position = n.position - (_titik["kemudi"] if pr == _depan else Vector3.ZERO)
		_mesh[nm].append(mi)
		if l == 1 and nm in ["badan", "depan", "roda_depan", "roda_belakang"]:      # bayangan jarak dekat memakai mesh sedang
			var b: MeshInstance3D = mi.duplicate()
			b.visibility_range_begin = 0.0
			b.visibility_range_end = 6.0
			b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			pr.add_child(b)
			_mesh[nm].append(b)
	g.free()
	var pg: Node3D = load(F + "Pengendara.glb").instantiate()      # badan dan helm: pemain melihat dari dalamnya, jadi hanya untuk kamera lain
	for n: MeshInstance3D in pg.find_children("SM_*", "MeshInstance3D", true, false):
		var l := int(String(n.name).get_slice("_LOD", 1))
		var mi := MeshInstance3D.new()
		mi.mesh = mesh_custom(n.mesh)
		mi.layers = LAPIS_BADAN
		mi.material_override = _bahan("orang_badan", n.position)
		mi.visibility_range_begin = [0.0, 6.0][l]
		mi.visibility_range_end = [6.0, 420.0][l]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # bayangannya dari orang_bayang
		mi.set_meta("orang", true)
		_badan.add_child(mi)
		mi.position = n.position
		_mesh.get_or_add("orang_badan", []).append(mi)
	pg.free()
	_lampu = SpotLight3D.new()
	_lampu.spot_range = 75.0
	_lampu.spot_angle = 36.0
	_lampu.spot_angle_attenuation = 1.7
	_lampu.spot_attenuation = 1.1
	_lampu.light_color = Color(1.0, 0.95, 0.86)
	_lampu.shadow_enabled = true
	_lampu.shadow_bias = 0.06
	_lampu.light_volumetric_fog_energy = 0.0
	_depan.add_child(_lampu)
	_lampu.position = _titik["lampu"] - _titik["kemudi"] + Vector3(0, 0, 0.06)
	_lampu.rotation = Vector3(deg_to_rad(-3.2), PI, 0)
	_rem = OmniLight3D.new()
	_rem.omni_range = 3.0
	_rem.light_color = Color(1.0, 0.12, 0.06)
	_rem.light_cull_mask = 0xFFFFF & ~2                      # menerangi jalan, bukan motor dan tangan
	_badan.add_child(_rem)
	_rem.position = _titik["lampu_rem"] + Vector3(0, 0, -0.08)
	_pasang_suara()
	visible = false
	_tampil_orang(false)
	set_physics_process(false)


static func mesh_custom(m: Mesh) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var b := PackedByteArray()
	b.resize(c.size() * 4)
	for i in range(c.size()):
		b.encode_u32(i * 4, c[i].to_abgr32())
	var r := []
	r.resize(Mesh.ARRAY_MAX)
	for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_INDEX, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
		r[k] = a[k]
	r[Mesh.ARRAY_CUSTOM0] = b
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, r, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return am


func _bahan(nm: String, pusat: Vector3) -> ShaderMaterial:
	if _mat.has(nm):
		return _mat[nm]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/kaca_motor.gdshader" if nm == "kaca" else "res://shaders/motor.gdshader")
	m.set_shader_parameter("pusat", pusat)
	if nm == "kaca":
		m.render_priority = 2
	else:
		m.set_shader_parameter("derau", peta.derau)
		m.set_shader_parameter("jam_muka", load(F + "T_Jam.webp"))
		m.set_shader_parameter("gigi_atlas", load(F + "T_Gigi.png"))
		if nm in ["tangan", "lengan_atas", "lengan_bawah", "orang_badan"]:
			m.set_shader_parameter("lumpur", 0.0)
	_mat[nm] = m
	return m


# ---------- suara ----------
func _pasang_suara() -> void:
	for r in SUARA_RPM:
		for j in ["lepas", "gas"]:
			_bunyi.append(_pemutar("mesin_%d_%s" % [r, j], true))
	_angin = _pemutar("angin", true)
	for n in ["starter", "klakson", "bentur"]:
		_sekali[n] = _pemutar(n, false)


func _pemutar(nama: String, ulang: bool) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	var w: AudioStreamWAV = load(folder_suara + nama + ".wav")
	if ulang:
		w = w.duplicate()
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_begin = 0
		w.loop_end = int(w.get_length() * w.mix_rate)
	p.stream = w
	p.volume_db = -80.0
	add_child(p)
	return p


func _suara(delta: float) -> void:
	var hidup := dikendarai
	for i in range(SUARA_RPM.size()):
		# dua lingkaran putaran terdekat dicampur, masing-masing dalam versi lepas gas dan bergas
		var k := 0.0
		var r: float = maxf(rpm, 700.0)
		if i == 0 and r <= SUARA_RPM[0]:
			k = 1.0
		elif i == SUARA_RPM.size() - 1 and r >= SUARA_RPM[i]:
			k = 1.0
		elif i > 0 and r > SUARA_RPM[i - 1] and r <= SUARA_RPM[i]:
			k = (r - SUARA_RPM[i - 1]) / float(SUARA_RPM[i] - SUARA_RPM[i - 1])
		elif i < SUARA_RPM.size() - 1 and r > SUARA_RPM[i] and r < SUARA_RPM[i + 1]:
			k = 1.0 - (r - SUARA_RPM[i]) / float(SUARA_RPM[i + 1] - SUARA_RPM[i])
		for j in range(2):
			var p: AudioStreamPlayer = _bunyi[i * 2 + j]
			var kuat := sqrt(k) * (sqrt(1.0 - gas * 0.85) * 0.35 if j == 0 else sqrt(gas) * 0.55) * minf(1.0, rpm / 900.0) if hidup else 0.0
			_atur(p, kuat, clampf(r / SUARA_RPM[i], 0.5, 1.9), delta)
	_atur(_angin, 0.42 * minf(1.0, pow(v / 42.0, 2.0)) if hidup else 0.0, 0.8 + absf(v) / 60.0, delta)


func _atur(p: AudioStreamPlayer, kuat: float, nada: float, delta: float) -> void:
	var a := move_toward(db_to_linear(p.volume_db), kuat, delta * 3.0)
	p.volume_db = linear_to_db(maxf(a, 0.0001))
	p.pitch_scale = nada
	if a > 0.0005 and not p.playing:
		p.play(randf() * p.stream.get_length())
	elif a <= 0.0005 and p.playing:
		p.stop()


# ---------- naik dan turun ----------
func ganti() -> void:
	if dikendarai:
		turun()
	else:
		naik()


func naik() -> void:
	var k := Stasiun.koord(pemain.global_position)
	if not pemain.berpijak or k.z > peta.tinggi(k.x, k.y) + 0.6:
		pesan.emit("Motor hanya bisa dinaiki di tanah.")
		return
	var dekat := terparkir and Vector2(Stasiun.bungkus(k.x - s), k.y - za).length() < 4.0
	if not dekat:
		s = k.x
		za = k.y
		arah = pemain.arah
	dikendarai = true
	terparkir = false
	v = 0.0; yaw = 0.0; setir = 0.0; miring = 0.0; toleh = 0.0; gas = 0.0; rpm = 300.0; gigi = 0; angguk = 0.0
	_sy = 0.0; _svy = 0.0; _vhs = 0.0; guncang = 0.0; _t_permukaan = 0.0; _toleh_diam = 0.0
	lihat = deg_to_rad(-12.0)
	h = peta.tinggi(s, za)
	_h_lalu = h
	visible = true
	_tampil_orang(true)
	pemain.mulai_kendara(self, 0.45)
	_sekali["starter"].volume_db = -6.0
	_sekali["starter"].play()
	GamepadPeta.getar(0.25, 0.6, 0.38)
	pesan.emit("Naik motor: W gas, S rem, A/D belok, Shift sport, Spasi klakson, C turun." if not dekat else "Naik motor.")
	_tata()


func turun(paksa := false) -> bool:
	if not dikendarai:
		return true
	if absf(v) > 2.8 and not paksa:
		pesan.emit("Pelankan dulu di bawah 10 km/jam untuk turun.")
		return false
	parkir()
	# ke sisi kiri, sisi standar samping; bila terhalang ke kanan
	var titik := Vector2(s, za)
	for sisi in [1.0, -1.0]:
		var q := Vector2(s + cos(arah) * 0.95 * sisi, za - sin(arah) * 0.95 * sisi)
		if not pemain.terhalang(Vector2(s, za), q) and peta.jenis_tanah(q.x, q.y) != "air":
			titik = q
			break
	pemain.selesai_kendara(titik.x, titik.y, arah + toleh, lihat)
	return true


func parkir() -> void:
	dikendarai = false
	terparkir = true
	v = 0.0; yaw = 0.0; miring = 0.0; gas = 0.0; _sy = 0.0; angguk = 0.0; acc = 0.0
	_tampil_orang(false)
	_tata()


func _tampil_orang(ya: bool) -> void:
	for nm in _mesh:
		for m: MeshInstance3D in _mesh[nm]:
			if m.get_meta("orang"):
				m.visible = ya
			elif nm == "standar":
				m.visible = not ya


## Tombol saat berkendara; true bila dipakai.
func tombol(k: int) -> bool:
	if k == KEY_SPACE:
		klakson()
		return true
	return false


func ganti_lampu() -> String:
	lampu = (lampu + 1) % 3
	return ["Lampu depan otomatis.", "Lampu depan menyala.", "Lampu depan padam."][lampu]


## Kuat lampu depan 0..1; siang hari lampu yang dinyalakan tetap terlihat.
func kuat_lampu(malam: float) -> float:
	return [malam, maxf(malam, 0.35), 0.0][lampu]


func klakson() -> void:
	if peta.has_meta("burung"):
		(peta.get_meta("burung") as Burung).kejutkan(s, za)
	_sekali["klakson"].volume_db = -4.0
	_sekali["klakson"].play()


func tengok(dx: float, dy: float) -> void:
	toleh = clampf(toleh + dx, deg_to_rad(-110.0), deg_to_rad(110.0))
	lihat = clampf(lihat + dy, deg_to_rad(-70.0), deg_to_rad(60.0))
	_toleh_diam = 0.0


## Berat terasa (g).
func berat() -> float:
	return Stasiun.berat(Stasiun.pos(s, za, h), v * sin(arah))


# ---------- gerak ----------
static func _halus(a: float, b: float, dt: float, tau: float) -> float:
	return a + (b - a) * (1.0 - exp(-dt / tau))


func langkah(delta: float) -> void:
	var f := gas_uji
	var b := belok_uji
	if Input.is_physical_key_pressed(KEY_W): f += 1.0
	if Input.is_physical_key_pressed(KEY_S): f -= 1.0
	if Input.is_physical_key_pressed(KEY_D): b += 1.0
	if Input.is_physical_key_pressed(KEY_A): b -= 1.0
	sport = Input.is_physical_key_pressed(KEY_SHIFT) or sport_uji
	for i in range(2):                                          # web menghitung 120 langkah per detik
		_langkah(delta * 0.5, clampf(f, -1.0, 1.0), clampf(b, -1.0, 1.0))
	pemain.ikut_kendara(s, za, h, arah + toleh)
	_tata()


func _langkah(dt: float, f: float, b: float) -> void:
	_waktu += dt
	_t_permukaan -= dt
	if _t_permukaan <= 0.0:
		_t_permukaan = 0.25
		permukaan = peta.jenis_tanah(s, za)
	var keras := permukaan == "keras"
	_t_getar -= dt
	if not keras and absf(v) > 2.0 and _t_getar <= 0.0:
		_t_getar = 0.25
		GamepadPeta.getar(0.05, 0.12 + 0.2 * minf(1.0, absf(v) / 15.0), 0.26)
	var r := Stasiun.R - h
	var ga := pow(Stasiun.OMEGA * r + v * sin(arah), 2.0) / r
	var mu := 0.85 if keras else 0.55
	var vmax := V_SPORT if sport else V_BIASA
	var thr := maxf(f, 0.0)
	var brk := maxf(-f, 0.0)
	gas = _halus(gas, thr, dt, 0.12)
	var a := 0.0
	if v >= -0.1:
		var dorong := minf(5.0 if sport else 3.2, 190.0 / maxf(v, 1.0)) * clampf((vmax - v) / 1.5, 0.0, 1.0)
		a += gas * minf(dorong, mu * ga)
		if brk > 0.0:
			a -= brk * 0.9 * mu * ga if v > 0.3 else brk * 1.2
		if thr < 0.05 and v > 1.0:
			a -= 0.5
	else:
		a += thr * 0.9 * mu * ga - brk * 1.2
	var sg := signf(v)
	a -= sg * ((0.012 if keras else 0.05) * ga + 0.00095 * v * v)
	var v0 := v
	v += a * dt
	if brk < 0.05 and thr < 0.05 and sg != 0.0 and signf(v) != sg:
		v = 0.0
	if v0 > 0.3 and v < 0.0 and brk > 0.0:
		v = 0.0
	v = clampf(v, -V_MUNDUR, V_SPORT * 1.05)
	if thr < 0.05 and brk < 0.05 and absf(v) < 0.15:
		v = 0.0
	acc = (v - v0) / dt
	setir = _halus(setir, b, dt, 0.12)
	var av := absf(v)
	var ym := minf(minf(av / WB * tan(0.6), 0.75 * mu * ga / maxf(av, 0.5)), 1.4)
	yaw = -setir * ym * (-1.0 if v < 0.0 else 1.0)
	arah += yaw * dt
	miring = _halus(miring, clampf(atan(-v * yaw / ga), -0.8, 0.8), dt, 0.18)
	# maju, lalu dorong keluar dari dinding
	var s0 := s
	var z0 := za
	var ds := v * sin(arah) * dt
	var dz := v * cos(arah) * dt
	if v != 0.0:
		var hasil: Vector4 = pemain.geser_kendara(s, za, h, ds, dz)      # s, za baru, lalu normal dinding (s, za)
		s = fposmod(hasil.x, Stasiun.KEL)
		za = hasil.y
		var n := Vector2(hasil.z, hasil.w)
		if n.length() > 0.01:
			var ke := -(n.x * sin(arah) + n.y * cos(arah)) / n.length() * (-1.0 if v < 0.0 else 1.0)
			if ke > 0.3:
				if av > 3.5 and ke > 0.6:
					_tabrak(av)
				v *= 1.0 - ke
	if za < 2.0 or za > Stasiun.L - 2.0:
		za = clampf(za, 2.0, Stasiun.L - 2.0)
		if av > 3.5:
			_tabrak(av)
		v = 0.0
	if peta.jenis_tanah(s + sin(arah) * 0.6 * signf(v), za + cos(arah) * 0.6 * signf(v)) == "air":
		s = s0
		za = z0
		if av > 1.0 and _waktu - _t_tabrak > 2.0:
			_t_tabrak = _waktu
			pesan.emit("Motor berhenti di tepi air.")
		v = 0.0
	jarak_tempuh += av * dt
	# lereng, angguk, suspensi
	h = peta.tinggi(s, za)
	var hf := peta.tinggi(s + sin(arah) * 0.67, za + cos(arah) * 0.67)
	var hb := peta.tinggi(s - sin(arah) * 0.67, za - cos(arah) * 0.67)
	var ang := -0.035 * minf(1.0, -acc / 8.0) if acc < 0.0 else 0.012 * minf(1.0, acc / 4.0)
	angguk = _halus(angguk, atan2(hf - hb, WB) + ang, dt, 0.12)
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
	# gigi dan putaran mesin
	var g := maxi(gigi, 1)
	if av < 0.3 and thr < 0.05:
		g = 0
	else:
		while g < 6 and av > GIGI[g - 1] * 0.95:
			g += 1
		while g > 1 and av < GIGI[g - 2] * 0.7:
			g -= 1
	gigi = g
	rpm = _halus(rpm, 1100.0 + 3800.0 * gas if g == 0 else minf(7800.0, 1800.0 + 6000.0 * av / GIGI[g - 1] * (0.85 + 0.15 * gas)), dt, 0.09)
	_putar_d = fposmod(_putar_d + v * dt / 0.3186, TAU)
	_putar_b = fposmod(_putar_b + v * dt / 0.320, TAU)


func _tabrak(laju: float) -> void:
	guncang = minf(1.0, laju / 12.0)
	if _waktu - _t_tabrak > 1.5:
		_t_tabrak = _waktu
		_sekali["bentur"].volume_db = linear_to_db(minf(1.0, laju / 15.0))
		_sekali["bentur"].play()
		GamepadPeta.getar(0.4, minf(1.0, laju / 12.0), 0.22)
		pesan.emit("Tabrakan pada %d km/jam. Motor berhenti." % int(laju * 3.6))


# ---------- tampilan ----------
## Kerangka motor: +x kiri, +y atas, +z depan.
func kerangka(guling: float, dongak: float) -> Transform3D:
	var t := Stasiun.di(s, za, h, arah)
	return Transform3D(t.basis * Basis(Vector3.RIGHT, -dongak) * Basis(Vector3.BACK, guling), t.origin)


func sudut_setang() -> float:
	return clampf(WB * yaw / maxf(absf(v), 1.2) * (-1.0 if v < 0.0 else 1.0) - 0.05 * setir, -0.6, 0.6) if dikendarai else 0.55


func _tata() -> void:
	global_transform = kerangka(miring if dikendarai else PARKIR_MIRING, angguk) * Transform3D(Basis(), Vector3(0, 0.5 * _sy, 0))
	_depan.basis = Basis(_sumbu, sudut_setang())
	for m: MeshInstance3D in _mesh["roda_depan"]:
		m.basis = Basis(Vector3.RIGHT, _putar_d)
	for m: MeshInstance3D in _mesh["roda_belakang"]:
		m.basis = Basis(Vector3.RIGHT, _putar_b)
	_mesh["jarum"][0].basis = Basis(_jam_n, 0.75 * PI - 1.5 * PI * clampf(absf(v) * 3.6 / 200.0, 0.0, 1.0))
	if dikendarai:
		for i in range(2):
			_lengan(i, ["ki", "ka"][i])


## Dua sarung tangan menggenggam pegangan setang. Titik pegangan dan siku sama dengan motor.py (GR dan SIKU).
func _sarung() -> Array:
	var r := []
	for sg: float in [1.0, -1.0]:
		var g0 := Vector3(sg * 0.250, 0.884, 0.320)
		var g1 := Vector3(sg * 0.382, 0.836, 0.256)
		var d := (g1 - g0).normalized()
		var c := (g0 + g1) * 0.5
		var ke := (Vector3(sg * 0.372, 1.010, -0.070) - c - Vector3(0, 0.02, 0)).normalized()
		ke = (ke - d * ke.dot(d)).normalized()
		var at := d.cross(ke).normalized()
		if at.y < 0.0:
			at = -at
		var x := -at if sg > 0.0 else at
		var n := ModeVR.sarung(0 if sg > 0.0 else 1, Vector3(0.30, 0.27, 0.25), 0.45)
		n.layers = 2
		n.transform = Transform3D(Basis(x, d.cross(x), d) * Basis(Vector3(0, 0, 1), 0.0), c - _titik["kemudi"])
		n.set_meta("orang", true)
		_depan.add_child(n)
		r.append(n)
	return r


## Lengan dua ruas: bahu tetap, pergelangan ikut setang.
func _lengan(i: int, sisi: String) -> void:
	var a: Vector3 = _titik["bahu_" + sisi]
	var c: Vector3 = _depan.transform * (_titik["pergelangan_" + sisi] - _titik["kemudi"])
	var d := c - a
	var l1 := 0.315
	var l2 := 0.262
	var j := clampf(d.length(), 0.10, l1 + l2 - 0.004)
	var u := d.normalized()
	var x := (l1 * l1 - l2 * l2 + j * j) / (2.0 * j)
	var luar := Vector3(1.0 if i == 0 else -1.0, -0.55, -0.25)
	luar = (luar - u * luar.dot(u)).normalized()
	var siku := a + u * x + luar * sqrt(maxf(l1 * l1 - x * x, 0.0))
	_ruas(_mesh["lengan_atas"][i], a, siku, 0.30)
	_ruas(_mesh["lengan_bawah"][i], siku, c, 0.24)


func _ruas(m: MeshInstance3D, p: Vector3, q: Vector3, panjang: float) -> void:
	var y := (q - p).normalized()
	var x := y.cross(Vector3(0, 0, 1)).normalized()
	m.transform = Transform3D(Basis(x, y * ((q - p).length() / panjang), x.cross(y)), p)


func _process(delta: float) -> void:
	if not visible:
		return
	_suara(delta)
	var hidup := 1.0 if dikendarai else 0.0
	var ngerem := 1.0 if dikendarai and acc < -1.5 else 0.0
	var malam: float = pemain.get_parent().cahaya.malam
	for nm in ["badan", "depan"]:
		_mat[nm].set_shader_parameter("hidup", hidup)
		_mat[nm].set_shader_parameter("rem", ngerem)
		_mat[nm].set_shader_parameter("gigi", gigi)
	_lampu.visible = dikendarai and kuat_lampu(malam) > 0.02
	_lampu.light_energy = 90.0 * kuat_lampu(malam)
	_rem.visible = dikendarai and (malam > 0.02 or ngerem > 0.0)
	_rem.light_energy = (0.5 + 2.5 * ngerem) * malam


## Kamera di mata pengendara: ikut miring motor 0,65 kali, dengan getar jalan dan guncangan.
func kamera() -> Transform3D:
	var kasar := (0.0005 if permukaan == "keras" else 0.002) * minf(1.0, absf(v) / 10.0)
	var d := jarak_tempuh
	var naik_ := kasar * (0.5 * sin(d * 1.3) + 0.3 * sin(d * 3.1 + 1.3) + 0.2 * sin(d * 6.7 + 2.1))
	var t := kerangka(0.65 * miring + guncang * 0.05 * sin(_waktu * 37.0) + kasar * 0.9 * sin(d * 1.7), angguk + guncang * 0.04 * sin(_waktu * 29.0 + 1.0))
	var bs := t.basis * Basis(Vector3.UP, toleh) * Basis(Vector3.RIGHT, -lihat)
	return Transform3D(Basis(-bs.x, bs.y, -bs.z), kerangka(miring, angguk) * (MATA + Vector3(0, 0.5 * _sy + naik_, 0)))


func fov() -> float:
	return Setelan.sudut() + 9.0 * pow(clampf((absf(v) - 6.0) / 22.0, 0.0, 1.0), 2.0)
