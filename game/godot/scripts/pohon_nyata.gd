class_name PohonNyata
extends Node3D
## Semua pohon stasiun dengan model setingkat nyata (game/blender/scripts/pohon). Letak, jenis, tinggi, dan lebar tajuk dari peta web.
## Dekat kamera (GANTI) daunnya helai demi helai, lalu kartu ranting (sampai rinci), kartu dahan (sampai DAHAN), lalu gambar segala arah.

const F := "res://assets/pohon/"
const JENIS := ["oak", "elm", "poplar", "maple", "birch", "pine", "willow", "bunga", "aspen", "beech", "basswood", "chestnut", "ash", "walnut", "hickory", "blacklocust", "honeylocust", "fir", "hemlock", "arborvitae", "redcedar"]
## Jenis yang juga punya model hutan (akhiran _b); batas = skala peta tempat model hutan mulai dipakai.
const HUTAN := {"oak": 1.4, "elm": 1.15, "birch": 1.0, "pine": 1.3, "fir": 1.3, "hemlock": 1.45}
const KAYU := {"maple": [116, 92, 72], "birch": [92, 62, 48], "beech": [112, 102, 92], "willow": [150, 142, 74], "bunga": [104, 74, 64], "pine": [128, 92, 62], "fir": [118, 104, 88], "hemlock": [128, 100, 74], "poplar": [142, 132, 100], "aspen": [118, 96, 74], "arborvitae": [120, 96, 66], "redcedar": [110, 80, 56]}
const GANTI := Vector2(4.2, 5.2)
## Kartu ranting dipakai sampai 10 m + 0,8 x tinggi pohon.
const RINCI := Vector2(10.0, 0.8)
const DAHAN := 78.0
## Di hutan lebat jarak detail dipendekkan sampai segitiga pohon yang terlihat tidak melewati angka ini.
const ANGGARAN := 1.3e6
const RAPAT := [1.0, 0.88, 0.77, 0.67, 0.58, 0.5]
const BAYANG := 46.0

static var segala_arah := false        # benar selama spion mobil hidup: pohon di belakang kamera ikut digambar
static var lensa := 1.0                                  # lensa panjang kamera foto: pohon rinci sampai lebih jauh
var pengali := 1.0                                       # kualitas gambar (setelan.gd)
var _k := 1.0                          # pengali jarak detail saat ini
var _arah := Vector3.ZERO
var _data: PackedFloat32Array
var _petak := {}                       # sel 64 m -> indeks pohon
var _model: Array = []                 # {nama, H, W, L, sel, tempat, mm1, mm2, mmb, mesh0, mat..., kumpulan}
var _dari := PackedInt32Array()        # pohon -> model
var _mat: Array[ShaderMaterial] = []
var _jauh: ShaderMaterial
var _rindang: ImageTexture
var _akhir := Vector3(1e9, 0, 0)
var _akhir_r := Vector3(1e9, 0, 0)
var _dekat: Array = []                 # [indeks pohon, akar, jarak]
var _ranting := {}                     # "pohon_sel" -> RID


func pasang(peta: Peta) -> void:
	pasang_data(peta.isian.pohon(peta.blok("pohon.b").to_float32_array(), peta))


## Warna daun menurut suasana: peluang, kuat, dan palet tiap jenis dari versi web (LEAF, TREE_SPECIES.fall). Data peta = suasana campur.
var suasana := "campur"
const PALET := {"kuning": Color8(232, 180, 30), "jingga": Color8(228, 112, 26), "merah": Color8(170, 38, 24), "cokelat": Color8(150, 92, 40), "hijau_kuning": Color8(172, 190, 62), "perunggu": Color8(178, 104, 46)}
const GUGUR := {"maple": [1.0, 0.95, ["kuning", "jingga", "merah", "jingga"]], "birch": [1.0, 0.95, ["kuning"]], "elm": [0.7, 0.85, ["kuning", "jingga"]], "oak": [0.6, 0.8, ["jingga", "cokelat"]], "poplar": [0.5, 0.85, ["kuning"]],
		"willow": [0.5, 0.6, ["hijau_kuning"]], "aspen": [0.85, 0.9, ["kuning", "jingga"]], "beech": [0.8, 0.85, ["jingga", "perunggu", "cokelat"]], "basswood": [0.7, 0.8, ["kuning"]], "chestnut": [0.7, 0.8, ["kuning", "cokelat"]],
		"ash": [0.75, 0.85, ["kuning", "hijau_kuning"]], "walnut": [0.7, 0.8, ["kuning", "cokelat"]], "hickory": [0.8, 0.9, ["kuning"]], "blacklocust": [0.65, 0.8, ["kuning", "hijau_kuning"]], "honeylocust": [0.8, 0.9, ["kuning"]]}


func _musim() -> void:
	if suasana != "campur":
		_ganti_musim()
	for o in range(0, _data.size(), 20):                     # palet web ke warna daun asli jenisnya
		var j: String = JENIS[int(_data[o + 16] + 0.5) / 2]
		if j != "bunga" and _data[o + 15] > 0.01:
			var w := WarnaDaun.musim(j, Vector3(_data[o + 12], _data[o + 13], _data[o + 14]))
			_data[o + 12] = w.x
			_data[o + 13] = w.y
			_data[o + 14] = w.z


func _ganti_musim() -> void:
	for o in range(0, _data.size(), 20):
		var j: String = JENIS[int(_data[o + 16] + 0.5) / 2]
		if j == "bunga":
			continue
		if suasana == "hijau":
			_data[o + 15] = 0.0
		elif GUGUR.has(j) and _data[o + 15] < 0.01:
			var x := sin(_data[o + 3] * 7.123 + _data[o + 11] * 3.917) * 91731.37
			var h := x - floorf(x)
			var g: Array = GUGUR[j]
			if h < g[0]:
				var c: Color = PALET[g[2][mini(int(h / g[0] * g[2].size()), g[2].size() - 1)]].srgb_to_linear()
				_data[o + 12] = c.r
				_data[o + 13] = c.g
				_data[o + 14] = c.b
				_data[o + 15] = g[1]


## Pohon berdaun terdekat dari (s, za): [s, za, tinggi, jari-jari tajuk, warna] untuk daun jatuh.
func sumber_daun(k: Vector3, jauh: float, maks: int) -> Array:
	var r := []
	for i in range(int((k.x - jauh) / 64.0) - 1, int((k.x + jauh) / 64.0) + 2):
		for j in range(maxi(int((k.y - jauh) / 64.0), 0), int((k.y + jauh) / 64.0) + 1):
			for q in _petak.get(Vector2i(posmod(i, int(ceil(Stasiun.KEL / 64.0))), j), PackedInt32Array()):
				var o: int = q * 20
				if JENIS[int(_data[o + 16] + 0.5) / 2] in ["pine", "fir", "hemlock", "arborvitae", "redcedar"]:
					continue
				var p := Stasiun.koord(Vector3(_data[o + 3], _data[o + 7], _data[o + 11]))
				var d := Vector2(Stasiun.bungkus(p.x - k.x), p.y - k.y).length()
				if d < jauh:
					var w := Color(_data[o + 12], _data[o + 13], _data[o + 14]) if _data[o + 15] > 0.2 else Color(0.16, 0.24, 0.05)
					r.append([d, p.x, p.y, p.z, _data[o + 17], _data[o + 18], w])
	r.sort_custom(func(a, b): return a[0] < b[0])
	return r.slice(0, maks)


## `data` = 20 angka per pohon seperti blok pohon.b di peta (matriks 3 x 4, warna musim, templat, tinggi, jari-jari tajuk, hutan). `hanya` = model yang dimuat (untuk uji).
func pasang_data(data: PackedFloat32Array, hanya: Array = []) -> void:
	_data = data
	_musim()
	var n := _data.size() / 20
	_dari.resize(n)
	var no := {}
	for j in JENIS:
		for x in ([j, j + "_b"] if HUTAN.has(j) else [j]):
			no[x] = _model.size()
			_model.append(_muat(x) if hanya.is_empty() or hanya.has(x) else {})
	for i in range(n):
		var o := i * 20
		var k := Stasiun.koord(Vector3(_data[o + 3], _data[o + 7], _data[o + 11]))
		var key := Vector2i(int(k.x / 64.0), int(k.y / 64.0))
		if not _petak.has(key):
			_petak[key] = PackedInt32Array()
		_petak[key].append(i)
		var j: String = JENIS[int(_data[o + 16] + 0.5) / 2]
		var s := Vector3(_data[o + 1], _data[o + 5], _data[o + 9]).length()
		_dari[i] = no[j + "_b"] if HUTAN.has(j) and s > HUTAN[j] else no[j]
	_pasang_jauh(n)
	_pasang_rindang(n)


func _muat(j: String) -> Dictionary:
	var dasar := j.trim_suffix("_b")
	var d := FileAccess.get_file_as_bytes(F + j + ".bin").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
	assert(d.size() > 0, F + j + ".bin tidak terbaca")
	var nk := d.decode_u32(0)
	var h: Dictionary = JSON.parse_string(d.slice(4, 4 + nk).get_string_from_utf8())
	var o := 4 + nk
	var r := {"nama": j, "H": h["H"], "W": h["W"], "L": h["L"], "sel": h["sel"], "ukuran_sel": h["sel_ukuran"], "jauh": h["jauh"], "mm0": {}}
	for b in h["bagian"]:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		for q in b["isi"]:
			var by := int(q[1]) * (1 if q[2] == "uint8" else 4)
			var p := d.slice(o, o + by)
			o += by
			match q[0]:
				"titik": a[Mesh.ARRAY_VERTEX] = p.to_vector3_array()
				"normal": a[Mesh.ARRAY_NORMAL] = p.to_vector3_array()
				"uv": a[Mesh.ARRAY_TEX_UV] = p.to_vector2_array()
				"uv2": a[Mesh.ARRAY_TEX_UV2] = p.to_vector2_array()
				"pivot": a[Mesh.ARRAY_CUSTOM0] = p.to_float32_array()
				"warna":
					var c := PackedColorArray()
					c.resize(p.size() / 4)
					for i in range(c.size()):
						c[i] = Color8(p[i * 4], p[i * 4 + 1], p[i * 4 + 2], p[i * 4 + 3])
					a[Mesh.ARRAY_COLOR] = c
				"indeks": a[Mesh.ARRAY_INDEX] = p.to_int32_array()
				"data": r["tempat"] = p.to_float32_array()
		if b["nama"] != "tempat":
			var m := ArrayMesh.new()
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
			r[b["nama"]] = m
	var ky: Array = KAYU.get(dasar, [108, 90, 72])
	for t in range(4):                                       # 0 ranting, 1 kartu ranting, 2 kartu dahan, 3 bayangan saja
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/pohon_nyata.gdshader")
		m.set_shader_parameter("tingkat", mini(t, 2))
		m.set_shader_parameter("daun", load(F + j + "_warna.webp"))
		m.set_shader_parameter("daun_r", load(F + j + "_rinci.webp"))
		m.set_shader_parameter("kulit", load(F + "T_Kulit_Warna.webp"))
		m.set_shader_parameter("kulit_r", load(F + "T_Kulit_Rinci.webp"))
		m.set_shader_parameter("kayu", Color8(ky[0], ky[1], ky[2]))
		m.set_shader_parameter("kilap", h["kilap"])
		m.set_shader_parameter("tinggi", h["H"])
		m.set_shader_parameter("panjang", h["L"])
		WarnaDaun.isi(m, dasar, h["L"])
		m.set_shader_parameter("mekar", 1.0 if j == "bunga" else 0.0)
		m.set_shader_parameter("ganti", GANTI)
		var rc := RINCI.x + RINCI.y * float(h["H"])
		r["rinci"] = rc
		m.set_shader_parameter("pudar", [Vector4(-2, -1, 1000, 1001), Vector4(-2, -1, rc - 2.5, rc), Vector4(rc - 2.5, rc, DAHAN - 1.5, DAHAN), Vector4(-2, -1, 1000, 1001)][t])
		_mat.append(m)
		r["mat%d" % t] = m
		if t == 0:
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = r["pohon1"] if t == 1 else r["pohon2"]
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = m
		n.name = "%s_%d" % [j, t]
		n.cast_shadow = [0, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY][t]
		add_child(n)
		r["mm%d" % t] = mm
	r["tri1"] = (r["pohon1"] as ArrayMesh).surface_get_array_index_len(0) / 3
	r["tri2"] = (r["pohon2"] as ArrayMesh).surface_get_array_index_len(0) / 3
	return r


func _pasang_jauh(n: int) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]:
		st.set_normal(Vector3(0, 0, 1))
		st.add_vertex(Vector3(q[0], q[1], 0))
	_jauh = ShaderMaterial.new()
	_jauh.shader = load("res://shaders/pohon_jauh.gdshader")
	_jauh.set_shader_parameter("gambar", load(F + "T_Jauh_Warna.webp"))
	_jauh.set_shader_parameter("gambar_n", load(F + "T_Jauh_Normal.webp"))
	_jauh.set_shader_parameter("batas", Vector2(DAHAN - 1.5, DAHAN))
	var uk := PackedVector3Array()
	for i in range(_model.size()):
		if _model[i].is_empty():
			uk.append(Vector3.ZERO)
			continue
		uk.append(Vector3(_model[i]["H"], _model[i]["jauh"], _model[i].get("lapis", i)))
	_jauh.set_shader_parameter("ukuran", uk)
	WarnaDaun.isi_jauh(_jauh, _model.map(func(x): return x.get("nama", "")))
	var b := _data.duplicate()
	for i in range(n):
		var o := i * 20
		var m: Dictionary = _model[_dari[i]]
		var s := Vector3(b[o + 1], b[o + 5], b[o + 9]).length()
		b[o + 16] = _dari[i]
		b[o + 17] = _data[o + 17] * s / m["H"]
		b[o + 18] = _data[o + 18] * s / m["W"]
		b[o + 19] = 1.0 if m["nama"] == "bunga" else 0.0
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = st.commit()
	mm.instance_count = n
	mm.buffer = b
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = _jauh
	x.name = "PohonJauh"
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	x.custom_aabb = AABB(Vector3(-1100, -1100, -4100), Vector3(2200, 2200, 8200))
	add_child(x)


## Bayangan tajuk semua pohon di peta seluruh stasiun, dilukis sekali saat mulai. Bayangan sungguhan hanya sampai 46 m;
## tanpa peta ini pohon jauh tampak melayang di rumput yang rata terangnya.
func _pasang_rindang(n: int) -> void:
	if DisplayServer.get_name() == "headless" or n < 1000:
		return
	var vp := SubViewport.new()
	vp.size = Vector2i(3142, 4000)                         # satu titik = 2 m
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	vp.disable_3d = true
	vp.transparent_bg = false
	var latar := ColorRect.new()
	latar.color = Color.BLACK
	latar.size = vp.size
	vp.add_child(latar)
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_2D
	mm.use_custom_data = true
	mm.mesh = q
	mm.instance_count = n
	for i in range(n):
		var o := i * 20
		var k := Stasiun.koord(Vector3(_data[o + 3], _data[o + 7], _data[o + 11]))
		var s := Vector3(_data[o + 1], _data[o + 5], _data[o + 9]).length()
		var r := maxf(_data[o + 18] * s * 0.5 * 1.08, 1.0)
		mm.set_instance_transform_2d(i, Transform2D(Vector2(r, 0), Vector2(0, r), Vector2(fposmod(k.x, Stasiun.KEL) / Stasiun.KEL * 3142.0, k.y * 0.5)))
		mm.set_instance_custom_data(i, Color(fposmod(k.x * 0.37, 1.0), fposmod(k.y * 0.61, 1.0), 0, 0))
	var x := MultiMeshInstance2D.new()
	x.multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/rindang.gdshader")
	x.material = m
	vp.add_child(x)
	add_child(vp)
	for i in range(3):
		await RenderingServer.frame_post_draw
	var g := vp.get_texture().get_image()
	vp.queue_free()
	if g == null or g.is_empty():
		return
	g.convert(Image.FORMAT_R8)
	g.generate_mipmaps()
	_rindang = ImageTexture.create_from_image(g)
	RenderingServer.global_shader_parameter_set("st_rindang", _rindang)


func _pilih(p: Vector3) -> void:
	var dh := DAHAN * lensa
	var buf := []
	for m in _model:
		buf.append([PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()])
	_dekat.clear()
	var k := Stasiun.koord(p)
	var c := Vector2i(int(k.x / 64.0), int(k.y / 64.0))
	var calon := []                                          # [no pohon, jarak, terlihat]
	var biaya := PackedFloat32Array()
	biaya.resize(RAPAT.size())
	for x in range(-2, 3):
		for z in range(-2, 3):
			var key := Vector2i(posmod(c.x + x, 99), c.y + z)
			if not _petak.has(key):
				continue
			for i in _petak[key]:
				var o: int = i * 20
				var q := Vector3(_data[o + 3], _data[o + 7], _data[o + 11])
				var d := q.distance_to(p)
				if d > dh + 4.0:
					continue
				var m: Dictionary = _model[_dari[i]]
				var lihat := segala_arah or d < 14.0
				if not lihat:                                    # kerucut pandang 55 derajat + 14 derajat cadangan + lebar tajuk
					var v := q + Stasiun.atas(q) * _data[o + 17] * 0.5 - p
					lihat = v.angle_to(_arah) < 1.2 + asin(clampf(maxf(_data[o + 18], _data[o + 17] * 0.5) / v.length(), 0.0, 0.95))
				calon.append([i, d, lihat])
				if lihat:
					for a in range(RAPAT.size()):
						if d < dh * RAPAT[a]:
							biaya[a] += m["tri1"] if d < m["rinci"] * RAPAT[a] else m["tri2"]
	var a := 0
	while a < RAPAT.size() - 1 and biaya[a] > ANGGARAN * pengali:
		a += 1
	_k = move_toward(_k, RAPAT[a], 0.06) if _akhir_r.x < 1e8 else RAPAT[a]   # berubah bertahap supaya pergantiannya tidak terlihat meloncat
	for m in _model:
		if not m.is_empty():
			var rc: float = m["rinci"] * _k
			m["mat1"].set_shader_parameter("pudar", Vector4(-2, -1, rc - 2.5, rc))
			m["mat2"].set_shader_parameter("pudar", Vector4(rc - 2.5, rc, dh * _k - 1.5, dh * _k))
	_jauh.set_shader_parameter("batas", Vector2(dh * _k - 1.5, dh * _k))
	for e in calon:
		var i: int = e[0]
		var d: float = e[1]
		var o: int = i * 20
		var no := _dari[i]
		var m: Dictionary = _model[no]
		var q := Vector3(_data[o + 3], _data[o + 7], _data[o + 11])
		var s := Vector3(_data[o + 1], _data[o + 5], _data[o + 9]).length()
		var st: float = _data[o + 17] / float(m["H"])
		var sr: float = _data[o + 18] / float(m["W"])
		var b := PackedFloat32Array([_data[o] * sr, _data[o + 1] * st, _data[o + 2] * sr, q.x, _data[o + 4] * sr, _data[o + 5] * st, _data[o + 6] * sr, q.y, _data[o + 8] * sr, _data[o + 9] * st, _data[o + 10] * sr, q.z,
			_data[o + 12], _data[o + 13], _data[o + 14], clampf(_data[o + 15], 0.0, 0.98)])
		var rc: float = m["rinci"] * _k
		if d < BAYANG:
			buf[no][2].append_array(b)
		if not e[2]:
			continue
		if d < rc + 3.0:
			buf[no][0].append_array(b)
		if d > rc - 5.5 and d < dh * _k + 3.0:
			buf[no][1].append_array(b)
		if d < float(m["W"]) * sr * s * 1.35 + GANTI.y + 3.0 or (m["nama"].ends_with("_b") and d < 24.0):
			_dekat.append([i, no, b, st * s])
	for no in range(_model.size()):
		if _model[no].is_empty():
			continue
		for t in range(3):
			var mm: MultiMesh = _model[no]["mm%d" % (t + 1)]
			mm.instance_count = buf[no][t].size() / 16
			if mm.instance_count > 0:
				mm.buffer = buf[no][t]


## Ranting berdaun satu per satu: sel tajuk yang dekat kamera saja.
func _pilih_ranting(p: Vector3) -> void:
	var pakai := {}
	for e in _dekat:
		var m: Dictionary = _model[e[1]]
		var b: PackedFloat32Array = e[2]
		var t := Transform3D(Basis(Vector3(b[0], b[4], b[8]), Vector3(b[1], b[5], b[9]), Vector3(b[2], b[6], b[10])), Vector3(b[3], b[7], b[11]))
		var lk := t.affine_inverse() * p
		var g: float = m["ukuran_sel"]
		var skl: float = t.basis.x.length()
		var bts := (GANTI.y + 0.5) / minf(skl, float(e[3])) + g * 0.87 + 0.3
		var sel: Array = m["sel"]
		for q in range(sel.size()):
			var c: Array = sel[q]
			var pc := Vector3((c[0] + 0.5) * g, (c[1] + 0.5) * g, (c[2] + 0.5) * g)
			if pc.distance_squared_to(lk) > bts * bts:
				continue
			var kunci := e[0] * 4096 + q as int
			pakai[kunci] = true
			if _ranting.has(kunci):
				continue
			if not m["mm0"].has(q):
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.use_custom_data = true
				mm.mesh = m["ranting%d" % int(c[3])]
				mm.instance_count = int(c[5])
				mm.buffer = (m["tempat"] as PackedFloat32Array).slice(int(c[4]) * 16, (int(c[4]) + int(c[5])) * 16)
				m["mm0"][q] = mm
			var r := RenderingServer.instance_create2((m["mm0"][q] as MultiMesh).get_rid(), get_world_3d().scenario)
			RenderingServer.instance_set_transform(r, t)
			RenderingServer.instance_geometry_set_material_override(r, (m["mat0"] as ShaderMaterial).get_rid())
			RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF)
			RenderingServer.instance_geometry_set_shader_parameter(r, "pohon", Vector4(b[3], b[7], b[11], t.basis.y.length()))
			RenderingServer.instance_geometry_set_shader_parameter(r, "musim4", Vector4(b[12], b[13], b[14], b[15]))
			_ranting[kunci] = r
	for x in _ranting.keys():
		if not pakai.has(x):
			RenderingServer.free_rid(_ranting[x])
			_ranting.erase(x)


func perbarui(p: Vector3) -> void:
	var cam := get_viewport().get_camera_3d()
	var mt := cam.global_position if cam else p
	for m in _mat:
		m.set_shader_parameter("mata", mt)
	_jauh.set_shader_parameter("mata", mt)
	var ar := -cam.global_basis.z if cam else Vector3.FORWARD
	if mt.distance_to(_akhir) > 2.0 or ar.angle_to(_arah) > 0.2:
		if mt.distance_to(_akhir) > 30.0:                  # pindah tempat: langsung pakai jarak yang tepat
			_akhir_r = Vector3(1e9, 0, 0)
		_akhir = mt
		_arah = ar
		_pilih(mt)
		_akhir_r = Vector3(1e9, 0, 0)
	if mt.distance_to(_akhir_r) > 0.4:
		_akhir_r = mt
		_pilih_ranting(mt)


func jumlah_ranting() -> int:
	return _ranting.size()


func _exit_tree() -> void:
	for x in _ranting.values():
		RenderingServer.free_rid(x)
	_ranting.clear()
