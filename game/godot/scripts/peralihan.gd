class_name Peralihan
extends RefCounted
## Peralihan antarjenis bangunan di lima kota besar: rumah deret, deretan toko, gedung sedang, dan gedung tinggi (docs/app/peralihan-kota.md).
##
## Di versi web tiap blok besar berisi satu jenis bangunan, jadi rumah 8 m berhadapan dengan toko 16 m dan menara 100 m berdiri di samping deretan rendah. Di sini
## tinggi dan warna tiap bangunan digeser sedikit ke arah lingkungannya sebelum apa pun digambar. Letak, lebar, dan jenisnya tidak berubah. Benda di atap ikut
## naik atau turun, dan benda dinding di atas atap baru dilepas.

const SEL := 48.0
const JANGKAU := 118.0                                    # lingkungan yang dirata-ratakan (m)
const TETAP := [[-205.7, 534.8, 26.0], [95.6, 539.0, 30.0], [410.0, 660.0, 45.0], [34.0, 861.0, 24.0], [64.0, 1053.0, 30.0]]      # apartemen pemain, menara ikon, rumah sakit, toko GROCER, pasar
const BATA := [Color(0.42, 0.20, 0.14), Color(0.50, 0.29, 0.19), Color(0.36, 0.17, 0.13), Color(0.55, 0.40, 0.28)]
const KREM := [Color(0.64, 0.56, 0.44), Color(0.68, 0.62, 0.53), Color(0.60, 0.50, 0.38), Color(0.66, 0.64, 0.58)]

const BERKAS := "res://data/peralihan.bin"                  # tests/peralihan_panggang.tscn
static var hasil := {}
static var ubahan: Array = []                             # [s, za, setengah w, setengah d, tinggi lama, tinggi baru] untuk kotak tabrakan
static var catatan := {}


class B:
	var nm: String
	var i: int
	var s: float
	var za: float
	var naik: float
	var w: float
	var t: float
	var d: float
	var g: int
	var baru: float
	var warna: Color
	var n: float                                          # undian tetap 0..1


static func _baca(nm: String, data: PackedFloat32Array, i: int) -> B:
	var o := Vector3(data[i + 3], data[i + 7], data[i + 11])
	var k := Stasiun.koord(o)
	var x := B.new()
	x.nm = nm; x.i = i; x.s = Stasiun.bungkus(k.x); x.za = k.y; x.naik = k.z
	x.w = Vector3(data[i], data[i + 4], data[i + 8]).length()
	x.t = Vector3(data[i + 1], data[i + 5], data[i + 9]).length()
	x.d = Vector3(data[i + 2], data[i + 6], data[i + 10]).length()
	x.g = int(data[i + 16] + 0.5)
	x.baru = x.t
	x.warna = Color(data[i + 12], data[i + 13], data[i + 14])
	x.n = data[i + 15] - floorf(data[i + 15])
	return x


static func _kotak(a: B, s: float, za: float, lebih: float) -> bool:
	return absf(Stasiun.bungkus(a.s - s)) <= a.w * 0.5 + lebih and absf(a.za - za) <= a.d * 0.5 + lebih


## set_ = nama -> {"data", "lebar"}; diubah di tempat. distrik = daftar dari peta.bin.
static func terapkan(set_: Dictionary, distrik: Array, hitung := false) -> void:
	ubahan = []
	var mulai := Time.get_ticks_msec()
	var berubah: Array[B] = []
	var cat := []                                             # [nama, letak data, warna]: dipasang sekaligus di akhir supaya larik besarnya tidak disalin berkali-kali
	if hitung or not FileAccess.file_exists(BERKAS):
		_hitung(set_, distrik, berubah, cat)
	else:                                                     # hasil hitungan yang sama, disimpan supaya memuat peta tidak lebih lama
		var h: Dictionary = bytes_to_var(FileAccess.get_file_as_bytes(BERKAS))
		catatan = h["catatan"].duplicate()
		for q in h["tinggi"]:
			var x := _baca(q[0], set_[q[0]]["data"], q[1])
			x.baru = q[2]
			berubah.append(x)
		cat = h["warna"]
	hasil = {"tinggi": berubah.map(func(x: B) -> Array: return [x.nm, x.i, x.baru]), "warna": cat, "catatan": catatan.duplicate()}
	_pasang(set_, berubah, cat, mulai)


static func _hitung(set_: Dictionary, distrik: Array, berubah: Array[B], cat: Array) -> void:
	catatan = {"rumah": 0, "sedang": 0, "menara": 0, "naik": 0, "turun": 0, "warna": 0, "lepas": 0}
	var pusat := []
	for q in distrik:
		if q["kind"] == "mega":
			pusat.append(Vector2(Stasiun.bungkus(q["c"]["s"]), q["c"]["za"]))
	var dekat_kota := func(s: float, za: float) -> bool:
		for p: Vector2 in pusat:
			if absf(Stasiun.bungkus(s - p.x)) < 820.0 and absf(za - p.y) < 640.0:
				return true
		return false
	var petak := {}
	var semua: Array[B] = []
	for nm in ["gedung_flat", "gedung_gable", "gedung_gablez", "gedung_hip"]:
		var data: PackedFloat32Array = set_[nm]["data"]
		for i in range(0, data.size(), 20):
			var g := int(data[i + 16] + 0.5)
			if not g in [0, 1, 2, 3, 8, 11, 12, 13, 14]:
				continue
			var x := _baca(nm, data, i)
			if x.w <= 0.0 or x.t <= 0.0 or not dekat_kota.call(x.s, x.za):
				continue
			semua.append(x)
			var kc := Vector2i(int(floor(x.s / SEL)), int(floor(x.za / SEL)))
			if not petak.has(kc):
				petak[kc] = []
			petak[kc].append(x)
	var sekitar := func(s: float, za: float, r: float) -> Array:
		var a := []
		var m := int(ceil(r / SEL))
		var c := Vector2i(int(floor(s / SEL)), int(floor(za / SEL)))
		for u in range(-m, m + 1):
			for v in range(-m, m + 1):
				a.append_array(petak.get(c + Vector2i(u, v), []))
		return a
	var ada_kota := {}                                        # petak yang berisi bangunan kota: rumah yang jauh dari kota dilewati
	for x in semua:
		if x.g != 3 and x.g != 14:
			ada_kota[Vector2i(int(floor(x.s / SEL)), int(floor(x.za / SEL)))] = true
	# ---- tinggi baru menurut rata-rata lingkungan ----
	for x in semua:
		if x.g == 14 or x.g == 8 or x.g == 0 and absf(x.t - 24.0) < 0.05 and absf(x.d - 22.0) < 0.05 and x.w > 40.0:      # sekolah dan rumah sakit (sipil.gd) tetap
			continue
		if x.g == 3:
			var ada := false
			var kc := Vector2i(int(floor(x.s / SEL)), int(floor(x.za / SEL)))
			for a in range(-3, 4):
				for b in range(-3, 4):
					ada = ada or ada_kota.has(kc + Vector2i(a, b))
			if not ada:
				continue
		var kw := maxf(Kawasan.kadar(0, x.s, x.za), Kawasan.kadar(1, x.s, x.za))
		if kw > 0.0 or TETAP.any(func(q) -> bool: return absf(Stasiun.bungkus(x.s - q[0])) < q[2] and absf(x.za - q[1]) < q[2]):
			continue
		if x.t + x.naik > 100.0 and Mahkota.ISI.any(func(m) -> bool: return absf(Stasiun.bungkus(m[1] * Stasiun.R - x.s)) < 30.0 and absf(m[2] + 4000.0 - x.za) < 30.0):
			continue
		var jml := 0.0
		var bobot := 0.0
		var rumah := 0.0                                      # bagian rumah di sekitar
		var kota := 1e9                                       # jarak ke bangunan kota terdekat
		var jr := 1e9                                         # jarak ke rumah terdekat
		var tumpang := false
		var tapak := x.w * x.d                                # luas tapak dalam 62 m: inti kota yang rapat tidak perlu disentuh
		for y: B in sekitar.call(x.s, x.za, JANGKAU):
			if y.g == 14 or y == x:
				continue
			var e := Vector2(Stasiun.bungkus(y.s - x.s), y.za - x.za).length()
			if y.naik > x.naik + x.t - 1.0 and e < (x.w + x.d) * 0.5 and _kotak(x, y.s, y.za, 0.5):
				tumpang = true                                    # ada menara di atasnya: podium tidak diubah
				break
			if e > JANGKAU:
				continue
			if e < 62.0 and y.naik < 1.0:
				tapak += y.w * y.d
			var b := exp(-e * e / 5000.0) * sqrt(y.w * y.d)
			jml += (y.naik + y.t) * b
			bobot += b
			if y.g == 3:
				rumah += b
				jr = minf(jr, e)
			else:
				kota = minf(kota, e)
		if tumpang or bobot <= 0.0:
			continue
		var rata := jml / bobot
		rumah /= bobot
		var u := KotaDekat.acak(int(x.n * 1024.0 + 0.5), 201)
		var t := x.t
		if x.g == 3:
			pass                                                    # rumah tidak diubah tingginya: talang, cerobong, dan pipanya menempel pada ukuran itu
		elif x.naik > 1.0 and x.t < 20.0:                      # ruang mesin dan lantai kecil di puncak gedung
			pass
		elif x.t > 44.0 or x.naik > 1.0:                       # menara: makin rendah makin dekat ke tepi inti kota
			var f := lerpf(0.50, 1.0, smoothstep(15.0, 38.0, rata))
			f = lerpf(f, 1.0, 0.25 * u)
			t = x.t * f
		else:                                                  # toko dan gedung sedang: tangga dari rumah ke menara
			var tuju := 9.5 + maxf(rata - 9.0, 0.0) * 1.05
			tuju *= lerpf(0.86, 1.20, u)
			tuju = clampf(tuju, 8.8, 40.0)
			t = lerpf(x.t, tuju, 0.82 * (1.0 - smoothstep(0.27, 0.41, tapak / 12076.0)))
			t = clampf(t, x.t * 0.42, x.t * 2.6)
			t = maxf(t, 5.0 + 3.6 if x.g == 13 or x.g == 0 or x.g == 1 else 8.8)
			if x.g == 11:
				t = x.t
		if t != x.t and x.g != 8:                                # naik atau turun selantai penuh: barisan jendelanya tetap utuh sampai atap
			var fh: float = KotaDekat.tata(x.g, int(x.n * 1024.0 + 0.5), minf(x.w, x.d), x.t, 0.5, x.naik > 1.0)["fh"]
			t = x.t + roundf((t - x.t) / fh) * fh
			if t < 8.0:
				t += fh
		if absf(t - x.t) > 0.8:
			x.baru = t
			berubah.append(x)
			catatan["rumah" if x.g == 3 else "menara" if x.t > 44.0 or x.naik > 1.0 else "sedang"] += 1
			catatan["naik" if t > x.t else "turun"] += 1
		# ---- warna saling meminjam di batas ----
		var w := x.warna
		var v := KotaDekat.acak(int(x.n * 1024.0 + 0.5), 202)
		var baru := w
		if x.g == 3 and v < 0.55 * (1.0 - smoothstep(40.0, 130.0, kota)):
			baru = w.lerp(BATA[int(u * 3.99)], 0.80)
		elif x.g in [2, 12] and v < 0.60 * smoothstep(0.08, 0.40, rumah):
			baru = w.lerp(KREM[int(u * 3.99)], 0.70)
		if baru != w:
			cat.append([x.nm, x.i, baru])
			catatan["warna"] += 1


static func _pasang(set_: Dictionary, berubah: Array[B], cat: Array, mulai: int) -> void:
	# ---- terapkan tinggi ----
	for nm in ["gedung_flat", "gedung_gable", "gedung_gablez", "gedung_hip"]:
		var data: PackedFloat32Array = set_[nm]["data"]
		for q in cat:
			if q[0] == nm:
				data[q[1] + 12] = q[2].r; data[q[1] + 13] = q[2].g; data[q[1] + 14] = q[2].b
		for x in berubah:
			if x.nm == nm:
				var f := x.baru / x.t
				data[x.i + 1] *= f; data[x.i + 5] *= f; data[x.i + 9] *= f
				if x.naik < 1.0:
					ubahan.append([x.s, x.za, x.w * 0.5, x.d * 0.5, x.t, x.baru])
				else:
					ubahan.append([x.s, x.za, x.w * 0.5, x.d * 0.5, x.naik + x.t, x.naik + x.baru])
		set_[nm]["data"] = data
	var pk := {}
	var lajur := PackedByteArray()                            # lajur za yang berisi bangunan berubah: benda di luarnya dilewati tanpa dihitung
	lajur.resize(int(8000.0 / SEL) + 2)
	for x in berubah:
		for a in range(int(floor((x.s - x.w * 0.5 - 2.0) / SEL)), int(floor((x.s + x.w * 0.5 + 2.0) / SEL)) + 1):
			for b in range(int(floor((x.za - x.d * 0.5 - 2.0) / SEL)), int(floor((x.za + x.d * 0.5 + 2.0) / SEL)) + 1):
				var kc := Vector2i(a, b)
				if not pk.has(kc):
					pk[kc] = []
				pk[kc].append(x)
				lajur[clampi(b, 0, lajur.size() - 1)] = 1
	catatan["ms_a"] = Time.get_ticks_msec() - mulai
	# ---- benda di atap dan di dinding ----
	for nm in set_:
		var lb: int = set_[nm]["lebar"]
		if lb == 20 and nm != "gedung_flat":
			continue
		var data: PackedFloat32Array = set_[nm]["data"]
		var ganti := false
		for i in range(0, data.size(), lb):
			if lajur[clampi(int((data[i + 11] + 4000.0) / SEL), 0, lajur.size() - 1)] == 0:
				continue
			var o := Vector3(data[i + 3], data[i + 7], data[i + 11])
			var r := Vector2(o.x, o.y).length()
			if r > Stasiun.R - 1.6 or r < Stasiun.R - 190.0:       # di tanah
				continue
			if nm == "gedung_flat" and not int(data[i + 16] + 0.5) == 14:
				continue
			var k := Stasiun.koord(o)
			var s := Stasiun.bungkus(k.x)
			for x: B in pk.get(Vector2i(int(floor(s / SEL)), int(floor(k.y / SEL))), []):
				if not _kotak(x, s, k.y, 1.3):
					continue
				var puncak := x.naik + x.t
				var dh := x.baru - x.t
				if k.z > puncak - 1.3 and k.z < puncak + 14.0 and (k.z > puncak - 0.4 or _kotak(x, s, k.y, 0.05)):
					var up := Stasiun.atas(o) * dh
					data[i + 3] += up.x; data[i + 7] += up.y; data[i + 11] += up.z
					ganti = true
				elif dh < 0.0 and k.z > x.naik + x.baru - 1.6 and k.z <= puncak:
					for j in range(12):                              # benda dinding di atas atap baru
						if j % 4 != 3:
							data[i + j] = 0.0
					catatan["lepas"] += 1
					ganti = true
				else:
					continue
				break
		if ganti:
			set_[nm]["data"] = data
	catatan["ms"] = Time.get_ticks_msec() - mulai


## Kotak tabrakan bangunan yang tingginya berubah: [s, za, setengah s, setengah za, tinggi].
static func kolisi(d: PackedFloat32Array) -> PackedFloat32Array:
	var pk := {}
	for q in ubahan:
		pk[Vector2i(roundi(fposmod(q[0], Stasiun.KEL)), roundi(q[1]))] = q
	for i in range(0, d.size(), 5):
		var c := Vector2i(roundi(fposmod(d[i], Stasiun.KEL)), roundi(d[i + 1]))
		for a in range(-1, 2):
			for b in range(-1, 2):
				var q = pk.get(c + Vector2i(a, b))
				if q != null and absf(d[i + 4] - q[4]) < 3.5 and absf(d[i + 2] - q[2]) < 1.5 and absf(d[i + 3] - q[3]) < 1.5:
					d[i + 4] += q[5] - q[4]
	return d


## Geometri peta yang menyatu (atap hijau, tangki, tiang di atap) di atas bangunan yang tingginya berubah: {nama jaring: [nomor titik, geseran]}.
## Dihitung oleh tests/peralihan_panggang.tscn, karena memeriksa ratusan ribu titik terlalu lama untuk dilakukan tiap memuat peta.
const DASAR := "res://data/peralihan_dasar.bin"
static var _dasar := {}


static func hitung_dasar(ambil: Callable, nama: Array) -> Dictionary:
	var pk := {}
	for q in ubahan:
		for a in range(int(floor((q[0] - q[2]) / SEL)), int(floor((q[0] + q[2]) / SEL)) + 1):
			for b in range(int(floor((q[1] - q[3]) / SEL)), int(floor((q[1] + q[3]) / SEL)) + 1):
				var c := Vector2i(a, b)
				if not pk.has(c):
					pk[c] = []
				pk[c].append(q)
	var keluar := {}
	var sela := 0
	for nm: String in nama:
		var v: PackedVector3Array = ambil.call(nm)
		var ix := PackedInt32Array()
		var dh := PackedFloat32Array()
		for i in range(v.size()):
			var r := Vector2(v[i].x, v[i].y).length()
			if r > Stasiun.R - 7.0 or r < Stasiun.R - 190.0:
				continue
			var k := Stasiun.koord(v[i])
			var s := Stasiun.bungkus(k.x)
			for q in pk.get(Vector2i(int(floor(s / SEL)), int(floor(k.y / SEL))), []):
				if absf(s - q[0]) > q[2] + 0.3 or absf(k.y - q[1]) > q[3] + 0.3:
					continue
				if k.z > q[4] - 0.6 and k.z < q[4] + 16.0:
					ix.append(i)
					dh.append(q[5] - q[4])
					break
				elif k.z > q[5] + 0.3 and k.z < q[4]:
					sela += 1
		if ix.size() > 0:
			keluar[nm] = [ix, dh]
	print("DASAR ", keluar.size(), " jaring, ", keluar.values().map(func(q): return q[0].size()), " titik; di dinding atas atap baru: ", sela)
	return keluar


static func geser_dasar(nm: String, v: PackedVector3Array) -> PackedVector3Array:
	if _dasar.is_empty() and FileAccess.file_exists(DASAR):
		_dasar = bytes_to_var(FileAccess.get_file_as_bytes(DASAR))
	if not _dasar.has(nm):
		return v
	var ix: PackedInt32Array = _dasar[nm][0]
	var dh: PackedFloat32Array = _dasar[nm][1]
	for i in range(ix.size()):
		v[ix[i]] += Stasiun.atas(v[ix[i]]) * dh[i]
	return v
