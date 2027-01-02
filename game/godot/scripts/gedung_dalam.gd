class_name GedungDalam
extends Node3D
## Isi gedung kantor dan menara: lobi sungguhan di lantai dasar yang bisa dimasuki lewat pintu geser, lalu lift ke beberapa lantai di atasnya.
## Ruangannya disusun dari petak 6 x 6 m (assets/kota/Gedung.bin, game/blender/scripts/kota/gedung_dalam.py) menurut denah tiap gedung, jadi letak dan ukuran gedung tetap milik peta.
## Kerangka gedung: x ke kanan dan z ke dalam dilihat dari muka depan; titik nol di tengah muka depan, setinggi lantai dasar.

signal pesan(teks: String)

const F := "res://assets/kota/"
const TEMA := ["klasik", "modern", "cyber"]
const TEPI := 0.16                                          # kaca ke tepi ruangan
const SEL := 5.6                                             # sel paling sempit bila bersebelahan; gedung selebar satu sel boleh lebih sempit
const SEMPIT := 5.1
const JARI := 0.26
const TINGGI_KANTOR := 2.8
## Nama penyewa = lambang di T_Gedung (petak 48 ke atas).
const PENYEWA := ["Ridgeway Seed Trust", "Holloway Engineering", "Pryce and Dunn", "Larkspur Studio", "Meridian Research", "Ring Transit Office", "Kite and Co", "Halden Group"]
const WARNA := {"klasik": Vector3(1.0, 0.76, 0.48), "modern": Vector3(1.0, 0.92, 0.80), "cyber": Vector3(0.55, 0.74, 1.0)}

static var _petak := {}                                      # "tema.nama" -> {mesh, kaca, halang, orang}
static var _data: PackedByteArray
static var _isi := {}

var kota: KotaDekat
var pemain: CharacterBody3D
var kini: Dictionary = {}                                    # gedung yang sedang dimasuki
var lantai := {}                                             # lantai yang sedang ditempati (denah)
var tamu: Array = []                                         # orang di dalam, bentuknya sama dengan Orang.tamu
var _ada := {}                                               # nomor gedung -> {simpul, denah, ...}
var _atas: Node3D = null
var _dalam: Node3D = null
var _bahan_kaca: ShaderMaterial
var _bahan_dalam: ShaderMaterial
var _lembar: Texture2D
var _gelap := 0.0                                            # layar menutup saat lift berjalan
var _tuju: Dictionary = {}
var _tirai: ColorRect
var _t_orang := 0.0
var jam := 12.0


# ---------- rencana (dihitung di utas pekerja, sama untuk fasad dan isinya) ----------
static func muka(x: KotaDekat.Gd) -> Array:                 # [kanan, luar, jarak, nomor arah, lebar, nomor muka web]
	return [[Vector3.RIGHT, Vector3.BACK, x.d * 0.5, 0, x.w, 2], [Vector3.LEFT, Vector3.FORWARD, x.d * 0.5, 1, x.w, 1], [Vector3.FORWARD, Vector3.RIGHT, x.w * 0.5, 2, x.d, 4], [Vector3.BACK, Vector3.LEFT, x.w * 0.5, 3, x.d, 3]]


static func berlobi(x: KotaDekat.Gd) -> bool:
	return x.naik < 1.0 and (x.g in [11, 13] or (x.g in [0, 1] and x.t > 12.0))


## Pintu gulung baja di kawasan cyberpunk, sama dengan shaders/fasad.gdshaderinc.
static func tergulung(x: KotaDekat.Gd, si: int) -> bool:
	return x.kw == 1 and KotaDekat.acak(x.n * 7 + si, 96) < 0.42


## Kosong = gedung tidak punya lobi yang bisa dimasuki. Selain itu: petak muka yang berkaca dan petak pintunya.
static func rencana(k: KotaDekat, x: KotaDekat.Gd, no: int) -> Dictionary:
	if not berlobi(x) or minf(x.w, x.d) < SEMPIT + 2.0 * TEPI or maxf(x.w, x.d) < 7.0:
		return {}
	var ds: float = KotaDekat.tata(x.g, x.n, x.w, x.t, x.p1, false, x.kw)["ds"]
	if ds < 4.0:
		return {}
	var kaca := {}                                            # Vector2i(arah, petak) -> true
	var terbaik := []
	for q in muka(x):
		var n := maxi(1, roundi(q[4] / 2.6))
		var lt: float = q[4] / n
		var buka := []
		var nk := maxi(1, int((q[4] - 2.0 * TEPI) / SEL))
		for i in range(n):
			var u: float = -q[4] * 0.5 + (i + 0.5) * lt
			var h := 1e9
			for e in [-0.45, 0.45]:
				var p: Vector3 = q[1] * (q[2] + 0.5) + q[0] * (u + e * lt)
				h = minf(h, k._tertutup(x.s + p.x, x.za + p.z, no) - x.naik)
			if h <= ds * 0.6 and not tergulung(x, i + q[3] * 16):
				kaca[Vector2i(q[3], i)] = true
				# pintu: petak berkaca yang halaman depannya bebas
				var bebas := true
				for z in [0.9, 2.2]:
					var p: Vector3 = q[1] * (q[2] + z) + q[0] * u
					bebas = bebas and k._tertutup(x.s + p.x, x.za + p.z, no) - x.naik < 0.5
				if bebas:
					buka.append([absf(u) * 0.35 + absf(fposmod(u + q[4] * 0.5, q[4] / nk) - q[4] / nk * 0.5), i, u])      # dekat tengah muka dan dekat tengah selnya
		if buka.is_empty():
			continue
		buka.sort()
		var nilai: float = buka.size() * lt + (40.0 if q[5] == x.depan else 0.0)
		if terbaik.is_empty() or nilai > terbaik[0]:
			terbaik = [nilai, q, buka[0], lt]
	if terbaik.is_empty():
		return {}
	var q: Array = terbaik[1]
	var naik := KotaDekat.naik(x.s + q[1].x * (q[2] - 1.0) + q[0].x * terbaik[2][2], x.za + q[1].z * (q[2] - 1.0) + q[0].z * terbaik[2][2]) if x.naik < 0.5 else 0.0
	return {"no": no, "ds": ds, "kaca": kaca, "arah": q[3], "pintu": Vector2i(q[3], terbaik[2][1]), "px": terbaik[2][2], "lt": terbaik[3], "W": q[4], "D": x.d if q[3] < 2 else x.w, "q": q, "naik": naik, "data": PackedFloat32Array(), "titik": PackedVector3Array()}


static func bendera(r: Dictionary, kt: Vector2i) -> int:
	return 0 if r.is_empty() or not r["kaca"].has(kt) else 12 if r["pintu"] == kt else 4


# ---------- bahan dan model ----------
func siap(k: KotaDekat, modul: Dictionary, bahan: Dictionary) -> void:
	kota = k
	var b := FileAccess.get_file_as_bytes(F + "Gedung.bin")
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(F + "Gedung.json"))
	_data = b.decompress(int(j["besar"]), FileAccess.COMPRESSION_GZIP)
	for p in j["petak"]:
		_isi["%s.%s" % [p["tema"], p["nama"]]] = p
	_lembar = load(F + "T_Gedung.webp")
	_bahan_kaca = bahan["lobi"].duplicate()
	_bahan_kaca.shader = load("res://shaders/kaca_toko.gdshader")
	_bahan_dalam = bahan["lobi"].duplicate()
	_bahan_dalam.shader = load("res://shaders/muka_dalam.gdshader")
	_mesh_lobi = modul["lobi"][0]
	_bahan_lobi = [bahan["lobi"], bahan["lobi#"]]


var _mesh_lobi: ArrayMesh
var _bahan_lobi: Array = []


static func petak(nama: String) -> Dictionary:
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
		var hasil := {"halang": h["halang"], "orang": h["orang"], "kaca": null}
		for q in [["mesh", 0, kc], ["kaca", kc, int(h["i"])]]:
			if q[2] > q[1]:
				a[Mesh.ARRAY_INDEX] = _data.slice(o + q[1] * 4, o + q[2] * 4).to_int32_array()
				var m := ArrayMesh.new()
				m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
				m.resource_name = nama
				hasil[q[0]] = m
		_petak[nama] = hasil
	return _petak[nama]


static func tema(x: KotaDekat.Gd) -> String:
	return "cyber" if x.kw == 1 else "modern" if x.kw == 2 or (x.g == 1 and KotaDekat.acak(x.n, 101) < 0.55) else "klasik"


## Kerangka gedung di dunia: titik nol di tengah muka depan, +x kanan dilihat dari luar, -z ke dalam.
static func kerangka(x: KotaDekat.Gd, r: Dictionary) -> Transform3D:
	var q: Array = r["q"]
	return x.tr * Transform3D(Basis(q[0], Vector3.UP, q[1]), q[1] * (q[2] - TEPI))


# ---------- denah ----------
## Isi tiap sel: [[nama petak, kolom, baris], ...]. Sel (kolom pintu, 0) selalu lorong masuk; lift di belakangnya, atau di sebelahnya kalau gedungnya dangkal.
static func _denah_lobi(nx: int, nz: int, cx: int, n: int, D := 99.0) -> Array:
	var h := {Vector2i(cx, 0): "l_masuk"}
	var inti := Vector2i(cx, 2) if nz >= 3 else Vector2i(cx, 1) if nz == 2 else Vector2i(cx + (1 if cx < nx - 1 else -1), 0)
	if nx * nz == 1:
		return [["l_meja", 0, 0]]
	if nz > 1 or D > 6.4:                                   # gedung yang sangat dangkal: lobi saja, tanpa lift
		h[inti] = "l_inti"
	var sb := 1 if (KotaDekat.acak(n, 110) < 0.5 and cx < nx - 1) or cx == 0 else -1
	for q in [Vector2i(cx + sb, mini(1, nz - 1)), Vector2i(cx - sb, mini(1, nz - 1)), Vector2i(cx + sb, 0), Vector2i(cx - sb, 0), Vector2i(cx, 1)]:
		if q.x >= 0 and q.x < nx and q.y < nz and not h.has(q):
			h[q] = "l_meja"
			break
	if nz >= 3 and not h.has(Vector2i(cx, 1)):
		h[Vector2i(cx, 1)] = "l_tiang"
	var pilihan := ["l_sofa", "l_kafe", "l_taman", "l_pamer", "l_sofa", "l_tiang"]
	var mulai := int(KotaDekat.acak(n, 111) * 4.0)
	var k := 0
	for j in range(nz):
		for i in range(nx):
			if not h.has(Vector2i(i, j)):
				h[Vector2i(i, j)] = pilihan[(mulai + k) % pilihan.size()]
				k += 1
	return h.keys().map(func(q: Vector2i) -> Array: return [h[q], q.x, q.y])


static func _denah_kantor(nx: int, nz: int, n: int, puncak: bool) -> Array:
	var h := {}
	var inti := Vector2i(nx / 2, nz / 2)
	h[inti] = "k_inti"
	var kerja := ["k_kerja", "k_rapat", "k_kerja", "k_gambar", "k_pantri", "k_kerja", "k_pimpin", "k_santai", "k_lab"] if not puncak else ["k_santai", "k_pantri", "k_pimpin", "k_santai", "k_rapat"]
	var mulai := int(KotaDekat.acak(n, 112) * kerja.size())
	var k := 0
	for j in range(nz):
		for i in range(nx):
			if not h.has(Vector2i(i, j)):
				h[Vector2i(i, j)] = kerja[(mulai + k) % kerja.size()]
				k += 1
	return h.keys().map(func(q: Vector2i) -> Array: return [h[q], q.x, q.y])


## Satu lantai: sel, penghalang langkah, tempat orang, dan kerangkanya. y = tinggi lantai di kerangka gedung.
func _lantai(x: KotaDekat.Gd, tr: Transform3D, W: float, D: float, daftar: Array, tm: String, n: int, y: float, dasar: bool) -> Dictionary:
	var wi := W - 2.0 * TEPI
	var di := D - 2.0 * TEPI
	var nx := 0
	var nz := 0
	for q in daftar:
		nx = maxi(nx, q[1] + 1)
		nz = maxi(nz, q[2] + 1)
	var sel := Vector2(wi / nx, di / nz)
	var sk := sel / 6.0
	var L := {"tr": tr * Transform3D(Basis.IDENTITY, Vector3(0, y, 0)), "W": wi * 0.5, "D": di, "sel": [], "halang": [], "orang": [], "dasar": dasar, "tema": tm, "lift": Vector3.ZERO, "nx": nx, "nz": nz}
	# arah keliling stasiun di kerangka gedung, untuk lantai dasar yang mengikuti lengkung tanah
	var ks := Vector2.ZERO
	if dasar:
		var up := Stasiun.atas(tr.origin)
		var s := Vector3(up.y, -up.x, 0.0)
		ks = Vector2(tr.basis.x.dot(s), -tr.basis.z.dot(s))
	L["ks"] = ks
	for q in daftar:
		var c := Vector2(-wi * 0.5 + (q[1] + 0.5) * sel.x, q[2] * sel.y)
		L["sel"].append([q[0], c])
		var p := petak("%s.%s" % [tm, q[0]])
		for h in p["halang"]:
			var b: Array
			if h[0] > 90.0:
				b = [c.x + h[2] * sk.x, c.x + h[3] * sk.x, c.y + h[4] * sk.y, c.y + h[5] * sk.y]
			else:
				b = [c.x + h[0] * sk.x + h[2], c.x + h[0] * sk.x + h[3], c.y + h[1] * sk.y + h[4], c.y + h[1] * sk.y + h[5]]
			L["halang"].append(b)
		for o in p["orang"]:
			var v := Vector2(o[1], o[2])
			if o[4] < 90.0:
				v += Vector2(o[4], o[5]) * (sk - Vector2.ONE)
			else:
				v *= sk
			L["orang"].append([o[0], c + v, o[3], L["orang"].size() + n * 31, q[0]])
		if String(q[0]).ends_with("_inti"):
			L["lift"] = Vector3(c.x, 0.0, c.y + (1.5 - 3.3) + 3.3 * sk.y)      # muka pintu lift tengah; pusat benda inti di z 3,3
	L["sk"] = sk
	return L


func _gambar(induk: Node3D, L: Dictionary, terbuka: Vector4, tambah: float, jendela: Vector4) -> void:
	var tm: String = L["tema"]
	var kel := {}
	for q in L["sel"]:
		if not kel.has(q[0]):
			kel[q[0]] = []
		kel[q[0]].append(q[1])
	var bhn := []
	for sh in ["gedung_isi", "gedung_sekat"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % sh)
		m.set_shader_parameter("lembar", _lembar)
		m.set_shader_parameter("tinggi", 4.1 if L["dasar"] else TINGGI_KANTOR)
		m.set_shader_parameter("tambah", tambah)
		m.set_shader_parameter("lengkung", Vector3(L["ks"].x, L["ks"].y, 0.5 / Stasiun.R) if L["dasar"] else Vector3.ZERO)
		m.set_shader_parameter("ukuran", Vector4(L["W"], L["D"], 0, 0))
		m.set_shader_parameter("terbuka", terbuka)
		m.set_shader_parameter("jendela", jendela)
		m.set_shader_parameter("warna_lampu", WARNA[tm])
		m.set_shader_parameter("lampu", Vector2(0.73, 0.055) if L["dasar"] else Vector2(0.60, 0.15))
		bhn.append(m)
	L["bahan"] = bhn
	var kotak := AABB(Vector3(-L["W"] - 1.0, -0.5, -L["D"] - 1.0), Vector3(2.0 * L["W"] + 2.0, 6.5, L["D"] + 2.0))
	for nm in kel:
		var p := petak("%s.%s" % [tm, nm])
		for i in range(2):
			var jr: ArrayMesh = p[["mesh", "kaca"][i]]
			if jr == null:
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = jr
			mm.instance_count = kel[nm].size()
			for j in range(kel[nm].size()):
				var c: Vector2 = kel[nm][j]
				mm.set_instance_transform(j, Transform3D(Basis.IDENTITY, Vector3(c.x, 0, -c.y)))
				mm.set_instance_custom_data(j, Color(L["sk"].x, L["sk"].y, c.x, c.y))
			mm.custom_aabb = kotak
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.material_override = bhn[i]
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.name = nm + ["", "_kaca"][i]
			induk.add_child(n)


## Bidang polos yang menutup muka tanpa kaca, atau dinding berjendela di lantai atas. lubang = [[u0, u1, y0, y1], ...] menurut muka: 0 depan, 1 belakang, 2 kiri, 3 kanan.
func _dinding(induk: Node3D, L: Dictionary, H: float, muka_: Array) -> void:
	var vt := PackedVector3Array()
	var uv := PackedVector2Array()
	var c0 := PackedByteArray()
	var c1 := PackedByteArray()
	var ix := PackedInt32Array()
	var W: float = L["W"]
	var D: float = L["D"]
	var tm: String = L["tema"]
	var sl: int = {"klasik": 8, "modern": 8, "cyber": 59}[tm]
	var dasar: Color = {"klasik": Color(0.84, 0.79, 0.68), "modern": Color(0.94, 0.93, 0.90), "cyber": Color(0.62, 0.66, 0.78)}[tm]
	var segi := func(a: Vector3, kn: Vector3, lb: float, tg: float, terang: float, kusen: bool) -> void:     # a = kiri bawah dilihat dari dalam, kn = arah kanan
		var nu := maxi(1, ceili(lb / 1.5))
		var nv := maxi(1, ceili(tg / 1.5))
		for i in range(nu):
			for j in range(nv):
				var q0 := vt.size()
				var lu := lb / nu
				var lv := tg / nv
				for e in [[0, 0], [1, 0], [1, 1], [0, 1]]:
					var p: Vector3 = a + kn * ((i + e[0]) * lu) + Vector3.UP * ((j + e[1]) * lv)
					vt.append(p)
					var su := sl if not kusen else 11
					var t := Vector2(su % 8 + 0.02 + 0.96 * e[0] * lu / 1.5, su / 8 + 0.98 - 0.96 * e[1] * lv / 1.5) / 8.0
					uv.append(t)
					var w := terang * (1.0 if kusen else lerpf(0.78, 1.05, clampf(p.y / H, 0.0, 1.0)))
					var d: Color = (dasar if not kusen else Color(0.55, 0.56, 0.58)).srgb_to_linear() * w
					for v in [d.r, d.g, d.b]:
						c0.append(int(sqrt(clampf(v / 4.0, 0.0, 1.0)) * 255.0 + 0.5))
					c0.append(255)
					c1.append_array([0, 0, 0, 0])
				ix.append_array([q0, q0 + 2, q0 + 1, q0, q0 + 3, q0 + 2])
	for q in muka_:                                          # [nomor muka, [[u0, u1, [y0, y1] atau null], ...]] dengan u di kerangka muka itu, dilihat dari dalam
		var f: int = q[0]
		var a: Vector3 = [Vector3(W, 0, 0.0), Vector3(-W, 0, -D), Vector3(-W, 0, 0.0), Vector3(W, 0, -D)][f]
		var kn: Vector3 = [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK][f]
		var ke: Vector3 = [Vector3.BACK, Vector3.FORWARD, Vector3.LEFT, Vector3.RIGHT][f]      # ke luar
		for r in q[1]:
			var lb: float = r[1] - r[0]
			if r[2] == null:
				segi.call(a + kn * r[0], kn, lb, H, 0.52, false)
				continue
			var y0: float = r[2][0]
			var y1: float = r[2][1]
			var w0: float = r[2][2]
			var w1: float = r[2][3]
			segi.call(a + kn * r[0], kn, lb, y0, 0.52, false)
			segi.call(a + kn * r[0] + Vector3.UP * y1, kn, lb, H - y1, 0.60, false)
			if w0 > 0.01:
				segi.call(a + kn * r[0] + Vector3.UP * y0, kn, w0, y1 - y0, 0.50, false)
				segi.call(a + kn * (r[0] + lb - w1) + Vector3.UP * y0, kn, w1, y1 - y0, 0.50, false)
			# kedalaman kusen: dua sisi, ambang, dan bingkai
			var t := 0.14
			var p0: Vector3 = a + kn * (r[0] + w0) + Vector3.UP * y0
			var p1: Vector3 = a + kn * (r[1] - w1) + Vector3.UP * y0
			segi.call(p0, ke, t, y1 - y0, 0.85, false)
			segi.call(p1 + ke * t, -ke, t, y1 - y0, 0.85, false)
			for e in [[p0 + ke * t, 0.035], [p1 + ke * t - kn * 0.035, 0.035]]:
				segi.call(e[0], kn, e[1], y1 - y0, 0.7, true)
			segi.call(p0 + ke * t, kn, (p1 - p0).length(), 0.035, 0.7, true)
			segi.call(p0 + ke * t + Vector3.UP * (y1 - y0 - 0.035), kn, (p1 - p0).length(), 0.035, 0.7, true)
	if vt.is_empty():
		return
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = vt; ar[Mesh.ARRAY_TEX_UV] = uv; ar[Mesh.ARRAY_CUSTOM0] = c0; ar[Mesh.ARRAY_CUSTOM1] = c1; ar[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
	var n := MeshInstance3D.new()
	n.mesh = m
	var b: ShaderMaterial = L["bahan"][0].duplicate()
	b.shader = load("res://shaders/gedung_dinding.gdshader")
	n.material_override = b
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.name = "Dinding"
	induk.add_child(n)


# ---------- lantai dasar ----------
func _pasang(r: Dictionary) -> Dictionary:
	var x := kota.gedung[r["no"]]
	var tm := tema(x)
	var tr := kerangka(x, r)
	var W: float = r["W"]
	var D: float = r["D"]
	var nx := maxi(1, int((W - 2.0 * TEPI) / SEL))
	var nz := maxi(1, int((D - 2.0 * TEPI) / SEL))
	var cx := clampi(int((r["px"] + W * 0.5) / W * nx), 0, nx - 1)
	var L := _lantai(x, tr, W, D, _denah_lobi(nx, nz, cx, x.n, D), tm, x.n, float(r["naik"]) + 0.03, true)
	var induk := Node3D.new()
	add_child(induk)
	induk.global_transform = L["tr"]
	var jml := [0, 0, 0, 0]
	var ada := [0, 0, 0, 0]
	var muka_ := []
	var H: float = r["ds"] - 0.34 - r["naik"]
	for q in muka(x):
		var f := _muka_lokal(tr, x, q)
		var n := maxi(1, roundi(q[4] / 2.6))
		var lb := []
		for i in range(n):
			jml[f] += 1
			if r["kaca"].has(Vector2i(q[3], i)):
				ada[f] += 1
			else:                                              # dilihat dari dalam urutannya terbalik
				var pj: float = (2.0 * L["W"]) if f < 2 else L["D"]
				lb.append([pj * (1.0 - float(i + 1) / n), pj * (1.0 - float(i) / n), null])
		muka_.append([f, lb])
	_gambar(induk, L, Vector4(float(ada[0]) / jml[0], float(ada[1]) / jml[1], float(ada[2]) / jml[2], float(ada[3]) / jml[3]), H - 4.1, Vector4(0.1, 3.7, 0, 0))
	_dinding(induk, L, H, muka_)
	# kaca muka gedung
	var nk := _muka_kaca(r, _bahan_kaca)
	add_child(nk)
	var g := {"r": r, "induk": induk, "kaca": nk, "L": L, "x": x, "sudut": 0.0}
	_pintu(g)
	return g


## Muka q (arah dunia gedung) di kerangka gedung: 0 depan, 1 belakang, 2 kiri, 3 kanan.
static func _muka_lokal(tr: Transform3D, x: KotaDekat.Gd, q: Array) -> int:
	var n := (tr.basis.inverse() * (x.tr.basis * (q[1] as Vector3)))
	return (0 if n.z > 0.0 else 1) if absf(n.z) > absf(n.x) else (3 if n.x > 0.0 else 2)


func _muka_kaca(r: Dictionary, bahan: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _mesh_lobi
	mm.instance_count = r["data"].size() / 20
	mm.buffer = r["data"]
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = bahan
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


## Pintu geser dua daun di petak pintu, rangkanya selebar petak muka gedung.
func _pintu(g: Dictionary) -> void:
	var r: Dictionary = g["r"]
	var nd := Node3D.new()
	g["induk"].add_child(nd)
	var b: float = g["L"]["ks"].x * r["px"]
	nd.position = Vector3(r["px"], b * b * 0.5 / Stasiun.R, TEPI)
	var m: ShaderMaterial = g["L"]["bahan"][0].duplicate()
	m.shader = load("res://shaders/gedung_pintu.gdshader")
	var k: ShaderMaterial = g["L"]["bahan"][1].duplicate()
	k.shader = load("res://shaders/gedung_pintu_kaca.gdshader")
	var daun := []
	var sk := Vector3(r["lt"] / 2.6, 1, 1)
	for q in ["p_kusen", "p_kiri", "p_kanan"]:
		var p := petak("%s.%s" % [g["L"]["tema"], q])
		var w := Node3D.new()
		nd.add_child(w)
		for e in [["mesh", m], ["kaca", k]]:
			if p[e[0]]:
				var n := MeshInstance3D.new()
				n.mesh = p[e[0]]
				n.material_override = e[1]
				n.scale = sk
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				w.add_child(n)
		daun.append(w)
	g["daun"] = daun
	g["pintu"] = Vector2(r["px"], 0.0)


# ---------- lantai atas ----------
## Perhentian lift gedung itu: lobi, lalu sampai tiga lantai di atasnya (menara di atas podium ikut).
func perhentian(g: Dictionary) -> Array:
	if g.has("henti"):
		return g["henti"]
	var x: KotaDekat.Gd = g["x"]
	var calon := []                                           # [tinggi, gedung, lantai, tinggi lantai]
	var daftar := [x]
	for y in kota.gedung:
		if y.naik > 1.0 and y.g in [0, 1, 13] and absf(y.s - x.s) < x.w * 0.5 and absf(y.za - x.za) < x.d * 0.5 and minf(y.w, y.d) > SEMPIT + 0.4:
			daftar.append(y)
	for y: KotaDekat.Gd in daftar:
		var t := KotaDekat.tata(y.g, y.n, y.w, y.t, y.p1, y.naik > 1.0, y.kw)
		var nf := int(floor((y.t - (1.2 if y.g == 13 else 0.5) - t["ds"]) / t["fh"] + 0.001))
		if int((y.w - 2.0 * TEPI) / SEL) * int((y.d - 2.0 * TEPI) / SEL) < 2 or t["fh"] < TINGGI_KANTOR + 0.25:
			continue
		for f in range(nf):
			calon.append([y.naik - x.naik + t["ds"] + f * t["fh"], y, f, t])
	calon.sort_custom(func(a, b) -> bool: return a[0] < b[0])
	var h := [{"nama": "Lobby", "y": 0.0}]
	if not calon.is_empty():
		var ambil := [calon[int(calon.size() * 0.35)], calon[int(calon.size() * 0.7)], calon[-1]]
		var tadi = null
		for i in range(3):
			var c: Array = ambil[i]
			if tadi == c:
				continue
			tadi = c
			var nomor := calon.find(c) + 2
			h.append({"nama": "Sky Lounge" if i == 2 and calon.size() > 3 else PENYEWA[(x.n + i * 3) % 8], "nomor": nomor, "y": c[0], "x": c[1], "f": c[2], "t": c[3], "puncak": i == 2 and calon.size() > 3})
	g["henti"] = h
	return h


func _pasang_atas(g: Dictionary, h: Dictionary) -> Dictionary:
	var x: KotaDekat.Gd = h["x"]
	var t: Dictionary = h["t"]
	var q: Array = muka(x)[g["r"]["arah"]]
	var tr := x.tr * Transform3D(Basis(q[0], Vector3.UP, q[1]), q[1] * (q[2] - TEPI - 0.12))
	var W: float = q[4] - 0.24
	var D: float = (x.d if q[3] < 2 else x.w) - 0.24
	var nx := maxi(1, int((W - 2.0 * TEPI) / SEL))
	var nz := maxi(1, int((D - 2.0 * TEPI) / SEL))
	var L := _lantai(x, tr, W, D, _denah_kantor(nx, nz, x.n + h["f"] * 7, h["puncak"]), tema(x), x.n + h["f"], t["ds"] + h["f"] * t["fh"] + 0.06, false)
	var induk := Node3D.new()
	add_child(induk)
	induk.global_transform = L["tr"]
	var no := kota.gedung.find(x)
	var muka_ := []
	var buka := [0.0, 0.0, 0.0, 0.0]
	for m in muka(x):
		var f := _muka_lokal(tr, x, m)
		var tt := KotaDekat.tata(x.g, x.n, m[4], x.t, x.p1, x.naik > 1.0, x.kw)
		var n: int = tt["nb"]
		var pj: float = (2.0 * L["W"]) if f < 2 else L["D"]
		var lb := []
		for i in range(n):
			var u: float = -m[4] * 0.5 + (i + 0.5) * tt["bay"]
			var p: Vector3 = m[1] * (m[2] + 0.5) + m[0] * u
			var h_ := kota._tertutup(x.s + p.x, x.za + p.z, no) - x.naik
			var u0 := pj * (1.0 - float(i + 1) / n)
			var u1 := pj * (1.0 - float(i) / n)
			if h_ > tt["ds"] + (h["f"] + 0.75) * tt["fh"]:
				lb.append([u0, u1, null])
				continue
			buka[f] += 1.0 / n
			var nm: String = KotaDekat.NAMA[KotaDekat.petak_kw(x.kw, tt["lembar"], x.n, i, h["f"]) if x.kw > 0 else tt["lembar"]]
			var bk: Vector3 = KotaDekat.BUKAAN[nm]
			var ac: Vector2 = KotaDekat.ACUAN[nm]
			var tepi: float = (u1 - u0) * (0.5 - bk.x / ac.x)
			lb.append([u0, u1, [maxf(bk.y / ac.y * tt["fh"] - 0.06, 0.12), minf(bk.z / ac.y * tt["fh"] - 0.06, TINGGI_KANTOR - 0.08), maxf(tepi, 0.02), maxf(tepi, 0.02)]])
		muka_.append([f, lb])
	_gambar(induk, L, Vector4(buka[0], buka[1], buka[2], buka[3]), 0.0, Vector4(0.8, 2.6, 0, 0))
	_dinding(induk, L, TINGGI_KANTOR, muka_)
	L["induk"] = induk
	return L


# ---------- langkah ----------
static func lokal(L: Dictionary, p: Vector3) -> Vector2:
	var q := (L["tr"] as Transform3D).affine_inverse() * p
	return Vector2(q.x, -q.z)


static func _tinggi(L: Dictionary, q: Vector2) -> float:
	if not L["dasar"]:
		return 0.0
	var s: float = (q - Vector2(0.0, L["D"] * 0.5)).dot(L["ks"])
	return s * s * 0.5 / Stasiun.R


## 0 = tertahan, 1 = lantai, 2 = jalur pintu.
func boleh(L: Dictionary, q: Vector2, g: Dictionary) -> int:
	if L["dasar"]:
		var p: Vector2 = g["pintu"]
		if absf(q.x - p.x) < 0.98 * g["r"]["lt"] / 2.6 - JARI and q.y > -1.4 and q.y < 0.42:
			return 2
		if absf(q.x - p.x) < 1.25 * g["r"]["lt"] / 2.6 and q.y > -1.4 and q.y < -0.28:      # di depan pintu, digeser ke tengah oleh _bantu
			return 2
	if absf(q.x) > L["W"] - JARI - 0.06 or q.y < JARI + 0.06 or q.y > L["D"] - JARI - 0.06:
		return 0
	for b in L["halang"]:
		if q.x > b[0] - JARI and q.x < b[1] + JARI and q.y > b[2] - JARI and q.y < b[3] + JARI:
			if Vector2(maxf(maxf(b[0] - q.x, q.x - b[1]), 0.0), maxf(maxf(b[2] - q.y, q.y - b[3]), 0.0)).length() < JARI:
				return 0
	return 1


func _dekat(p: Vector3, batas: float) -> Dictionary:
	var h := {}
	for no in _ada:
		var g: Dictionary = _ada[no]
		var d: float = (lokal(g["L"], p) - (g["pintu"] as Vector2)).length()
		if d < batas and absf(((g["L"]["tr"] as Transform3D).affine_inverse() * p).y) < 3.0:
			batas = d
			h = g
	return h


func langkah(delta: float, gerak: Vector3) -> bool:
	if _gelap > 0.0 and not kini.is_empty():
		return true
	var pos := pemain.global_position
	if kini.is_empty():
		if not pemain.berpijak or gerak.length() < 0.3:
			return false
		var g := _dekat(pos, 2.0)
		if g.is_empty():
			return false
		var L: Dictionary = g["L"]
		var q := _bantu(g, lokal(L, pos + gerak * delta), gerak, delta)
		var ke_dalam: Vector3 = -(L["tr"] as Transform3D).basis.z
		if boleh(L, q, g) != 2 or q.y < -0.55 or gerak.normalized().dot(ke_dalam) < 0.25 or g["sudut"] < 0.55:
			return false
		kini = g
		lantai = L
		_masuk()
	var L := lantai
	var q0 := lokal(L, pos)
	var q1 := _bantu(kini, lokal(L, pos + gerak * delta), gerak, delta) if L["dasar"] else lokal(L, pos + gerak * delta)
	if boleh(L, q1, kini) == 0:
		if boleh(L, Vector2(q1.x, q0.y), kini) > 0:
			q1 = Vector2(q1.x, q0.y)
		elif boleh(L, Vector2(q0.x, q1.y), kini) > 0:
			q1 = Vector2(q0.x, q1.y)
		else:
			q1 = q0
	pemain.global_position = L["tr"] * Vector3(q1.x, _tinggi(L, q1) + 0.012, -q1.y)
	pemain.velocity = gerak
	pemain.berpijak = true
	if L["dasar"] and q1.y < -0.60:
		keluar()
	return true


func _bantu(g: Dictionary, q: Vector2, gerak: Vector3, delta: float) -> Vector2:
	var a: float = q.x - g["pintu"].x
	var z: Vector3 = (g["L"]["tr"] as Transform3D).basis.z
	if gerak.length() > 0.3 and absf(a) < 1.3 and q.y > -0.9 and q.y < 0.7 and absf(gerak.normalized().dot(z)) > 0.72:
		return q - Vector2(clampf(a, -2.5 * delta, 2.5 * delta), 0.0)
	return q


func _masuk() -> void:
	if _dalam:
		_dalam.queue_free()
	_dalam = _muka_kaca(kini["r"], _bahan_dalam)
	_bahan_dalam.set_shader_parameter("buka", 1.0)
	add_child(_dalam)
	_t_orang = 0.0


func keluar() -> void:
	if lantai.has("x"):
		_kotak(lantai["x"], true)
	kini = {}
	lantai = {}
	_tuju = {}
	_gelap = 0.0
	if _tirai:
		_tirai.visible = false
	for n in [_dalam, _atas]:
		if n:
			n.queue_free()
	_dalam = null
	_atas = null
	_t_orang = 0.0


## Letakkan pemain di lantai itu, di depan lift atau di titik q (dipakai uji dan foto).
func taruh(g: Dictionary, i := 0, q := Vector2(1e9, 0)) -> void:
	keluar()
	kini = g
	_masuk()
	_pindah_lantai(perhentian(g)[i])
	if q.x < 1e8:
		pemain.global_position = lantai["tr"] * Vector3(q.x, _tinggi(lantai, q) + 0.012, -q.y)
		pemain._tegakkan()


## Kotak polos di balik modul gedung dilepas selama pemain berada di salah satu lantai atasnya.
func _kotak(x: KotaDekat.Gd, tampil: bool) -> void:
	kota.peta._set["gedung_flat"]["jauh"].warna(x.i, Color(x.warna.r if tampil else -1.0, x.warna.g, x.warna.b, x.n / 1024.0 + 1.0 + 2.0 * x.kw))


func _pindah_lantai(h: Dictionary) -> void:
	if _atas:
		_atas.queue_free()
		_atas = null
	if lantai.has("x"):
		_kotak(lantai["x"], true)
	if h["y"] == 0.0:
		lantai = kini["L"]
	else:
		lantai = _pasang_atas(kini, h)
		_atas = lantai["induk"]
		lantai["x"] = h["x"]
		_kotak(h["x"], false)
	kini["di"] = perhentian(kini).find(h)
	var l: Vector3 = lantai["lift"]
	var q := Vector2(l.x, maxf(l.z - 0.75, 0.42))
	pemain.global_position = lantai["tr"] * Vector3(q.x, _tinggi(lantai, q) + 0.012, -q.y)
	pemain._tegakkan()
	_t_orang = 0.0


# ---------- lift ----------
func aksi() -> Array:
	if kini.is_empty() or _gelap > 0.0 or lantai["lift"] == Vector3.ZERO:
		return []
	var q := lokal(lantai, pemain.global_position)
	var l: Vector3 = lantai["lift"]
	if absf(q.x - l.x) > 2.3 or q.y > l.z + 0.1 or q.y < l.z - 1.7:
		return []
	var h := perhentian(kini)
	if h.size() < 2:
		return []
	var i: int = (int(kini.get("di", 0)) + 1) % h.size()
	return ["lift_gedung", Bahasa.t("Lift turun ke lobi") if i == 0 else Bahasa.t("Lift naik ke lantai %d, %s") % [h[i]["nomor"], h[i]["nama"]]]


func lakukan() -> bool:
	if aksi().is_empty():
		return false
	var h := perhentian(kini)
	_tuju = h[(int(kini.get("di", 0)) + 1) % h.size()]
	_gelap = 0.001
	return true


# ---------- tiap bingkai ----------
func perbarui(dt: float, p: Vector3, jarak: float, aktif: Array, daftar: Dictionary) -> void:
	for m in [_bahan_lobi[0], _bahan_lobi[1], _bahan_kaca, _bahan_dalam]:
		m.set_shader_parameter("titik_toko", p if lantai.is_empty() or lantai["dasar"] else kini["r"]["titik"][0])
		m.set_shader_parameter("jarak_toko", jarak)
	var pakai := {}
	for q in aktif:
		for r in daftar.get(q, []):
			var d := 1e9
			for v in r["titik"]:
				d = minf(d, v.distance_to(p))
			if d < jarak or (not kini.is_empty() and kini["r"]["no"] == r["no"]):
				pakai[r["no"]] = true
				if not _ada.has(r["no"]):
					_ada[r["no"]] = _pasang(r)
	for no in _ada.keys():
		if not pakai.has(no):
			if not kini.is_empty() and kini["r"]["no"] == no:
				continue
			_ada[no]["induk"].queue_free()
			_ada[no]["kaca"].queue_free()
			_ada.erase(no)


func detak(dt: float) -> void:
	if pemain == null:
		return
	var p := pemain.global_position
	if not kini.is_empty() and _gelap <= 0.0 and (pemain.kendaraan or absf(((lantai["tr"] as Transform3D).affine_inverse() * p).y) > 4.0 or lokal(lantai, p).y < -3.0 or absf(lokal(lantai, p).x) > lantai["W"] + 3.0):
		keluar()                                             # dipindah ke tempat lain (tur, peta)
	for no in _ada:                                          # pintu geser otomatis
		var g: Dictionary = _ada[no]
		var d: float = (lokal(g["L"], p) - (g["pintu"] as Vector2)).length() if kini.is_empty() or (kini["r"]["no"] == no and lantai["dasar"]) else 99.0
		var tj := 1.0 if d < 2.6 and not pemain.kendaraan else 0.0
		if g["sudut"] != tj:
			g["sudut"] = move_toward(g["sudut"], tj, dt * 1.9)
			var e: float = smoothstep(0.0, 1.0, g["sudut"]) * 0.92 * g["r"]["lt"] / 2.6
			g["daun"][1].position.x = -e
			g["daun"][2].position.x = e
	if _gelap > 0.0:
		_layar_lift(dt)


func _layar_lift(dt: float) -> void:
	if _tirai == null:
		var c := CanvasLayer.new()
		c.layer = 60
		add_child(c)
		_tirai = ColorRect.new()
		_tirai.color = Color(0.01, 0.01, 0.012)
		_tirai.set_anchors_preset(Control.PRESET_FULL_RECT)
		_tirai.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.add_child(_tirai)
	var t0 := _gelap
	_gelap += dt
	_tirai.visible = true
	_tirai.modulate.a = clampf(minf(_gelap / 0.45, (2.0 - _gelap) / 0.5), 0.0, 1.0)
	if t0 < 0.7 and _gelap >= 0.7 and not _tuju.is_empty():
		_pindah_lantai(_tuju)
		pesan.emit(Bahasa.t("Lobi") if _tuju["y"] == 0.0 else Bahasa.t("Lantai %d: %s") % [_tuju["nomor"], _tuju["nama"]])
		_tuju = {}
	if _gelap > 2.0:
		_gelap = 0.0
		_tirai.visible = false


# ---------- orang di dalam ----------
static func ramai(h: float, lobi: bool) -> float:
	var kerja := smoothstep(7.0, 9.0, h) * (1.0 - smoothstep(17.5, 20.0, h))
	return 0.16 + 0.44 * kerja if lobi else 0.05 + 0.62 * kerja


## Diperbarui dua kali sedetik: [s, za, arah, sikap, laju, fase, tokoh, benih, naik].
func orang(dt: float, kali: float) -> Array:
	_t_orang -= dt
	if _t_orang > 0.0:
		return tamu
	_t_orang = 0.5
	tamu = []
	for no in _ada:
		_orang_lantai(_ada[no]["L"], ramai(jam, true) * kali)
	if not lantai.is_empty() and not lantai["dasar"]:
		_orang_lantai(lantai, ramai(jam, false) * kali)
	return tamu


func _orang_lantai(L: Dictionary, am: float) -> void:
	var tr: Transform3D = L["tr"]
	for o in L["orang"]:
		var n: int = o[3]
		if KotaDekat.acak(n, 120) > (am if o[0] != "layan" else maxf(am * 2.0, 0.5)):
			continue
		var q: Vector2 = o[1]
		var w := tr * Vector3(q.x, _tinggi(L, q), -q.y)
		var k := Stasiun.koord(w)
		var a := deg_to_rad(float(o[2]))
		# sikap petak: 0 derajat = menghadap ke dalam (+z petak)
		var hd3 := tr.basis * Vector3(sin(a), 0.0, -cos(a))
		var up := Stasiun.atas(w)
		var hd := atan2(hd3.dot(Vector3(up.y, -up.x, 0.0)), hd3.z)
		tamu.append([fposmod(k.x, Stasiun.KEL), k.y, hd, _sikap(o[0], o[4], KotaDekat.acak(n, 121)), 0.0, KotaDekat.acak(n, 122), int(KotaDekat.acak(n, 123) * 14.0), n & 255, k.z - kota.peta.tinggi(k.x, k.y)])


## Yang duduk di meja kerja mengetik, yang di kafe makan atau minum, penjaga kafe bekerja di mejanya.
static func _sikap(jenis: String, petak_: String, a: float) -> int:
	match jenis:
		"sofa":
			return 2
		"layan":
			return Orang.LAYAN if a < 0.75 else 1
		"duduk":
			if petak_ in ["k_kerja", "k_gambar", "k_pimpin", "k_lab", "l_meja"]:
				return Orang.KETIK if a < 0.8 else 2
			return Orang.MAKAN if petak_ in ["l_kafe", "k_pantri"] and a < 0.65 else 2
	return 1 if a < 0.5 else 3
