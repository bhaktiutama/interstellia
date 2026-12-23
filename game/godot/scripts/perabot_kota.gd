class_name PerabotKota
extends RefCounted
## Perabot jalan dan mobil parkir dari Blender menggantikan kotak-kotak sederhana peta web, di titik dan arah yang sama.
## Tiap jenis: satu MultiMesh tingkat terjauh per sel peta (yang dekat dilipat di shader), ditambah tingkat rinci yang isinya dipilih ulang
## tiap pemain bergerak 2,5 m, jadi hanya benda di dalam jaraknya yang diproses. Bayangan benda dekat memakai mesh ringan tersendiri.

const FOLDER := "res://assets/kota/"
## nama set peta -> [berkas, mesh, batas jarak tiap tingkat, rona instans, bayangan]
const GANTI := {
	"i414": ["Perabot", "lampu", [28.0], 1.0, true], "p_bench": ["Perabot", "bangku", [16.0], 1.0, true], "p_bin": ["Perabot", "sampah", [16.0], 0.6, true], "p_hydrant": ["Perabot", "hidran", [14.0], 1.0, true],
	"p_grate": ["Perabot", "kisi_pohon", [14.0], 0.0, false], "p_stake": ["Perabot", "pasak", [18.0], 0.0, false], "p_mailbox": ["Perabot", "kotak_surat", [20.0], 1.0, true], "p_cabinet": ["Perabot", "panel", [20.0], 1.0, true],
	"p_signal": ["Perabot", "sinyal", [35.0], 1.0, true], "p_r22fireA": ["Perabot", "tangga_a", [32.0], 0.0, true], "p_r22fireB": ["Perabot", "tangga_b", [32.0], 0.0, true], "p_r22fireT": ["Perabot", "tangga_t", [32.0], 0.0, true],
	"p_r22ladder": ["Perabot", "tangga_turun", [32.0], 0.0, false], "p_r22ac": ["Perabot", "ac", [26.0], 0.0, false], "p_r22awning": ["Perabot", "awning", [26.0], 1.0, true], "p_r22blade": ["Perabot", "papan_gantung", [26.0], 1.0, false],
	"p_bulbPole": ["Perabot", "tiang_bohlam", [20.0], 0.0, true], "p_bulb": ["Perabot", "bohlam", [14.0], 0.0, false],
	"p_r22carP": ["Mobil", "sedan", [11.0, 32.0, 85.0], 0.0, true], "p_r24carP1": ["Mobil", "hatch", [11.0, 32.0, 85.0], 0.0, true], "p_r24carP2": ["Mobil", "suv", [11.0, 32.0, 85.0], 0.0, true], "p_r24carP3": ["Mobil", "van", [11.0, 32.0, 85.0], 0.0, true],
	"p_r24carP4": ["Mobil", "pikap", [11.0, 32.0, 85.0], 0.0, true], "p_r24carL5": ["Mobil", "taksi", [11.0, 32.0, 85.0], 0.0, false]}
## Bagian mobil web yang sudah menyatu di model baru.
const BUANG := ["p_r22carT", "p_r22carW", "p_r22carL", "p_r24carT1", "p_r24carW1", "p_r24carL1", "p_r24carT2", "p_r24carW2", "p_r24carL2", "p_r24carT3", "p_r24carW3", "p_r24carL3", "p_r24carT4", "p_r24carW4", "p_r24carL4", "p_r24carT5", "p_r24carW5"]
const UBIN := 20.0
const LANGKAH := 2.5

var _mesh := {}                                           # nama -> Array[ArrayMesh]
var _bahan := {}                                          # nama set -> ShaderMaterial tingkat rinci
var _bahan_jauh := {}
var _isi := {}                                            # nama set -> { id sel: { ubin: [data, PackedVector2Array (s, za)] } }
var _simpul := {}                                         # nama set -> Array[MultiMeshInstance3D]: tiap tingkat rinci, lalu bayangan
var _acu := {}                                            # nama set -> Vector2 tempat pemilihan terakhir
var _giliran := 0


static func mesh_custom(m: Mesh) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var b := PackedByteArray()
	b.resize(c.size() * 4)
	for i in range(c.size()):
		b[i * 4] = int(clampf(c[i].r, 0, 1) * 255.0 + 0.5)
		b[i * 4 + 1] = int(clampf(c[i].g, 0, 1) * 255.0 + 0.5)
		b[i * 4 + 2] = int(clampf(c[i].b, 0, 1) * 255.0 + 0.5)
		b[i * 4 + 3] = int(clampf(c[i].a, 0, 1) * 255.0 + 0.5)
	var r := []
	r.resize(Mesh.ARRAY_MAX)
	for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_INDEX, Mesh.ARRAY_TEX_UV]:
		r[k] = a[k]
	r[Mesh.ARRAY_CUSTOM0] = b
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, r, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return am


static func bahan(derau: Texture2D, rona := 1.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/perabot.gdshader")
	m.set_shader_parameter("kota_dasar", load(FOLDER + "T_Kota_Dasar.webp"))
	m.set_shader_parameter("kota_rinci", load(FOLDER + "T_Kota_Rinci.webp"))
	m.set_shader_parameter("derau", derau)
	m.set_shader_parameter("rona", rona)
	return m


func muat(derau: Texture2D, induk: Node3D) -> void:
	var g := {}
	for f in ["Perabot", "Mobil"]:
		g[f] = load(FOLDER + f + ".glb").instantiate()
	for nm in GANTI:
		var q: Array = GANTI[nm]
		var l: Array[ArrayMesh] = []
		while true:
			var n: MeshInstance3D = g[q[0]].find_child("SM_%s_LOD%d" % [q[1], l.size()], true, false)
			if n == null:
				break
			l.append(mesh_custom(n.mesh))
		_mesh[nm] = l
		_bahan[nm] = bahan(derau, q[3])
		_bahan_jauh[nm] = bahan(derau, q[3])
		_bahan_jauh[nm].set_shader_parameter("rentang", Vector2(q[2][-1], 1e6))
		_bahan_jauh[nm].set_shader_parameter("ikut", false)
		_bahan_jauh[nm].set_shader_parameter("acu", Vector2(1e7, 0))
		_isi[nm] = {}
		_acu[nm] = Vector2(1e7, 0)
		_simpul[nm] = []
		for i in range(l.size() if q[4] else l.size() - 1):
			var bayang := i == l.size() - 1
			var n := _multi(l[maxi(i - 1, 0) if bayang and l.size() > 2 else i], PackedFloat32Array(), _bahan[nm])
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if bayang else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_simpul[nm].append(n)
			induk.add_child(n)
	for f in g:
		g[f].free()


func _multi(mesh: Mesh, data: PackedFloat32Array, m: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = data.size() / 16
	if data.size() > 0:
		mm.buffer = data
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = m
	return n


## Tingkat terjauh, satu simpul per sel.
func jauh(nm: String, data: PackedFloat32Array) -> MultiMeshInstance3D:
	var n := _multi(_mesh[nm][-1], data, _bahan_jauh[nm])
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if GANTI[nm][4] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


## Daftarkan benda satu sel, dipilah per ubin 20 m supaya pemilihan hanya memeriksa ubin di sekitar pemain.
func tambah(id: int, nm: String, data: PackedFloat32Array) -> void:
	var ubin := {}
	for i in range(0, data.size(), 16):
		var k := Stasiun.koord(Vector3(data[i + 3], data[i + 7], data[i + 11]))
		var u := Vector2i(int(floor(k.x / UBIN)), int(floor(k.y / UBIN)))
		if not ubin.has(u):
			ubin[u] = [PackedFloat32Array(), PackedVector2Array()]
		ubin[u][0].append_array(data.slice(i, i + 16))
		ubin[u][1].append(Vector2(k.x, k.y))
	_isi[nm][id] = ubin
	_acu[nm] = Vector2(1e7, 0)


func hapus(id: int) -> void:
	for nm in _isi:
		if _isi[nm].erase(id):
			_acu[nm] = Vector2(1e7, 0)


## Bagi benda ke tingkat detail menurut jarak di lantai; beberapa jenis per panggilan supaya bebannya rata.
func pilih(s: float, za: float, semua: bool) -> void:
	var nama := GANTI.keys()
	var kerja := nama.size() if semua else 3
	for a in range(nama.size()):
		var nm: String = nama[(_giliran + a) % nama.size()]
		if kerja == 0:
			_giliran = (_giliran + a) % nama.size()
			return
		if Vector2(Stasiun.bungkus(_acu[nm].x - s), _acu[nm].y - za).length() < LANGKAH:
			continue
		kerja -= 1
		var batas: Array = GANTI[nm][2]
		var jr: float = batas[-1]
		var buf: Array[PackedFloat32Array] = []
		for l in range(batas.size()):
			buf.append(PackedFloat32Array())
		for id in _isi[nm]:
			for u: Vector2i in _isi[nm][id]:
				var ds := maxf(absf(Stasiun.bungkus((u.x + 0.5) * UBIN - s)) - UBIN * 0.5, 0.0)
				var dz := maxf(absf((u.y + 0.5) * UBIN - za) - UBIN * 0.5, 0.0)
				if ds * ds + dz * dz >= jr * jr:
					continue
				var q: Array = _isi[nm][id][u]
				for i in range(q[1].size()):
					var d := Vector2(Stasiun.bungkus(q[1][i].x - s), q[1][i].y - za).length()
					for l in range(batas.size()):
						if d < batas[l]:
							buf[l].append_array(q[0].slice(i * 16, i * 16 + 16))
							break
		_acu[nm] = Vector2(s, za)
		_bahan_jauh[nm].set_shader_parameter("acu", _acu[nm])
		if _simpul[nm].size() > batas.size():                      # bayangan: semua benda dekat dengan satu mesh ringan
			var g := PackedFloat32Array()
			for b in buf:
				g.append_array(b)
			buf.append(g)
		for l in range(buf.size()):
			var mm: MultiMesh = _simpul[nm][l].multimesh
			mm.instance_count = buf[l].size() / 16
			if mm.instance_count > 0:
				mm.buffer = buf[l]
			_simpul[nm][l].visible = mm.instance_count > 0
