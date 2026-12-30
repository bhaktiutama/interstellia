class_name Hub
extends Node3D
## Lift ke sumbu (994 m), hub nol-g tempat pemain melayang, dan dek pandang menara 175 m. Rumus geraknya sama dengan versi web (copper3.md 2.8).

signal pesan(teks: String)

const S := 60.0
const ZA := 4.0
const R_ATAS := 6.0
const DEK := Vector3(95.605, 539.261, 175.0)              # s, za, tinggi
const PINTU_DEK := 539.261 - 20.0

var pemain
var peta: Peta
var r := Stasiun.R                                        # jarak kabin dari sumbu
var laju := 0.0
var arah := 0                                              # 1 naik, -1 turun
var di_kabin := false
var cepat := false                                         # perjalanan gerbang B1
var melayang := false
var di_dek := false
var kabin: Node3D
var tumpang: Tumpangan
var p := Vector3.ZERO                                      # posisi mata saat melayang
var v := Vector3.ZERO
var _bas := Basis()                                        # kerangka tegak saat melayang (terkunci di nilai lift)
var _pandang := 0.0
var _angguk := 0.0


func pasang(pt: Peta, pl) -> void:
	peta = pt
	pemain = pl
	kabin = Node3D.new()
	add_child(kabin)
	var k := AngkutanAset.mesh("kabin")
	for q in [["badan", AngkutanAset.bahan_badan(peta.derau)], ["kaca", null]]:
		var n := MeshInstance3D.new()
		n.mesh = k[q[0]]
		if q[1] == null:
			var kc := ShaderMaterial.new()
			kc.shader = load("res://shaders/kaca_angkutan.gdshader")
			kc.set_shader_parameter("derau", peta.derau)
			n.material_override = kc
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			n.material_override = q[1]
		kabin.add_child(n)
	_kabin_letak()
	_dek()


func _kabin_letak() -> void:
	kabin.transform = Stasiun.di(S, ZA, Stasiun.R - r)


## Lantai, badan menara, dan pagar dek pandang supaya bisa dipijak.
func _dek() -> void:
	var b := StaticBody3D.new()
	b.collision_layer = 2                                  # kotak tabrakan menara di peta setinggi gedung, jadi dek punya lapis sendiri
	for q in [[0.0, -0.5, 0.0, 8.0, 0.5, 8.0], [0.0, 5.0, 0.0, 5.0, 5.0, 5.0], [0.0, 1.0, 7.95, 8.0, 1.0, 0.1], [0.0, 1.0, -7.95, 8.0, 1.0, 0.1], [7.95, 1.0, 0.0, 0.1, 1.0, 8.0], [-7.95, 1.0, 0.0, 0.1, 1.0, 8.0]]:
		var c := CollisionShape3D.new()
		var x := BoxShape3D.new()
		x.size = Vector3(q[3], q[4], q[5]) * 2.0
		c.shape = x
		c.position = Vector3(q[0], q[1], q[2])
		b.add_child(c)
	add_child(b)
	b.transform = Stasiun.di(DEK.x, DEK.y, DEK.z)


func ke_dek(naik: bool) -> void:
	di_dek = naik
	pemain.collision_mask = 2 if naik else 1
	if naik:
		pemain.pindah(DEK.x, DEK.y - 6.5, 180.0, -6.0)
		pemain.global_position = Stasiun.pos(DEK.x, DEK.y - 6.5, DEK.z + 0.05)
		pemain.berpijak = false
		pemain._tegakkan()
		pesan.emit("Dek pandang 175 m. Di sini berat %.2f g. B: lempar bola, G: jatuhkan bola ke luar pagar." % (Stasiun.berat(pemain.global_position, 0.0)))
	else:
		pemain.pindah(DEK.x, DEK.y - 22.76, 180.0)


## Masuk kabin lalu berangkat. naik_ = dari tanah ke sumbu.
func berangkat(naik_: bool) -> void:
	melayang = false
	di_kabin = true
	arah = 1 if naik_ else -1
	r = Stasiun.R if naik_ else R_ATAS
	laju = 0.0
	if tumpang:
		tumpang.queue_free()
	tumpang = Tumpangan.new()
	add_child(tumpang)
	tumpang.goyang = 0.4
	tumpang.g = func(): return Stasiun.OMEGA * Stasiun.OMEGA * r / Stasiun.G
	tumpang.tombol_lain = func(_k): return true
	_kabin_letak()
	tumpang.mulai(pemain, func(): return kabin.transform, Vector3(0, 1.7, 0), 0.0)
	pesan.emit("Lift %s sumbu. Tahan Shift untuk lebih cepat." % ("naik ke" if naik_ else "turun dari"))


func sisa_waktu() -> float:
	var d := (r - R_ATAS) if arah > 0 else (Stasiun.R - r)
	return d / 20.0 + laju / 2.0 if d > 200.0 else sqrt(2.0 * maxf(d, 0.0))


func perbarui(dt: float) -> void:
	if not di_kabin:
		return
	var h := dt
	while h > 0.0:
		var x := minf(h, 1.0 / 60.0)
		h -= x
		var tempuh := Stasiun.R - r if arah > 0 else r - R_ATAS
		var sisa := r - R_ATAS if arah > 0 else Stasiun.R - r
		laju = minf(20.0, minf(sqrt(2.0 * (tempuh + 0.5)), sqrt(2.0 * maxf(sisa, 0.0)))) * (5.0 if Input.is_physical_key_pressed(KEY_SHIFT) or cepat else 1.0)
		r -= arah * minf(laju * x, sisa)
		if sisa <= 0.002:
			_kabin_letak()
			_tiba()
			return
	_kabin_letak()


func _tiba() -> void:
	di_kabin = false
	if arah < 0:
		r = Stasiun.R
		_kabin_letak()
		pemain.kendaraan = null
		tumpang.queue_free()
		tumpang = null
		pemain.selesai_kendara(S, 7.0, tumpang_arah(), 0.0)
		return
	_melayang_dari(tumpang.hadap + tumpang.pandang, tumpang.angguk)


## Langsung ke hub (penanda H di peta): kabin sudah di atas.
func ke_hub() -> void:
	r = R_ATAS
	_kabin_letak()
	_melayang_dari(0.0, 0.0)


func _melayang_dari(pandang: float, angguk: float) -> void:
	var t := kabin.transform
	_bas = t.basis
	_pandang = pandang
	_angguk = angguk
	p = t * Vector3(0, 1.7, 0)
	v = Vector3.ZERO
	if tumpang:
		tumpang.queue_free()
		tumpang = null
	melayang = true
	pemain.kendaraan = null
	pemain.mulai_kendara(self, 0.32)
	pesan.emit("Hub nol-g. W A S D mendorong, Spasi naik, C turun. E di dekat kabin: turun ke tanah.")


func tumpang_arah() -> float:
	return 0.0


# ---------- melayang (dipakai player.gd sebagai kendaraan) ----------
func langkah(dt: float) -> void:
	var b := kamera().basis
	var d: Vector3 = pemain.arah_tombol()
	var a := b * d
	if Input.is_physical_key_pressed(KEY_SPACE):
		a += b.y
	if Input.is_physical_key_pressed(KEY_C) or Input.is_physical_key_pressed(KEY_CTRL):
		a -= b.y
	a = a.limit_length(1.0) * 1.2
	a += Stasiun.percepatan(p, v) - 0.3 * v
	v += a * dt
	p += v * dt
	var q := Vector2(p.x, p.y)
	if q.length() > 24.0:
		var n := q.normalized()
		p.x = n.x * 24.0
		p.y = n.y * 24.0
		var k := Vector2(v.x, v.y).dot(n)
		if k > 0.0:
			v.x -= n.x * k
			v.y -= n.y * k
	for bt in [[3.0 - 4000.0, 1.0], [59.0 - 4000.0, -1.0]]:
		if (p.z - bt[0]) * bt[1] < 0.0:
			p.z = bt[0]
			if v.z * bt[1] < 0.0:
				v.z = 0.0
	pemain.global_position = p
	pemain.velocity = Vector3.ZERO
	pemain.camera.global_transform = kamera()


func kamera() -> Transform3D:
	return Transform3D(_bas * Basis(Vector3.UP, _pandang) * Basis(Vector3.RIGHT, -_angguk) * Basis(Vector3.UP, PI), p)


func fov() -> float:
	return Setelan.sudut()


func berat() -> float:
	return 0.0


func tengok(dx: float, dy: float) -> void:
	_pandang = wrapf(_pandang + dx, -PI, PI)
	_angguk = clampf(_angguk + dy, -1.5, 1.5)


func tombol(_k: int) -> void:
	pass


func dekat_kabin() -> bool:
	return melayang and p.distance_to(kabin.transform * Vector3(0, 1.3, 0)) < 6.0


func turun() -> void:
	pemain.kendaraan = null
	berangkat(false)


## Pemain berpindah ke kapsul dermaga: kabin dan pelayangan dilepas tanpa memindahkan pemain.
func lepas() -> void:
	di_kabin = false
	melayang = false
	r = Stasiun.R
	_kabin_letak()
	if tumpang:
		tumpang.queue_free()
		tumpang = null
	pemain.kendaraan = null


func dekat_kapsul() -> bool:
	return melayang and p.z < -3990.0 and Vector2(p.x, p.y).length() < 12.0 and not (dekat_kabin() and p.distance_to(kabin.transform * Vector3(0, 1.3, 0)) < p.distance_to(Vector3(0, 0, -3999.0)))      # di dekat kabin, turun ke tanah didahulukan


## Keluar dari hub atau kabin karena pindah tempat.
func batal() -> void:
	di_dek = false
	pemain.collision_mask = 1
	if not di_kabin and not melayang:
		return
	di_kabin = false
	melayang = false
	r = Stasiun.R
	_kabin_letak()
	if tumpang:
		tumpang.queue_free()
		tumpang = null
	pemain.selesai_kendara(S, 18.0, 0.0, 0.0)
