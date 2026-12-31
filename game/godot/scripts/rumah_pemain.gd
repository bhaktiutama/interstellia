class_name RumahPemain
extends Node3D
## Dua rumah pemain dari versi web (38h sampai 39e): apartemen lantai 7 dengan lift dan rumah tapak bergarasi.
## Pemain di dalam rumah bergerak di lantai rata dengan dinding sendiri (kerangka lokal x = +s, y = atas, z = +za).
## E: duduk, rebahan, tidur sampai pagi, TV, masak, makan, kulkas, keran, toilet, pancuran, tirai, lampu, lift, pintu garasi.

signal pesan(teks: String)
signal minta_link                                          # saluran YouTube menyala: antarmuka membuka panel link

const F := "res://assets/rumah_pemain/"
const RESEP := [["nasi goreng", 25.0], ["mi rebus", 20.0], ["roti panggang", 15.0], ["teh hangat", 10.0]]
const SALURAN := ["Station News", "Outside Camera", "Radio Copper", "YouTube"]
const RADIUS := 0.3

class Rumah:
	var id: String
	var s: float
	var za: float
	var d: Dictionary
	var akar: Node3D
	var bahan: ShaderMaterial
	var bahan_tv: ShaderMaterial
	var simpul := {}
	var pintu: Array = []
	var tirai: Array = []
	var jarak := 1e9
	var lampu := true
	var k_lampu := 1.0
	var tirai_buka := true
	var garasi_buka := false
	var k_garasi := 0.0
	var lift := {"lvi": 0, "y": 0.15, "pintu": 0.0, "jalan": {}, "tahan": 0.0}
	var tv := 0
	var masak := {}
	var makanan := ""
	var kulkas_t := 0.0
	var kulkas_k := 0.0
	var keran := 0.0
	var pancuran := false
	var siram := 0.0
	var uap: GPUParticles3D
	var air: GPUParticles3D
	var hujan: GPUParticles3D
	var suara: AudioStreamPlayer3D

var peta: Peta
var pemain: CharacterBody3D
var daftar: Array[Rumah] = []
var kini: Rumah = null                                    # rumah yang sedang dimasuki
var lvi := 0
var y := 0.0
var pose := {}
var tidur := -1.0
var gelap_luar := false                                   # layar gelap yang diminta hari_tani.gd (tidur di Rumah Cooper)
var sudut_putar := 0.0                                    # sudut putar stasiun (waktu_cahaya.gd)
var _tidur_sudah := false
var _resep := 0
var _layar_tidur: ColorRect
var _vp: SubViewport
var _vp_tv: Control
var youtube := TvYoutube.new()
var _vp_luar: SubViewport
var _t := 0.0


func pasang(p: Peta, pm: CharacterBody3D) -> void:
	peta = p
	pemain = pm
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/rumah_pemain.json"))
	_buat_layar()
	for d in j["rumah"]:
		var H := Rumah.new()
		H.id = d["id"]
		H.s = d["s"]
		H.za = d["za"]
		H.d = d
		d["perabot"] = {}
		for k in j["furnCol"]:
			if String(k).begins_with(H.id):
				d["perabot"][int(String(k).trim_prefix(H.id))] = j["furnCol"][k]
		_bangun(H, j["pintu"])
		daftar.append(H)


func _bangun(H: Rumah, pintu: Array) -> void:
	H.akar = (load(F + "rumah_%s.glb" % H.id) as PackedScene).instantiate()
	H.akar.name = "Rumah_" + H.id
	add_child(H.akar)
	H.akar.transform = Stasiun.di(H.s, H.za, 0.0)
	H.bahan = _bahan(0)
	var seni := _bahan(1)
	seni.set_shader_parameter("gambar", load(F + "T_Seni.webp"))
	H.bahan_tv = _bahan(2)
	H.bahan_tv.set_shader_parameter("gambar", _vp.get_texture())
	var kaca := ShaderMaterial.new()
	kaca.shader = load("res://shaders/kaca_jendela.gdshader")
	kaca.set_shader_parameter("derau", peta.derau)
	for n in H.akar.find_children("SM_*", "MeshInstance3D", true, false):
		var nm := String(n.name).trim_prefix("SM_")
		var m: MeshInstance3D = n
		m.material_override = kaca if nm.ends_with("kaca") else seni if nm == "seni" else H.bahan_tv if nm == "tv" else H.bahan
		m.visibility_range_end = 420.0 if nm == "statis" or nm == "kaca" else 90.0
		if nm.ends_with("kaca"):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var dasar := nm.trim_suffix("_kaca")
		if H.d["simpul"].has(dasar):                          # bagian bergerak: matriks asal dari web
			var q: Array = H.d["simpul"][dasar]
			m.transform = Transform3D(Basis(Vector3(q[0], q[1], q[2]), Vector3(q[4], q[5], q[6]), Vector3(q[8], q[9], q[10])), Vector3(q[12], q[13], q[14]))
		if not H.simpul.has(dasar):
			H.simpul[dasar] = []
		H.simpul[dasar].append([m, m.transform])
	for q in pintu:
		if q["r"] == H.id:
			H.pintu.append({"d": q, "k": 0.0})
	for i in range(H.d["curtains"].size()):
		H.tirai.append({"k": 0.0, "len": float(H.d["curtains"][i]["len"]), "lvi": int(H.d["curtains"][i]["lvi"]), "nama": "tirai%d" % i})
	_tampil(H, "makanan", false)
	_tampil(H, "panci", false)
	H.uap = _tetes(H, 36, 2.0, 0.05, Color(0.92, 0.92, 0.92, 0.22))
	H.air = _tetes(H, 40, 0.22, 0.006, Color(0.78, 0.88, 0.95, 0.65))
	H.hujan = _tetes(H, 260, 0.62, 0.008, Color(0.80, 0.90, 0.97, 0.55))
	for sp in H.d["spots"]:
		if sp["kind"] == "cook":
			H.uap.position = Vector3((-0.51 if H.id == "apt" else 2.51), sp["y"] + 1.02, 4.6 if H.id == "apt" else 3.7)
		elif sp["kind"] == "sink":
			H.air.position = _dari(Vector3(sp["wx"], sp["y"], sp["wz"]), sp["wr"], Vector3(0, 1.10, -0.05))
		elif sp["kind"] == "shower":
			H.hujan.position = Vector3(sp["sx"], sp["y"] + 1.88, sp["sz"])
	var bk: Array = [[H.uap, 0.10, 0.28, 0.25], [H.air, 0.004, -1.1, 0.0], [H.hujan, 0.11, -2.0, 0.0]]
	for q in bk:
		var pm: ParticleProcessMaterial = q[0].process_material
		pm.emission_sphere_radius = q[1]
		pm.direction = H.akar.global_basis * Vector3(0, signf(q[2]), 0)
		pm.initial_velocity_min = absf(q[2]) * 0.8
		pm.initial_velocity_max = absf(q[2])
		pm.gravity = H.akar.global_basis * Vector3(0, 0.05 if q[2] > 0 else -5.0, 0)
	H.suara = AudioStreamPlayer3D.new()
	H.suara.stream = _derau_suara()
	H.suara.unit_size = 2.0
	H.suara.max_distance = 18.0
	H.akar.add_child(H.suara)


func _bahan(mode: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/rumah_pemain.gdshader")
	m.set_shader_parameter("kota_dasar", load("res://assets/kota/T_Kota_Dasar.webp"))
	m.set_shader_parameter("kota_rinci", load("res://assets/kota/T_Kota_Rinci.webp"))
	m.set_shader_parameter("derau", peta.derau)
	m.set_shader_parameter("mode", mode)
	return m


static func _dari(o: Vector3, putar: float, v: Vector3) -> Vector3:
	return o + Basis(Vector3.UP, putar) * v


func _tetes(H: Rumah, n: int, umur: float, r: float, w: Color) -> GPUParticles3D:
	var g := GPUParticles3D.new()
	g.amount = n
	g.lifetime = umur
	g.emitting = false
	g.local_coords = false
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.spread = 6.0
	g.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(r, r) * 2.0 if r > 0.02 else Vector2(r, r * 5.0)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.albedo_color = w
	var gt := GradientTexture2D.new()
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	gt.gradient = Gradient.new()
	gt.gradient.set_color(0, Color(1, 1, 1, 1))
	gt.gradient.set_color(1, Color(1, 1, 1, 0))
	m.albedo_texture = gt
	q.material = m
	g.draw_pass_1 = q
	H.akar.add_child(g)
	return g


## Desis derau 1 detik berulang, dipakai kompor, keran, pancuran, dan toilet (nada dan keras diatur lewat pitch dan volume).
static func _derau_suara() -> AudioStreamWAV:
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = 22050
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = 22050
	var b := PackedByteArray()
	b.resize(44100)
	var r := RandomNumberGenerator.new()
	r.seed = 38
	var a := 0.0
	for i in range(22050):
		a = lerpf(a, r.randf_range(-1, 1), 0.45)
		b.encode_s16(i * 2, int(a * 15000.0))
	w.data = b
	return w


func _tampil(H: Rumah, nm: String, ya: bool) -> void:
	for q in H.simpul.get(nm, []):
		q[0].visible = ya


func _geser(H: Rumah, nm: String, v: Vector3) -> void:
	for q in H.simpul.get(nm, []):
		q[0].transform = Transform3D(q[1].basis, q[1].origin + v)


# ---------- kerangka lokal ----------
func lokal(H: Rumah, tinggi := 0.0) -> Vector2:
	var k := Stasiun.koord(pemain.global_position)
	return Vector2(tan(Stasiun.bungkus(k.x - H.s) / Stasiun.R) * (Stasiun.R - tinggi), k.y - H.za)


func _taruh(H: Rumah, h: float, x: float, z: float) -> void:
	pemain.global_position = H.akar.global_transform * Vector3(x, h, z)


func _di_dalam(H: Rumah, l: int, x: float, z: float) -> bool:
	if H.id == "apt":
		return l == 1 or (x > -10.0 and x < 2.0 and z > -6.75 and z < 6.5)
	return (x > -7.0 and x < 7.0 and z > -5.75 and z < 5.75) or (x > 7.0 and x < 13.0 and z > -5.75 and z < 0.5)


func dinding(H: Rumah, l: int) -> Array:
	var w: Array = H.d["lv"][l]["walls"].duplicate()
	if H.d.get("liftDoorBox"):
		var L: Dictionary = H.lift
		if L["lvi"] != l or L["pintu"] < 0.9 or not L["jalan"].is_empty():
			w.append(H.d["liftDoorBox"])
	if H.id == "tapak" and H.k_garasi < 0.9:
		w.append([7.6, 12.4, -5.65, -5.35])
	w.append_array(H.d["perabot"].get(l, []))
	return w


static func dorong(p: Vector2, r: float, w: Array) -> Vector2:
	for lintas in range(2):
		for q in w:
			var c := Vector2(clampf(p.x, q[0], q[1]), clampf(p.y, q[2], q[3]))
			var d := p - c
			var l2 := d.length_squared()
			if l2 >= r * r:
				continue
			if l2 > 1e-10:
				p += d * (r - sqrt(l2)) / sqrt(l2)
			else:
				var a := [p.x - q[0], q[1] - p.x, p.y - q[2], q[3] - p.y]
				var i := a.find(a.min())
				if i == 0: p.x = q[0] - r
				elif i == 1: p.x = q[1] + r
				elif i == 2: p.y = q[2] - r
				else: p.y = q[3] + r
	return p


# ---------- gerak, dipanggil player.gd ----------
## Benar bila pemain sedang di dalam rumah: posisi diurus di sini, bukan oleh fisika biasa.
func langkah(delta: float, arah_gerak: Vector3) -> bool:
	if kini == null:
		return false
	var H := kini
	if not pose.is_empty():
		if arah_gerak.length() > 0.2 and tidur < 0.0:
			berdiri()
		else:
			_taruh_pose()
		pemain.velocity = Vector3.ZERO
		pemain.berpijak = true
		return true
	var p := lokal(H, y)
	var b := H.akar.global_basis.inverse() * arah_gerak
	p += Vector2(b.x, b.z) * delta
	p = dorong(p, RADIUS, dinding(H, lvi))
	if not _di_dalam(H, lvi, p.x, p.y):
		_keluar()
		return false
	_taruh(H, y, p.x, p.y)
	pemain.velocity = arah_gerak
	pemain.berpijak = true
	return true


func _keluar() -> void:
	kini = null
	pose = {}
	pemain.camera.position.y = 1.7


func _masuk() -> void:
	if pemain.kendaraan or not pemain.berpijak:
		return
	for H in daftar:
		if H.jarak > 30.0:
			continue
		var p := lokal(H)
		var f: Array = H.d["fp"]
		var k := Stasiun.koord(pemain.global_position)
		if k.z < H.d["lv"][0]["y"] + 1.5 and _di_dalam(H, 0, p.x, p.y) and p.x > f[0] + 0.1 and p.x < f[1] - 0.1 and p.y > f[2] + 0.05 and p.y < f[3] - 0.05:
			kini = H
			lvi = 0
			y = H.d["lv"][0]["y"]


# ---------- pose ----------
func _mulai_pose(jenis: String, sp: Dictionary) -> void:
	pose = {"jenis": jenis, "p": sp}
	pemain.arah = sp["hd"]
	var a := 1.15 if jenis == "tidur" else -0.08
	if jenis == "rebah":
		pemain.arah = sp["hd"] + wrapf(atan2(sp["cx"] - sp["x"], sp["cz"] - sp["z"]) - sp["hd"], -PI, PI) * 0.35
		a = -0.12
	pemain.angguk(a)
	pesan.emit({"tidur": "Berbaring. E untuk tidur sampai pagi, gerak (W A S D) untuk bangun.", "rebah": "Rebahan di sofa. E = TV, gerak (W A S D) untuk bangun.", "duduk": "Duduk. Gerak (W A S D) untuk berdiri."}[jenis])
	_taruh_pose()


func _taruh_pose() -> void:
	var sp: Dictionary = pose["p"]
	var x: float = sp["x"]
	var z: float = sp["z"]
	var mata: float = 1.15 + sp["y"] - y
	if pose["jenis"] == "tidur":
		x -= sin(sp["hd"]) * 0.62
		z -= cos(sp["hd"]) * 0.62
		mata = 0.8
	elif pose["jenis"] == "rebah":
		mata = 0.84
	_taruh(kini, y, x, z)
	pemain.camera.position.y = mata


func berdiri() -> void:
	var sp: Dictionary = pose["p"]
	pose = {}
	pemain.camera.position.y = 1.7
	var m := Vector2(sin(sp["hd"]), cos(sp["hd"]))
	var calon: Array = [Vector2.ZERO]
	if sp["kind"] == "bed":
		calon = [Vector2(-m.y, m.x) * 1.3, Vector2(m.y, -m.x) * 1.3, m * 1.6]
	elif String(sp["kind"]).begins_with("sofa"):
		calon = [m * 0.8]
	var w := dinding(kini, lvi)
	for c in calon:
		var q: Vector2 = Vector2(sp["x"], sp["z"]) + c
		var r := dorong(q, RADIUS, w)
		if r.distance_to(q) < 0.05 and _di_dalam(kini, lvi, r.x, r.y):
			_taruh(kini, y, r.x, r.y)
			return
	var r2 := dorong(Vector2(sp["x"], sp["z"]) + calon[0], RADIUS, w)
	_taruh(kini, y, r2.x, r2.y)


# ---------- aksi E ----------
func _dekat() -> Rumah:
	var b: Rumah = null
	for H in daftar:
		if H.jarak < 30.0 and (b == null or H.jarak < b.jarak):
			b = H
	return b


## [kunci, tulisan]; kunci kosong = hanya keterangan. Hasil kosong = tidak ada aksi.
func aksi() -> Array:
	var H := kini if kini else _dekat()
	if H == null or pemain.kendaraan:
		return []
	if kini:
		var p := lokal(H, y)
		if not pose.is_empty():
			var sp: Dictionary = pose["p"]
			if pose["jenis"] == "tidur":
				return ["", "Tidur..."] if tidur >= 0.0 else ["tidur", "Tidur sampai pagi"]
			if String(sp["kind"]).begins_with("sofa"):
				return ["tv", _tulisan_tv(H)]
			var meja := Vector2(6.2, 3.0) if H.id == "apt" else Vector2(-4.4, 2.6)
			if sp["kind"] == "chair" and H.makanan != "" and meja.distance_to(Vector2(sp["x"], sp["z"])) < 1.3:
				return ["makan", "Makan " + H.makanan]
			return ["", "Gerak (W A S D) untuk berdiri"]
		var sp := _titik(H, p)
		if not sp.is_empty():
			match String(sp["kind"]):
				"cook": return ["", "Memasak %s... %d detik" % [H.masak["nama"], int(ceilf(H.masak["t"]))]] if not H.masak.is_empty() else ["masak", "Masak " + RESEP[_resep][0]]
				"fridge": return ["kulkas", "Ambil air dingin"]
				"sink": return ["keran", "Tutup keran" if H.keran > 0.0 else "Buka keran"]
				"toilet": return ["siram", "Siram toilet"]
				"shower": return ["pancuran", "Matikan pancuran" if H.pancuran else "Nyalakan pancuran"]
				"sofaLie": return ["rebah", "Rebahan di sofa"]
				"bed": return ["baring", "Berbaring"]
			return ["duduk", "Duduk"]
		if H.id != "apt" or lvi == 1:
			var tv := Vector3(2.28, -3.5, 1.0) if H.id == "apt" else Vector3(2.72, -3.7, -1.0)
			var dx := (p.x - tv.x) * tv.z
			if absf(p.y - tv.y) < 1.6 and dx > 0.3 and dx < 3.5:
				return ["tv", _tulisan_tv(H)]
		for q in H.d["switches"]:
			if int(q[2]) == lvi and p.distance_to(Vector2(q[0], q[1])) < 1.1:
				return ["lampu", "Matikan lampu" if H.lampu else "Nyalakan lampu"]
		for t in H.tirai:
			if t["lvi"] != lvi:
				continue
			var tr: Transform3D = H.simpul[t["nama"]][0][1]
			var a := Vector2(tr.origin.x, tr.origin.z)
			var u := Vector2(tr.basis.x.x, tr.basis.x.z).normalized()
			if p.distance_to(a + u * clampf((p - a).dot(u), 0.0, t["len"])) < 1.0:
				return ["tirai", "Tutup tirai" if H.tirai_buka else "Buka tirai"]
		if H.id == "apt":
			if _di_lift(p):
				return ["", "Lift berjalan..."] if not H.lift["jalan"].is_empty() else ["lift", "Lift ke lantai 7 (rumah)" if lvi == 0 else "Lift ke lobi"]
			if p.x > -7.4 and p.x < -5.0 and p.y > 2.6 and p.y < 5.2 and H.lift["lvi"] != lvi and H.lift["jalan"].is_empty():
				return ["panggil", "Panggil lift"]
	if H.id == "tapak":
		var p2 := lokal(H, y if kini else 0.0)
		if p2.x > 7.4 and p2.x < 12.6 and absf(p2.y + 5.5) < 3.0:
			return ["garasi", "Tutup pintu garasi" if H.garasi_buka else "Buka pintu garasi"]
	return []


func _titik(H: Rumah, p: Vector2) -> Dictionary:
	var b := {}
	var jb := 1e9
	for sp in H.d["spots"]:
		var d := p.distance_to(Vector2(sp["x"], sp["z"]))
		if int(sp["lvi"]) == lvi and d < (1.8 if sp["kind"] == "bed" else 0.85) and d < jb:
			jb = d
			b = sp
	return b


func _tulisan_tv(H: Rumah) -> String:
	return "Nyalakan TV" if H.tv == 0 else "Matikan TV" if H.tv == SALURAN.size() else "TV: " + SALURAN[H.tv]


static func _di_lift(p: Vector2) -> bool:
	return p.x > -9.7 and p.x < -7.45 and p.y > 2.7 and p.y < 5.1


func lakukan() -> bool:
	var a := aksi()
	if a.is_empty() or a[0] == "":
		return false
	var H := kini if kini else _dekat()
	match a[0]:
		"duduk", "baring", "rebah":
			_mulai_pose({"duduk": "duduk", "baring": "tidur", "rebah": "rebah"}[a[0]], _titik(H, lokal(H, y)))
		"tidur":
			tidur = 0.0
			_tidur_sudah = false
		"tv":
			H.tv = (H.tv + 1) % (SALURAN.size() + 1)
			if H.tv:
				pesan.emit("TV: " + SALURAN[H.tv - 1])
			if H.tv == 4:
				putar_video()
				minta_link.emit()
		"masak":
			H.masak = {"nama": RESEP[_resep][0], "t": RESEP[_resep][1]}
			_resep = (_resep + 1) % RESEP.size()
			H.makanan = ""
			_tampil(H, "panci", true)
			_tampil(H, "makanan", false)
			pesan.emit("Memasak %s..." % H.masak["nama"])
		"makan":
			pesan.emit("Enak! %s habis." % H.makanan.capitalize())
			H.makanan = ""
			_tampil(H, "makanan", false)
		"kulkas":
			H.kulkas_t = 4.0
			pesan.emit("Air dingin dituang dari 30 cm jatuh bergeser sekitar 5 mm melawan arah putaran stasiun (Coriolis).")
		"keran":
			H.keran = 0.0 if H.keran > 0.0 else 8.0
			if H.keran > 0.0:
				pesan.emit("Air keran jatuh lurus: 20 cm hanya bergeser sekitar 3 mm karena Coriolis.")
		"pancuran":
			H.pancuran = not H.pancuran
		"siram":
			if H.siram <= 0.0:
				H.siram = 4.0
				pesan.emit("Byur. Arah pusaran ditentukan bentuk kloset, bukan Coriolis.")
		"tirai":
			H.tirai_buka = not H.tirai_buka
		"lampu":
			H.lampu = not H.lampu
		"lift":
			_lift_ke(H, 1 - lvi, true)
		"panggil":
			_lift_ke(H, lvi, false)
		"garasi":
			H.garasi_buka = not H.garasi_buka
	return true


func _lift_ke(H: Rumah, ke: int, ikut: bool) -> void:
	if H.lift["lvi"] == ke or not H.lift["jalan"].is_empty():
		return
	H.lift["jalan"] = {"dari": H.lift["lvi"], "ke": ke, "y0": H.lift["y"], "y1": H.d["lv"][ke]["y"], "t": 0.0, "ikut": ikut}
	H.lift["tahan"] = 0.0


# ---------- tiap bingkai ----------
func perbarui(delta: float) -> void:
	_t += delta
	var k := Stasiun.koord(pemain.global_position)
	for H in daftar:
		H.jarak = Vector2(Stasiun.bungkus(k.x - H.s), k.y - H.za).length()
	if kini == null:
		_masuk()
	elif kini.jarak > 30.0 or pemain.kendaraan:
		_keluar()
	if tidur >= 0.0:
		tidur += delta
		if not _tidur_sudah and tidur > 2.5:
			_tidur_sudah = true
			GameState.tidur()
		if tidur > 5.6:
			tidur = -1.0
	_layar_tidur.color.a = move_toward(_layar_tidur.color.a, 1.0 if (tidur >= 0.0 and tidur < 5.0) or gelap_luar else 0.0, delta)
	_layar_tidur.visible = _layar_tidur.color.a > 0.001
	var tv_nyala: Rumah = null
	for H in daftar:
		if H.jarak > 420.0:
			continue
		_gerak_bagian(H, delta)
		if H.tv and H.jarak < 25.0:
			tv_nyala = H
		elif H.tv >= 3:                                    # radio dan YouTube mati saat rumah ditinggal
			H.tv = 0
		H.k_lampu = move_toward(H.k_lampu, 1.0 if H.lampu else 0.0, delta / 0.25)
		H.bahan.set_shader_parameter("lampu", H.k_lampu)
		H.bahan_tv.set_shader_parameter("lampu", H.k_lampu)
		H.bahan_tv.set_shader_parameter("layar", 1.6 if H.tv else 0.0)
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if tv_nyala else SubViewport.UPDATE_DISABLED
	_vp_luar.render_target_update_mode = SubViewport.UPDATE_ALWAYS if tv_nyala and tv_nyala.tv == 2 else SubViewport.UPDATE_DISABLED
	if tv_nyala:
		if tv_nyala.tv == 2:
			_arahkan_kamera_luar(sudut_putar)
		_vp_tv.set_meta("saluran", tv_nyala.tv)
		if tv_nyala.tv == 4:
			youtube.perbarui(_keras_tv(tv_nyala), delta)
	if youtube.nyala() and (tv_nyala == null or tv_nyala.tv != 4):
		youtube.berhenti()
	if tv_nyala:
		_vp_tv.queue_redraw()


## Putar video tersimpan di TV yang sedang di saluran 4 (dipanggil saat saluran dipilih dan setelah link baru ditempel).
func putar_video() -> void:
	for H in daftar:
		if H.tv == 4:
			youtube.putar()


## Keras suara TV menurut jarak telinga ke layar; dinding di antaranya menyisakan 0,3 (rumus versi web).
func _keras_tv(H: Rumah) -> float:
	if kini != H or (H.id == "apt" and lvi != 1):
		return 0.0
	var tv: MeshInstance3D = H.simpul["tv"][0][0]
	var o := tv.to_global(tv.get_aabb().get_center())
	var k := clampf(1.0 - (pemain.camera.global_position.distance_to(o) - 2.5) / 9.0, 0.06, 1.0)
	var a := lokal(H, y)
	var q := H.akar.global_transform.affine_inverse() * o
	var b := Vector2(q.x, q.z)
	for w in H.d["lv"][lvi]["walls"]:
		var kotak := Rect2(w[0], w[2], w[1] - w[0], w[3] - w[2])
		if maxf(kotak.size.x, kotak.size.y) < 0.4 or kotak.grow(0.35).has_point(b):
			continue
		for i in range(1, 24):
			if kotak.has_point(a.lerp(b, i / 24.0)):
				return k * 0.3
	return k


func _gerak_bagian(H: Rumah, delta: float) -> void:
	var h := y if kini == H else 0.0
	for q in H.pintu:
		var d: Dictionary = q["d"]
		var ly: float = H.d["lv"][int(d["lv"])]["y"]
		var mau := 0.0
		if H.jarak < 25.0 and (absf(h - ly) < 1.5 or (kini != H and int(d["lv"]) == 0)) and lokal(H, ly).distance_to(Vector2(d["near"][0], d["near"][1])) < d["near"][2]:
			mau = 1.0
		q["k"] = move_toward(q["k"], mau, delta / (0.7 if mau > 0.5 else 0.9))
		var o: float = d["w"] * smoothstep(0.0, 1.0, q["k"]) * d["dir"]
		_geser(H, "pintu%d" % int(d["i"]), Vector3(o, 0, 0) if d["axis"] == "x" else Vector3(0, 0, o))
	for t in H.tirai:
		t["k"] = move_toward(t["k"], 0.0 if H.tirai_buka else 1.0, delta / 2.0)
		for q in H.simpul[t["nama"]]:
			var tr: Transform3D = q[1]
			var u := tr.basis.x.normalized() * (0.16 + 0.84 * smoothstep(0.0, 1.0, t["k"]))
			q[0].transform = Transform3D(Basis(u, tr.basis.y, tr.basis.z), tr.origin)
	if H.id == "apt":
		_gerak_lift(H, delta)
	else:
		H.k_garasi = move_toward(H.k_garasi, 1.0 if H.garasi_buka else 0.0, delta / 4.0)
		for q in H.simpul.get("garasi", []):
			var sk := 1.0 - 0.92 * H.k_garasi
			q[0].transform = Transform3D(q[1].basis.scaled(Vector3(1, sk, 1)), q[1].origin + Vector3(0, (1.0 - sk) * 2.5 if q[1].origin.y < 0.1 else 0.0, 0))
	if not H.masak.is_empty():
		H.masak["t"] -= delta
		_geser(H, "panci", Vector3(0, 0.004 * sin(_t * 14.0), 0))
		if H.masak["t"] <= 0.0:
			H.makanan = H.masak["nama"]
			H.masak = {}
			_tampil(H, "panci", false)
			_tampil(H, "makanan", true)
			pesan.emit("%s siap di meja makan." % H.makanan.capitalize())
	H.kulkas_t = maxf(H.kulkas_t - delta, 0.0)
	H.kulkas_k = move_toward(H.kulkas_k, 1.0 if H.kulkas_t > 0.0 else 0.0, delta / 0.6)
	for q in H.simpul.get("kulkas", []):
		q[0].transform = Transform3D(q[1].basis * Basis(Vector3.UP, -1.75 * smoothstep(0.0, 1.0, H.kulkas_k)), q[1].origin)
	H.keran = maxf(H.keran - delta, 0.0) if H.jarak < 25.0 else 0.0
	H.pancuran = H.pancuran and H.jarak < 25.0
	H.siram = maxf(H.siram - delta, 0.0)
	H.uap.emitting = not H.masak.is_empty() and H.jarak < 25.0
	H.air.emitting = H.keran > 0.0
	H.hujan.emitting = H.pancuran
	# satu sumber desis per rumah, di tempat benda yang bersuara
	var sumber := Vector4.ZERO                              # letak, keras
	var nada := 1.0
	if H.pancuran: sumber = Vector4(H.hujan.position.x, H.hujan.position.y, H.hujan.position.z, 0.5)
	elif H.siram > 0.0:
		sumber = Vector4(H.air.position.x, H.air.position.y, H.air.position.z, 0.6 * minf(H.siram, 1.0))
		nada = 0.45
	elif H.keran > 0.0: sumber = Vector4(H.air.position.x, H.air.position.y, H.air.position.z, 0.3)
	elif not H.masak.is_empty():
		sumber = Vector4(H.uap.position.x, H.uap.position.y, H.uap.position.z, 0.25)
		nada = 1.6
	if sumber.w > 0.0:
		H.suara.position = Vector3(sumber.x, sumber.y, sumber.z)
		H.suara.volume_db = linear_to_db(sumber.w)
		H.suara.pitch_scale = nada
		if not H.suara.playing:
			H.suara.play()
	elif H.suara.playing:
		H.suara.stop()


func _gerak_lift(H: Rumah, delta: float) -> void:
	var L: Dictionary = H.lift
	var disini := kini == H
	var p := lokal(H, y) if disini else Vector2(99, 99)
	if not L["jalan"].is_empty():
		var J: Dictionary = L["jalan"]
		if L["pintu"] > 0.0:
			L["pintu"] = maxf(0.0, L["pintu"] - delta)
		else:
			J["t"] = minf(1.0, J["t"] + delta / 8.0)
			L["y"] = lerpf(J["y0"], J["y1"], smoothstep(0.0, 1.0, J["t"]))
			if J["ikut"] and disini:
				y = L["y"]
				lvi = J["ke"] if J["t"] > 0.5 else J["dari"]
			if J["t"] >= 1.0:
				L["lvi"] = J["ke"]
				L["y"] = H.d["lv"][L["lvi"]]["y"]
				if J["ikut"] and disini:
					y = L["y"]
					lvi = L["lvi"]
				L["jalan"] = {}
				L["tahan"] = 4.0
	else:
		var mau: bool = disini and lvi == L["lvi"] and (_di_lift(p) or (p.x > -7.4 and p.x < -5.0 and p.y > 2.8 and p.y < 5.0))
		if L["tahan"] > 0.0:
			L["tahan"] -= delta
			mau = true
		L["pintu"] = move_toward(L["pintu"], 1.0 if mau else 0.0, delta)
	var asal: float = H.simpul["kabin"][0][1].origin.y
	_geser(H, "kabin", Vector3(0, L["y"] - asal, 0))
	for i in range(H.d["liftDoor"].size()):
		var cd: Dictionary = H.d["liftDoor"][i]
		var k2: float = L["pintu"] if cd["car"] or (int(cd.get("lvi", -1)) == L["lvi"] and (L["jalan"].is_empty() or L["jalan"]["t"] == 0.0)) else 0.0
		_geser(H, "lift%d" % i, Vector3(0, L["y"] - asal if cd["car"] else 0.0, 0.53 * smoothstep(0.0, 1.0, k2) * cd["dr"]))


# ---------- layar TV dan layar tidur ----------
func _buat_layar() -> void:
	_vp = SubViewport.new()
	_vp.size = Vector2i(1280, 720)
	_vp.size_2d_override = Vector2i(768, 432)
	_vp.size_2d_override_stretch = true
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	_vp.disable_3d = true
	add_child(_vp)
	_vp_tv = Control.new()
	_vp_tv.size = Vector2(768, 432)
	_vp_tv.set_meta("saluran", 0)
	_vp_tv.draw.connect(_gambar_tv)
	_vp.add_child(_vp_tv)
	add_child(youtube)
	youtube.pasang(_vp_tv)
	_vp_luar = SubViewport.new()                              # kamera di luar lambung: hanya langit, Saturnus, dan bintang
	_vp_luar.size = Vector2i(512, 288)
	_vp_luar.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_vp_luar)
	var c := Camera3D.new()
	c.name = "KameraLuar"
	c.cull_mask = 0
	c.fov = 32.0
	_vp_luar.add_child(c)
	var lapis := CanvasLayer.new()
	lapis.layer = 50
	add_child(lapis)
	_layar_tidur = ColorRect.new()
	_layar_tidur.color = Color(0, 0, 0, 0)
	_layar_tidur.set_anchors_preset(Control.PRESET_FULL_RECT)
	_layar_tidur.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layar_tidur.visible = false
	lapis.add_child(_layar_tidur)


## Kamera luar diam terhadap bintang dan selalu menghadap Saturnus (kebalikan putaran di langit.gdshader).
func _arahkan_kamera_luar(sudut: float) -> void:
	var c: Camera3D = _vp_luar.get_node("KameraLuar")
	var a := Vector3(-cos(sudut), sin(sudut), 0.12).normalized()
	c.look_at_from_position(Vector3.ZERO, a, Vector3(0, 0, 1))


func _gambar_tv() -> void:
	var c := _vp_tv
	var f := ThemeDB.fallback_font
	var W := 768.0
	match int(c.get_meta("saluran")):
		1:
			c.draw_rect(Rect2(0, 0, W, 432), Color("0d1b2a"))
			c.draw_rect(Rect2(0, 0, W, 60), Color("c8102e"))
			c.draw_string(f, Vector2(24, 43), "Station News", HORIZONTAL_ALIGNMENT_LEFT, -1, 36)
			var j := fposmod(GameState.station_hours, 24.0)
			c.draw_string(f, Vector2(W - 134, 43), "%02d.%02d" % [int(j), int(fposmod(j, 1.0) * 60.0)], HORIZONTAL_ALIGNMENT_RIGHT, 110, 36)
			var cuaca := "Clear"
			var aw := get_tree().get_first_node_in_group("awan")
			if aw:
				cuaca = Bahasa.dunia(aw.teks())
			var isi := ["Weather: " + cuaca, "City buses and the ring train run on schedule", "The co-op opens for harvest sales at 6:00"]
			for i in range(3):
				c.draw_circle(Vector2(34, 116 + i * 56), 5, Color("f2c14e"))
				c.draw_string(f, Vector2(54, 126 + i * 56), isi[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color("d7e3ee"))
			c.draw_rect(Rect2(0, 354, W, 78), Color("13263a"))
			var berita := "Corn harvest in the farm districts is on schedule   +   Weekend crowds at the Coriolis Fountain   +   Station baseball team trains at the city field   +   "
			var lb := f.get_string_size(berita, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
			var o := fposmod(_t * 120.0, lb)
			for i in range(3):
				c.draw_string(f, Vector2(24 - o + i * lb, 404), berita, HORIZONTAL_ALIGNMENT_LEFT, -1, 34)
			c.draw_rect(Rect2(0, 354, 18, 78), Color("f2c14e"))
		2:
			c.draw_texture_rect(_vp_luar.get_texture(), Rect2(0, 0, W, 432), false)
			c.draw_string(f, Vector2(24, 40), "OUTSIDE CAMERA   LIVE", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(1, 1, 1, 0.8))
			c.draw_circle(Vector2(W - 36, 32), 8, Color(0.9, 0.1, 0.1, 0.5 + 0.5 * sin(_t * 4.0)))
		3:
			c.draw_rect(Rect2(0, 0, W, 432), Color("120d1c"))
			c.draw_string(f, Vector2(24, 54), Nama.t("Radio Copper"), HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Color("e8dcff"))
			c.draw_string(f, Vector2(24, 96), "Station theme music", HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color("a99cc4"))
			for i in range(24):
				var v := 0.25 + 0.75 * absf(sin(_t * (1.3 + i * 0.37) + i * 1.7) * sin(_t * 0.7 + i))
				c.draw_rect(Rect2(30 + i * 30, 390 - v * 240, 21, v * 240), Color.from_hsv((260 + i * 4) / 360.0, 0.6, 0.75 + v * 0.25))
		4:                                                     # layar tunggu; videonya sendiri digambar pemutar di atasnya
			c.draw_rect(Rect2(0, 0, W, 432), Color("0b0b0d"))
			c.draw_rect(Rect2(324, 156, 120, 84), Color("e8463c"))
			c.draw_colored_polygon(PackedVector2Array([Vector2(369, 177), Vector2(408, 198), Vector2(369, 219)]), Color.WHITE)
			c.draw_string(f, Vector2(0, 300), "Paste a YouTube link" if youtube.video == "" else "Loading video" if youtube.nyala() else "Video opened in the PC browser", HORIZONTAL_ALIGNMENT_CENTER, W, 30, Color("c9ccd2"))
		_:
			c.draw_rect(Rect2(0, 0, W, 432), Color("050607"))


# ---------- simpan ----------
func data_simpan() -> Dictionary:
	var d := {}
	for H in daftar:
		d[H.id] = {"lampu": H.lampu, "tirai": H.tirai_buka, "makanan": H.makanan}
	if kini and tidur < 0.0 and kini.lift["jalan"].is_empty():
		var p := lokal(kini, y)
		d["di"] = {"id": kini.id, "lvi": lvi, "x": p.x, "z": p.y}
	return d


func pulihkan(d: Dictionary) -> void:
	for H in daftar:
		if d.has(H.id):
			H.lampu = d[H.id]["lampu"]
			H.tirai_buka = d[H.id]["tirai"]
			H.makanan = d[H.id]["makanan"]
			_tampil(H, "makanan", H.makanan != "")
	if d.has("di"):
		for H in daftar:
			if H.id == d["di"]["id"]:
				masuk_ke(H, int(d["di"]["lvi"]), d["di"]["x"], d["di"]["z"])


## Taruh pemain langsung di dalam rumah (simpanan, uji, foto).
func masuk_ke(H: Rumah, l: int, x: float, z: float) -> void:
	kini = H
	lvi = l
	y = H.d["lv"][l]["y"]
	pose = {}
	var p := dorong(Vector2(x, z), RADIUS, dinding(H, l))
	_taruh(H, y, p.x, p.y)
	pemain.velocity = Vector3.ZERO
	pemain.berpijak = true
	if H.id == "apt" and l > 0:
		H.lift = {"lvi": l, "y": y, "pintu": 0.0, "jalan": {}, "tahan": 0.0}


## Buang geometri rumah versi web dari peta; gantinya model di atas.
func buang(m: ArrayMesh) -> ArrayMesh:
	var kotak: Array = []
	for d in JSON.parse_string(FileAccess.get_file_as_string("res://data/rumah_pemain.json"))["rumah"]:
		kotak.append([Stasiun.di(d["s"], d["za"]).affine_inverse(), AABB(Vector3(-10.4, -0.05, -7.75), Vector3(22.8, 28.6, 14.7)) if d["id"] == "apt" else AABB(Vector3(-8.1, -0.05, -6.8), Vector3(21.9, 6.6, 16.5))])
	var bb := m.get_aabb()
	var kena := false
	for q in kotak:
		kena = kena or bb.intersects(q[0].affine_inverse() * q[1])
	if not kena:
		return m
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var baru := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var t := (v[ix[i]] + v[ix[i + 1]] + v[ix[i + 2]]) / 3.0
		var di := false
		for q in kotak:
			di = di or q[1].has_point(q[0] * t)
		if not di:
			baru.append_array([ix[i], ix[i + 1], ix[i + 2]])
	if baru.size() == ix.size():
		return m
	a[Mesh.ARRAY_INDEX] = baru
	var b := ArrayMesh.new()
	if baru.size():
		b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		b.surface_set_material(0, m.surface_get_material(0))
	return b
