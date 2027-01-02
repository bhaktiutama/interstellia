class_name KotaDekat
extends Node3D
## Gedung kota di seluruh stasiun dari dekat (kantor, menara, apartemen, bata, batu, podium, sekolah, pasar): tiap muka gedung disusun dari modul Blender (assets/kota/Modul.glb) di atas kotak bangunan versi web.
## Letak, ukuran, gaya, jumlah lantai, dan jumlah petak jendela tetap milik peta; rumusnya sama dengan shaders/fasad.gdshaderinc.
## Di luar JANGKAU gedung kembali jadi satu kotak dengan lembar gambar dari modul yang sama.

const FOLDER := "res://assets/kota/"
const BATAS := Rect2(-3200.0, -100.0, 6400.0, 8200.0)       # s, za: seluruh stasiun (tahap 4 hanya inti New York)
const SEL := 40.0
const PITA := 26.0                                        # pita tinggi untuk tingkat detail
const JANGKAU := 72.0
static var jangkau := 72.0                                # menurut mutu (setelan.gd): bingkai jendela setipis satu piksel lebih baik dilukis daripada dibangun
static var jarak_toko := 44.0                              # toko lebih dekat dari ini berisi benda sungguhan, menurut mutu; di luarnya gambar berkedalaman
static var lod0 := 46.0                                   # batas model rinci ke model sederhana, menurut mutu
const NAMA := ["bata_a", "bata_b", "bata_c", "batu_a", "batu_b", "apt", "kantor", "pita", "tirai", "sirip", "toko_a", "toko_b", "toko_c", "lobi", "lis_a", "lis_b",
	"cy_panel", "cy_kapsul", "cy_kisi", "cy_kandang", "cy_beton", "cy_menara", "cy_lis",
	"mf_bingkai", "mf_teras", "mf_sirip", "mf_surya", "mf_taman", "mf_rangka", "mf_lis"]      # nomor = lembar gambar; 16 ke atas milik kawasan (kawasan.gd)
const BUKAAN := {"bata_a": Vector3(0.575, 0.64, 2.56), "bata_b": Vector3(0.575, 0.64, 2.56), "bata_c": Vector3(0.575, 0.64, 2.56), "batu_a": Vector3(0.624, 0.576, 3.024), "batu_b": Vector3(0.624, 0.576, 3.024),
	"apt": Vector3(1.02, 0.91, 2.795), "kantor": Vector3(0.9, 1.08, 2.952), "pita": Vector3(1.46, 1.08, 2.952), "tirai": Vector3(0.87, 0.95, 3.86), "sirip": Vector3(0.87, 0.55, 3.80),
	"cy_panel": Vector3(1.05, 1.05, 2.45), "cy_kapsul": Vector3(0.92, 1.12, 2.52), "cy_kisi": Vector3(1.45, 0.35, 3.05), "cy_kandang": Vector3(0.95, 0.22, 2.38), "cy_beton": Vector3(1.12, 0.55, 2.85), "cy_menara": Vector3(1.42, 0.92, 3.72),
	"mf_bingkai": Vector3(1.52, 0.52, 2.92), "mf_teras": Vector3(1.95, 0.12, 3.05), "mf_sirip": Vector3(1.46, 0.70, 3.86), "mf_surya": Vector3(0.72, 0.30, 3.20), "mf_taman": Vector3(1.90, 0.20, 3.35), "mf_rangka": Vector3(2.06, 0.40, 3.46)}
const ACUAN := {"bata_a": Vector2(2.95, 3.2), "bata_b": Vector2(2.95, 3.2), "bata_c": Vector2(2.95, 3.2), "batu_a": Vector2(1.95, 3.6), "batu_b": Vector2(1.95, 3.6), "apt": Vector2(3.4, 3.25), "kantor": Vector2(3.0, 3.6),
	"pita": Vector2(3.0, 3.6), "tirai": Vector2(1.8, 4.0), "sirip": Vector2(1.8, 4.0), "toko_a": Vector2(4.2, 4.2), "toko_ab": Vector2(4.2, 4.2), "toko_b": Vector2(4.2, 4.2), "toko_c": Vector2(4.2, 4.2),
	"lobi": Vector2(2.6, 4.6), "lis_a": Vector2(0.6, 0.7), "lis_b": Vector2(0.6, 0.7), "lis_c": Vector2(0.6, 0.7), "pitabatu": Vector2(1.0, 0.25), "balkon": Vector2(3.4, 3.25), "polos": Vector2(1, 1),
	"cy_panel": Vector2(3.6, 3.4), "cy_kapsul": Vector2(3.6, 3.4), "cy_kisi": Vector2(3.6, 3.4), "cy_kandang": Vector2(3.6, 3.4), "cy_beton": Vector2(3.6, 3.4), "cy_menara": Vector2(3.0, 4.0), "cy_lis": Vector2(0.6, 0.7),
	"mf_bingkai": Vector2(4.2, 3.6), "mf_teras": Vector2(4.2, 3.6), "mf_sirip": Vector2(3.0, 4.0), "mf_surya": Vector2(3.6, 3.6), "mf_taman": Vector2(4.2, 3.6), "mf_rangka": Vector2(4.2, 3.6), "mf_lis": Vector2(0.6, 0.7)}

## Blok bertrotoar tinggi di sekitar alun-alun (s0, za0, s1, za1), sama dengan BLOK di alunalun.py; muka trotoar 15 cm di atas aspal.
const BLOK: Array[Vector4] = [Vector4(-113.25, 512.25, -67.5, 555), Vector4(-113.25, 564.5, -67.5, 620.75), Vector4(-113.25, 631.25, -67.5, 682.5), Vector4(-113.25, 692.75, -67.5, 738.25), Vector4(-57.75, 512.25, -20, 555), Vector4(-57.75, 564.5, -20, 620.75), Vector4(-57.75, 631.25, -20, 682.5), Vector4(-57.75, 692.75, -20, 738.25), Vector4(20.25, 512.25, 58.5, 564), Vector4(20.25, 573.75, 58.5, 625.25), Vector4(20.25, 635, 58.5, 680.4), Vector4(20.25, 690.25, 58.5, 738.25), Vector4(68.25, 512.25, 123, 564), Vector4(68.25, 573.75, 123, 625.25), Vector4(68.25, 635, 123, 680.4), Vector4(68.25, 690.25, 123, 738.25), Vector4(132.75, 512.25, 180.75, 564), Vector4(132.75, 573.75, 180.75, 625.25), Vector4(132.75, 635, 180.75, 680.4), Vector4(132.75, 690.25, 180.75, 738.25), Vector4(190.5, 512.25, 230, 564), Vector4(190.5, 573.75, 230, 625.25), Vector4(190.5, 635, 230, 680.4), Vector4(190.5, 690.25, 230, 738.25)]
const TINGGI := 0.15
const KOLAM := Vector2(40.7, 657.39)

class Gd:
	var i: int; var s: float; var za: float; var naik: float; var w: float; var d: float; var t: float
	var g: int; var depan: int; var p1: float; var p2: float; var warna: Color; var n: int; var tr: Transform3D
	var kw := 0                                             # 0 kota biasa, 1 cyberpunk, 2 modern future (kawasan.gd)

var peta: Peta
var gedung: Array[Gd] = []
var _petak := {}                                          # sel 32 m -> Array[int], untuk mencari tetangga
var _sel := {}                                            # sel 40 m -> Array[int]
var _aktif := {}                                          # sel -> Node3D
var _jadi := {}                                           # sel -> hasil hitungan (disimpan supaya tidak diulang)
var _kerja := {}                                          # sel -> id tugas
var _kunci := Mutex.new()
var _mesh := {}                                           # nama -> [LOD0, LOD1]
var _bahan := {}
var _hadap := Vector3(1e9, 0, 0)
var _toko := {}                                           # sel -> Array[Dictionary] toko yang boleh berisi sungguhan (toko_isi.gd)
var isi: TokoIsi
var _lobi := {}                                           # sel -> Array[Dictionary] gedung berlobi (gedung_dalam.gd)
var dalam: GedungDalam
var _hadap_n := -1


## Pemain tidak sedang di dalam toko atau gedung.
func di_jalan(main) -> bool:
	return main.belanja.kini.is_empty() and dalam.kini.is_empty()


static func acak(n: int, k: int) -> float:
	var x := (n * 1619 + k * 31337 + 1013) & 0x7fffffff
	x = (x >> 13) ^ x
	x = (x * ((x * x * 60493 + 19990303) & 0xffffffff) + 1376312589) & 0x7fffffff
	return float(x >> 8) / 8388608.0


static func benih(x: float, y: float, z: float) -> int:
	return int(acak(int(floor(x * 2.0)) + int(floor(y * 2.0)) * 5003, int(floor(z * 2.0))) * 1024.0)


## Tinggi trotoar di (s, za): 0 di aspal, 0,15 di dalam blok, landai 25 cm di tepinya supaya langkah halus.
static func naik(s: float, za: float) -> float:
	if za < 512.0 or za > 738.5:
		return 0.0
	s = Stasiun.bungkus(s)
	if s < -113.5 or s > 230.0:
		return 0.0
	for b in BLOK:
		if s > b.x - 0.01 and s < b.z + 0.01 and za > b.y - 0.01 and za < b.w + 0.01:
			var q := Vector2(absf(s - (b.x + b.z) * 0.5) - (b.z - b.x) * 0.5 + 3.6, absf(za - (b.y + b.w) * 0.5) - (b.w - b.y) * 0.5 + 3.6)
			var d := 3.6 - (Vector2(maxf(q.x, 0.0), maxf(q.y, 0.0)).length() + minf(maxf(q.x, q.y), 0.0))
			return TINGGI * smoothstep(0.0, 0.25, d)
	return 0.0


static func isi_bahan(m: ShaderMaterial, derau: Texture2D) -> void:
	for q in [["kota_dasar", "T_Kota_Dasar.webp"], ["kota_rinci", "T_Kota_Rinci.webp"], ["modul_rinci", "T_Modul_Rinci.webp"], ["modul_bagian", "T_Modul_Bagian.webp"], ["ruang", "T_Ruang.webp"], ["papan", "T_Papan.png"]]:
		m.set_shader_parameter(q[0], load(FOLDER + q[1]))
	for q in [["rumah_dasar", "T_Rumah_Dasar.webp"], ["rumah_rinci", "T_Rumah_Rinci.webp"], ["rumah_modul_rinci", "T_Rumah_Modul_Rinci.webp"], ["rumah_modul_bagian", "T_Rumah_Modul_Bagian.webp"]]:
		m.set_shader_parameter(q[0], load(RumahDekat.F + q[1]))
	m.set_shader_parameter("derau", derau)


func pasang(p: Peta) -> void:
	peta = p
	_muat_modul()
	_pasang_trotoar()
	_pasang_kolam()
	var data: PackedFloat32Array = p._set["gedung_flat"]["data"]
	for i in range(data.size() / 20):
		var o := Vector3(data[i * 20 + 3], data[i * 20 + 7], data[i * 20 + 11])
		var k := Stasiun.koord(o)
		var s := Stasiun.bungkus(k.x)
		if not BATAS.has_point(Vector2(s, k.y)):
			continue
		if data[i * 20] == 0.0 and data[i * 20 + 4] == 0.0 and data[i * 20 + 8] == 0.0:       # diganti monumen.gd
			continue
		var x := Gd.new()
		x.i = i; x.s = s; x.za = k.y; x.naik = k.z
		x.w = Vector3(data[i * 20], data[i * 20 + 4], data[i * 20 + 8]).length()
		x.t = Vector3(data[i * 20 + 1], data[i * 20 + 5], data[i * 20 + 9]).length()
		x.d = Vector3(data[i * 20 + 2], data[i * 20 + 6], data[i * 20 + 10]).length()
		x.g = int(data[i * 20 + 16] + 0.5); x.depan = int(data[i * 20 + 17] + 0.5); x.p1 = data[i * 20 + 18]
		x.p2 = floorf(data[i * 20 + 19] * 8.0) / 8.0
		x.warna = Color(data[i * 20 + 12], data[i * 20 + 13], data[i * 20 + 14]); x.n = int(data[i * 20 + 15] * 1024.0 + 0.5)
		x.tr = Transform3D(Basis(Vector3(data[i * 20], data[i * 20 + 4], data[i * 20 + 8]) / x.w, Vector3(data[i * 20 + 1], data[i * 20 + 5], data[i * 20 + 9]) / x.t, Vector3(data[i * 20 + 2], data[i * 20 + 6], data[i * 20 + 10]) / x.d), o)
		var no := gedung.size()
		gedung.append(x)
		if x.g != 14:
			for a in range(int(floor((s - x.w * 0.5) / 32.0)), int(floor((s + x.w * 0.5) / 32.0)) + 1):
				for b in range(int(floor((k.y - x.d * 0.5) / 32.0)), int(floor((k.y + x.d * 0.5) / 32.0)) + 1):
					if not _petak.has(Vector2i(a, b)):
						_petak[Vector2i(a, b)] = []
					_petak[Vector2i(a, b)].append(no)
		if x.g in [0, 1, 2, 8, 11, 12, 13, 14]:
			var q := Vector2i(int(floor(s / SEL)), int(floor(k.y / SEL)))
			if not _sel.has(q):
				_sel[q] = []
			_sel[q].append(no)


func _pasang_trotoar() -> void:
	var g: Node = load(FOLDER + "Trotoar.glb").instantiate()
	for i in range(BLOK.size()):
		var b := BLOK[i]
		var n := MeshInstance3D.new()
		n.mesh = (g.find_child("SM_Blok_%02d" % i, true, false) as MeshInstance3D).mesh
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/trotoar.gdshader")
		m.set_shader_parameter("kota_dasar", load(FOLDER + "T_Kota_Dasar.webp"))
		m.set_shader_parameter("kota_rinci", load(FOLDER + "T_Kota_Rinci.webp"))
		m.set_shader_parameter("derau", peta.derau)
		m.set_shader_parameter("alun", 1.0 if b.x < KOLAM.x and b.z > KOLAM.x and b.y < KOLAM.y and b.w > KOLAM.y else 0.0)
		m.set_shader_parameter("pusat", KOLAM - Vector2(0, 600))
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visibility_range_end = 900.0
		add_child(n)
		n.global_transform = Stasiun.di((b.x + b.z) * 0.5, (b.y + b.w) * 0.5)
	# mulut saluran air di sudut blok dan tutup lubang orang di jalan
	var sal: Array[Transform3D] = []
	var got: Array[Transform3D] = []
	for b in BLOK:
		for q in [[b.x + 6.5, b.y, PI], [b.z - 6.5, b.w, 0.0]]:
			sal.append(Stasiun.di(q[0], q[1], 0.0, q[2]))
		got.append(Stasiun.di(b.z + 2.6, b.y + 11.0 + 6.0 * acak(int(b.x * 10.0), int(b.y)), 0.0))
		got.append(Stasiun.di(b.x + 14.0 + 8.0 * acak(int(b.y * 10.0), int(b.x)), b.w + 3.1, 0.0))
	var p: Node = load(FOLDER + "Perabot.glb").instantiate()
	for q in [["saluran", sal], ["tutup_got", got]]:
		for l in range(2):
			if l == 0:                                    # yang rinci satu simpul tiap benda, jadi hanya 1 atau 2 terdekat yang digambar
				var ms := PerabotKota.mesh_custom((p.find_child("SM_%s_LOD0" % q[0], true, false) as MeshInstance3D).mesh)
				var md := PerabotKota.bahan(peta.derau, 0.0)
				md.set_shader_parameter("rentang", Vector2(0, 20))
				for x in q[1]:
					var s := MeshInstance3D.new()
					s.mesh = ms
					s.material_override = md
					s.transform = x
					s.visibility_range_end = 26.0
					s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					add_child(s)
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = PerabotKota.mesh_custom((p.find_child("SM_%s_LOD%d" % [q[0], l], true, false) as MeshInstance3D).mesh)
			mm.instance_count = q[1].size()
			for i in range(q[1].size()):
				mm.set_instance_transform(i, q[1][i])
				mm.set_instance_color(i, Color.WHITE)
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			var m := PerabotKota.bahan(peta.derau, 0.0)
			m.set_shader_parameter("rentang", Vector2(20, 90))
			n.material_override = m
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(n)
	p.free()
	g.free()


func _pasang_kolam() -> void:
	var induk := Node3D.new()
	induk.name = "AirMancur"
	add_child(induk)
	induk.global_transform = Stasiun.di(KOLAM.x, KOLAM.y)
	var g: Node = load(FOLDER + "AirMancur.glb").instantiate()
	for l in range(3):
		var n := MeshInstance3D.new()
		n.mesh = PerabotKota.mesh_custom((g.find_child("SM_kolam_LOD%d" % l, true, false) as MeshInstance3D).mesh)
		var m := PerabotKota.bahan(peta.derau, 0.0)
		m.set_shader_parameter("nyala_siang", 0.25)
		n.material_override = m
		n.visibility_range_begin = [0.0, 22.0, 70.0][l]
		n.visibility_range_end = [22.0, 70.0, 0.0][l]
		induk.add_child(n)
	g.free()
	var air := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 4.24
	c.bottom_radius = 4.24
	c.height = 0.001
	c.radial_segments = 48
	c.cap_bottom = false
	air.mesh = c
	air.position.y = 0.42
	var a := ShaderMaterial.new()
	a.shader = load("res://shaders/air_kolam.gdshader")
	a.set_shader_parameter("derau", peta.derau)
	air.material_override = a
	air.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	air.visibility_range_end = 400.0
	induk.add_child(air)
	# 3.600 butir air: 400 per nosel, sama dengan versi web; gerak dihitung di shader
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	mm.mesh = q
	mm.instance_count = 3600
	for i in range(3600):
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		mm.set_instance_custom_data(i, Color(i / 400, acak(i, 71), acak(i, 72), acak(i, 73)))
	mm.custom_aabb = AABB(Vector3(-4, 0, -4), Vector3(9, 6.5, 8))
	var t := MultiMeshInstance3D.new()
	t.multimesh = mm
	var tm := ShaderMaterial.new()
	tm.shader = load("res://shaders/tetes.gdshader")
	t.material_override = tm
	t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	t.visibility_range_end = 230.0
	induk.add_child(t)


func _muat_modul() -> void:
	var g: Node = load(FOLDER + "Modul.glb").instantiate()
	for nm: String in ACUAN:
		_mesh[nm] = []
		for l in range(2):
			var m: MeshInstance3D = g.find_child("SM_%s_LOD%d" % [nm, l], true, false)
			var a := m.mesh.surface_get_arrays(0)
			var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
			var b := PackedByteArray()
			b.resize(c.size() * 4)
			for i in range(c.size()):                         # warna titik jadi CUSTOM0, supaya tidak dikalikan warna instans
				b[i * 4] = int(clampf(c[i].r, 0, 1) * 255.0 + 0.5); b[i * 4 + 1] = int(clampf(c[i].g, 0, 1) * 255.0 + 0.5); b[i * 4 + 2] = int(clampf(c[i].b, 0, 1) * 255.0 + 0.5)
			var r := []
			r.resize(Mesh.ARRAY_MAX)
			r[Mesh.ARRAY_VERTEX] = a[Mesh.ARRAY_VERTEX]; r[Mesh.ARRAY_NORMAL] = a[Mesh.ARRAY_NORMAL]; r[Mesh.ARRAY_INDEX] = a[Mesh.ARRAY_INDEX]; r[Mesh.ARRAY_CUSTOM0] = b
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, r, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
			_mesh[nm].append(am)
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/modul.gdshader")
		isi_bahan(sm, peta.derau)
		sm.set_shader_parameter("acuan", ACUAN[nm])
		sm.set_shader_parameter("bukaan", BUKAAN.get(nm, Vector3.ZERO))
		sm.set_shader_parameter("jenis", 0 if BUKAAN.has(nm) else 1 if nm.begins_with("toko") or nm == "lobi" else 2 if nm.begins_with("lis") or nm.ends_with("_lis") or nm == "pitabatu" else 3 if nm == "balkon" else 4)
		_bahan[nm] = sm
		if not nm.begins_with("cy_") and not nm.begins_with("mf_"):      # versi ringan untuk kota di luar kedua kawasan
			var sb: ShaderMaterial = sm.duplicate()
			sb.shader = load("res://shaders/modul_biasa.gdshader")
			_bahan[nm + "#"] = sb
	g.free()
	isi = TokoIsi.new()
	isi.name = "TokoIsi"
	add_child(isi)
	isi.siap(_mesh, _bahan)
	dalam = GedungDalam.new()
	dalam.name = "GedungDalam"
	add_child(dalam)
	dalam.siap(self, _mesh, _bahan)


# ---------- aturan tata letak, sama dengan tata() di fasad.gdshaderinc ----------
## Lembar dinding utama bangunan kawasan; sama dengan lembar_kw() di fasad.gdshaderinc.
static func lembar_kw(kw: int, g: int, n: int) -> int:
	var u := acak(n, 80)
	if kw == 1:
		match g:
			1: return 21
			13: return 20 if u < 0.62 else 17
			12: return 16 if u < 0.40 else 19 if u < 0.74 else 17
			2: return 19 if u < 0.6 else 17
			11: return 20 if u < 0.5 else 16
		return 16 if u < 0.55 else 20
	match g:
		1: return 25 if u < 0.6 else 28
		13: return 23 if u < 0.5 else 28
		12: return 24 if u < 0.45 else 23
		2: return 24
		11: return 23 if u < 0.6 else 26
	return 23 if u < 0.40 else 26 if u < 0.68 else 28


## Selingan di dalam satu bangunan: lantai mesin dan lajur balkon. Sama dengan petak_kw() di fasad.gdshaderinc.
static func petak_kw(kw: int, lb: int, n: int, bi: int, fi: int) -> int:
	if kw == 2:                                              # modern future: lantai taman, teras berselang di antara bingkai
		if fi == 0:
			return lb if lb == 25 or lb == 28 else 23
		if fi > 1 and acak(n * 17 + fi, 81) < 0.10:
			return 27
		var hm := acak(n * 23 + (bi & 63) + (fi >> 1) * 41, 82)
		return 24 if lb == 23 and hm < 0.20 else 23 if lb == 24 and hm < 0.24 else 27 if lb == 26 and hm < 0.12 else lb
	if kw != 1:
		return lb
	if fi == 0:                                              # lantai di atas toko selalu rata: tempat papan nama
		return lb if lb >= 20 else 16
	if fi > 1 and acak(n * 17 + fi, 81) < 0.085:
		return 18
	var h := acak(n * 23 + (bi & 63), 82)
	if lb == 16:
		return 19 if h < 0.22 else 17 if h > 0.86 else 16
	if lb == 19:
		return 16 if h < 0.26 else 19
	if lb == 17:
		return 16 if h < 0.18 else 17
	return lb


static func tata(g: int, n: int, w: float, t: float, p1: float, atas: bool, kw := 0) -> Dictionary:
	var k2 := acak(n, 2)
	var pola := int(acak(n, 3) * 4.0)
	var q := int(acak(n, 1) * 4.0)
	var fh := 3.2
	var bay := 3.0
	var ds := 0.0
	var lb := 6
	match g:
		1:
			fh = 3.6 + 0.8 * k2
			ds = 4.6 if t > 12.0 and not atas else 0.0            # menara kaca yang berdiri di tanah: lobi yang bisa dimasuki
			match pola:
				0: bay = [1.2, 1.5, 1.8, 2.4][q]; lb = 8
				1: bay = 3.0 if q < 2 else 2.4; lb = 7
				2: bay = 2.4 if q < 2 else 3.0; lb = 6
				_: bay = 1.5 if q < 2 else 1.8; lb = 9
		0, 8:
			fh = (t - 0.5) / maxf(1.0, roundf((t - 0.5) / 3.8)) if g == 8 else 3.2 + 0.8 * k2
			bay = [2.4, 3.0, 3.4, 4.2][q]
			ds = 4.4 if g == 0 and t > 12.0 and not atas else 0.0
			lb = 7 if pola == 3 else 6
		2:
			fh = 3.0 + 0.5 * k2; bay = [3.0, 3.4, 3.4, 4.2][q]; ds = 0.0 if atas else 3.6; lb = 7 if pola == 3 else 5
		11:
			fh = 3.6 + 0.6 * k2; bay = [2.8, 3.6, 3.6, 4.5][q]; ds = 0.0 if atas else 4.6; lb = 7 if pola < 2 else 6
		12:
			bay = 2.5 + 0.9 * p1; ds = 0.0 if atas else 4.2; lb = int(acak(n, 3) * 3.0)
		13:
			fh = 3.6; bay = 1.6 + 0.7 * p1; ds = 0.0 if atas else 5.0; lb = 3 if acak(n, 3) < 0.55 else 4
	if kw > 0 and g != 14:
		lb = lembar_kw(kw, g, n)
		if lb == 21 or lb == 25:
			fh = 3.6 + 0.8 * k2; bay = [2.6, 3.0, 3.0, 3.4][q]
		elif kw == 2:
			fh = fh if g == 8 else 3.4 + 0.4 * k2; bay = [3.4, 3.8, 4.2, 4.4][q]
		else:
			fh = fh if g == 8 else 3.2 + 0.5 * k2; bay = [3.2, 3.6, 3.6, 4.0][q]
		var sisa := t - (1.2 if g == 12 or g == 13 else 0.5) - ds      # bangunan kawasan: lantai dibagi rata sampai atap, tanpa pita kosong di puncak
		if sisa > 2.3:
			fh = sisa / maxf(1.0, floorf(sisa / fh + 0.5))
	var nb := maxi(1, roundi(w / bay))
	return {"fh": fh, "bay": w / nb, "nb": nb, "ds": ds, "lembar": lb}


## Puncak bangunan tertinggi yang menutup titik (s, za), selain bangunan no.
func _tertutup(s: float, za: float, no: int) -> float:
	var h := -1.0
	for j: int in _petak.get(Vector2i(int(floor(s / 32.0)), int(floor(za / 32.0))), []):
		var x := gedung[j]
		if j != no and absf(s - x.s) < x.w * 0.5 and absf(za - x.za) < x.d * 0.5 and x.naik < 1.0:
			h = maxf(h, x.naik + x.t)
		elif j != no and x.naik >= 1.0 and absf(s - x.s) < x.w * 0.5 and absf(za - x.za) < x.d * 0.5:
			h = maxf(h, x.naik + x.t if h >= x.naik - 0.5 else h)
	return h


static func jumlah_toko(x: Gd, lebar: float) -> int:
	return maxi(1, roundi(lebar / (3.2 + 1.8 * fposmod(7.31 * x.p1, 1.0) if x.g == 12 else 4.4)))


## Nomor toko yang menentukan papan nama, warna, bentuk muka, dan isinya. Muka samping di pojok gedung ikut toko muka depannya: satu toko sudut, satu nama. Sama dengan shaders/gedung.gdshader.
static func nomor_toko(x: Gd, arah: int, i: int) -> int:
	if arah >= 2:
		var n0 := jumlah_toko(x, x.w)
		if i == 0:
			return n0 - 1 if arah == 2 else 16 + n0 - 1
		if i == jumlah_toko(x, x.d) - 1:
			return 16 if arah == 2 else 0
	return i + arah * 16


# ---------- penyusunan satu sel (di utas pekerja) ----------
func _hitung(sel: Vector2i) -> void:
	var out := {}                                             # [nama, pita] -> PackedFloat32Array
	var daftar_toko: Array[Dictionary] = []
	var daftar_lobi: Array[Dictionary] = []
	var kb := PackedByteArray()
	kb.resize(16)
	var tulis := func(nm: String, x: Gd, sisi: Array, u: float, y: float, a: Vector2, w: float, bi: int, fi: int, lb: int, z := 0.0, c := Color(-1, 0, 0)) -> void:
		var b := Basis(sisi[0], Vector3.UP, sisi[1])
		var o: Vector3 = sisi[1] * (sisi[2] + z) + sisi[0] * u + Vector3.UP * y
		var t := x.tr * Transform3D(b, o)
		kb.encode_half(0, a.x); kb.encode_half(2, a.y); kb.encode_half(4, w); kb.encode_half(6, x.t); kb.encode_half(8, u); kb.encode_half(10, y)
		var kunci := [nm, int(floor((x.naik + y) / PITA)), sisi[3] if absf(x.tr.basis.z.z) > 0.999 else 4]        # bangunan serong tidak ikut pemangkasan muka belakang
		if not out.has(kunci):
			out[kunci] = PackedFloat32Array()
		out[kunci].append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z,
			x.warna.r, x.warna.g, x.warna.b, x.n / 1024.0 + 2.0 * x.kw, kb.decode_float(0), kb.decode_float(4), kb.decode_float(8), float(x.g + 16 * lb + 512 * (bi & 63) + 32768 * mini(fi, 63) + 2097152 * int(x.p2 * 8.0))])
	for no: int in _sel[sel]:
		var x := gedung[no]
		var atas := x.naik > 1.0
		var denah := TokoIsi.denah(self, x, no) if (x.g == 12 or x.g == 2) and not atas else {}
		var data_toko := {}
		var lb_ := GedungDalam.rencana(self, x, no)
		# muka: [arah kanan, arah keluar, jarak bidang, nomor arah, lebar, nomor muka versi web, geser nomor toko]
		for q in [[Vector3.RIGHT, Vector3.BACK, x.d * 0.5, 0, x.w, 2, 0], [Vector3.LEFT, Vector3.FORWARD, x.d * 0.5, 1, x.w, 1, 16], [Vector3.FORWARD, Vector3.RIGHT, x.w * 0.5, 2, x.d, 4, 32], [Vector3.BACK, Vector3.LEFT, x.w * 0.5, 3, x.d, 3, 48]]:
			var w: float = q[4]
			var luar: Vector3 = q[1]
			var kanan: Vector3 = q[0]
			var tutup := func(u: float) -> float:
				var p: Vector3 = luar * (q[2] + (0.5 if x.g != 14 else 0.1)) + kanan * u
				return _tertutup(x.s + p.x, x.za + p.z, no) - x.naik
			if x.g == 14:                                          # lis atap: kotak web lebih lebar 0,9 m dari gedungnya
				var lb := 22 if x.kw == 1 else 29 if x.kw == 2 else 14 + int(acak(x.n, 7) * 2.0)
				var wd := w - 0.9
				var m := maxi(1, roundi(wd / 0.6))
				for i in range(m):
					var u := -wd * 0.5 + (i + 0.5) * wd / m
					if tutup.call(u) < x.t * 0.5:
						var uj := (1 if i == 0 else 0) | (2 if i == m - 1 else 0)
						tulis.call(NAMA[lb], x, [kanan, luar, q[2] - 0.45, q[3]], u, 0.0, Vector2(wd / m, x.t), w, uj, 0, lb)
				continue
			var t := tata(x.g, x.n, w, x.t, x.p1, atas, x.kw)
			var ds: float = t["ds"]
			var fh: float = t["fh"]
			var bay: float = t["bay"]
			var lb: int = t["lembar"]
			var nf := int(floor((x.t - (1.2 if x.g == 12 or x.g == 13 else 0.5) - ds) / fh + 0.001))
			var tinggi_blok: PackedFloat32Array = []
			var sebagian := false
			for i in range(t["nb"]):
				var u := -w * 0.5 + (i + 0.5) * bay
				var h: float = maxf(minf(tutup.call(u - bay * 0.45), tutup.call(u + bay * 0.45)), -1.0)
				tinggi_blok.append(h)
				for f in range(nf):
					var y := ds + f * fh
					if y + fh * 0.75 < h:
						continue
					var lp := petak_kw(x.kw, lb, x.n, i, f) if x.kw > 0 else lb
					tulis.call(NAMA[lp], x, q, u, y, Vector2(bay, fh), w, i, f, lp)
					if x.g == 2 and lb == 5 and q[5] == x.depan and f >= 1 and i % 2 == 0:
						tulis.call("balkon", x, q, u, y, Vector2(bay, fh), w, i, f, 31)
				sebagian = sebagian or h < x.t
			if not sebagian:
				continue
			var ya := ds + nf * fh
			if x.t - ya > 0.02:                                    # dinding polos di bawah atap
				tulis.call("polos", x, q, 0.0, ya, Vector2(w, x.t - ya), w, 0, 0, 31)
			if (x.g == 12 or x.g == 13) and x.t - 1.2 > ya and x.kw == 0:
				tulis.call("pitabatu", x, q, 0.0, x.t - 1.2, Vector2(w, 0.25), w, 3, 0, 31)
			if ds > 0.0:
				var ns := jumlah_toko(x, w) if x.g == 12 or x.g == 2 else maxi(1, roundi(w / 2.6))
				var lt := w / ns
				for i in range(ns):
					var u := -w * 0.5 + (i + 0.5) * lt
					if minf(tutup.call(u - lt * 0.45), tutup.call(u + lt * 0.45)) > ds * 0.6:
						continue
					var si: int = i + q[6]
					var nm := "lobi"
					var lm := 13
					if x.g == 12 or x.g == 2:
						si = nomor_toko(x, q[3], i)
						nm = TokoIsi.modul(x, si)
						lm = 31 if nm == "toko_ab" else NAMA.find(nm)
					var sudut := 0                                     # ujung muka toko di sudut gedung disambung serong
					for e in [[0, -1.0, 1], [ns - 1, 1.0, 2]]:
						var p: Vector3 = luar * (q[2] - 0.5) + kanan * e[1] * (w * 0.5 + 0.4)
						if i == e[0] and _tertutup(x.s + p.x, x.za + p.z, no) - x.naik < 1.0:
							sudut |= e[2]
					var kt := Vector2i(q[3], i)
					tulis.call(nm, x, q, u, 0.0, Vector2(lt, ds), w, si, sudut | (4 if denah.has(kt) else 0) | GedungDalam.bendera(lb_, kt), lm)
					if GedungDalam.bendera(lb_, kt) > 0:
						var semua: PackedFloat32Array = out[[nm, int(floor(x.naik / PITA)), q[3] if absf(x.tr.basis.z.z) > 0.999 else 4]]
						var satu := semua.slice(semua.size() - 20)
						lb_["data"].append_array(satu)
						lb_["titik"].append(Vector3(satu[3], satu[7], satu[11]))
					if denah.has(kt):
						var semua: PackedFloat32Array = out[[nm, int(floor(x.naik / PITA)), q[3] if absf(x.tr.basis.z.z) > 0.999 else 4]]
						data_toko[kt] = semua.slice(semua.size() - 20)
		if not lb_.is_empty() and not lb_["titik"].is_empty():
			daftar_lobi.append(lb_)
		for kt: Vector2i in denah:
			if denah[kt]["jenis"] == "ikut":
				continue
			var r := TokoIsi.ruang(x, kt, denah[kt], denah)
			for k in r["kaca"]:
				k["data"] = data_toko.get(Vector2i(k["arah"], k["no"]), PackedFloat32Array())
			daftar_toko.append(r)
	_kunci.lock()
	_jadi[sel] = out
	_toko[sel] = daftar_toko
	_lobi[sel] = daftar_lobi
	_kunci.unlock()


func _tampilkan(sel: Vector2i) -> void:
	var induk := Node3D.new()
	_aktif[sel] = induk
	for k in _jadi[sel]:
		var data: PackedFloat32Array = _jadi[sel][k]
		var tk := PackedVector3Array()
		for i in range(0, data.size(), 20):
			tk.append(Vector3(data[i + 3], data[i + 7], data[i + 11]))
		var kotak := AABB(tk[0], Vector3.ZERO)
		var tepi := false
		for v in tk:
			kotak = kotak.expand(v)
			tepi = tepi or Kawasan.dekat(v)
		var khusus := tepi or not _bahan.has(k[0] + "#")
		kotak = kotak.grow(4.0 if not k[0] in ["polos", "pitabatu"] else 14.0)
		# muka yang membelakangi kamera tidak digambar; batasnya bidang modul paling belakang di kelompok ini
		var batas := 1e9
		for v in tk:
			var c := Stasiun.koord(v)
			batas = minf(batas, [c.y, -c.y, Stasiun.bungkus(c.x), -Stasiun.bungkus(c.x), -1e6][k[2]])
		for l in range(2):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = true
			mm.mesh = _mesh[k[0]][l]
			mm.instance_count = data.size() / 20
			mm.buffer = data
			mm.custom_aabb = kotak
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.material_override = _bahan[k[0] if khusus else k[0] + "#"]
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l == 1 and k[0] in ["lis_a", "lis_b", "balkon", "cy_lis", "cy_kandang", "cy_kapsul", "mf_lis", "mf_teras"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.visibility_range_begin = lod0 * l
			n.visibility_range_end = lod0 if l == 0 else 0.0
			n.set_meta("hadap", Vector2(k[2], batas - (2.5 if k[0] in ["lis_a", "lis_b", "balkon", "cy_lis", "cy_kandang", "cy_kapsul", "mf_lis", "mf_teras"] else 0.6)))
			induk.add_child(n)
	add_child(induk)
	_tandai(sel, true)


## Kotak gedung jauh menyusut 42 cm (dan lis kotaknya hilang) selama modulnya tampil.
func _tandai(sel: Vector2i, dekat: bool) -> void:
	var jauh: Sektor = peta._set["gedung_flat"]["jauh"]
	for no: int in _sel[sel]:
		var x := gedung[no]
		jauh.warna(x.i, Color(x.warna.r, x.warna.g, x.warna.b, x.n / 1024.0 + (1.0 if dekat else 0.0) + 2.0 * x.kw))


static func _jarak(q: Vector2i, s: float, za: float) -> float:
	return Vector2(maxf(absf(s - (q.x + 0.5) * SEL) - SEL * 0.5, 0.0), maxf(absf(za - (q.y + 0.5) * SEL) - SEL * 0.5, 0.0)).length()


func perbarui(p: Vector3, tunggu := false) -> void:
	var k := Stasiun.koord(p)
	var s := Stasiun.bungkus(k.x)
	var jauh := k.z > 260.0 or not BATAS.grow(JANGKAU + 40.0).has_point(Vector2(s, k.y))
	for q in _aktif.keys():
		if jauh or _jarak(q, s, k.y) > jangkau + 25.0:
			_aktif[q].queue_free()
			_aktif.erase(q)
			_tandai(q, false)
	if jauh:
		return
	# muka gedung yang membelakangi kamera disembunyikan; lantai melengkung, jadi beri kelonggaran menurut tinggi
	if _aktif.size() != _hadap_n or Vector3(s, k.y, k.z).distance_to(_hadap) > 0.4:
		_hadap = Vector3(s, k.y, k.z)
		_hadap_n = _aktif.size()
		var lg := 1.4 + k.z * 0.12
		for q in _aktif:
			for n: MultiMeshInstance3D in _aktif[q].get_children():
				var hd: Vector2 = n.get_meta("hadap")
				n.visible = [k.y, -k.y, s, -s, 0.0][int(hd.x)] + lg > hd.y
		isi.perbarui(p, _aktif.keys(), _toko, jarak_toko)
		dalam.perbarui(0.0, p, jarak_toko, _aktif.keys(), _lobi)
	var a := int(floor(s / SEL))
	var b := int(floor(k.y / SEL))
	for i in range(-4, 5):
		for j in range(-4, 5):
			var q := Vector2i(a + i, b + j)
			if not _sel.has(q) or _aktif.has(q) or _jarak(q, s, k.y) > jangkau:
				continue
			_kunci.lock()
			var siap := _jadi.has(q)
			_kunci.unlock()
			if siap:
				if _kerja.has(q):
					WorkerThreadPool.wait_for_task_completion(_kerja[q])
					_kerja.erase(q)
				_tampilkan(q)
				if not tunggu:
					return                                       # satu sel per langkah, supaya tidak tersendat
			elif tunggu:
				if _kerja.has(q):
					WorkerThreadPool.wait_for_task_completion(_kerja[q])
					_kerja.erase(q)
				else:
					_hitung(q)
				_tampilkan(q)
			elif not _kerja.has(q):
				_kerja[q] = WorkerThreadPool.add_task(_hitung.bind(q))


func _exit_tree() -> void:
	for q in _kerja:
		WorkerThreadPool.wait_for_task_completion(_kerja[q])
	_kerja.clear()
