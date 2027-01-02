class_name TokoIsi
extends Node3D
## Isi toko sebagai benda sungguhan di balik kaca, untuk toko yang dekat dengan pemain; yang jauh memakai gambar berkedalaman di shaders/fasad.gdshaderinc.
## Model 11 jenis toko dalam tiga bentuk ruangan (0..10 sedalam 6 m, 11..21 pendek 3,4 m, 22..32 sudut 4,2 x 4,2 m): assets/kota/Toko.bin dan T_Toko.webp (game/blender/scripts/kota/toko_nyata.py), cahayanya sudah dipanggang, jadi tidak menambah lampu.

const F := "res://assets/kota/"
const ISI_TOKO := [14, 13, 12, 12, 13, 16, 15, 14, 12, 14, 12, 19, 20, 22, 21, 12, 12, 12, 12, 17, 18, 17, 22, 22, 20, 14, 12, 12, 12, 18, 22, 15]      # sama dengan fasad.gdshaderinc
const DALAM := 6.0

var _data: PackedByteArray
var _isi: Array
var _mesh := {}                                           # [jenis, bagian] -> ArrayMesh; bagian 0 isi, 1 isi dan etalase, 2 etalase saja, 3 punggung benda, 4 punggung etalase saja
var _kaca := {}                                           # nama modul -> mesh kacanya saja
var _bahan := {}
var _bahan_kaca := {}
var _bahan_dalam := {}
var _muka_utuh := {}                                      # nama modul -> mesh muka toko lengkap
var _pintu := Vector4(0, 0, 0, 0)
var _ada := {}                                            # kunci toko -> Node3D
var _lembar: Texture2D


## Muka gedung: [arah kanan, arah keluar, jarak bidang, nomor arah, lebar]
static func _muka(x: KotaDekat.Gd) -> Array:
	return [[Vector3.RIGHT, Vector3.BACK, x.d * 0.5, 0, x.w], [Vector3.LEFT, Vector3.FORWARD, x.d * 0.5, 1, x.w], [Vector3.FORWARD, Vector3.RIGHT, x.w * 0.5, 2, x.d], [Vector3.BACK, Vector3.LEFT, x.w * 0.5, 3, x.d]]


static func _petak(q: Array, u: float, lt: float, d: float) -> Rect2:
	var a: Vector3 = q[1] * q[2] + q[0] * (u - lt * 0.5)
	var b: Vector3 = q[1] * (q[2] - d) + q[0] * (u + lt * 0.5)
	return Rect2(Vector2(minf(a.x, b.x), minf(a.z, b.z)), Vector2(absf(a.x - b.x), absf(a.z - b.z))).grow(-0.02)


## Denah semua toko di lantai dasar gedung no: tiap muka toko mendapat ruangan sungguhan yang tidak bertabrakan dengan toko lain.
## Dua muka yang bertemu di pojok gedung berbagi satu toko sudut berkaca dua sisi; sisanya sedalam 6 m, atau lebih pendek kalau gedungnya sempit.
## Hasil: [nomor arah, nomor toko] -> {ruang: Array nomor ruang, ...}; muka toko yang tertutup gedung sebelah tidak ikut.
static func denah(kota: KotaDekat, x: KotaDekat.Gd, no: int) -> Dictionary:
	var ds := 4.2 if x.g == 12 else 3.6
	var muka := _muka(x)
	var ns := []
	var lt := []
	var buka := {}
	for q in muka:
		var n := KotaDekat.jumlah_toko(x, q[4])
		ns.append(n)
		lt.append(q[4] / n)
		for i in range(n):
			var u: float = -q[4] * 0.5 + (i + 0.5) * q[4] / n
			var h := 1e9
			for e in [-0.45, 0.45]:
				var p: Vector3 = q[1] * (q[2] + 0.5) + q[0] * (u + e * q[4] / n)
				h = minf(h, kota._tertutup(x.s + p.x, x.za + p.z, no) - x.naik)
			if h <= ds * 0.6:
				buka[Vector2i(q[3], i)] = u
	var hasil := {}
	var isi: Array[Rect2] = []
	var bebas := func(r: Rect2, q: Array, u: float, d: float) -> bool:
		for e in isi:
			if e.intersects(r):
				return false
		for a in [[-0.42, 1.0], [0.42, 1.0], [0.0, d * 0.5], [-0.42, d], [0.42, d]]:
			var p: Vector3 = q[1] * (q[2] - a[1]) + q[0] * (u + a[0] * lt[q[3]])
			if kota._tertutup(x.s + p.x, x.za + p.z, no) - x.naik > 0.3:
				return false
		return true
	# pasangan pojok: [muka samping, nomornya, muka depan, nomornya]
	for c in [[2, 0, 0, ns[0] - 1], [2, ns[2] - 1, 1, 0], [3, 0, 1, ns[1] - 1], [3, ns[3] - 1, 0, 0]]:
		var a := Vector2i(c[2], c[3])
		var b := Vector2i(c[0], c[1])
		if not buka.has(a) or not buka.has(b) or hasil.has(a) or hasil.has(b):
			continue
		var q: Array = muka[a.x]
		var r := _petak(q, buka[a], lt[a.x], lt[b.x])
		if bebas.call(r, q, buka[a], lt[b.x] - 0.1):
			isi.append(r)
			hasil[a] = {"jenis": "sudut", "d": lt[b.x], "pasang": b, "u": buka[a]}
			hasil[b] = {"jenis": "ikut", "induk": a, "u": buka[b]}
	var kunci := buka.keys()
	kunci.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		var ua: bool = (a.x < 2) == (x.depan == 1 or x.depan == 2)
		var ub: bool = (b.x < 2) == (x.depan == 1 or x.depan == 2)
		return ua if ua != ub else (a.x * 100 + a.y < b.x * 100 + b.y))
	for a: Vector2i in kunci:
		if hasil.has(a):
			continue
		var q: Array = muka[a.x]
		for d in [6.0, 5.4, 4.8, 4.2, 3.8, 3.4, 3.1, 2.8, 2.5, 2.2, 1.9]:
			if d > q[2] * 2.0 - 0.3:
				continue
			var r := _petak(q, buka[a], lt[a.x], d)
			if bebas.call(r, q, buka[a], d):
				isi.append(r)
				hasil[a] = {"jenis": "dalam" if d > 4.5 else "pendek", "d": d, "u": buka[a]}
				break
	return hasil


## Pintu tiap modul muka toko (kerangka modul 4,2 m, sebelum dicerminkan): x kiri, x kanan, dalamnya bidang daun pintu.
const PINTU := {"toko_a": [0.72, 1.74, 0.92], "toko_ab": [-1.74, -0.72, 0.92], "toko_b": [-0.46, 0.46, 0.10], "toko_c": [0.68, 1.76, 0.10]}


static func modul(x: KotaDekat.Gd, si: int) -> String:
	var lm := int(KotaDekat.acak(x.n * 7 + si, 21) * 3.0)
	return "toko_ab" if lm == 0 and KotaDekat.acak(x.n * 7 + si, 22) < 0.5 else ["toko_a", "toko_b", "toko_c"][lm]


static func kata(x: KotaDekat.Gd, si: int) -> int:
	return int(KotaDekat.acak(x.n * 7 + si, 41) * 32.0)


## Letak satu ruangan toko dan muka-mukanya di dunia. R = kerangka ruangan (x -2,1..2,1 dan z ke luar, dalam meter model), kaca = muka toko miliknya.
static func ruang(x: KotaDekat.Gd, a: Vector2i, dn: Dictionary, semua: Dictionary) -> Dictionary:
	var muka := _muka(x)
	var q: Array = muka[a.x]
	var ds := 4.2 if x.g == 12 else 3.6
	var ns := KotaDekat.jumlah_toko(x, q[4])
	var lt: float = q[4] / ns
	var si := KotaDekat.nomor_toko(x, a.x, a.y)
	var nm := modul(x, si)
	var u: float = dn["u"]
	var luar: Vector3 = q[1]
	var kanan: Vector3 = q[0]
	var t := x.tr * Transform3D(Basis(kanan, Vector3.UP, luar), luar * q[2] + kanan * u)
	var lantai := KotaDekat.naik(x.s + luar.x * (q[2] - 1.0) + kanan.x * u, x.za + luar.z * (q[2] - 1.0) + kanan.z * u) if x.naik < 0.5 else 0.0      # trotoar tinggi menerus di bawah gedung
	var tinggi := minf(ds / 4.2, 1.0)
	var model: int = ISI_TOKO[kata(x, si)] - 12                # sama dengan lapis T_Ruang
	var dalam := DALAM
	var balik := nm == "toko_ab"
	if dn["jenis"] == "pendek":
		model += 11
		dalam = 3.4
	elif dn["jenis"] == "sudut":
		model += 22
		dalam = 4.2
		balik = a.y > 0 or (ns == 1 and dn["pasang"].x == (2 if a.x == 0 else 3))      # sisi kaca samping selalu di x = -2,1
	var cx := -1.0 if balik else 1.0
	var tr := t * Transform3D(Basis.from_scale(Vector3(cx * lt / 4.2, (tinggi * 3.24 - lantai) / 3.24, dn["d"] / dalam)), Vector3(0.0, lantai, 0.0))
	var r := {"o": t.origin, "tr": tr, "jenis": model, "lantai": lantai, "buka": 1.0 if KotaDekat.acak(x.n * 7 + si, 65) < 0.6 else 0.06, "kaca": []}
	var pj: Array = PINTU[nm]
	var cm := cx                                            # arah x modul terhadap x ruangan
	r["kaca"].append({"arah": a.x, "no": a.y, "modul": nm, "o": t.origin, "t": t * Transform3D(Basis.from_scale(Vector3(lt / 4.2, tinggi, 1.0)), Vector3.ZERO), "sisi": 0,
		"pintu": [minf(pj[0] * cm, pj[1] * cm), maxf(pj[0] * cm, pj[1] * cm)], "menjorok": pj[2] * dalam / dn["d"], "etalase": nm != "toko_b" and dn["jenis"] == "sudut"})
	if dn["jenis"] == "sudut":
		var b: Vector2i = dn["pasang"]
		var q2: Array = muka[b.x]
		var lt2: float = dn["d"]
		var nm2 := modul(x, KotaDekat.nomor_toko(x, b.x, b.y))
		var u2: float = semua[b]["u"]
		var t2 := x.tr * Transform3D(Basis(q2[0], Vector3.UP, q2[1]), q2[1] * q2[2] + q2[0] * u2)
		var se := -signf((q2[0] as Vector3).dot(luar))       # x modul samping -> kedalaman ruangan
		var p2: Array = PINTU[nm2]
		var z0: float = 2.1 + minf(p2[0] * se, p2[1] * se)
		var z1: float = 2.1 + maxf(p2[0] * se, p2[1] * se)
		var ada_e := nm2 != "toko_b" and 2.1 + minf(-1.72 * se * (-1.0 if nm2 == "toko_ab" else 1.0), 0.34 * se * (-1.0 if nm2 == "toko_ab" else 1.0)) > 0.95
		r["kaca"].append({"arah": b.x, "no": b.y, "modul": nm2, "o": t2.origin, "t": t2 * Transform3D(Basis.from_scale(Vector3(lt2 / 4.2, tinggi, 1.0)), Vector3.ZERO), "sisi": 1,
			"pintu": [z0, z1], "menjorok": p2[2] * 4.2 / lt, "etalase": ada_e})
		if z0 < 1.25:                                         # pintu samping dekat pojok: etalase depan akan menghalanginya
			r["kaca"][0]["etalase"] = false
	return r


## Letak (s, za) tengah semua pintu toko dan lobi gedung no, di muka gedungnya.
static func titik_pintu(kota: KotaDekat, no: int) -> Array:
	var x := kota.gedung[no]
	var h := []
	if x.g in [2, 12]:
		var dn := denah(kota, x, no)
		for a: Vector2i in dn:
			if dn[a]["jenis"] == "ikut":
				continue
			var r := ruang(x, a, dn[a], dn)
			for k in r["kaca"]:
				var c: float = (k["pintu"][0] + k["pintu"][1]) * 0.5
				var w := Stasiun.koord(r["tr"] * (Vector3(c, 0, 0) if k["sisi"] == 0 else Vector3(-2.1, 0, -c)))
				h.append(Vector2(Stasiun.bungkus(w.x), w.y))
	else:
		var r := GedungDalam.rencana(kota, x, no)
		if not r.is_empty():
			var w := Stasiun.koord(GedungDalam.kerangka(x, r) * Vector3(r["px"], 0, 0))
			h.append(Vector2(Stasiun.bungkus(w.x), w.y))
	return h


func siap(modul: Dictionary, bahan: Dictionary) -> void:
	var b := FileAccess.get_file_as_bytes(F + "Toko.bin")
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(F + "Toko.json"))
	_data = b.decompress(int(j["besar"]), FileAccess.COMPRESSION_GZIP)
	_isi = j["toko"]
	_lembar = load(F + "T_Toko.webp")
	for nm in ["toko_a", "toko_ab", "toko_b", "toko_c"]:
		var a: Array = (modul[nm][0] as ArrayMesh).surface_get_arrays(0)
		var c: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var baru := PackedInt32Array()
		for i in range(0, idx.size(), 3):                     # bagian 3 = kaca
			if roundi(c[idx[i] * 4 + 2] / 16.0) == 3:
				baru.append_array([idx[i], idx[i + 1], idx[i + 2]])
		a[Mesh.ARRAY_INDEX] = baru
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		_kaca[nm] = m
		_muka_utuh[nm] = modul[nm][0]
		for q in [nm, nm + "#"]:
			if bahan.has(q):
				bahan[q].set_shader_parameter("daun_pintu", Vector4(PINTU[nm][0], PINTU[nm][1], -1.0 if nm == "toko_ab" else 1.0, 0.0))
				_bahan[q] = bahan[q]
		var k: ShaderMaterial = bahan[nm].duplicate()
		k.shader = load("res://shaders/kaca_toko.gdshader")
		_bahan_kaca[nm] = k


func _model(jenis: int, bagian: int) -> ArrayMesh:
	var kunci := Vector2i(jenis, bagian)
	if not _mesh.has(kunci):
		var h: Dictionary = _isi[jenis]
		var o := int(h["o"])
		var n := int(h["v"])
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = _data.slice(o, o + n * 12).to_vector3_array(); o += n * 12
		a[Mesh.ARRAY_TEX_UV] = _data.slice(o, o + n * 8).to_vector2_array(); o += n * 8
		a[Mesh.ARRAY_CUSTOM0] = _data.slice(o, o + n * 4); o += n * 4
		a[Mesh.ARRAY_CUSTOM1] = _data.slice(o, o + n * 4); o += n * 4
		var batas := [[0, h["pajang"]], [0, h["belakang"]], [h["pajang"], h["belakang"]], [h["belakang"], h["i"]], [h.get("belakang_e", h["i"]), h["i"]]][bagian] as Array
		a[Mesh.ARRAY_INDEX] = _data.slice(o + int(batas[0]) * 4, o + int(batas[1]) * 4).to_int32_array()
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
		_mesh[kunci] = m
	return _mesh[kunci]


## Pasang dan lepas isi toko di sekitar p. Modul fasad memakai titik dan jarak yang sama untuk melepas kaca bergambarnya, jadi keduanya selalu berganti bersamaan.
func perbarui(p: Vector3, sel: Array, toko: Dictionary, jarak: float) -> void:
	for nm in _bahan:
		_bahan[nm].set_shader_parameter("titik_toko", p)
		_bahan[nm].set_shader_parameter("jarak_toko", jarak)
	var pakai := {}
	for q in sel:
		var daftar: Array = toko.get(q, [])
		for i in range(daftar.size()):
			if (daftar[i]["o"] as Vector3).distance_to(p) < jarak:
				var kunci := Vector3i(q.x, q.y, i)
				pakai[kunci] = true
				if not _ada.has(kunci):
					_ada[kunci] = _pasang(daftar[i])
	for k in _ada.keys():
		if not pakai.has(k):
			_ada[k].queue_free()
			_ada.erase(k)


func _bahan_isi(t: Dictionary, ceruk: Vector4, ceruk2 := Vector4(9.0, 9.0, -9.0, 0.0)) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/toko.gdshader")
	m.set_shader_parameter("lembar", _lembar)
	m.set_shader_parameter("buka", t["buka"])
	m.set_shader_parameter("ceruk", ceruk)
	m.set_shader_parameter("ceruk2", ceruk2)
	return m


func _benda(induk: Node3D, jaring: Mesh, bahan: Material, tr: Transform3D) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = jaring
	n.material_override = bahan
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	induk.add_child(n)
	n.global_transform = tr
	return n


func _muka_kaca(induk: Node3D, k: Dictionary, jaring: Mesh, bahan: Material) -> void:
	if (k["data"] as PackedFloat32Array).is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = jaring
	mm.instance_count = 1
	mm.buffer = k["data"]
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = bahan
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(k["o"], Vector3.ZERO).grow(5.0)
	induk.add_child(n)


func _balik(t: Dictionary, k: Dictionary) -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3(-1.0 if k["modul"] == "toko_ab" else 1.0, 1.0, 1.0)), Vector3(0.0, t["lantai"], 0.0))


func _pasang(t: Dictionary) -> Node3D:
	var induk := Node3D.new()
	add_child(induk)
	var c1 := Vector4(9.0, 9.0, 0.0, 0.0)
	var c2 := Vector4(9.0, 9.0, -9.0, 0.0)
	for k in t["kaca"]:
		if k["modul"] in ["toko_a", "toko_ab"]:            # pintu yang menjorok memakan lantai dan plafon toko
			var p: Array = k["pintu"]
			if k["sisi"] == 0:
				c1 = Vector4(p[0] - 0.32, p[1] + 0.10, k["menjorok"] * 1.05, 0.0) if p[0] > 0.0 else Vector4(p[0] - 0.10, p[1] + 0.32, k["menjorok"] * 1.05, 0.0)
			else:
				c2 = Vector4(p[0] - 0.32, p[1] + 0.10, -2.1 + k["menjorok"] * 1.05, 0.0) if p[0] > 2.1 else Vector4(p[0] - 0.10, p[1] + 0.32, -2.1 + k["menjorok"] * 1.05, 0.0)
	var m := _bahan_isi(t, c1, c2)
	var j: int = t["jenis"]
	_benda(induk, _model(j, 1 if j < 11 and t["kaca"][0]["modul"] != "toko_b" else 0), m, t["tr"])
	for k in t["kaca"]:
		_muka_kaca(induk, k, _kaca[k["modul"]], _bahan_kaca[k["modul"]])
		if k["etalase"]:
			_benda(induk, _model(j % 11, 2), _bahan_isi(t, Vector4(9.0, 9.0, 0.0, 0.0)), (k["t"] as Transform3D) * _balik(t, k))
	induk.set_meta("toko", t)
	return induk


## Yang hanya terlihat dari dalam: punggung meja dan rak, serta sisi dalam muka toko. Dipasang saat pemain masuk, jadi jalan di luar tidak menanggungnya.
func tampil_dalam(t: Dictionary) -> Node3D:
	var induk := Node3D.new()
	add_child(induk)
	if int(_isi[t["jenis"]]["i"]) > int(_isi[t["jenis"]]["belakang"]):
		_benda(induk, _model(t["jenis"], 3), _bahan_isi(t, Vector4(9.0, 9.0, 0.0, 0.0)), t["tr"])
	for k in t["kaca"]:
		if k["etalase"] and int(_isi[t["jenis"] % 11]["i"]) > int(_isi[t["jenis"] % 11].get("belakang_e", 1 << 30)):
			_benda(induk, _model(t["jenis"] % 11, 4), _bahan_isi(t, Vector4(9.0, 9.0, 0.0, 0.0)), (k["t"] as Transform3D) * _balik(t, k))
		var nm: String = k["modul"]
		if not _bahan_dalam.has(nm):
			var m: ShaderMaterial = _bahan[nm].duplicate()
			m.shader = load("res://shaders/muka_dalam.gdshader")
			_bahan_dalam[nm] = m
		_bahan_dalam[nm].set_shader_parameter("buka", t["buka"])
		_bahan_dalam[nm].set_shader_parameter("pintu", _pintu)
		_muka_kaca(induk, k, _muka_utuh[nm], _bahan_dalam[nm])
	return induk


## Daun pintu toko di o (letak muka tokonya) terbuka sebesar sudut a; hanya satu pintu yang bergerak pada satu waktu.
func buka_pintu(o: Vector3, a: float) -> void:
	_pintu = Vector4(o.x, o.y, o.z, a)
	for d in [_bahan, _bahan_kaca, _bahan_dalam]:
		for nm in d:
			d[nm].set_shader_parameter("pintu", _pintu)


func nyalakan(t: Dictionary) -> void:
	for n: Node3D in _ada.values():
		if n.has_meta("toko") and n.get_meta("toko")["o"] == t["o"]:
			for b in n.get_children():
				if b is MeshInstance3D and b.material_override is ShaderMaterial:
					b.material_override.set_shader_parameter("buka", t["buka"])


## Toko di dekat p (yang sedang terpasang), untuk langkah pemain.
func terpasang() -> Array:
	return _ada.values().map(func(n: Node3D) -> Dictionary: return n.get_meta("toko"))


func data(jenis: int) -> Dictionary:
	return _isi[jenis]


## Nomor model barang di tangan (sesudah 33 ruangan di Toko.bin).
func nomor_rupa(nama: String) -> int:
	for i in range(33, _isi.size()):
		if _isi[i]["nama"] == nama:
			return i
	return -1
