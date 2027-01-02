extends CharacterBody3D
## Pemain orang pertama: WASD, Shift lari, Spasi lompat, mouse melihat, E aksi, G aksi kedua.
## Berjalan di dinding dalam silinder: berat berasal dari putaran, dan lompatan melenceng karena Coriolis (stasiun.gd).

signal interacted(text: String)

const WALK := 1.4               # Shift (sama dengan versi web: lari bawaan)
const RUN := 5.0
const TURBO := 50.0             # X, untuk menjelajah peta
const JUMP := 3.0
const MOUSE_SENS := 0.0022
const REACH := 3.2

var peta: Peta
var arah := 0.0                 # 0 = +za, 90 derajat = +s
var berpijak := false
var gerak_uji := Vector2.ZERO   # dipakai uji otomatis
var lompat_uji := false
var _di_udara := 0.0
var _tadi_pijak := false
var camera: Camera3D
var ray: RayCast3D
var _pitch := 0.0
var _sandar := 0.0
var analog := Vector2.ZERO      # stik pengontrol headset: x kanan, y mundur, panjang 0 sampai 1 = bagian dari kecepatan lari
var arah_jalan := 0.0           # headset: arah kepala terhadap badan bila memilih jalan ke arah kepala
var bola: Bola
var otomatis := false                                      # O: maju terus
var berenang := false
var arungan := 0.0                                         # kedalaman air di kaki (m)
var langkah_kaki := 0                                      # hitungan tapak, dipakai suara
var ayun := {"fase": 0.0, "lari": 0.0, "amp": 0.0, "y": 0.0, "vy": 0.0, "t": 0.0, "udara": 0.0, "di_udara": false}
var kunci := false              # layar peta atau menu terbuka: gerak dan tengok berhenti
var orang: Orang = null          # pejalan kaki yang tidak boleh ditembus
var mobil: Node = null          # mobil parkir yang bisa dikemudikan (mobil.gd)
var aksi: AksiStasiun = null    # trem, bus, bangku, lift, dek, plakat
var rahasia: Rahasia = null
var lompat_kali := 1.0
var dek: DekSkyway = null          # aula di bawah Skyway
var gedung: GedungDalam = null     # lobi dan lantai kantor yang bisa dimasuki
var belanja: Belanja = null      # toko yang bisa dimasuki
var tani: HariTani = null        # tidur, peti panen, dan toko tujuan antar
var rumah: RumahPemain = null   # rumah pemain: gerak di dalam dan aksi E
var _gp_lalu := Vector3.ZERO    # letak badan di dua denyut fisika terakhir, untuk kamera yang mulus di antaranya
var _gp_kini := Vector3.ZERO
var _kam_ang := 0.0
var _kam_gl := 0.0
var _kam_p := Vector3(0, 1.7, 0)
var _kam_ada := false
var kendaraan: Node = null      # kendaraan yang sedang dinaiki (motor.gd)
var _kapsul: CapsuleShape3D
var _bentuk: CollisionShape3D


func _ready() -> void:
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.75
	col.shape = cap
	col.position.y = 0.875
	add_child(col)
	_kapsul = cap
	_bentuk = col
	camera = Camera3D.new()
	camera.position.y = 1.7
	camera.fov = Setelan.sudut()
	camera.near = 0.1
	camera.far = 9500.0
	camera.cull_mask = 0xFFFFF & ~(CerminKaca.LAPIS_RINGAN | Motor.LAPIS_BADAN)
	add_child(camera)
	ray = RayCast3D.new()
	ray.target_position = Vector3(0, 0, -REACH)
	ray.add_exception(self)
	ray.collision_mask = 1 | 16                             # 16 = sasaran petak, tidak menahan langkah
	camera.add_child(ray)
	camera.make_current()
	floor_snap_length = 0.0
	floor_max_angle = deg_to_rad(50.0)
	process_priority = -1
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if kunci:
		return
	var mm := event as InputEventMouseMotion
	if mm and kendaraan and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		kendaraan.tengok(-mm.relative.x * MOUSE_SENS * Setelan.isi["tikus"], -mm.relative.y * MOUSE_SENS * Setelan.isi["tikus"])
		return
	if mm and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		arah -= mm.relative.x * MOUSE_SENS * Setelan.isi["tikus"]
		_tegakkan()
		_pitch = clamp(_pitch - mm.relative.y * MOUSE_SENS * Setelan.isi["tikus"], -1.45, 1.45)
		camera.rotation.x = _pitch
		return
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	var mw := event as InputEventMouseButton
	if mw and mw.pressed and bola and bola.tahan and mw.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		bola.roda(mw.button_index == MOUSE_BUTTON_WHEEL_UP, mw.ctrl_pressed)
		return
	var k := event as InputEventKey
	if k and not k.echo and bola and (rumah == null or rumah.kini == null) and bola.tekan(k.physical_keycode, k.pressed):
		get_viewport().set_input_as_handled()
		return
	if k == null or not k.pressed or k.echo:
		return
	if k.physical_keycode == KEY_O and kendaraan == null:
		otomatis = not otomatis
		return
	if kendaraan and k.physical_keycode == KEY_E and (kendaraan is Hub or (kendaraan is Tumpangan and aksi and aksi.pelabuhan.perjalanan)):
		aksi.lakukan()
		return
	if kendaraan and k.physical_keycode == KEY_E and tani and tani.lakukan():      # memuat kotak tanpa turun
		return
	if kendaraan and k.physical_keycode != KEY_ESCAPE:
		if not kendaraan is Pelabuhan:                       # tombol wahana antariksa ditangani main.gd; dipanggil dua kali berarti V dan X langsung batal sendiri
			kendaraan.tombol(k.physical_keycode)
		return
	match k.physical_keycode:
		KEY_E:
			if rumah and rumah.lakukan():
				return
			if tani and tani.lakukan():
				return
			if dek and dek.lakukan():
				return
			if gedung and gedung.lakukan():
				return
			if belanja and belanja.lakukan():
				return
			if rahasia and rahasia.lakukan():
				return
			if aksi and aksi.lakukan():
				return
			var t = target()
			if t and t.has_method("interact"):
				interacted.emit(t.interact())
		KEY_G:
			if aksi and aksi.has_method("ganti_benih") and aksi.ganti_benih():
				return
			var t2 = target()
			if t2 and t2.has_method("toggle_irrigation"):
				interacted.emit(t2.toggle_irrigation())


## Objek yang sedang dilihat (petak, terminal, atau shuttle), lewat meta "plot" pada badan tabrakannya.
func target() -> Node:
	if kendaraan:
		return null
	var c = ray.get_collider() if ray.is_colliding() else null
	if c and c.has_meta("plot"):
		return c.get_meta("plot")
	return mobil.dekat() if mobil else null


func angguk(a: float) -> void:
	_pitch = a
	camera.rotation.x = a


## Letakkan pemain di (s, za) menghadap arah derajat versi web (0 = +za, 90 = +s).
func pindah(s: float, za: float, arah_derajat := 0.0, angguk_derajat := 0.0) -> void:
	arah = deg_to_rad(arah_derajat)
	_pitch = deg_to_rad(angguk_derajat)
	camera.rotation.x = _pitch
	global_position = Stasiun.pos(s, za, (peta.tinggi(s, za) if peta else 0.0) + 0.02)
	velocity = Vector3.ZERO
	_tegakkan()


## Kaki selalu ke arah lantai silinder; arah pandang disimpan relatif sumbu stasiun.
func _tegakkan() -> void:
	var up := Stasiun.atas(global_position)
	var t := Vector3(up.y, -up.x, 0.0)                     # +s
	var maju := Vector3(0, 0, 1) * cos(arah) + t * sin(arah)
	global_basis = Basis(maju.cross(up), up, -maju)
	up_direction = up


# ---------- kendaraan ----------
func mulai_kendara(k: Node, jari: float) -> void:
	kendaraan = k
	velocity = Vector3.ZERO
	_kapsul.radius = jari
	_bentuk.position.y = 1.05                              # ambang rendah dan rumput tidak ikut menahan


func selesai_kendara(s: float, za: float, arah_baru: float, lihat: float) -> void:
	kendaraan = null
	_kapsul.radius = 0.32
	_bentuk.position.y = 0.875
	pindah(s, za, rad_to_deg(arah_baru), rad_to_deg(lihat))
	camera.transform = Transform3D(Basis(Vector3.RIGHT, _pitch), Vector3(0, 1.7, 0))
	camera.fov = Setelan.sudut()


func ikut_kendara(s: float, za: float, h: float, arah_baru: float) -> void:
	arah = arah_baru
	global_position = Stasiun.pos(s, za, h)
	berpijak = true
	_tadi_pijak = true
	_tegakkan()
	camera.global_transform = kendaraan.kamera()
	camera.fov = lerpf(camera.fov, kendaraan.fov(), 0.047)


## Geser kendaraan (ds, dz) meter di lantai; hasil = s, za baru dan normal dinding (s, za) bila tertahan.
func geser_kendara(s: float, za: float, h: float, ds: float, dz: float) -> Vector4:
	global_position = Stasiun.pos(s, za, h)
	_tegakkan()
	var gerak := Stasiun.pos(s + ds, za + dz, h) - global_position
	var t := move_and_collide(gerak)
	var n := Vector2.ZERO
	if t:
		var up := Stasiun.atas(global_position)
		var nn := t.get_normal()
		nn = (nn - up * nn.dot(up))
		if nn.length() > 0.3:
			nn = nn.normalized()
			n = Vector2(nn.dot(Vector3(up.y, -up.x, 0.0)), nn.z)
			move_and_collide(t.get_remainder().slide(nn))
	var k := Stasiun.koord(global_position)
	return Vector4(k.x, k.y, n.x, n.y)


## Apakah jalur pendek dari p ke q (s, za) tertahan dinding.
func terhalang(p: Vector2, q: Vector2) -> bool:
	var h: float = peta.tinggi(p.x, p.y) + 0.1
	return test_move(Transform3D(global_basis, Stasiun.pos(p.x, p.y, h)), Stasiun.pos(q.x, q.y, h) - Stasiun.pos(p.x, p.y, h))


## Kendaraan melangkah tiap bingkai gambar, bukan tiap denyut fisika 60 Hz: kabin, dunia, dan kamera selalu berasal dari saat yang sama.
func _process(delta: float) -> void:
	if not is_physics_processing():                          # tur, kamera luar, dan menu mengatur letak pemain sendiri
		return
	if kendaraan:
		var sisa := minf(delta, 0.25)
		while sisa > 1e-6 and kendaraan:
			var h := minf(sisa, 1.0 / 60.0)
			kendaraan.langkah(h)
			sisa -= h
		_gp_kini = global_position
		_gp_lalu = global_position
		return
	if _kam_ada:                                             # berjalan kaki: badan bergerak 60 kali per detik, kamera meluncur mulus di antaranya
		var d := _gp_lalu - _gp_kini
		var f := Engine.get_physics_interpolation_fraction()
		camera.transform = Transform3D(Basis(Vector3.RIGHT, _pitch + _kam_ang) * Basis(Vector3.BACK, _kam_gl), _kam_p)
		if d.length_squared() < 4.0 and global_position.is_equal_approx(_gp_kini):
			camera.global_position += d * (1.0 - f)


## Dipanggil main.gd setelah semua benda bergerak: kamera di trem, kereta, lift, dan wahana dipasang lagi ke kerangka kendaraan bingkai ini.
func segarkan_kamera() -> void:
	if kendaraan and not kendaraan is Motor and is_physics_processing():
		camera.global_transform = kendaraan.kamera()


func _physics_process(delta: float) -> void:
	if kendaraan:
		return
	_gp_lalu = global_position
	_jalan(delta)
	_gp_kini = global_position


func _jalan(delta: float) -> void:
	_tegakkan()
	var up := Stasiun.atas(global_position)
	var v_atas := velocity.dot(up)
	if rumah and rumah.kini:
		var jalan := WALK if Input.is_physical_key_pressed(KEY_SHIFT) else 2.6
		if rumah.langkah(delta, global_basis * arah_tombol() * jalan):
			_tadi_pijak = true
			_tegakkan()
			return
	if rahasia and rahasia.di_ruang:
		if rahasia.langkah(delta, global_basis * arah_tombol() * (WALK if Input.is_physical_key_pressed(KEY_SHIFT) else 2.2)):
			_tadi_pijak = true
			_tegakkan()
			_kepala(delta)
			return
	if dek and (berpijak or not dek.kini.is_empty()):
		var jalan := WALK if Input.is_physical_key_pressed(KEY_SHIFT) else (3.2 if not dek.kini.is_empty() else RUN)
		if dek.kini.get("renang", false):
			jalan = 1.1
		if dek.langkah(delta, global_basis * arah_tombol() * jalan):
			_tadi_pijak = true
			_tegakkan()
			_kepala(delta)
			return
	if gedung and (berpijak or not gedung.kini.is_empty()) and belanja.kini.is_empty():
		var jalan := WALK if Input.is_physical_key_pressed(KEY_SHIFT) else (2.6 if not gedung.kini.is_empty() else RUN)
		if gedung.langkah(delta, global_basis * arah_tombol() * jalan):
			_tadi_pijak = true
			_tegakkan()
			_kepala(delta)
			return
	if belanja and (berpijak or not belanja.kini.is_empty()):
		var jalan := WALK if Input.is_physical_key_pressed(KEY_SHIFT) or not belanja.kini.is_empty() else RUN
		if not belanja.kini.is_empty():
			jalan = WALK if Input.is_physical_key_pressed(KEY_SHIFT) else 2.4
		if belanja.langkah(delta, global_basis * arah_tombol() * jalan):
			_tadi_pijak = true
			_tegakkan()
			_kepala(delta)
			return
	if berpijak:
		var dir := arah_tombol()
		var kec := WALK if Input.is_physical_key_pressed(KEY_SHIFT) else RUN
		if Input.is_physical_key_pressed(KEY_X):
			kec = TURBO
		if arungan > 0.15 and kec != TURBO:                  # air menahan langkah; lebih dalam dari 1,25 m berenang
			kec = (1.1 if kec == WALK else 1.7) if berenang else kec * (1.0 - 0.55 * arungan / 1.25)
		var tuju := global_basis * dir * kec
		var datar := (velocity - up * v_atas).move_toward(tuju, 40.0 * delta)
		velocity = datar + up * minf(v_atas, 0.0)
		if (Input.is_physical_key_pressed(KEY_SPACE) and not kunci) or lompat_uji:
			lompat_uji = false
			velocity += up * JUMP * lompat_kali
			berpijak = false
	velocity += Stasiun.percepatan(global_position, velocity if not berpijak else Vector3.ZERO) * delta
	move_and_slide()
	# tanah: peta tinggi yang sama dengan versi web
	up = Stasiun.atas(global_position)
	v_atas = velocity.dot(up)
	berpijak = is_on_floor()
	if peta:
		var k := Stasiun.koord(global_position)
		if orang and not orang.sekitar.is_empty() and k.z < 6.0:
			var dg := orang.dorong(k, orang.umur())
			if dg != Vector2.ZERO:
				k.x += dg.x
				k.y += dg.y
				global_position = Stasiun.pos(k.x, k.y, k.z)
		var g: float = peta.tinggi(k.x, k.y)
		var w := peta.air(k.x, k.y) if absf(k.z - g) < 3.5 else Vector2.ZERO
		berenang = w.y > 1.25
		arungan = minf(w.y, 1.25)
		if w.y > 0.0:
			g = w.x - (1.4 if berenang else w.y)               # berenang: mata 0,3 m di atas air
		if k.z <= g + (0.25 if _tadi_pijak and v_atas <= 0.5 and not is_on_floor() else 0.0) and v_atas <= 0.5:
			global_position = Stasiun.pos(k.x, clampf(k.y, 1.0, 7999.0), g)
			velocity -= up * v_atas
			berpijak = true
		elif k.y < 1.0 or k.y > 7999.0:
			global_position = Stasiun.pos(k.x, clampf(k.y, 1.0, 7999.0), k.z)
	if berpijak and _di_udara > 0.25:
		GamepadPeta.getar(0.45, 0.25, 0.12)
	_di_udara = 0.0 if berpijak else _di_udara + delta
	_tadi_pijak = berpijak
	_tegakkan()
	_kepala(delta)


## Gerak kepala saat melangkah, mendarat, dan berenang (versi web 19a). Kuatnya dari setelan "kepala" (0 mati, 1 penuh).
func _kepala(dt: float) -> void:
	var L := 0.0 if ModeVR.hidup else float(Setelan.isi["kepala"])      # di headset kepala pemain sendiri yang bergerak
	var b := ayun
	var v := (velocity - Stasiun.atas(global_position) * velocity.dot(Stasiun.atas(global_position))).length() if berpijak else 0.0
	var jalan := berpijak and v > 0.05 and v < 20.0 and not berenang
	if jalan:
		var f0: float = b["fase"]
		b["fase"] += v * dt / (0.39 + 0.253 * v)              # panjang langkah tumbuh bersama laju: 1,9 m/s = 2,2 langkah per detik, 5 m/s = 3,0
		if floorf(b["fase"]) != floorf(f0):
			langkah_kaki += 1
	b["lari"] = lerpf(b["lari"], 1.0 if v > 3.0 else 0.0, 1.0 - exp(-dt / 0.25))
	b["amp"] = lerpf(b["amp"], 1.0 if jalan else 0.0, 1.0 - exp(-dt / (0.15 if jalan else 0.22)))
	if not berpijak:
		b["udara"] += dt
	elif b["di_udara"]:
		b["vy"] -= L * minf(2.2, 0.35 + 1.1 * b["udara"]) if b["udara"] > 0.12 else 0.0
		b["udara"] = 0.0
	b["di_udara"] = not berpijak
	b["vy"] += (-140.0 * b["y"] - 16.5 * b["vy"]) * dt
	b["y"] += b["vy"] * dt
	b["t"] += dt
	var k: float = b["lari"]
	var a: float = L * b["amp"]
	var ph: float = TAU * (b["fase"] - 0.12 * k)
	var sw: float = sin(PI * b["fase"])
	var diam: float = L * (1.0 - b["amp"]) if berpijak and not jalan else 0.0
	var oy: float = -a * (0.018 + 0.018 * k) * cos(ph) + diam * 0.004 * sin(TAU * 0.23 * b["t"]) + b["y"]
	var ox: float = a * (0.012 + 0.006 * k) * sw
	var gl: float = a * deg_to_rad(0.35 + 0.4 * k) * sw
	var ang: float = -a * deg_to_rad(0.12 + 0.28 * k) * cos(ph) + diam * deg_to_rad(0.12) * sin(TAU * 0.23 * b["t"] - 0.8) + b["y"] * 0.25
	if berenang:
		var s := L * (0.6 + 0.4 * minf(1.0, v))
		oy = s * (0.035 * sin(TAU * 0.42 * b["t"]) + 0.02 * sin(TAU * 1.1 * b["t"]))
		gl = s * deg_to_rad(1.4) * sin(TAU * 0.31 * b["t"])
		ox = 0.0
		ang = s * deg_to_rad(0.8) * sin(TAU * 0.42 * b["t"] + 1.2)
	_kam_ang = ang
	_kam_gl = gl
	_kam_p = Vector3(ox, 1.7 + oy, 0) + _condong(dt)
	_kam_ada = true
	camera.transform = Transform3D(Basis(Vector3.RIGHT, _pitch + ang) * Basis(Vector3.BACK, gl), _kam_p)


## Arah tombol gerak di kerangka badan, panjang 0 atau 1.
func arah_tombol() -> Vector3:
	var dir := Vector3(gerak_uji.x, 0, gerak_uji.y)
	if kunci:
		return dir.normalized()
	if analog != Vector2.ZERO:
		return Vector3(analog.x, 0, analog.y).rotated(Vector3.UP, arah_jalan)
	if Input.is_physical_key_pressed(KEY_W):
		dir.z -= 1.0
	if Input.is_physical_key_pressed(KEY_S):
		dir.z += 1.0
		otomatis = false
	elif otomatis and kendaraan == null:
		dir.z = -1.0
	if Input.is_physical_key_pressed(KEY_A):
		dir.x -= 1.0
	if Input.is_physical_key_pressed(KEY_D):
		dir.x += 1.0
	return dir.normalized()


## Berat terasa dalam g: berlari searah putaran lebih berat, melawan putaran lebih ringan.
func berat() -> float:
	if kendaraan:
		return kendaraan.berat()
	var up := Stasiun.atas(global_position)
	return Stasiun.berat(global_position, velocity.dot(Vector3(up.y, -up.x, 0.0))) if berpijak else 0.0


## Bersandar di pagar dek pandang: mata maju 0,85 m dan turun 0,15 m kalau melihat ke bawah dekat pagar (versi web deckLean).
func _condong(dt: float) -> Vector3:
	var mau := 0.0
	var k := Stasiun.koord(global_position)
	if aksi and aksi.hub.di_dek and k.z > 100.0:
		var d := Vector2(Stasiun.bungkus(k.x - Hub.DEK.x) * (Stasiun.R - k.z) / Stasiun.R, k.y - Hub.DEK.y)
		var n := Vector2(signf(d.x), 0) if absf(d.x) >= absf(d.y) else Vector2(0, signf(d.y))
		var jr := 8.0 - maxf(absf(d.x), absf(d.y))
		mau = smoothstep(1.3, 0.6, jr) * smoothstep(0.2, 0.6, Vector2(sin(arah), cos(arah)).dot(n)) * smoothstep(-0.15, -0.6, _pitch)
	_sandar += (mau - _sandar) * (1.0 - exp(-dt / 0.35))
	return Vector3(0, -0.15, -0.85) * _sandar
