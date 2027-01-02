class_name CerminKaca
extends Node
## Kaca gedung yang dilihat berhadapan memantulkan keadaan nyata di depannya (versi web 44g, 44i, 44j).
## Delapan sinar pandang memilih bidang muka gedung; kamera cermin di belakang kaca menggambar hanya bagian kaca yang terlihat
## (frustum miring tepat selebar bagian itu), lalu fasad.gdshaderinc dan kaca_gedung.gdshader membacanya lewat cermin_kaca().
## Bidang baru dipakai setelah menang enam bingkai dan pergantiannya memudar, jadi pantulan tidak berkedip saat menoleh.

const JAUH := 60.0                                        # kaca lebih jauh dari ini memakai pantulan hitungan
const GESER := 0.45                                       # bidang potong di depan kaca supaya muka gedungnya sendiri tidak ikut
const LAPIS_HALUS := 1 << 4                               # rumput dan tanaman kecil: tidak digambar di cermin
const LAPIS_RINGAN := 1 << 5                              # orang, kendaraan, dan perabot jalan: satu-satunya isi cermin ringan (Sedang)
const LAPIS_KENDARAAN := 1 << 1                           # mobil dan motor yang sedang dikemudikan

var kuat := 0.0
var paksa_mati := false                                  # alat ukur
var _vp: SubViewport
var _kamera: Camera3D
var _env: Environment
var _asal: Environment
var _aktif := {}                                          # {n, d}
var _calon := {}
var _menang := 0
var _hilang := 0
var _nyala := false                                       # pengalih pudar: bidang aktif masih dikehendaki
var _bingkai := 0
var _jeda := 1
var _jarak_gambar := 260.0
var _ringan := false


func pasang(env: Environment) -> void:
	_asal = env
	_vp = SubViewport.new()
	_vp.size = Vector2i(960, 540)
	_vp.msaa_3d = Viewport.MSAA_4X                          # gambarnya kecil, jadi murah, dan tepi mobil serta gedung tidak bergerigi
	_vp.transparent_bg = true
	_vp.use_hdr_2d = true
	_vp.positional_shadow_atlas_size = 0
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_vp)
	_env = env.duplicate()
	_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_env.tonemap_exposure = 1.0
	_env.glow_enabled = false
	_env.ssao_enabled = false
	_env.ssr_enabled = false
	_env.volumetric_fog_enabled = false
	_env.adjustment_enabled = false
	_kamera = Camera3D.new()
	_kamera.environment = _env
	_kamera.cull_mask = 0xFFFFF & ~(LAPIS_HALUS | LAPIS_RINGAN | ModeVR.LAPIS_TANGAN | Awan.LAPIS)
	_vp.add_child(_kamera)
	RenderingServer.global_shader_parameter_set("st_cermin", _vp.get_texture())
	_tulis(0.0)


## Kembaran sebuah simpul bayangan (mesh ringan, isi sama) yang hanya terlihat oleh cermin ringan.
static func kembaran(bayangan: MultiMeshInstance3D) -> MultiMeshInstance3D:
	var n := MultiMeshInstance3D.new()
	n.multimesh = bayangan.multimesh
	n.material_override = bayangan.material_override
	n.custom_aabb = bayangan.custom_aabb
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.layers = LAPIS_RINGAN
	return n


func _tulis(k: float) -> void:
	kuat = k
	RenderingServer.global_shader_parameter_set("st_cermin_k", k)


## Mutu 0 Ultra: 0,75 layar tiap bingkai; 1 Tinggi: 0,5 layar tiap tiga bingkai; keduanya menggambar kota sekali lagi. 2 Sedang: cermin ringan, 0,4 layar
## tiap tiga bingkai, isinya hanya orang, kendaraan, dan perabot dalam 34 m; latarnya bening, jadi gedung dan pohon di belakangnya tetap dari pantulan
## peta (pantulan_jalan.gdshaderinc), yang letaknya sama. Rendah dan Hemat: pantulan peta saja.
func atur(mutu: int, layar: Vector2) -> void:
	_jeda = [1, 3, 3, 0, 0][mutu]
	_ringan = mutu == 2
	_kamera.cull_mask = LAPIS_RINGAN | LAPIS_KENDARAAN if _ringan else 0xFFFFF & ~(LAPIS_HALUS | LAPIS_RINGAN | ModeVR.LAPIS_TANGAN | Awan.LAPIS)
	if _jeda > 0:                                        # cermin mati di mutu rendah: mengganti MSAA-nya hanya memaksa bahan disusun ulang
		_vp.msaa_3d = Viewport.MSAA_2X if _ringan else Viewport.MSAA_4X
	var q: Vector2 = [0.75, 0.5, 0.4, 0.4, 0.4][mutu] * layar
	_vp.size = Vector2i(maxi(320, int(q.x)), maxi(180, int(q.y)))
	_jarak_gambar = [420.0, 220.0, 34.0, 34.0, 34.0][mutu]


func _sama(a: Dictionary, b: Dictionary) -> bool:
	return not a.is_empty() and not b.is_empty() and (a["n"] as Vector3).dot(b["n"]) > 0.995 and absf(a["d"] - b["d"]) < 0.6


## Bidang yang paling banyak kena delapan sinar pandang; sinar menuju kotak tabrakan bangunan.
func _pilih(kam: Camera3D) -> Dictionary:
	var ruang := kam.get_world_3d().direct_space_state
	var o := kam.global_position
	var b := kam.global_basis
	var tv := tan(deg_to_rad(kam.fov) * 0.5)
	var suara: Array = []
	for q: Vector2 in [Vector2(0, 0), Vector2(-0.35, 0.05), Vector2(0.35, 0.05), Vector2(0, 0.4), Vector2(-0.7, 0.15), Vector2(0.7, 0.15), Vector2(-1.0, 0.0), Vector2(1.0, 0.0)]:
		var a: Vector3 = (-b.z + b.x * q.x * tv * 1.6 + b.y * q.y * tv).normalized()
		var kena := ruang.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + a * JAUH, Peta.LAPIS))
		if kena.is_empty():
			continue
		var n: Vector3 = kena["normal"]
		var p: Vector3 = kena["position"]
		var atas := Vector3(-p.x, -p.y, 0).normalized()
		var sh = kena["collider"].shape_owner_get_owner(kena["collider"].shape_find_owner(kena["shape"]))
		if absf(n.dot(atas)) > 0.3 or a.dot(n) > -0.04 or not (sh is CollisionShape3D) or not (sh.shape is BoxShape3D) or sh.shape.size.y < 3.6 or minf(sh.shape.size.x, sh.shape.size.z) < 3.0:
			continue
		var c := {"n": n, "d": n.dot(p), "v": 1.0 + 6.0 / maxf(o.distance_to(p), 1.5), "t": o.distance_to(p)}      # kaca yang dekat lebih penting
		var ada := false
		for s in suara:
			if _sama(s, c):
				s["v"] += c["v"]
				s["t"] = minf(s["t"], c["t"])
				ada = true
				break
		if not ada:
			suara.append(c)
	var baik := {}
	for s in suara:
		if baik.is_empty() or s["v"] > baik["v"] or (s["v"] == baik["v"] and s["t"] < baik["t"]):
			baik = s
	return baik


func perbarui(kam: Camera3D, boleh: bool, dt: float) -> void:
	_bingkai += 1
	if not boleh or paksa_mati or _jeda == 0 or kam == null:
		if kuat > 0.0 or not _aktif.is_empty():
			_aktif = {}
			_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
			_tulis(0.0)
		return
	var c := _pilih(kam)
	if _aktif.is_empty():
		if not c.is_empty():
			_aktif = c
			_nyala = true
	elif _sama(c, _aktif):
		_hilang = 0
		_menang = 0
		_nyala = true
	else:
		if c.is_empty():
			_hilang += 1
		elif _sama(c, _calon):
			_menang += 1
		else:
			_calon = c
			_menang = 0
		if _menang >= 6 or _hilang > 20:
			_nyala = false                                 # memudar dulu, baru pindah
	if _aktif.is_empty():
		return
	var n: Vector3 = _aktif["n"]
	var jr := n.dot(kam.global_position) - float(_aktif["d"])
	if jr < 0.3 or jr > JAUH:
		_nyala = false
	var k := move_toward(kuat, 1.0 if _nyala else 0.0, dt / 0.12)
	if k <= 0.0 and not _nyala:
		_aktif = {}
		_menang = 0
		_hilang = 0
		_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		_tulis(0.0)
		return
	if jr >= 0.3 and (_bingkai % maxi(_jeda, 1) == 0 or kuat <= 0.0):
		if not _arahkan(kam, n, jr):
			k = 0.0
	_tulis(k)


## Kotak bagian kaca yang terlihat (kisi 13 x 13 sinar), lalu frustum kamera cermin tepat selebar kotak itu.
func _arahkan(kam: Camera3D, n: Vector3, jr: float) -> bool:
	var o := kam.global_position
	var c := o - n * 2.0 * jr
	var kaki := o - n * jr
	var atas := Vector3(-kaki.x, -kaki.y, 0)
	atas = (atas - n * atas.dot(n)).normalized()
	var ks := n.cross(atas)                                # kanan kamera cermin (menghadap ke n)
	var b := kam.global_basis
	var uk := Vector2(kam.get_viewport().get_visible_rect().size)
	var tv := tan(deg_to_rad(kam.fov) * 0.5)
	var th := tv * uk.x / uk.y
	var jangkau := clampf(9.0 * jr + 8.0, 16.0, JAUH)          # menyusuri etalase dari dekat: gambar dipakai untuk kaca terdekat saja, jadi tetap tajam
	var a0 := Vector2(1e9, 1e9)
	var a1 := -a0
	for i in range(13):
		for j in range(13):
			var a := -b.z + b.x * th * (i / 6.0 - 1.0) + b.y * tv * (j / 6.0 - 1.0)
			var dn := a.dot(n)
			if dn > -1e-3:
				continue
			var t := -jr / dn
			if t * a.length() > jangkau + 1.0:
				a = a.normalized() * jangkau                    # tepi jangkauan
				t = 1.0
				if a.dot(n) * t + jr > 0.5:
					continue
			var q := a * t
			var g := Vector2(q.dot(ks), q.dot(atas))
			a0 = a0.min(g)
			a1 = a1.max(g)
	if a0.x > a1.x:
		_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return false
	var tg := (a0 + a1) * 0.5
	var se := (a1 - a0) * 1.06 + Vector2(0.4, 0.4)
	var r := float(_vp.size.x) / _vp.size.y
	if se.x / se.y > r:
		se.y = se.x / r
	else:
		se.x = se.y * r
	var dekat := jr + GESER
	var sk := dekat / jr
	_kamera.global_transform = Transform3D(Basis(ks, atas, -n), c)
	_kamera.set_frustum(se.y * sk, tg * sk, dekat, dekat + _jarak_gambar)
	_env.ambient_light_color = _asal.ambient_light_color
	RenderingServer.global_shader_parameter_set("st_cermin_c", Vector4(c.x, c.y, c.z, jr))
	RenderingServer.global_shader_parameter_set("st_cermin_n", Vector4(n.x, n.y, n.z, float(_aktif["d"])))
	RenderingServer.global_shader_parameter_set("st_cermin_x", Vector4(ks.x, ks.y, ks.z, tg.x) / se.x)
	RenderingServer.global_shader_parameter_set("st_cermin_y", Vector4(atas.x, atas.y, atas.z, tg.y) / se.y)
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	return true
