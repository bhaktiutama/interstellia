class_name Monumen
extends Node3D
## Masjid, gereja, dan balai distrik dari Blender (assets/monumen/) di tempat dan ukuran yang sama dengan versi web.
## Kotak gedung gaya 7 dan bagian warna polosnya (kubah, menara, kolom) dari peta disembunyikan lewat buang().

const F := "res://assets/monumen/%s.glb"
const DEKAT := 70.0
## nama -> kotak tapak dari pusat bangunan (s, za, lebar, dalam)
const TAPAK := {"utsmani": Rect2(-17, -23.5, 34, 37), "maroko": Rect2(-15, -18, 30, 30), "saudi": Rect2(-18.5, -17.5, 37, 32), "gereja": Rect2(-9.5, -21, 19, 37), "balai": Rect2(-20.5, -18.2, 41, 34.7), "balai_kubah": Rect2(-20.5, -18.2, 41, 34.7), "pasar": Rect2(-23, -13, 46, 26)}

const DAGANGAN := ["sayur", "buah", "roti", "bunga", "barang"]

var daftar: Array = []                                    # [nama, s, za, skala lebar]
var lapak: Array = []                                     # [s, za, warna tenda]
var tani: Array = []                                      # [Lumbung atau Silo, s, za, warna]
var _tapak := {}                                          # petak 8 m -> [[s, za, tapak, tinggi terendah yang dibuang, no lapak]]


## Kenali bangunan umum dari data gedung, lalu kecilkan kotaknya menjadi nol. Dipanggil sebelum MultiMesh dibuat.
func kumpulkan(nm: String, data: PackedFloat32Array, jenis: Callable) -> PackedFloat32Array:
	if nm == "gedung_gambrel" or nm == "gedung_silo":           # lumbung dan silo rumah tani; tangki kompleks utilitas tetap
		for o in range(0, data.size(), 20):
			var k := Stasiun.koord(Vector3(data[o + 3], data[o + 7], data[o + 11]))
			if k.y > 6350.0 and k.y < 6950.0:
				continue
			tani.append(["Lumbung" if nm == "gedung_gambrel" else "Silo", k.x, k.y, Color(data[o + 12], data[o + 13], data[o + 14])])
			for q in [0, 1, 2, 4, 5, 6, 8, 9, 10]:
				data[o + q] = 0.0
		return data
	for i in range(data.size() / 20):
		var o := i * 20
		var gy := int(data[o + 16] + 0.5)
		if gy != 7 and gy != 8:
			continue
		var k := Stasiun.koord(Vector3(data[o + 3], data[o + 7], data[o + 11]))
		var w := Vector3(data[o], data[o + 4], data[o + 8]).length()
		if gy == 8:                                         # gedung pasar 6,5 m: dindingnya tetap, hanya atapnya yang diganti
			if absf(Vector3(data[o + 1], data[o + 5], data[o + 9]).length() - 6.5) < 0.1:
				daftar.append(["pasar", k.x, k.y, w / 44.0])
			continue
		if nm == "gedung_gablez":
			daftar.append(["gereja", k.x, k.y, 1.0])
		elif nm == "gedung_flat" and w > 39.0:
			daftar.append(["balai_kubah" if jenis.call(k.x, k.y) == "mega" else "balai", k.x, k.y - 3.0, 1.0])
		elif nm == "gedung_flat" and Vector3(data[o + 2], data[o + 6], data[o + 10]).length() > 10.0:
			daftar.append(["utsmani" if w < 25.0 else "saudi" if w < 27.0 else "maroko", k.x, k.y, 1.0])
		for q in [0, 1, 2, 4, 5, 6, 8, 9, 10]:
			data[o + q] = 0.0
	return data


## Lapak pasar dari kotak tabrakan versi web (2,6 x 1,2 m). Satu lorong menjual barang yang berganti-ganti.
func kumpulkan_lapak(kol: PackedFloat32Array) -> void:
	for i in range(0, kol.size(), 5):
		if absf(kol[i + 2] - 1.3) < 0.02 and absf(kol[i + 3] - 0.6) < 0.02:
			lapak.append([kol[i], kol[i + 1], Color(0.6, 0.55, 0.45)])


func _peta_tapak() -> void:
	for x in daftar:
		_catat(Stasiun.bungkus(x[1]), x[2], TAPAK[x[0]], 5.9 if x[0] == "pasar" else 0.25, -1)
	for i in range(lapak.size()):
		_catat(Stasiun.bungkus(lapak[i][0]), lapak[i][1], Rect2(-1.6, -1.1, 3.2, 2.4), -9.0, i)


func _catat(s: float, za: float, t: Rect2, bawah: float, no: int) -> void:
	for a in range(int(floor((s + t.position.x) / 8.0)), int(floor((s + t.end.x) / 8.0)) + 1):
		for b in range(int(floor((za + t.position.y) / 8.0)), int(floor((za + t.end.y) / 8.0)) + 1):
			var q := Vector2i(a, b)
			if not _tapak.has(q):
				_tapak[q] = []
			_tapak[q].append([s, za, t, bawah, no])


## Buang segitiga warna polos yang berdiri di tapak bangunan umum dan lapak; warna tenda lapak dicatat dulu.
func buang(m: ArrayMesh) -> ArrayMesh:
	if _tapak.is_empty():
		_peta_tapak()
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var w: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var hapus := PackedByteArray()
	hapus.resize(v.size())
	var ada := false
	for i in range(v.size()):
		var k := Stasiun.koord(v[i])
		if k.z > 60.0:
			continue
		var s := Stasiun.bungkus(k.x)
		for q in _tapak.get(Vector2i(int(floor(s / 8.0)), int(floor(k.y / 8.0))), []):
			if k.z > q[3] and q[2].has_point(Vector2((s - q[0]) * (1.0 - k.z / 1000.0), k.y - q[1])):
				hapus[i] = 1
				ada = true
				if q[4] >= 0 and k.z > 2.2:
					var c := w[i]
					if maxf(c.r, maxf(c.g, c.b)) > 0.13:
						lapak[q[4]][2] = c
				break
	if not ada:
		return m
	var baru := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		if hapus[ix[i]] + hapus[ix[i + 1]] + hapus[ix[i + 2]] < 3:
			baru.append_array([ix[i], ix[i + 1], ix[i + 2]])
	a[Mesh.ARRAY_INDEX] = baru
	var b := ArrayMesh.new()
	b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	b.surface_set_material(0, m.surface_get_material(0))
	return b


## Daftarkan lapak sebagai set peta biasa supaya tingkat detailnya diurus perabot_kota.gd.
func daftarkan_lapak(p: Peta) -> void:
	var isi := {}
	for i in range(lapak.size()):
		var x: Array = lapak[i]
		var nm: String = "lapak_" + DAGANGAN[int(KotaDekat.acak(int(x[0] * 3.0) * 31 + int(x[1] * 3.0), 61) * 5.0) % 5]
		var id := Peta.id_sel(x[0], x[1])
		var t := Stasiun.di(x[0], x[1], p.tinggi(x[0], x[1]))
		if not isi.has(nm):
			isi[nm] = {}
		if not isi[nm].has(id):
			isi[nm][id] = PackedFloat32Array()
		isi[nm][id].append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z, x[2].r, x[2].g, x[2].b, 1.0])
	for d in DAGANGAN:
		var nm: String = "lapak_" + d
		var data := PackedFloat32Array()
		var sel := {}
		for id in isi.get(nm, {}):
			sel[id] = Vector2i(data.size() / 16, isi[nm][id].size() / 16)
			data.append_array(isi[nm][id])
		p._set[nm] = {"mesh": null, "data": data, "sel": sel, "jarak": 700.0, "lebar": 16, "tri": 0}


func pasang(p: Peta) -> void:
	var mesh := {}
	for nm in TAPAK:
		var g: Node = load(F % nm).instantiate()
		mesh[nm] = [0, 1].map(func(l): return (g.find_child("SM_%s_LOD%d" % [nm, l], true, false) as MeshInstance3D).mesh)
		g.free()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/monumen.gdshader")
	KotaDekat.isi_bahan(sm, p.derau)
	for x in daftar:
		for l in range(2):
			var n := MeshInstance3D.new()
			n.mesh = mesh[x[0]][l]
			n.material_override = sm
			n.transform = Stasiun.di(x[1], x[2]) * Transform3D(Basis.from_scale(Vector3(x[3], 1, 1)), Vector3.ZERO)
			n.name = "%s_%d_%d_%d" % [x[0], int(x[1]), int(x[2]), l]
			n.visibility_range_begin = DEKAT if l else 0.0
			n.visibility_range_end = 0.0 if l else DEKAT
			add_child(n)
	_pasang_tani(p)


## Lumbung 14 x 20 m dan silo 6 m memakai model Rumah Cooper yang diskalakan ke ukuran versi web.
func _pasang_tani(p: Peta) -> void:
	var mesh := {}
	var bahan := {}
	for nm in ["Lumbung", "Silo"]:
		var g: Node = load(DistrikCooper.FOLDER + nm + ".glb").instantiate()
		mesh[nm] = [0, 1, 2].map(func(l): return (g.find_child("SM_%s_LOD%d" % [nm, l], true, false) as MeshInstance3D).mesh)
		g.free()
	for x in tani:
		var kunci := "%s %s" % [x[0], x[3].to_html()]
		if not bahan.has(kunci):
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/bangunan.gdshader")
			m.set_shader_parameter("dasar", load(DistrikCooper.FOLDER + "T_Bahan_Dasar.webp"))
			m.set_shader_parameter("rinci", load(DistrikCooper.FOLDER + "T_Bahan_Rinci.webp"))
			m.set_shader_parameter("topeng", load(DistrikCooper.FOLDER + "T_%s_Topeng.png" % x[0]))
			m.set_shader_parameter("derau", p.derau)
			if x[0] == "Lumbung" and x[3].r > 0.28:           # merah bata yang lebih muda di sebagian lumbung
				m.set_shader_parameter("rona", Vector3(1.45, 1.35, 1.0))
			bahan[kunci] = m
		var lb: bool = x[0] == "Lumbung"
		var sk := Vector3(1.20, 1.108, 1.128) if lb else Vector3(0.90, 0.875, 0.90)
		var no := int(absf(x[1]) * 3.0) + int(x[2])
		var tr := Stasiun.di(x[1], x[2], p.tinggi(x[1], x[2]), (PI / 2 if no % 2 else -PI / 2) if lb else KotaDekat.acak(no, 62) * TAU) * Transform3D(Basis.from_scale(sk), Vector3.ZERO)
		for l in range(3):
			var n := MeshInstance3D.new()
			n.mesh = mesh[x[0]][l]
			n.material_override = bahan[kunci]
			n.transform = tr
			n.visibility_range_begin = DistrikCooper.JARAK[l]
			n.visibility_range_end = DistrikCooper.JARAK[l + 1]
			n.lod_bias = 100.0
			add_child(n)
