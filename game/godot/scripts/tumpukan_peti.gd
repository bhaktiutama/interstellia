class_name TumpukanPeti
extends Node3D
## Setumpuk peti panen beserta isinya dalam beberapa MultiMesh: di samping ladang, di motor, di mobil, dan di bak pikap.
## atur() memberi isi dan letak tiap peti; yang digambar selalu sama dengan yang tercatat.

const JARAK := [0.0, 6.0, 20.0, 140.0]
const JARAK_ISI := [0.0, 3.0, 45.0]

static var _peti: Array = []                              # tiga tingkat detail
static var _bahan_peti: Material
static var _isi := {}                                     # tanaman -> {"mesh": [dekat, jauh], "bahan": Material, "letak": Callable}

var _mm: Array[MultiMesh] = []
var _mi := {}                                             # tanaman -> [MultiMesh dekat, jauh]
var _lama := ""


## Dipanggil sekali oleh ladang_tani.gd.
static func siapkan(distrik: DistrikCooper, mesh_tongkol: Array, bahan_tongkol: Material) -> void:
	_peti = []
	var n: Node3D = load(LadangTani.F + "Peti.glb").instantiate()
	for l in range(3):
		_peti.append((n.find_child("*LOD%d" % l, true, false) as MeshInstance3D).mesh)
	n.free()
	_bahan_peti = distrik.bahan("Peti", LadangTani.F)
	_isi = {"jagung": {"mesh": mesh_tongkol, "bahan": bahan_tongkol, "letak": LadangTani.letak_tongkol, "banyak": 48}}
	var b: Node3D = load(LadangTani.F + "Butir.glb").instantiate()
	var mb := []
	for l in range(2):
		mb.append((b.find_child("*LOD%d" % l, true, false) as MeshInstance3D).mesh)
	b.free()
	var sh: Shader = load("res://shaders/butir.gdshader")
	for k: String in ["gandum", "kedelai", "sorgum"]:         # biji-bijian: satu karung per kotak
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("warna", load(LadangTani.F + "T_Butir_%s_Warna.webp" % k.capitalize()))
		m.set_shader_parameter("rinci", load(LadangTani.F + "T_Butir_%s_Rinci.webp" % k.capitalize()))
		m.set_shader_parameter("jenuh", 0.86 if k == "sorgum" else 1.0)
		_isi[k] = {"mesh": mb, "bahan": m, "banyak": 1}


static func _baru(m: Mesh, b: Material, a: float, z: float, data: bool, induk: Node3D, bayang: bool) -> MultiMesh:
	var k := MultiMesh.new()
	k.transform_format = MultiMesh.TRANSFORM_3D
	k.use_custom_data = data
	k.mesh = m
	var n := MultiMeshInstance3D.new()
	n.multimesh = k
	n.material_override = b
	n.visibility_range_begin = a
	n.visibility_range_end = z
	n.lod_bias = 100.0
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if bayang else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	induk.add_child(n)
	return k


## isi: tanaman -> satuan. letak: letak peti dari yang pertama diisi. kosong: peti kosong yang ikut digambar sesudahnya.
func atur(isi: Dictionary, letak: Array, kosong := 0) -> void:
	var kunci := "%s %d %d" % [isi, kosong, hash(letak)]
	if kunci == _lama:
		return
	_lama = kunci
	if _mm.is_empty():
		for l in range(3):
			_mm.append(_baru(_peti[l], _bahan_peti, JARAK[l], JARAK[l + 1], false, self, l > 0))
	var kotak := []                                       # [tanaman, satuan] tiap peti yang berisi
	for k in Usaha.URUT:
		var n := int(isi.get(k, 0))
		while n > 0:
			kotak.append([k, mini(n, Usaha.KOTAK)])
			n -= Usaha.KOTAK
	var jml := mini(kotak.size() + kosong, letak.size())
	for m in _mm:
		m.instance_count = jml
		for i in range(jml):
			m.set_instance_transform(i, letak[i])
	var per := {}
	for i in range(mini(kotak.size(), letak.size())):
		per.get_or_add(kotak[i][0], []).append([letak[i], float(kotak[i][1]) / Usaha.KOTAK, _tertutup(letak, i, jml), i])
	for k in _isi:
		if not per.has(k):
			if _mi.has(k):
				for m: MultiMesh in _mi[k]:
					m.instance_count = 0
			continue
		if not _mi.has(k):
			_mi[k] = [_baru(_isi[k]["mesh"][0], _isi[k]["bahan"], JARAK_ISI[0], JARAK_ISI[1], true, self, false), _baru(_isi[k]["mesh"][1], _isi[k]["bahan"], JARAK_ISI[1], JARAK_ISI[2], true, self, false)]
		var t: Array[Transform3D] = []
		var c: Array[Color] = []
		var b: int = _isi[k]["banyak"]
		for q in per[k]:
			if _isi[k]["banyak"] == 1:                         # letak karung = letak kotak; tinggi isi di shader
				t.append(q[0])
				c.append(Color(fposmod(q[3] * 0.618, 1.0), float(q[1]), 1.0 if q[2] else 0.0, 0))
				continue
			var l: Array = _isi[k]["letak"].call(5 + q[3] % 4)
			var n := maxi(1, roundi(b * float(q[1])))
			for i in range(b / 2 if q[2] and n > b / 2 else 0, n):      # peti yang tertindih: hanya lapis atasnya yang terlihat dari sela papan
				t.append(q[0] * Transform3D(Basis(), Vector3(0, 0.0 if q[2] else 0.066 * float(q[1]), 0)) * l[i])      # kotak penuh terisi sampai dekat bibirnya
				c.append(Color(fposmod((i + q[3] * 7) * 0.618, 1.0), 0.75 if i >= b / 2 else 0.5, 0, 0))
		for m: MultiMesh in _mi[k]:
			m.instance_count = t.size()
			for i in range(t.size()):
				m.set_instance_transform(i, t[i])
				m.set_instance_custom_data(i, c[i])


static func _tertutup(letak: Array, i: int, n: int) -> bool:
	var a: Vector3 = letak[i].origin
	for j in range(n):
		var d: Vector3 = letak[j].origin - a
		if d.y > 0.1 and d.y < 0.3 and Vector2(d.x, d.z).length() < 0.2:
			return true
	return false


func jumlah() -> int:
	return _mm[0].instance_count if not _mm.is_empty() else 0
