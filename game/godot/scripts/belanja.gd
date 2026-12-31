class_name Belanja
extends Node3D
## Masuk ke toko dan mengambil barang. Pintu terbuka saat didekati; di dalam, langkah pemain dihitung di kerangka toko itu sendiri
## (petak 10 cm "halang" dari Blender), jadi tidak ada tabrakan fisika tambahan di seluruh kota. Barang sementara gratis: harganya kolom ke-2 di BARANG.

signal pesan(teks: String)

const JARI := 0.24
const JANGKAU := 1.9
## id -> [nama, harga, rupa di tangan]. Sistem uang nanti cukup mengisi harga dan memeriksa bisa_bayar().
const BARANG := {
	"apel": ["Apel", 0, "apel"], "jeruk": ["Jeruk", 0, "jeruk"], "pir": ["Pir", 0, "pir"], "lemon": ["Lemon", 0, "lemon"], "anggur": ["Anggur", 0, "anggur"],
	"kopi": ["Kopi hangat", 0, "kopi"], "biji_kopi": ["Biji kopi", 0, "toples"], "sirup": ["Sirup", 0, "botol"], "roti": ["Roti", 0, "roti"], "kue": ["Kue", 0, "kue"],
	"sereal": ["Sereal", 0, "dus"], "mi": ["Mi kering", 0, "dus"], "sup": ["Sup kaleng", 0, "kaleng"], "jagung_kaleng": ["Jagung kaleng", 0, "kaleng"], "minyak": ["Minyak goreng", 0, "botol"], "selai": ["Selai", 0, "toples"],
	"plester": ["Plester luka", 0, "obat"], "vitamin": ["Vitamin", 0, "obat"], "antiseptik": ["Antiseptik", 0, "botol"], "salep": ["Salep", 0, "toples"],
	"sekrup": ["Sekrup sekotak", 0, "dus"], "cat": ["Cat kaleng", 0, "kaleng"], "pelumas": ["Pelumas", 0, "botol"], "palu": ["Palu", 0, "alat"],
	"buku": ["Buku", 0, "buku"], "baju": ["Baju", 0, "baju"], "bunga": ["Seikat bunga", 0, "bunga"], "vas": ["Benih bunga", 0, "toples"],
	"sampo": ["Sampo", 0, "botol"], "sabun": ["Sabun cuci", 0, "dus"], "handuk": ["Handuk", 0, "baju"], "cincin": ["Cincin", 0, "cincin"], "paket": ["Kotak surat", 0, "dus"],
}
## Isi rak yang sama berarti barang yang berbeda di tiap jenis toko.
const ARTI := {
	"makan": {"botol": ["sirup"], "toples": ["biji_kopi"], "dus": ["biji_kopi"]}, "roti": {"dus": ["kue"]}, "pangan": {"dus": ["sereal", "mi"], "kaleng": ["sup", "jagung_kaleng"], "botol": ["minyak", "sirup"], "toples": ["selai"]},
	"apotek": {"dus": ["plester", "vitamin"], "botol": ["antiseptik"], "toples": ["salep"], "kaleng": ["vitamin"]}, "perkakas": {"dus": ["sekrup"], "kaleng": ["cat"], "botol": ["pelumas"], "alat": ["palu"], "toples": ["sekrup"]},
	"busana": {"lipat": ["baju"], "dus": ["baju"]}, "bunga": {"toples": ["vas"]}, "cukur": {"botol": ["sampo"], "dus": ["sabun"], "toples": ["sampo"]}, "cuci": {"lipat": ["handuk"], "dus": ["sabun"], "botol": ["sabun"]},
	"layanan": {"dus": ["paket"], "kaleng": ["paket"], "botol": ["paket"], "toples": ["paket"]}, "buku": {"dus": ["buku"]},
}

static var tambahan := {}                                 # barang yang bukan dari toko

var peta: Peta
var pemain: CharacterBody3D
var kini: Dictionary = {}                                 # toko yang sedang dimasuki
var _dalam: Node3D = null
var _pintu_o := Vector3.ZERO
var _sudut := 0.0
var _halang := {}
var _sasar: Array = []                                     # barang yang sedang dilihat: [jenis, id]
var _t := 0.0
var _tangan: MeshInstance3D
var _bahan_tangan: ShaderMaterial
var _t_tangan := 9.0


func pasang(p: Peta, pm: CharacterBody3D) -> void:
	peta = p
	pemain = pm
	pemain.belanja = self


# ---------- kerangka toko ----------
## Letak p di toko T: x sepanjang muka, y ke dalam, dalam meter model (x -2,1..2,1).
static func lokal(T: Dictionary, p: Vector3) -> Vector2:
	var q := (T["tr"] as Transform3D).affine_inverse() * p
	return Vector2(q.x, -q.z)


static func _skala(T: Dictionary) -> Vector2:
	var b: Basis = T["tr"].basis
	return Vector2(b.x.length(), b.z.length())


func _petak(T: Dictionary) -> PackedByteArray:
	var j: int = T["jenis"]
	if not _halang.has(j):
		_halang[j] = Marshalls.base64_to_raw(peta.kota.isi.data(j)["halang"])
	return _halang[j]


## Boleh berdiri di sini? 0 = tidak, 1 = lantai toko, 2 = jalur pintu.
func boleh(T: Dictionary, p: Vector2) -> int:
	var sk := _skala(T)
	var dt: Dictionary = peta.kota.isi.data(T["jenis"])
	for k in T["kaca"]:
		var a: float = p.x if k["sisi"] == 0 else p.y
		var z: float = p.y if k["sisi"] == 0 else p.x + 2.1
		var sa := sk.x if k["sisi"] == 0 else sk.y
		var sz := sk.y if k["sisi"] == 0 else sk.x
		var q: Array = k["pintu"]
		if a * sa > q[0] * sa + JARI - 0.04 and a * sa < q[1] * sa - JARI + 0.04 and z * sz > -1.2 and z < k["menjorok"] + (JARI + 0.12) / sz:
			return 2
	var D: float = dt["D"]
	if absf(p.x) * sk.x > 2.1 * sk.x - JARI or p.y * sk.y > D * sk.y - JARI or p.y * sk.y < 0.16 + JARI:
		return 0
	for k in T["kaca"]:
		var a: float = p.x if k["sisi"] == 0 else p.y
		var z: float = p.y if k["sisi"] == 0 else p.x + 2.1
		var sa := sk.x if k["sisi"] == 0 else sk.y
		var sz := sk.y if k["sisi"] == 0 else sk.x
		var q: Array = k["pintu"]
		if z * sz < 0.16 + JARI:
			return 0
		if k["menjorok"] * sz > 0.5 and z * sz < k["menjorok"] * sz + JARI and a * sa > (q[0] - 0.32) * sa - JARI and a * sa < (q[1] + 0.32) * sa + JARI:
			return 0
		if (k["etalase"] or (T["jenis"] < 11 and k["modul"] != "toko_b")) and z * sz < 0.90 * (sk.y if T["jenis"] < 11 else 1.0) + JARI:
			var kn: bool = q[0] + q[1] > (0.0 if k["sisi"] == 0 else 4.2)
			var tg := 0.0 if k["sisi"] == 0 else 2.1
			if (a < tg + 0.34 + JARI / sa) if kn else (a > tg - 0.34 - JARI / sa):
				return 0
	var g := _petak(T)
	var nz := g.size() / 42
	var rx := JARI / sk.x
	var rz := JARI / sk.y
	for i in range(int(floor((p.y - rz) * 10.0)), int(floor((p.y + rz) * 10.0)) + 1):
		for j in range(int(floor((p.x + 2.1 - rx) * 10.0)), int(floor((p.x + 2.1 + rx) * 10.0)) + 1):
			if i < 0 or j < 0 or i >= nz or j >= 42 or g[i * 42 + j] == 0:
				continue
			var d := Vector2(maxf(absf(j * 0.1 + 0.05 - 2.1 - p.x) - 0.05, 0.0) * sk.x, maxf(absf(i * 0.1 + 0.05 - p.y) - 0.05, 0.0) * sk.y)
			if d.length() < JARI:
				return 0
	return 1


## Pintu terdekat di depan pemain: [toko, muka, jarak].
func _pintu_dekat(p: Vector3, batas: float) -> Array:
	var b: Array = []
	for T in peta.kota.isi.terpasang():
		if (T["o"] as Vector3).distance_to(p) > 9.0:
			continue
		var q := lokal(T, p)
		var sk := _skala(T)
		for k in T["kaca"]:
			var c: float = (k["pintu"][0] + k["pintu"][1]) * 0.5
			var d := Vector2((q.x - c) * sk.x, (q.y - k["menjorok"]) * sk.y) if k["sisi"] == 0 else Vector2((q.y - c) * sk.y, (q.x + 2.1 - k["menjorok"]) * sk.x)
			if d.length() < batas:
				batas = d.length()
				b = [T, k, batas]
	return b


# ---------- langkah ----------
## Dipanggil player.gd tiap denyut fisika; true = letak pemain sudah diatur di sini.
func langkah(delta: float, gerak: Vector3) -> bool:
	if peta == null or KotaDekat.jarak_toko <= 0.0:
		return false
	var pos := pemain.global_position
	if kini.is_empty():
		if not pemain.berpijak or gerak.length() < 0.3:
			return false
		var d := _pintu_dekat(pos, 1.9)
		if d.is_empty():
			return false
		var T: Dictionary = d[0]
		var q := _bantu(T, lokal(T, pos + gerak * delta), gerak, delta)
		if boleh(T, q) != 2 or not _di_ambang(T, d[1], q, gerak):
			return false
		_masuk(T)
	var T := kini
	var sk := _skala(T)
	var q0 := lokal(T, pos)
	var q1 := _bantu(T, lokal(T, pos + gerak * delta), gerak, delta)
	if boleh(T, q1) == 0:
		if boleh(T, Vector2(q1.x, q0.y)) > 0:
			q1 = Vector2(q1.x, q0.y)
		elif boleh(T, Vector2(q0.x, q1.y)) > 0:
			q1 = Vector2(q0.x, q1.y)
		else:
			q1 = q0
	var g: Vector3 = T["tr"] * Vector3(q1.x, 0.012, -q1.y)
	pemain.global_position = g
	pemain.velocity = gerak
	pemain.berpijak = true
	for k in T["kaca"]:                                     # lewat 0,45 m di luar muka toko: kembali ke jalan
		if (q1.y * sk.y if k["sisi"] == 0 else (q1.x + 2.1) * sk.x) < -0.45:
			keluar()
			return true
	return true


## Pintu selebar satu meter mudah terlewat: langkah yang jelas menuju atau meninggalkan pintu digeser halus ke tengahnya.
func _bantu(T: Dictionary, q: Vector2, gerak: Vector3, delta: float) -> Vector2:
	var sk := _skala(T)
	var b: Basis = T["tr"].basis
	if gerak.length() < 0.3:
		return q
	for k in T["kaca"]:
		var arah := -b.z.normalized() if k["sisi"] == 0 else b.x.normalized()
		var c: float = (k["pintu"][0] + k["pintu"][1]) * 0.5
		var a := (q.x - c) * sk.x if k["sisi"] == 0 else (q.y - c) * sk.y
		var z := q.y * sk.y if k["sisi"] == 0 else (q.x + 2.1) * sk.x
		var dl: float = k["menjorok"] * (sk.y if k["sisi"] == 0 else sk.x)
		if absf(a) < 0.95 and z > -0.75 and z < dl + 0.7 and absf(gerak.normalized().dot(arah)) > 0.72:
			var g := clampf(a, -3.5 * delta, 3.5 * delta)
			return q - (Vector2(g / sk.x, 0.0) if k["sisi"] == 0 else Vector2(0.0, g / sk.y))
	return q


func _di_ambang(T: Dictionary, k: Dictionary, q: Vector2, gerak: Vector3) -> bool:
	var sk := _skala(T)
	var z := q.y * sk.y if k["sisi"] == 0 else (q.x + 2.1) * sk.x
	var b: Basis = T["tr"].basis
	var arah := -b.z.normalized() if k["sisi"] == 0 else b.x.normalized()
	return z > -0.44 and gerak.normalized().dot(arah) > 0.25


func _masuk(T: Dictionary) -> void:
	kini = T
	T["buka"] = maxf(T["buka"], 0.8)                         # toko yang tutup menyalakan lampunya saat ada yang masuk
	peta.kota.isi.nyalakan(T)
	if _dalam:
		_dalam.queue_free()
	_dalam = peta.kota.isi.tampil_dalam(T)


func keluar() -> void:
	kini = {}
	_sasar = []
	if _dalam:
		_dalam.queue_free()
		_dalam = null


## Letakkan pemain di dalam toko T, sekitar 1,3 m dari pintunya (dipakai uji dan foto).
func taruh(T: Dictionary, q: Vector2) -> void:
	_masuk(T)
	pemain.global_position = T["tr"] * Vector3(q.x, 0.012, -q.y)
	pemain._tegakkan()


# ---------- tiap bingkai ----------
func perbarui(dt: float) -> void:
	if peta == null or peta.kota.isi == null:
		return
	if not kini.is_empty() and (pemain.kendaraan or lokal(kini, pemain.global_position).length() > 14.0):      # dipindah ke tempat lain (tur, peta)
		keluar()
	_t -= dt
	var d: Array = [] if pemain.kendaraan or KotaDekat.jarak_toko <= 0.0 else _pintu_dekat(pemain.global_position, 1.7 if kini.is_empty() else 1.35)
	var tuju := 0.0
	if not d.is_empty() and (kini.is_empty() or d[0]["o"] == kini["o"]):
		var o: Vector3 = d[1]["o"]
		if o == _pintu_o or _sudut < 0.02:
			_pintu_o = o
			tuju = 1.42
	var lama := _sudut
	_sudut = lerpf(_sudut, tuju, 1.0 - exp(-dt * (5.5 if tuju > 0.0 else 3.0)))
	if tuju == 0.0 and _sudut < 0.004:
		_sudut = 0.0
	if _sudut != lama:
		peta.kota.isi.buka_pintu(_pintu_o, _sudut)
	if _t <= 0.0:
		_t = 0.1
		_sasar = _lihat() if not kini.is_empty() else []
	_gerak_tangan(dt)


## Barang di garis pandang, paling jauh JANGKAU: [jenis, id].
func _lihat() -> Array:
	var kam: Node3D = pemain.ray                            # sama dengan mata di layar biasa, tangan kanan di headset
	var inv: Transform3D = (kini["tr"] as Transform3D).affine_inverse()
	var o: Vector3 = inv * kam.global_position
	var r: Vector3 = inv.basis * -kam.global_basis.z
	o.z = -o.z
	r.z = -r.z
	var dt: Dictionary = peta.kota.isi.data(kini["jenis"])
	var jr := JANGKAU
	var hasil: Array = []
	for i in range(dt["barang"].size()):
		var b: Array = dt["barang"][i]
		var t0 := 0.0
		var t1 := jr
		for s in range(3):
			var a: float = b[1 + s * 2] - 0.03
			var c: float = b[2 + s * 2] + 0.03
			if absf(r[s]) < 1e-6:
				if o[s] < a or o[s] > c:
					t1 = -1.0
				continue
			var u: float = (a - o[s]) / r[s]
			var v: float = (c - o[s]) / r[s]
			t0 = maxf(t0, minf(u, v))
			t1 = minf(t1, maxf(u, v))
		if t0 <= t1 and t0 < jr:
			jr = t0
			var h: Vector3 = o + r * t0
			hasil = [b[0], arti(dt["nama"], b[0], i * 31 + int(floor(h.x * 2.2)) * 7 + int(floor(h.z * 2.2)))]
	return hasil


static func arti(toko: String, jenis: String, acak: int) -> String:
	if jenis == "kasir":
		return ""
	var a: Array = ARTI.get(toko, {}).get(jenis, [jenis if jenis != "lipat" else "baju"])
	var id: String = a[posmod(acak, a.size())]
	return id if BARANG.has(id) else ""


## Tulisan ajakan untuk layar: [aksi, teks], kosong bila tidak ada.
func aksi() -> Array:
	if kini.is_empty() or _sasar.is_empty():
		return []
	if _sasar[0] == "kasir":
		return ["kasir", "Lihat tas belanja"]
	if _sasar[1] == "":
		return []
	return ["ambil", "Ambil %s" % String(BARANG[_sasar[1]][0]).to_lower() + ("" if BARANG[_sasar[1]][1] == 0 else ", %d" % BARANG[_sasar[1]][1])]


func lakukan() -> bool:
	var a := aksi()
	if a.is_empty():
		return false
	if a[0] == "kasir":
		pesan.emit(isi_tas())
		return true
	return ambil(_sasar[1])


## Belum ada uang: semua boleh diambil. Sistem harga nanti cukup mengganti fungsi ini.
func bisa_bayar(_id: String) -> bool:
	return true


func ambil(id: String) -> bool:
	if not BARANG.has(id) or not bisa_bayar(id):
		return false
	GameState.tas[id] = int(GameState.tas.get(id, 0)) + 1
	pesan.emit("%s masuk tas. Gratis." % BARANG[id][0])
	_pegang(BARANG[id][2])
	return true


static func isi_tas() -> String:
	if GameState.tas.is_empty():
		return "Tas masih kosong. Lihat barang di rak lalu tekan E."
	var a := PackedStringArray()
	for id in GameState.tas:
		var q: Array = BARANG.get(id, tambahan.get(id, []))
		if not q.is_empty():
			a.append("%s x%d" % [q[0], int(GameState.tas[id])])
	return "Tas: " + ", ".join(a)


# ---------- barang di tangan ----------
func _pegang(rupa: String) -> void:
	var isi := peta.kota.isi
	var no := isi.nomor_rupa(rupa)
	if no < 0:
		return
	if _tangan == null:
		_bahan_tangan = ShaderMaterial.new()
		_bahan_tangan.shader = load("res://shaders/toko.gdshader")
		_bahan_tangan.set_shader_parameter("lembar", isi._lembar)
		_tangan = MeshInstance3D.new()
		_tangan.material_override = _bahan_tangan
		_tangan.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pemain.camera.add_child(_tangan)
	_tangan.mesh = isi._model(no, 0)
	_t_tangan = 0.0


func _gerak_tangan(dt: float) -> void:
	if _tangan == null:
		return
	_t_tangan += dt
	_tangan.visible = _t_tangan < 1.9
	if not _tangan.visible:
		return
	var naik := smoothstep(0.0, 0.28, _t_tangan) * (1.0 - smoothstep(1.45, 1.9, _t_tangan))
	_tangan.position = Vector3(0.18, -0.40 + 0.20 * naik, -0.50)
	_tangan.rotation = Vector3(0.25, -0.5 + _t_tangan * 0.7, 0.0)
