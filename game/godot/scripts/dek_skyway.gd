class_name DekSkyway
extends Node3D
## Ruang di bawah Skyway yang bisa dijelajahi: di dinding lubang Skyway, za 1.372 sampai 1.444 m, gambar ruang dek diganti aula sungguhan setinggi 15,7 m.
## Sisi kiri: rekreasi, hunian, penelitian (tiga dek). Sisi kanan: terminal kapal, lewat jembatan di atas ruang hampa. Semuanya dicapai dengan lift kaca dari tepi Skyway.
## Modelnya assets/kota/Dek.bin (game/blender/scripts/skyway/dek.py). Kerangka dek: x sepanjang dinding, y ke atas, -z masuk ke dalam dek, titik nol di kaki kaca.

signal pesan(teks: String)
signal teropong
signal feri                                                   # gerbang kapal: minta main.gd menerbangkan pemain ke dermaga

const F := "res://assets/kota/"
const ZA := 1408.0
const PANJANG := 72.0
const SK := Stasiun.KEL * 0.5
const MZ := 7.6
const JARI := 0.26
const AS := 18.6                                              # jarak poros lift dari sumbu Skyway
const DEK := [
	{"nama": "Drift Deck", "guna": "recreation", "sisi": -1, "d": 22.66, "ruas": ["panjat", "gim", "taman", "tangga1", "kafe", "kolam", "kolam", "taman"]},
	{"nama": "Hull Row", "guna": "homes", "sisi": -1, "d": 40.32, "ruas": ["rumah_b", "rumah_a", "teras", "tangga2", "rumah_a", "rumah_b", "taman", "rumah_a"]},
	{"nama": "Deep Window Labs", "guna": "research", "sisi": -1, "d": 57.98, "ruas": ["hidro", "arsip", "hidro", "tangga3", "lab", "teropong", "taman", "arsip"]},
	{"nama": "Ring Port", "guna": "spaceships", "sisi": 1, "d": 57.98, "ruas": ["kargo", "gerbang2", "tunggu", "tangga4", "loket", "tunggu", "gerbang1", "kargo"]}]
const X_LIFT := -4.5                                          # pintu lift di kerangka dek kiri; jembatan bintang 9 m di sebelahnya
const X_BINTANG := 4.5

var peta: Peta
var pemain: CharacterBody3D
var kini: Dictionary = {}                                     # {"dek": nomor atau -1 (lift, jembatan, anjungan)} selama pemain berada di dalam
var jam := 12.0
var tamu: Array = []
var _isi := {}
var _petak := {}
var _data: PackedByteArray
var _tugas := -1
var _antre: Array = []
var _siap := false
var _T: Array = []                                            # kerangka tiap dek
var _simpul: Array = []
var _L := Transform3D.IDENTITY                                # kerangka lift di permukaan; -z ke arah dek kiri
var _pusat: Array = []                                        # jarak pusat lift dari kaca tiap dek kiri
var _henti: Array = []                                        # tinggi lantai kabin di tiap perhentian (kerangka lift)
var _kabin: Node3D
var _dunia: Node3D
var _di := 0
var _naik: Dictionary = {}
var _halang: Array = []                                       # dek -> [lantai, x0, x1, z0, z1]
var _tetap: Array = []                                        # dek -> orang yang diam di tempat
var _bahan: Array = []
var _t_orang := 0.0
var _w := 0.0
var _kolam: Array = []                                        # rentang x kolam di dek pertama


## Setengah sudut dinding lubang Skyway pada kedalaman d, sama dengan peta.gd _buat_kaca.
static func sudut(d: float) -> float:
	return lerpf(15.0 / 1000.0, 44.0 / 1080.0, d / 80.0)


static func kerangka(i: int) -> Transform3D:
	var q: Dictionary = DEK[i]
	var s0: float = SK + q["sisi"] * sudut(q["d"]) * Stasiun.R
	var b := Stasiun.basis(s0 + q["sisi"] * 5.5 / (Stasiun.R + q["d"]) * Stasiun.R)
	var z: Vector3 = b.x * -q["sisi"]
	return Transform3D(Basis(b.y.cross(z), b.y, z), Stasiun.pos(s0, ZA, -q["d"]))


## Di bawah Skyway: tidak ada hujan, angin, atau burung, dan gemanya gema aula.
static func dalam(k: Vector3) -> bool:
	return k.z < -3.0 and k.z > -75.0 and absf(k.y - ZA) < 60.0 and absf(Stasiun.bungkus(k.x - SK)) < 420.0


func pasang(p: Peta, pl: CharacterBody3D) -> void:
	peta = p
	pemain = pl
	for i in range(DEK.size()):
		_T.append(kerangka(i))
	var zl: float = (_T[0] * Vector3(X_LIFT, 0, 0)).z + 4000.0
	var b := Stasiun.basis(SK - AS)
	var t := Basis(b.y.cross(b.x), b.y, b.x)
	_L = Transform3D(t, Stasiun.pos(SK - AS, zl, p.tinggi(SK - AS, zl)) + b.x * 1.5)
	_henti = [0.10]
	for i in range(3):
		var c: Vector3 = _T[i].affine_inverse() * (_L * Vector3(0, -DEK[i]["d"], -1.5))
		_pusat.append(c.z)
		_henti.append((_L.affine_inverse() * (_T[i] * Vector3(X_LIFT, 0.0, c.z - 1.45))).y)
	_badan()
	_tugas = WorkerThreadPool.add_task(_muat)


func _exit_tree() -> void:
	if _tugas >= 0:
		WorkerThreadPool.wait_for_task_completion(_tugas)


## Dinding kaca anjungan di permukaan: pemain yang berjalan di luar tertahan, kecuali di pintunya.
func _badan() -> void:
	var b := StaticBody3D.new()
	b.collision_layer = Peta.LAPIS
	for i in range(16):
		var a := (i + 0.5) * TAU / 16.0
		if cos(a) > 0.0 and absf(sin(a)) * 1.95 < 0.9:
			continue
		var s := CollisionShape3D.new()
		var k := BoxShape3D.new()
		k.size = Vector3(0.80, 3.0, 0.12)
		s.shape = k
		s.transform = Transform3D(Basis(Vector3.UP, -a), Vector3(1.95 * sin(a), 1.5, -1.5 - 1.95 * cos(a)))
		b.add_child(s)
	add_child(b)
	b.global_transform = _L


# ---------- model ----------
func _muat() -> void:
	var b := FileAccess.get_file_as_bytes(F + "Dek.bin")
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(F + "Dek.json"))
	_data = b.decompress(int(j["besar"]), FileAccess.COMPRESSION_GZIP)
	for p in j["petak"]:
		_isi[p["nama"]] = p


func petak(nama: String) -> Dictionary:
	if not _petak.has(nama):
		var h: Dictionary = _isi[nama]
		var o := int(h["o"])
		var n := int(h["v"])
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = _data.slice(o, o + n * 12).to_vector3_array(); o += n * 12
		a[Mesh.ARRAY_TEX_UV] = _data.slice(o, o + n * 8).to_vector2_array(); o += n * 8
		a[Mesh.ARRAY_CUSTOM0] = _data.slice(o, o + n * 4); o += n * 4
		a[Mesh.ARRAY_CUSTOM1] = _data.slice(o, o + n * 4); o += n * 4
		var kc := int(h["kaca"])
		var hasil := {"mesh": null, "kaca": null}
		for q in [["mesh", 0, kc], ["kaca", kc, int(h["i"])]]:
			if q[2] > q[1]:
				a[Mesh.ARRAY_INDEX] = _data.slice(o + q[1] * 4, o + q[2] * 4).to_int32_array()
				var m := ArrayMesh.new()
				m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
				m.resource_name = nama
				hasil[q[0]] = m
		_petak[nama] = hasil
	return _petak[nama]


func _buat_bahan() -> void:
	for dek in [true, false]:
		for sh in ["gedung_isi", "gedung_sekat"]:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/%s.gdshader" % sh)
			m.set_shader_parameter("lembar", load(F + "T_Dek.webp"))
			m.set_shader_parameter("tinggi", 15.66)
			m.set_shader_parameter("ukuran", Vector4(PANJANG * 0.5, 11.0, 0, 0) if dek else Vector4(1000, 1000, 0, 0))
			m.set_shader_parameter("terbuka", Vector4(0.25, 0, 0, 0) if dek else Vector4.ZERO)
			m.set_shader_parameter("jendela", Vector4(0.2, 15.0, 0, 0))
			m.set_shader_parameter("warna_lampu", Vector3(1.0, 0.89, 0.72))
			m.set_shader_parameter("lampu", Vector2(1.07, 0.10))
			_bahan.append(m)


## Benda bernama itu di beberapa tempat sekaligus; skala = ukuran ruas dibagi 6 m, dipakai shader untuk pantulan lampu plafon.
func _taruh(induk: Node3D, nama: String, tempat: Array, dek := false) -> void:
	var p := petak(nama)
	for i in range(2):
		if p[["mesh", "kaca"][i]] == null:
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = p[["mesh", "kaca"][i]]
		mm.instance_count = tempat.size()
		for j in range(tempat.size()):
			var t: Transform3D = tempat[j]
			mm.set_instance_transform(j, t)
			mm.set_instance_custom_data(j, Color(1.5, 11.0 / 6.0, t.origin.x, 0.0) if dek else Color(1, 1, 0, 0))
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = _bahan[i if dek else i + 2]
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.name = nama + ["", "_kaca"][i]
		induk.add_child(n)


## Dipasang sebagian tiap bingkai supaya tidak tersendat.
func _susun() -> bool:
	if _antre.is_empty() and _simpul.is_empty():
		if _bahan.is_empty():
			_buat_bahan()
		_dunia = Node3D.new()
		_dunia.name = "Luar"
		add_child(_dunia)
		_simpul = [null, null, null, null]
		for i in range(4):
			var n := Node3D.new()
			n.name = String(DEK[i]["nama"]).replace(" ", "")
			add_child(n)
			n.transform = _T[i]
			_simpul[i] = n
			var kel := {}
			for j in range(8):
				var r: String = DEK[i]["ruas"][j]
				if not kel.has(r):
					kel[r] = []
				kel[r].append(Transform3D(Basis.IDENTITY, Vector3((j - 3.5) * 9.0, 0, 0)))
			for r in kel:
				_antre.append([n, r, kel[r], true])
			_antre.append([n, "ujung", [Transform3D(Basis.IDENTITY, Vector3(-36.0, 0, 0)), Transform3D(Basis.IDENTITY, Vector3(36.0, 0, 0))], true])
		_antre.append_array(_susun_luar())
		for n in _simpul + [_dunia]:                            # baru tampil setelah semuanya terpasang
			n.visible = false
		_denah()
		return false
	if not _antre.is_empty():
		var q: Array = _antre.pop_front()
		if q[1] == "kabin":
			_kabin = Node3D.new()
			_kabin.name = "Kabin"
			add_child(_kabin)
			_kabin.visible = false
			_letak_kabin(_henti[_di])
			_taruh(_kabin, "kabin", q[2])
		else:
			_taruh(q[0], q[1], q[2], q[3])
		return _antre.is_empty()
	return true


## Satu benda dari Dek.bin sebagai simpul lepas, untuk ruangan di tempat lain.
func benda(nama: String) -> Node3D:
	if _tugas >= 0:
		WorkerThreadPool.wait_for_task_completion(_tugas)
		_tugas = -1
	if _bahan.is_empty():
		_buat_bahan()
	var n := Node3D.new()
	_taruh(n, nama, [Transform3D.IDENTITY])
	return n


func _letak_kabin(y: float) -> void:
	_kabin.transform = _L * Transform3D(Basis.IDENTITY, Vector3(0, y, 0))


func _susun_luar() -> Array:
	var h := []
	h.append([_dunia, "kios", [_L], false])
	h.append([_dunia, "sumur", [_L * Transform3D(Basis.IDENTITY, Vector3(0, -3.5, 0)), _L * Transform3D(Basis.IDENTITY, Vector3(0, -7.0, 0))], false])
	var p := []
	for i in range(18):
		p.append(_L * Transform3D(Basis.IDENTITY, Vector3(0, -10.0 - i * 3.0, 0)))
	h.append([_dunia, "poros", p, false])
	h.append([null, "kabin", [Transform3D.IDENTITY], false])
	var jb := []
	for i in range(3):                                        # dari pintu lift ke pintu dek
		var pj: float = _pusat[i] - 1.45 - 1.2
		var n := maxi(1, roundi(pj / 4.5))
		for j in range(n):
			jb.append(_T[i] * Transform3D(Basis.from_scale(Vector3(1, 1, pj / n / 4.5)), Vector3(X_LIFT, 0, 1.2 + pj * (j + 1.0) / n)))
	# jembatan bintang: ruasnya mengikuti lengkung silinder, jadi selalu terasa datar
	var b := _bintang()
	var n := roundi((b[1] - b[0]) * (1.0 + b[3] / Stasiun.R) / 4.5)
	for j in range(n):
		var s0 := lerpf(b[0], b[1], float(j) / n)
		var s1 := lerpf(b[0], b[1], float(j + 1) / n)
		var a := Stasiun.pos(s0, b[2], -b[3])
		var c := Stasiun.pos(s1, b[2], -b[3])
		var z := (a - c).normalized()
		var y := Stasiun.atas((a + c) * 0.5)
		jb.append(Transform3D(Basis(y.cross(z), y, z * (a - c).length() / 4.5), a))
	h.append([_dunia, "jembatan", jb, false])
	h.append([_dunia, "tabung", [_T[3] * Transform3D(Basis.IDENTITY, Vector3(-22.5, 0, 0)), _T[3] * Transform3D(Basis.IDENTITY, Vector3(22.5, 0, 0))], false])
	return h


## [s awal, s akhir, za, kedalaman] jembatan dari laboratorium ke terminal.
func _bintang() -> Array:
	var a := Stasiun.koord(_T[2] * Vector3(X_BINTANG, 0, 1.2))
	var b := Stasiun.koord(_T[3] * Vector3(-X_BINTANG, 0, 1.2))
	return [a.x, b.x, a.y, -a.z]


func _denah() -> void:
	for i in range(4):
		var h := []
		var o := []
		for j in range(8):
			var c := (j - 3.5) * 9.0
			var r: String = DEK[i]["ruas"][j]
			for q in _isi[r]["halang"]:
				h.append([int(q[0]), c + q[1], c + q[2], float(q[3]), float(q[4])])
			for q in _isi[r]["orang"]:
				o.append([q[0], c + q[1], float(q[2]), float(q[3]), (MZ if q[4] > 0.5 else 0.0) + q[5], r, o.size() + i * 211])
			if r == "kolam":
				_kolam.append(c)
		_halang.append(h)
		_tetap.append(o.filter(func(q: Array) -> bool: return q[0] != "berdiri" or _lega(i, 1 if q[4] > 3.0 else 0, q[1], q[2])))


# ---------- lantai yang bisa dipijak ----------
## Posisi berdiri terdekat dengan p (dunia) yang selisih tingginya kecil, atau null bila tertahan. -1 = lift, jembatan, anjungan.
func pijak(p: Vector3) -> Array:
	var t := _L.affine_inverse() * p
	var kb: float = _naik["y"] if not _naik.is_empty() else _henti[_di]
	# kabin dan anjungan di permukaan
	var r := Vector2(t.x, t.z + 1.5)
	if absf(t.y - kb) < 0.6 and (r.length() < 1.06 or (_naik.is_empty() and absf(t.x) < 0.52 and r.y < 0.0 and r.y > -1.75)):
		return [_L * Vector3(t.x, kb, t.z), -1]
	if absf(t.y) < 0.6 and absf(t.x) < 0.66 and r.y < -1.3 and r.y > -3.6:
		return [_L * Vector3(t.x, 0.10 if r.y > -2.3 else lerpf(0.10, 0.0, clampf((-r.y - 2.3) / 0.35, 0.0, 1.0)), t.z), -1]
	var b := _bintang()
	var k := Stasiun.koord(p)
	if absf(k.y - b[2]) < 1.12 and k.x > b[0] - 0.05 and k.x < b[1] + 0.05 and absf(k.z + b[3]) < 0.6:
		return [Stasiun.pos(k.x, k.y, -b[3]), -1]
	for i in range(4):
		var q: Vector3 = _T[i].affine_inverse() * p
		if absf(q.x) > 36.0 or q.z < -11.0 or q.y < -1.6 or q.y > 9.0:
			continue
		var y := _tinggi(i, q.x, -q.z, q.y)
		if y > -90.0:
			return [_T[i] * Vector3(q.x, y, q.z), i]
	return []


## Tinggi lantai dek i di (x, z ke dalam) yang terjangkau dari tinggi y; -99 = tidak ada.
func _tinggi(i: int, x: float, z: float, y: float) -> float:
	var h := -99.0
	var j := clampi(int((x + 36.0) / 9.0), 0, 7)
	var c := (j - 3.5) * 9.0
	var r: String = DEK[i]["ruas"][j]
	var u := x - c
	if r.begins_with("tangga"):
		var calon := []
		if z > 3.38 and z < 4.22 and u > -3.6 and u <= 2.74:
			calon.append(clampf((u + 3.335) * 0.6397, 0.0, 3.8))
		if u > 2.74 and u < 3.9 and z > 3.38 and z < 5.62:
			calon.append(3.8)
		if z > 4.78 and z < 5.62 and u <= 2.74 and u > -3.2:
			calon.append(3.8 + minf((2.875 - u) * 0.6397, 3.8))
		if u <= -3.2 and u > -4.1 and z > 4.78 and z < 6.55:
			calon.append(MZ)
		for a in calon:
			if absf(a - y) < 0.5 and a > h:
				h = a
		if h > 0.25:
			return h
	# pintu dek ke lift dan jembatan
	var pintu: float = X_LIFT if r.begins_with("tangga") else (X_BINTANG if r == "lab" else 1e9)
	if absf(y) < 0.5 and absf(x - pintu) < 1.14 and z < 0.75:
		var luar: float = 1.25 if i == 3 or pintu == X_BINTANG else _pusat[i] - 1.40
		if z > -luar:
			return 0.0
	if r == "kolam" and kini.get("renang", false) and y < 0.3:
		for a in _kolam:
			if absf(x - a) < 4.55 and z > 3.8 and z < 8.8:
				return -0.94
		return -99.0
	if absf(y) < 0.5 and z > 0.60 and z < 10.64 and absf(x) < 35.6 and _lega(i, 0, x, z):
		return maxf(h, 0.0)
	if absf(y - MZ) < 0.5 and r != "panjat" and z > 6.4 and z < 10.64 and absf(x) < 35.6 and _lega(i, 1, x, z):
		return MZ
	return h


func _lega(i: int, lantai: int, x: float, z: float) -> bool:
	for b in _halang[i]:
		if b[0] == lantai and x > b[1] - JARI and x < b[2] + JARI and z > b[3] - JARI and z < b[4] + JARI:
			if Vector2(maxf(maxf(b[1] - x, x - b[2]), 0.0), maxf(maxf(b[3] - z, z - b[4]), 0.0)).length() < JARI:
				return false
	return true


func langkah(delta: float, gerak: Vector3) -> bool:
	if not _siap:
		return false
	var pos := pemain.global_position
	if kini.is_empty():                                       # masuk lewat pintu anjungan
		if not pemain.berpijak or gerak.length() < 0.3 or _di != 0 or not _naik.is_empty():
			return false
		var t := _L.affine_inverse() * (pos + gerak * delta)
		if absf(t.y) > 1.0 or absf(t.x) > 0.95 or t.z + 1.5 > -1.3 or t.z + 1.5 < -3.0 or gerak.normalized().dot(_L.basis.z) < 0.3:
			return false
		kini = {"dek": -1}
		t.x = clampf(t.x, -0.64, 0.64)
		pos = _L * t - gerak * delta
	if not _naik.is_empty():
		return true
	# selip sepanjang dinding: coba gerak penuh, lalu arah dinding dan arah tegak lurusnya
	var z := Vector3(0, 0, 1)
	var x := gerak - z * gerak.dot(z)
	var hasil := []
	for g in [gerak, x, z * gerak.dot(z)]:
		hasil = pijak(pos + g * delta)
		if not hasil.is_empty():
			break
	pemain.velocity = gerak
	pemain.berpijak = true
	if hasil.is_empty():
		pemain.velocity = Vector3.ZERO
		if pijak(pos).is_empty():                             # tersangkut (misalnya dipindah ke tengah perabot): biarkan melangkah ke lorong
			kini["macet"] = float(kini.get("macet", 0.0)) + delta
			if kini["macet"] > 1.5:
				_ke_lorong()
		return true
	kini["macet"] = 0.0
	kini["dek"] = hasil[1]
	var p: Vector3 = hasil[0]
	var naik := (p - pos).dot(Stasiun.atas(p))               # anak tangga dinaiki mulus
	pemain.global_position = p - Stasiun.atas(p) * (naik - clampf(naik, -5.0 * delta, 5.0 * delta)) if absf(naik) < 0.45 else p
	if hasil[1] == -1 and (_L.affine_inverse() * p).z + 1.5 < -2.95 and (_L.affine_inverse() * p).y > -1.0:
		keluar()
	return true


func _ke_lorong() -> void:
	var i: int = maxi(0, int(kini["dek"]))
	var q: Vector3 = _T[i].affine_inverse() * pemain.global_position
	pemain.global_position = _T[i] * Vector3(clampf(q.x, -35.0, 35.0), 0.0, -1.7)
	kini["renang"] = false


func keluar() -> void:
	kini = {}
	if not _naik.is_empty():
		_naik = {}
		_letak_kabin(_henti[_di])


## Letakkan pemain di dek i, titik (x, z ke dalam), lantai 0 atau 1 (uji, foto, dan simpanan).
func taruh(i: int, x: float, z: float, lantai := 0) -> void:
	siapkan()
	kini = {"dek": i}
	pemain.global_position = _T[i] * Vector3(x, MZ * lantai, -z)
	pemain.velocity = Vector3.ZERO
	pemain.berpijak = true
	pemain._tegakkan()
	_t_orang = 0.0


func siapkan() -> void:
	if _tugas >= 0:
		WorkerThreadPool.wait_for_task_completion(_tugas)
		_tugas = -1
	while not _siap:
		_siap = _susun()
	_sandar()
	_tampil(true)


# ---------- tombol E ----------
func _dekat() -> Dictionary:
	if kini.is_empty() or not _siap or not _naik.is_empty():
		return {}
	var p := pemain.global_position
	var t := _L.affine_inverse() * p
	if Vector2(t.x, t.z + 1.5).length() < 1.3 and absf(t.y - _henti[_di]) < 0.6:
		return {"a": "lift", "ke": (_di + 1) % 4}
	for i in range(4):                                        # kabin sedang di lantai lain
		if i != _di and absf(t.y - _henti[i]) < 0.8 and absf(t.x) < 1.4 and t.z + 1.5 < 0.0 and t.z + 1.5 > -3.4:
			return {"a": "panggil", "ke": i}
	var d: int = kini["dek"]
	if d < 0:
		return {}
	var q: Vector3 = _T[d].affine_inverse() * p
	var z := -q.z
	if kini.get("renang", false):
		if z < 4.4 or z > 8.2:
			return {"a": "naik_kolam"}
		return {}
	if d == 0:
		for c in _kolam:
			if absf(q.x - c) < 4.5 and (absf(z - 2.7) < 0.55) and absf(q.y) < 0.5:
				return {"a": "renang"}
	if d == 2:
		var c := (DEK[2]["ruas"].find("teropong") - 3.5) * 9.0
		if absf(q.x - c) < 1.3 and z > 7.0 and z < 8.9 and absf(q.y) < 0.5:
			return {"a": "teropong"}
	if d == 3:
		for c in [-22.5, 22.5]:
			if absf(q.x - c) < 1.6 and z < 2.6 and absf(q.y) < 0.5:
				return {"a": "feri"}
	return {}


func aksi() -> Array:
	var a := _dekat()
	match a.get("a", ""):
		"lift":
			return ["lift_dek", Bahasa.t("Lift ke permukaan, tepi Skyway") if a["ke"] == 0 else Bahasa.t("Lift turun ke dek %d, %s") % [a["ke"], DEK[a["ke"] - 1]["nama"]]]
		"panggil":
			return ["lift_dek", Bahasa.t("Panggil lift")]
		"renang":
			return ["renang", Bahasa.t("Masuk kolam")]
		"naik_kolam":
			return ["renang", Bahasa.t("Naik dari kolam")]
		"teropong":
			return ["teropong", Bahasa.t("Lihat lewat teropong")]
		"feri":
			return ["feri", Bahasa.t("Naik feri ke dermaga kapal")]
	return []


func lakukan() -> bool:
	var a := _dekat()
	match a.get("a", ""):
		"lift", "panggil":
			_naik = {"dari": _henti[_di], "ke": _henti[a["ke"]], "no": a["ke"], "t": 0.0, "y": _henti[_di], "ikut": a["a"] == "lift"}
			if _naik["ikut"]:
				_naik["p"] = _kabin.transform.affine_inverse() * pemain.global_position
				var v := Vector2(_naik["p"].x, _naik["p"].z + 1.5).limit_length(1.0)
				_naik["p"] = Vector3(v.x, 0.0, v.y - 1.5)
			pemain.velocity = Vector3.ZERO
		"renang":
			kini["renang"] = true
			_geser(4.0, -0.94)
		"naik_kolam":
			kini["renang"] = false
			_geser(2.62, 0.0)
		"teropong":
			teropong.emit()
		"feri":
			keluar()
			feri.emit()
		_:
			return false
	return true


func _geser(z: float, y: float) -> void:
	var t: Transform3D = _T[kini["dek"]]
	var q := t.affine_inverse() * pemain.global_position
	pemain.global_position = t * Vector3(q.x, y, -z)


# ---------- tiap bingkai ----------
func _tampil(v: bool) -> void:
	if _dunia == null or _dunia.visible == v and _simpul[0].visible == v:
		return
	for n in _simpul + [_dunia, _kabin]:
		if n:
			n.visible = v
	for m in kapal:
		m.visible = v
	if peta.bahan_lubang:
		peta.bahan_lubang.set_shader_parameter("ruang", Vector2(ZA - 4000.0 - PANJANG * 0.5, ZA - 4000.0 + PANJANG * 0.5) if v and _siap else Vector2.ZERO)


var kapal: Array = []                                         # kapal yang bersandar di gerbang
var buat_kapal: Callable                                      # (id) -> Node3D, diberi main.gd


## Kapal bersandar membelakangi gerbang: KS-07S di gerbang 1, PR-11 di gerbang 2.
func _sandar() -> void:
	if not buat_kapal.is_valid() or not kapal.is_empty():
		return
	for q in [["ks07", 22.5, 12.2, 1.0], ["pr11", -22.5, 16.4, 1.0]]:
		var n: Node3D = buat_kapal.call(q[0])
		add_child(n)
		n.transform = _T[3] * Transform3D(Basis(Vector3.UP, PI), Vector3(q[1], q[3], q[2]))
		for g in n.find_children("*", "GeometryInstance3D", true, false):
			g.layers = 1
		kapal.append(n)


func perbarui(dt: float) -> void:
	_w += dt
	var k := Stasiun.koord(pemain.camera.global_position if pemain.camera.current else get_viewport().get_camera_3d().global_position)
	var ds := absf(Stasiun.bungkus(k.x - SK))
	var dz := absf(k.y - ZA)
	if not _siap:
		if ds > 420.0 or dz > 460.0 or k.z > 300.0:
			return
		if _tugas >= 0:
			if not WorkerThreadPool.is_task_completed(_tugas):
				return
			WorkerThreadPool.wait_for_task_completion(_tugas)
			_tugas = -1
		_siap = _susun()
		if _siap:
			_sandar()
			_tampil(true)
		return
	# dari permukaan aula hanya terlihat lewat kaca Skyway; dari bawah dari mana saja di dalam lubang
	_tampil(not kini.is_empty() or (dz < 260.0 and (ds < 34.0 + maxf(k.z, 0.0) * 0.5 if k.z > -2.0 else ds < 80.0) and k.z < 160.0))
	if not kini.is_empty() and _naik.is_empty():              # dipindah ke tempat lain (peta, tur, kendaraan)
		var q := _L.affine_inverse() * pemain.global_position
		if pemain.kendaraan or absf(q.x) > 60.0 or absf(q.z) > 90.0 or q.y > 3.0:
			keluar()
	if not _naik.is_empty():
		_jalankan_lift(dt)


func _jalankan_lift(dt: float) -> void:
	var a: float = _naik["dari"]
	var b: float = _naik["ke"]
	var lama := 2.2 + absf(b - a) / 6.5
	_naik["t"] += dt
	var u := clampf(_naik["t"] / lama, 0.0, 1.0)
	_naik["y"] = lerpf(a, b, u * u * u * (u * (u * 6.0 - 15.0) + 10.0))
	_letak_kabin(_naik["y"])
	if _naik["ikut"]:
		pemain.global_position = _kabin.transform * (_naik["p"] as Vector3)
		pemain._gp_kini = pemain.global_position
		pemain._gp_lalu = pemain.global_position
		pemain._tegakkan()
	if u >= 1.0:
		var ikut: bool = _naik["ikut"]
		_di = _naik["no"]
		_naik = {}
		_t_orang = 0.0
		if ikut:
			pesan.emit(Bahasa.t("Tepi Skyway") if _di == 0 else Bahasa.t("Dek %d: %s") % [_di, DEK[_di - 1]["nama"]])


# ---------- orang ----------
static func ramai(i: int, h: float) -> float:
	var siang := smoothstep(6.0, 8.5, h) * (1.0 - smoothstep(21.0, 23.5, h))
	var kerja := smoothstep(7.5, 9.0, h) * (1.0 - smoothstep(17.5, 19.5, h))
	return [0.10 + 0.45 * siang, 0.10 + 0.35 * siang * (1.0 - 0.45 * kerja), 0.14 + 0.62 * kerja, 0.24 + 0.34 * siang][i]


## Yang diam disusun dua kali sedetik; yang berjalan di lorong dan jembatan mengikuti waktu.
var _diam: Array = []


func orang(dt: float, kali: float) -> Array:
	if not _siap or not _simpul[0].visible:
		tamu = []
		return tamu
	_t_orang -= dt
	var di: int = kini.get("dek", -1)
	if _t_orang <= 0.0:
		_t_orang = 0.5
		_diam = []
		for i in range(4):
			var am := ramai(i, jam) * kali * (1.0 if i == di else 0.5)
			for o in _tetap[i]:
				var n: int = o[6]
				if KotaDekat.acak(n, 220) > (am if o[0] != "layan" else am * 1.7) or (o[4] < 0.1 and o[2] < 2.55 and o[2] > 0.5):
					continue
				_diam.append(_tamu(_T[i] * Vector3(o[1], o[4], -o[2]), _T[i].basis * Vector3(sin(deg_to_rad(o[3])), 0.0, -cos(deg_to_rad(o[3]))), _sikap(o, KotaDekat.acak(n, 221)), 0.0, KotaDekat.acak(n, 222), n))
	tamu = _diam.duplicate()
	for i in range(4):
		var n := int(roundf(9.0 * ramai(i, jam) * kali))
		for j in range(n):
			var v := 1.05 + 0.45 * KotaDekat.acak(j + i * 17, 223)
			var u := fposmod(_w * v + KotaDekat.acak(j + i * 17, 224) * 136.0, 136.0)
			var x := -34.0 + (u if u < 68.0 else 136.0 - u)
			tamu.append(_tamu(_T[i] * Vector3(x, 0.0, -(1.25 if u < 68.0 else 2.05)), _T[i].basis.x * (1.0 if u < 68.0 else -1.0), 0, v, fposmod(_w * v / 1.25 + j * 0.37, 1.0), 900 + j + i * 17))
	var b := _bintang()
	var pj: float = b[1] - b[0]
	for j in range(int(roundf(6.0 * ramai(3, jam) * kali))):
		var v := 1.1 + 0.4 * KotaDekat.acak(j, 225)
		var u := fposmod(_w * v + KotaDekat.acak(j, 226) * 2.0 * pj, 2.0 * pj)
		var s: float = b[0] + (u if u < pj else 2.0 * pj - u)
		tamu.append(_tamu(Stasiun.pos(s, b[2] + (0.55 if u < pj else -0.55), -b[3]), Stasiun.basis(s).x * (1.0 if u < pj else -1.0), 0, v, fposmod(_w * v / 1.25 + j * 0.41, 1.0), 980 + j))
	return tamu


func _tamu(w: Vector3, hadap: Vector3, sikap: int, laju: float, fase: float, n: int) -> Array:
	var k := Stasiun.koord(w)
	var up := Stasiun.atas(w)
	return [fposmod(k.x, Stasiun.KEL), k.y, atan2(hadap.dot(Vector3(up.y, -up.x, 0.0)), hadap.z), sikap, laju, fase, int(KotaDekat.acak(n, 227) * 14.0), n & 255, k.z - peta.tinggi(k.x, k.y)]


static func _sikap(o: Array, a: float) -> int:
	match o[0]:
		"duduk":
			if o[5] in ["kafe", "teras"]:
				return Orang.MAKAN if a < 0.6 else 2
			return Orang.KETIK if o[5] in ["lab", "kargo", "hidro"] else 2
		"layan":
			return Orang.LAYAN
		"taichi":
			return Orang.TAICHI
		"tepuk":
			return Orang.TEPUK
		"panjat":
			return Orang.LUKIS
		"lari":
			return Orang.LARI
	return 1 if a < 0.5 else 3
