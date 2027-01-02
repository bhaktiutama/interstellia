class_name PerabotKota
extends RefCounted
## Perabot jalan dan mobil parkir dari Blender menggantikan kotak-kotak sederhana peta web, di titik dan arah yang sama.
## Tiap jenis: satu MultiMesh tingkat terjauh per sel peta (yang dekat dilipat di shader), ditambah tingkat rinci yang isinya dipilih ulang
## tiap pemain bergerak 2,5 m, jadi hanya benda di dalam jaraknya yang diproses. Bayangan benda dekat memakai mesh ringan tersendiri.

const FOLDER := "res://assets/kota/"
## nama set peta -> [berkas, mesh, batas jarak tiap tingkat, rona instans, bayangan]
static var GANTI := {
	"i414": ["Perabot", "lampu", [28.0], 1.0, true], "p_bench": ["Perabot", "bangku", [16.0], 1.0, true], "p_bin": ["Perabot", "sampah", [16.0], 0.6, true], "p_hydrant": ["Perabot", "hidran", [14.0], 1.0, true],
	"p_grate": ["Perabot", "kisi_pohon", [14.0], 0.0, false], "p_stake": ["Perabot", "pasak", [18.0], 0.0, false], "p_mailbox": ["Perabot", "kotak_surat", [20.0], 1.0, true], "p_cabinet": ["Perabot", "panel", [20.0], 1.0, true],
	"p_signal": ["Perabot", "sinyal", [35.0], 1.0, true], "p_r22fireA": ["Perabot", "tangga_a", [32.0], 0.0, true], "p_r22fireB": ["Perabot", "tangga_b", [32.0], 0.0, true], "p_r22fireT": ["Perabot", "tangga_t", [32.0], 0.0, true],
	"p_r22ladder": ["Perabot", "tangga_turun", [32.0], 0.0, false], "p_r22ac": ["Perabot", "ac", [26.0], 0.0, false], "p_r22awning": ["Perabot", "awning", [26.0], 1.0, true], "p_r22blade": ["Perabot", "papan_gantung", [26.0], 1.0, false],
	"p_bulbPole": ["Perabot", "tiang_bohlam", [20.0], 0.0, true], "p_bulb": ["Perabot", "bohlam", [14.0], 0.0, false],
	"p_planter": ["PerabotTepi", "bak_tanaman", [18.0], 1.0, true], "p_bollardA": ["PerabotTepi", "tonggak_beton", [16.0], 0.0, true], "p_bollardB": ["PerabotTepi", "tonggak_besi", [16.0], 0.0, true],
	"p_signA": ["PerabotTepi", "papan_arah_a", [26.0], 0.0, true], "p_signB": ["PerabotTepi", "papan_arah_b", [26.0], 0.0, true], "p_kioskA": ["PerabotTepi", "kios_koran", [32.0], 0.0, true],
	"p_kioskB": ["PerabotTepi", "gerobak_kopi", [28.0], 0.0, true], "p_busStop": ["PerabotTepi", "halte", [34.0], 0.0, true], "p_busStopC": ["PerabotTepi", "halte_warna", [34.0], 0.0, true],
	"p_cafeTable": ["PerabotTepi", "meja_kafe", [18.0], 0.0, true], "p_cafeChair": ["PerabotTepi", "kursi_kafe", [18.0], 0.0, true], "p_cafeBulb": ["PerabotTepi", "lampu_kafe", [14.0], 0.0, false],
	"p_umb0": ["PerabotTepi", "payung_merah", [22.0], 0.0, true], "p_umb1": ["PerabotTepi", "payung_biru", [22.0], 0.0, true], "p_umb2": ["PerabotTepi", "payung_kuning", [22.0], 0.0, true],
	"p_umb3": ["PerabotTepi", "payung_hijau", [22.0], 0.0, true], "p_bike": ["PerabotTepi", "sepeda", [16.0], 0.0, true], "p_bikeRack": ["PerabotTepi", "rak_sepeda_kota", [16.0], 0.0, true],
	"p_t32porch": ["Halaman", "beranda", [22.0], 0.0, true], "p_t32canopy": ["Halaman", "kanopi", [18.0], 0.0, true], "p_t32pergola": ["Halaman", "pergola", [22.0], 0.0, true], "p_t32terrace": ["Halaman", "teras", [14.0], 0.0, false],
	"p_t32stone": ["Halaman", "pijakan", [10.0], 0.0, false], "p_t32deck": ["Halaman", "dek", [18.0], 0.0, true], "p_t32table": ["Halaman", "meja", [18.0], 0.0, true], "p_t32umbrella": ["Halaman", "payung", [24.0], 1.0, true],
	"p_t32grill": ["Halaman", "panggangan", [16.0], 0.0, true], "p_t32swing": ["Halaman", "ayunan", [16.0], 0.0, true], "p_t32tramp": ["Halaman", "trampolin", [20.0], 0.0, true],
	"p_o36shutter": ["Halaman", "daun_jendela", [18.0], 1.0, false], "p_o36fboxA": ["Halaman", "kotak_bunga_a", [16.0], 0.0, false], "p_o36fboxB": ["Halaman", "kotak_bunga_b", [16.0], 0.0, false], "p_o36gutter": ["Halaman", "talang", [18.0], 1.0, false],
	"p_o36pipe": ["Halaman", "pipa_turun", [18.0], 1.0, false], "p_o36elbow": ["Halaman", "siku_talang", [16.0], 1.0, false], "p_o36mailbox": ["Halaman", "kotak_surat_rumah", [18.0], 1.0, true],
	"lapak_sayur": ["lapak_sayur", "lapak_sayur", [22.0], 0.0, true], "lapak_buah": ["lapak_buah", "lapak_buah", [22.0], 0.0, true], "lapak_roti": ["lapak_roti", "lapak_roti", [22.0], 0.0, true],
	"lapak_bunga": ["lapak_bunga", "lapak_bunga", [22.0], 0.0, true], "lapak_barang": ["lapak_barang", "lapak_barang", [22.0], 0.0, true],
	# isian lahan kosong (isian_kota.gd)
	"isian_pagar_kayu": ["isian_pagar_kayu", "isian_pagar_kayu", [36.0], 0.0, true], "isian_pagar_piket": ["isian_pagar_piket", "isian_pagar_piket", [32.0], 0.0, true], "isian_semak": ["isian_semak", "isian_semak", [22.0], 0.0, true],
	"isian_kebun": ["isian_kebun", "isian_kebun", [16.0], 0.0, true], "isian_gudang_kebun": ["isian_gudang_kebun", "isian_gudang_kebun", [36.0], 0.0, true], "isian_meja_piknik": ["isian_meja_piknik", "isian_meja_piknik", [24.0], 0.0, true],
	"isian_gazebo": ["isian_gazebo", "isian_gazebo", [30.0], 0.0, true], "isian_bermain": ["isian_bermain", "isian_bermain", [28.0], 0.0, true], "isian_basket": ["isian_basket", "isian_basket", [26.0], 0.0, true],
	"isian_lapangan": ["isian_lapangan", "isian_lapangan", [30.0], 0.0, false], "isian_parkir": ["isian_parkir", "isian_parkir", [20.0], 0.0, false], "isian_aspal": ["isian_aspal", "isian_aspal", [20.0], 0.0, false],
	"isian_jalur": ["isian_jalur", "isian_jalur", [12.0], 0.0, false], "isian_rak_sepeda": ["isian_rak_sepeda", "isian_rak_sepeda", [16.0], 0.0, true], "isian_kios": ["isian_kios", "isian_kios", [36.0], 0.0, true],
	"isian_bak_bunga": ["isian_bak_bunga", "isian_bak_bunga", [14.0], 0.0, true], "isian_kontainer": ["isian_kontainer", "isian_kontainer", [26.0], 0.0, true], "isian_kontainer_atas": ["isian_kontainer", "isian_kontainer", [26.0], 0.0, true],
	"isian_jemuran": ["isian_jemuran", "isian_jemuran", [18.0], 0.0, true], "isian_rumah_kaca": ["isian_rumah_kaca", "isian_rumah_kaca", [36.0], 0.0, true], "isian_tong_hujan": ["isian_tong_hujan", "isian_tong_hujan", [16.0], 0.0, true],
	"isian_patung": ["isian_patung", "isian_patung", [24.0], 0.0, true],
	"p_r22carP": ["Mobil", "sedan", [7.0, 26.0, 130.0], 0.0, true], "p_r24carP1": ["Mobil", "hatch", [7.0, 26.0, 130.0], 0.0, true], "p_r24carP2": ["Mobil", "suv", [7.0, 26.0, 130.0], 0.0, true], "p_r24carP3": ["Mobil", "van", [7.0, 26.0, 130.0], 0.0, true],
	"p_r24carP4": ["Mobil", "pikap", [7.0, 26.0, 130.0], 0.0, true], "p_r24carL5": ["Mobil", "taksi", [7.0, 26.0, 130.0], 0.0, false]}
## Bagian mobil dan tiang payung web yang sudah menyatu di model baru.
const BUANG := ["p_o36garage", "p_cafePole", "p_r22carT", "p_r22carW", "p_r22carL", "p_r24carT1", "p_r24carW1", "p_r24carL1", "p_r24carT2", "p_r24carW2", "p_r24carL2", "p_r24carT3", "p_r24carW3", "p_r24carL3", "p_r24carT4", "p_r24carW4", "p_r24carL4", "p_r24carT5", "p_r24carW5"]
## Jenis model baru tiap set mobil (assets/mobil/<jenis>.bin); taksi = badan sedan dengan lampu atap.
const MOBIL := {"p_r22carP": "sedan", "p_r24carP1": "hatch", "p_r24carP2": "suv", "p_r24carP3": "van", "p_r24carP4": "pikap"}
const LAMPU_TAKSI := "p_r24carL5"
## Perabot yang ikut cermin ringan (cermin_kaca.gd); yang menempel di dinding tidak, karena dindingnya tidak digambar di sana.
const DI_CERMIN := ["i414", "p_bench", "p_bin", "p_hydrant", "p_mailbox", "p_cabinet", "p_signal", "p_planter", "p_bollardA", "p_bollardB", "p_signA", "p_signB", "p_kioskA", "p_kioskB", "p_busStop", "p_busStopC",
	"p_cafeTable", "p_cafeChair", "p_umb0", "p_umb1", "p_umb2", "p_umb3", "p_bike"]
const PINDAHAN := -1                                      # id sel semu untuk mobil yang ditinggal di tempat baru
const UBIN := 20.0
const LANGKAH := 2.5

static var faktor_jauh := 1.0                             # pengali jarak tampil benda di luar batas itu
static var faktor := 1.0                                  # pengali semua batas jarak, menurut mutu (setelan.gd)
var _faktor := 1.0

var _mesh := {}                                           # nama -> Array[ArrayMesh]
var _bahan := {}                                          # nama set -> ShaderMaterial tingkat rinci
var _bahan_jauh := {}
var _isi := {}                                            # nama set -> { id sel: { ubin: [data, PackedVector2Array (s, za)] } }
var _simpul := {}                                         # nama set -> Array[MultiMeshInstance3D]: tiap tingkat rinci, lalu bayangan
var _acu := {}                                            # nama set -> Vector2 tempat pemilihan terakhir
var _giliran := 0
var _di_cermin := {}                                      # nama set mobil -> kembarannya di cermin ringan
var _ikut := {}                                           # nama set mobil -> Array per tingkat: MultiMesh yang memakai data yang sama (kabin, roda, kaca)
var _diambil := {}                                        # kunci mobil yang sudah dipakai dan tidak lagi di tempat asalnya
var _induk: Node3D
var _jauh_pindah := {}                                    # nama set -> MultiMeshInstance3D tingkat jauh untuk mobil pindahan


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
	if a[Mesh.ARRAY_TEX_UV] != null and a[Mesh.ARRAY_INDEX] != null:
		r[Mesh.ARRAY_TEX_UV] = _tanpa_ao_buta(a)
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, r, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return JaringLod.buat(am)


## Bidang lebar yang semua sudutnya tertanam di benda lain (papan gantung di dalam bingkainya) mendapat keterbukaan panggang 0 dan tampil hitam pekat.
static func _tanpa_ao_buta(a: Array) -> PackedVector2Array:
	var u: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	for i in range(0, ix.size(), 3):
		if u[ix[i]].x < 0.06 and u[ix[i + 1]].x < 0.06 and u[ix[i + 2]].x < 0.06 and (v[ix[i + 1]] - v[ix[i]]).cross(v[ix[i + 2]] - v[ix[i]]).length_squared() > 0.09:
			for t in range(3):
				u[ix[i + t]] = Vector2(0.8, 0.7)
	return u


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
	if not GANTI.has("cy_lampu"):                             # papan dan perabot kawasan (kawasan.gd)
		for nm: String in Kawasan.BENDA_CY:
			var q: Array = Kawasan.BENDA_CY[nm]
			GANTI[nm] = ["KawasanCyber", nm, [q[0]], q[2], q[3]]
		for nm: String in Kawasan.BENDA_MD:
			var q: Array = Kawasan.BENDA_MD[nm]
			GANTI[nm] = ["KawasanModern", nm, [q[0]], q[2], q[3]]
		for nm: String in Plaza.BENDA:
			var q: Array = Plaza.BENDA[nm]
			GANTI[nm] = ["Plaza", nm, [q[0]], q[2], q[3]]
	for nm in GANTI:
		var f: String = GANTI[nm][0]
		if not g.has(f):
			g[f] = load(("res://assets/rumah/" if f == "Halaman" else "res://assets/monumen/" if f.begins_with("lapak") else "res://assets/isian/" if f.begins_with("isian") else FOLDER) + f + ".glb").instantiate()
	for nm in GANTI:
		var q: Array = GANTI[nm]
		var l: Array[ArrayMesh] = []
		while true:
			var n: MeshInstance3D = g[q[0]].find_child("SM_%s_LOD%d" % [q[1], l.size()], true, false)
			if n == null:
				break
			l.append(mesh_custom(n.mesh))
		if MOBIL.has(nm):                                       # tiga tingkat terdekat dari model baru; siluet jauh tetap yang lama
			var k := MobilAset.ambil(MOBIL[nm])
			l = [k["badan"], k["p1"], k["p2"], l[-1]]
		for i in range(l.size()):
			l[i].resource_name = "%s_%d" % [nm, i]
		_mesh[nm] = l
		_bahan[nm] = bahan(derau, q[3])
		_bahan_jauh[nm] = bahan(derau, q[3])
		_bahan_jauh[nm].set_shader_parameter("rentang", Vector2(q[2][-1], 1e6))
		_bahan_jauh[nm].set_shader_parameter("ikut", false)
		_bahan_jauh[nm].set_shader_parameter("acu", Vector2(1e7, 0))
		if nm.begins_with("lapak"):
			for b in [_bahan[nm], _bahan_jauh[nm]]:
				b.set_shader_parameter("tenda", 0.26)
		if nm == "p_signal":                                    # papan nama jalan di tiang lampu lalu lintas
			_bahan[nm].set_shader_parameter("papan_jalan", 1.0)
			_bahan[nm].set_shader_parameter("huruf_pelat", load(FOLDER + "T_Pelat.png"))
		if Kawasan.BENDA_CY.has(nm):
			for b in [_bahan[nm], _bahan_jauh[nm]]:
				b.set_shader_parameter("kedip", 1.0)
				b.set_shader_parameter("nyala_siang", 0.45)
				b.set_shader_parameter("layar_jenis", 1 if nm == "cy_s_lebar" else 2 if nm == "cy_s_pita" else 0)
				b.set_shader_parameter("iklan", load(FOLDER + "T_Iklan.webp"))
		if Kawasan.BENDA_MD.has(nm):
			for b in [_bahan[nm], _bahan_jauh[nm]]:
				b.set_shader_parameter("nyala_siang", 0.35)
				b.set_shader_parameter("aus_cat", 0.0)
				b.set_shader_parameter("daya_malam", 0.85 if nm.begins_with("md_g_") or nm.begins_with("md_n_") else 1.9)
		if Plaza.BENDA.has(nm):
			for b in [_bahan[nm], _bahan_jauh[nm]]:
				b.set_shader_parameter("nyala_siang", 0.35)
				b.set_shader_parameter("aus_cat", 0.15)
				b.set_shader_parameter("daya_malam", 0.45 if nm == "pz_lampion" else 0.9)
		if nm == "p_bulb":
			_bahan[nm].set_shader_parameter("titik", 0.075)
			_bahan_jauh[nm].set_shader_parameter("titik", 0.075)
		if nm == "p_cafeBulb":
			for b in [_bahan[nm], _bahan_jauh[nm]]:
				b.set_shader_parameter("titik", 0.075)
				b.set_shader_parameter("titik_pusat", Vector3(0, 2.05, 0))
		_isi[nm] = {}
		_acu[nm] = Vector2(1e7, 0)
		_simpul[nm] = []
		for i in range(l.size() if q[4] else l.size() - 1):
			var bayang := i == l.size() - 1
			var n := _multi(l[maxi(i - 1, 0) if bayang and l.size() > 2 else i], PackedFloat32Array(), _bahan[nm])
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if bayang else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_simpul[nm].append(n)
			induk.add_child(n)
			if bayang and q[4] and (MOBIL.has(nm) or nm in DI_CERMIN):
				var c := CerminKaca.kembaran(n)
				induk.add_child(c)
				if MOBIL.has(nm):
					_di_cermin[nm] = c
		if MOBIL.has(nm):
			_pasang_mobil(nm, derau, induk)
	for f in g:
		g[f].free()


func _pasang_mobil(nm: String, derau: Texture2D, induk: Node3D) -> void:
	var k := MobilAset.ambil(MOBIL[nm])
	var bh := MobilAset.bahan(derau)
	bh.set_shader_parameter("atap", k["atap"])
	bh.set_shader_parameter("pelat", k["pelat"])
	var kc := MobilAset.bahan_kaca(derau)
	for n in _simpul[nm] + [_di_cermin[nm]]:
		n.material_override = bh
	_ikut[nm] = []
	for q in [[["isi0", bh], ["kaca", kc]], [["k1", kc]], []]:
		var l := []
		for x in q:
			var n := _multi(k[x[0]], PackedFloat32Array(), x[1])
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			induk.add_child(n)
			l.append(n)
		_ikut[nm].append(l)
	_induk = induk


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
	var n := _multi(_mesh[nm][-1], _tanpa_diambil(nm, data), _bahan_jauh[nm])
	n.set_meta("set", nm)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if GANTI[nm][4] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


## Daftarkan benda satu sel, dipilah per ubin 20 m supaya pemilihan hanya memeriksa ubin di sekitar pemain.
func tambah(id: int, nm: String, data: PackedFloat32Array) -> void:
	if id != PINDAHAN:
		data = _tanpa_diambil(nm, data)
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
	if _faktor != faktor:
		_faktor = faktor
		for nm in GANTI:
			_bahan_jauh[nm].set_shader_parameter("rentang", Vector2(GANTI[nm][2][-1] * faktor, 1e6))
			_acu[nm] = Vector2(1e7, 0)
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
		var jr: float = batas[-1] * faktor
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
						if d < batas[l] * faktor:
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
			if _ikut.has(nm) and l < _ikut[nm].size():
				for n: MultiMeshInstance3D in _ikut[nm][l]:
					n.multimesh.instance_count = mm.instance_count
					if mm.instance_count > 0:
						n.multimesh.buffer = buf[l]
					n.visible = mm.instance_count > 0


# ---------- mobil yang dikemudikan pergi dan ditinggal ----------
static func kunci(nm: String, p: Vector3) -> String:
	return "%s %d %d %d" % [nm, roundi(p.x * 10.0), roundi(p.y * 10.0), roundi(p.z * 10.0)]


func _tanpa_diambil(nm: String, data: PackedFloat32Array) -> PackedFloat32Array:
	if _diambil.is_empty() or not (MOBIL.has(nm) or nm == LAMPU_TAKSI):
		return data
	var r := PackedFloat32Array()
	for i in range(0, data.size(), 16):
		if not _diambil.has(kunci(nm, Vector3(data[i + 3], data[i + 7], data[i + 11]))):
			r.append_array(data.slice(i, i + 16))
	return r


## Mobil terdekat yang dihadapi pemain dalam 2,8 m (di belakang sudut 60 derajat tidak dihitung), sama dengan versi web. Kosong bila tidak ada.
func mobil_dekat(s: float, za: float, arah: float) -> Dictionary:
	var pilih_ := {}
	var dekat := 2.8
	for nm in MOBIL:
		for id in _isi[nm]:
			for u: Vector2i in _isi[nm][id]:
				if absf(Stasiun.bungkus((u.x + 0.5) * UBIN - s)) > UBIN * 0.5 + 3.0 or absf((u.y + 0.5) * UBIN - za) > UBIN * 0.5 + 3.0:
					continue
				var q: Array = _isi[nm][id][u]
				for i in range(q[1].size()):
					var d := Vector2(Stasiun.bungkus(q[1][i].x - s), q[1][i].y - za)
					var j := d.length()
					if j >= dekat or (j > 0.05 and d.normalized().dot(Vector2(sin(arah), cos(arah))) < 0.5):
						continue
					dekat = j
					pilih_ = {"nm": nm, "id": id, "jenis": MOBIL[nm], "s": q[1][i].x, "za": q[1][i].y, "data": q[0].slice(i * 16, i * 16 + 16)}
	return pilih_


## Angkat satu mobil dari daftar parkir. Hasil: true bila ia taksi.
func ambil(m: Dictionary) -> bool:
	var p := Vector3(m["data"][3], m["data"][7], m["data"][11])
	var taksi := false
	for nm: String in [m["nm"], LAMPU_TAKSI]:
		var ada := false
		for id in _isi[nm]:
			for u in _isi[nm][id]:
				var q: Array = _isi[nm][id][u]
				for i in range(q[1].size() - 1, -1, -1):
					var o := Vector3(q[0][i * 16 + 3], q[0][i * 16 + 7], q[0][i * 16 + 11])
					if o.distance_to(p) > 0.4:
						continue
					ada = true
					if id != PINDAHAN:
						_diambil[kunci(nm, o)] = true
					q[1].remove_at(i)
					var b: PackedFloat32Array = q[0].slice(0, i * 16)
					b.append_array(q[0].slice(i * 16 + 16))
					q[0] = b
		if not ada:
			continue
		if nm == LAMPU_TAKSI:
			taksi = true
		_acu[nm] = Vector2(1e7, 0)
		for n in _induk.find_children("*", "MultiMeshInstance3D", true, false):      # tingkat jauh di sel itu
			if n.get_meta("set", "") == nm:
				for i in range(n.multimesh.instance_count):
					var t: Transform3D = n.multimesh.get_instance_transform(i)
					if t.origin.distance_to(p) < 0.4:
						n.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * 0.0001), t.origin))
	return taksi


## Letakkan mobil di tempat baru; ia kembali menjadi mobil parkir biasa.
func taruh(nm: String, t: Transform3D, warna: PackedFloat32Array, taksi: bool) -> void:
	for x: String in ([nm, LAMPU_TAKSI] if taksi else [nm]):
		var data := PackedFloat32Array()
		for u in _isi[x].get(PINDAHAN, {}):
			data.append_array(_isi[x][PINDAHAN][u][0])
		var b := t.basis
		data.append_array([b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z])
		data.append_array(warna)
		tambah(PINDAHAN, x, data)
		if _jauh_pindah.has(x):
			_jauh_pindah[x].queue_free()
		var n := jauh(x, data)
		n.remove_meta("set")
		n.set_meta("set", x)
		_induk.add_child(n)
		_jauh_pindah[x] = n
