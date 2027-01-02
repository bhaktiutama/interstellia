class_name LaluLintas
extends Node3D
## Mobil berjalan, bus kota, dan lampu lalu lintas. Lajur, letak awal, warna, jenis, dan rumus kemudinya sama dengan versi web
## (docs/app/inventaris/copper5.md 2.3 sampai 2.5, benih acak yang sama). Hitungannya di utas kerja sekitar 10 kali per detik;
## di antaranya mobil digeser di shader dengan laju dan percepatannya, jadi gerakannya halus tanpa membebani utas utama.

const ART_Z := 250.0
const CAT := ["e8e8e6", "1d1f22", "8c9196", "9a1c1c", "1f3a66", "c9c3b5", "2f5a3a", "d8a23a", "5a6470", "f2f2f0"]
const JENIS := ["sedan", "hatch", "suv", "van", "pikap", "sedan"]          # indeks 5 = taksi, 6 = bus
const PELUANG := [0.34, 0.22, 0.18, 0.08, 0.08, 0.10]
const SETENGAH := [2.2, 2.0, 2.3, 2.5, 2.65, 2.2, 6.0]
const JALUR_BUS := [[500.0, "c8312a", "Red Line"], [1250.0, "2a5fc4", "Blue Line"], [1750.0, "2f9a4a", "Green Line"]]
const SKY_S := Stasiun.KEL * 0.5
const DEKAT := 13.0
const SEDANG := 75.0
const JAUH := 850.0
const A := 1.4
const SQ := 3.50999                                                       # 2 akar(a b)
const PANDANG := 160.0
const SIM_M := [1, 2, 3, 5, 6, 7, 9, 10]

class Lajur:
	var tipe := 0
	var garis := 0.0
	var lat := 0.0
	var dir := 1.0
	var seg0 := 0.0
	var pj := 0.0
	var n := 0
	var u := PackedFloat32Array()
	var v := PackedFloat32Array()
	var v0 := PackedFloat32Array()
	var pan := PackedFloat32Array()
	var ac := PackedFloat32Array()
	var gulir := PackedFloat32Array()
	var ada := PackedByteArray()
	var jenis := PackedByteArray()
	var no := PackedInt32Array()
	var warna := PackedColorArray()
	var si := PackedInt32Array()
	var henti: Array = []                                                  # [u, k, m, trem?]
	var halte: Array = []                                                  # [u, nama, s, za]
	var bus := {}                                                         # indeks mobil -> keadaan bus
	var tunda := 0.0

class Bus:
	var jalur := 0
	var no := 0
	var dir := 1.0
	var si := 0
	var tunggu := 0.0
	var ditahan := 0.0
	var sibuk := false                                                    # masih ada yang naik atau turun (penumpang_bus.gd)
	var sd := 0
	var keluar := 1000.0
	var lat := 7.0
	var simpul: AngkutanAset
	var kini := []                                                        # potret terakhir: s, za, v, a, tunggu, dir
	var pintu := 0.0
	var gulir := 0.0
	var papan: Array = []
	var lajur: Lajur

## Pikap armada pemain (armada.gd) yang menumpang di hitungan ini: ikut antre, berhenti di lampu merah, dan menjadi penghalang bagi mobil lain.
## Jalannya lajur biasa (lajur, u = letak poros depan) atau jalur bebas (titik, d). Selalu digambar bersama pikap lalu lintas.
class Titip:
	var lajur: Lajur = null
	var u := 0.0
	var tuju := 0.0                                                       # u tempat berhenti di lajur
	var titik := PackedVector2Array()                                     # jalur bebas (s, za)
	var d := 0.0
	var pj := 0.0
	var jeda := []                                                        # [jarak, lajur-lajur yang diberi jalan, za penyeberangan rel atau INF]
	var _i := 0
	var lama := 0.0
	var v := 0.0
	var v0 := 14.0
	var ac := 0.0
	var gulir := 0.0
	var diam := true
	var mundur := false                                                   # jalur ditempuh dengan bak di depan
	var warna := Color.WHITE
	var muka := Vector2.ZERO                                              # poros depan dan belakang, s boleh keluar 0..KEL
	var blk := Vector2.ZERO
	var kini := []                                                        # potret: Transform3D, laju, percepatan

	func taruh(s: float, za: float, yaw: float) -> void:
		lajur = null
		titik = PackedVector2Array()
		diam = true
		v = 0.0
		ac = 0.0
		var h := Vector2(sin(yaw), cos(yaw))
		muka = Vector2(s, za) + h * 1.775
		blk = Vector2(s, za) - h * 1.775

	func jalur(p: PackedVector2Array, laju: float, jeda_ := [], mundur_ := false) -> void:
		lajur = null
		mundur = mundur_
		titik = PackedVector2Array([blk if mundur else muka])
		titik.append_array(p)
		d = 0.0
		pj = 0.0
		for i in range(1, titik.size()):
			pj += titik[i - 1].distance_to(titik[i])
		jeda = jeda_
		_i = 0
		lama = 0.0
		v0 = laju
		diam = false

	func di_lajur(l: Lajur, u_: float, tuju_: float) -> void:
		lajur = l
		mundur = false
		u = u_
		tuju = tuju_
		v0 = 14.5
		diam = false

	func pada(x: float) -> Vector2:
		for i in range(1, titik.size()):
			var p := titik[i - 1].distance_to(titik[i])
			if x <= p or i == titik.size() - 1:
				return titik[i - 1].lerp(titik[i], clampf(x / maxf(p, 0.01), 0.0, 1.0))
			x -= p
		return muka

	func jauh_lajur(l: Lajur, u_: float) -> void:                          # poros depan di u_ tanpa berbelok
		var a := l.seg0 + (u_ if l.dir > 0.0 else l.pj - u_)
		muka = Vector2(l.garis + l.lat * l.dir, a)
		blk = muka - Vector2(0, l.dir * 3.55)

	func tengah() -> Vector2:
		return (muka + blk) * 0.5

	func arah() -> float:
		return atan2(muka.x - blk.x, muka.y - blk.y)


var titipan: Array[Titip] = []
var sela: Callable                                                        # dipanggil di utas utama saat utas kerja menganggur
var trem_z := Vector2(1e9, 0.0)
var peta: Peta
var pemain
var trem                                                                # Trem: untuk palang perlintasan
var lajur: Array[Lajur] = []
var bus: Array[Bus] = []
var waktu := 0.0                                                          # jam simulasi (detik)
var tutup := [false, false, false, false, false, false, false, false]     # palang perlintasan tertutup, menurut SIM_M
var jumlah := 0
var ms := 0.0
var _tugas := -1
var _t_potret := 0.0
var _lewat := 0.0
var _hasil := {}
var _jam_lalu := -1.0
var _mm := {}                                                            # [jenis, tingkat] -> MultiMeshInstance3D
var _sorot: MultiMeshInstance3D
var _badan: Array = []                                                   # kotak tabrakan mobil dekat
var _dekat := PackedFloat32Array()                                        # s, za, vs, vz, setengah panjang, setengah lebar (mobil dekat)
var _titik := Vector4.ZERO                                                # s, za, laju s, laju za pemain
var _lebar_pemain := 0.35
var _halang: Array = []                                                  # [s, za, laju s, laju za, setengah panjang, setengah lebar, Titip]
var ms_orang := 0.0
var orang: Orang                                          # pejalan kaki, dilangkahkan di utas yang sama
var _bebas := true
var pengali := 1.0                                       # kualitas gambar (setelan.gd)
var _jam := 10.0
var _siap := false


# ---------- lajur dan mobil awal ----------
class Acak:
	var x := 1
	func _init(b: int) -> void: x = b
	func r() -> float:
		x = (x * 16807) % 2147483647
		return float(x) / 2147483647.0


static func lampu(k: int, m: int, sumbu: int, t: float) -> int:             # 0 hijau, 1 kuning, 2 merah
	var p := fposmod(t - m * 18.5 - k * 17.9, 60.0)
	if sumbu == 1:
		p = fmod(p + 30.0, 60.0)
	return 0 if p < 26.0 else (1 if p < 29.0 else 2)


func pasang(p: Peta, pl, tr) -> void:
	peta = p
	pemain = pl
	trem = tr
	var g := Acak.new(24680)
	var peta_l := {}
	var semua: Array = []                                                  # [lajur, u, v0, warna]
	var cat: Array = []
	for c in CAT:
		var w := Color(c).srgb_to_linear()
		cat.append(w)
	var baru := func(tipe: int, garis: float, lat: float, dir: float, seg0: float, pj: float) -> Lajur:
		var kunci := "%d|%.2f|%.1f|%d" % [tipe, garis, lat, int(dir)]
		if not peta_l.has(kunci):
			var l := Lajur.new()
			l.tipe = tipe
			l.garis = garis
			l.lat = lat
			l.dir = dir
			l.seg0 = seg0
			l.pj = pj
			peta_l[kunci] = l
			lajur.append(l)
		return peta_l[kunci]
	var isi := func(tipe: int, garis: float, lat: float, dir: float, seg0: float, pj: float, celah: float) -> void:
		var l: Lajur = baru.call(tipe, garis, lat, dir, seg0, pj)
		var q := g.r() * celah
		while q < pj:
			var vv := 11.0 + 5.0 * g.r()
			semua.append([l, q, vv, cat[int(g.r() * 10.0)]])
			q += celah * (0.6 + 0.8 * g.r())
	for k in range(1, 26):
		if k == 13:
			continue
		for dir in [1.0, -1.0]:
			for lat in [3.2, 7.0]:
				isi.call(0, k * Stasiun.ART, lat, dir, 160.0, 3030.0, 110.0 if lat < 5.0 else 190.0)
	for dir in [1.0, -1.0]:
		for lat in [11.0, 14.8]:
			var l: Lajur = baru.call(0, 0.0, lat, dir, 160.0, 7690.0)
			var q := g.r() * 90.0
			while q < 7690.0:
				var vv := 12.0 + 5.0 * g.r()
				semua.append([l, q, vv, cat[int(g.r() * 10.0)]])
				var za := 160.0 + (q if dir > 0.0 else 7690.0 - q)
				q += ((110.0 if lat < 13.0 else 170.0) if za < 3200.0 else 420.0) * (0.6 + 0.8 * g.r())
	for k in SIM_M:
		for dir in [1.0, -1.0]:
			for lat in [3.2, 7.0]:
				isi.call(1, k * ART_Z, lat, dir, SKY_S + 30.0, Stasiun.KEL, 130.0 if lat < 5.0 else 230.0)
	var gj := Acak.new(24404)
	for q in semua:
		var a := gj.r()
		var t := 0
		while t < 5 and a >= PELUANG[t]:
			a -= PELUANG[t]
			t += 1
		q.append(t)
		if t == 5:
			q[3] = Color("e9b10e").srgb_to_linear()
	var gb := Acak.new(24420)
	for li in range(3):
		for dir in [1.0, -1.0]:
			var l: Lajur = peta_l["1|%.2f|7.0|%d" % [JALUR_BUS[li][0], int(dir)]]
			var us: Array = []
			for q in semua:
				if q[0] == l and q[4] < 6:
					us.append(q[1])
			us.sort()
			for b in range(4):
				var u := fmod((b + 0.37 * li + (0.0 if dir > 0.0 else 0.5)) / 4.0 * Stasiun.KEL, Stasiun.KEL)
				var dm := 1e9
				for x in us:
					dm = minf(dm, absf(Stasiun.bungkus(x - u)))
				if dm < 16.0:
					var j := 0
					while j < us.size() and us[j] <= u:
						j += 1
					j = j % us.size()
					var a0: float = us[(j - 1 + us.size()) % us.size()]
					u = fmod(a0 + fposmod(us[j] - a0, Stasiun.KEL) / 2.0, Stasiun.KEL)
				semua.append([l, u, 10.0 + 1.2 * gb.r(), Color(JALUR_BUS[li][1]).srgb_to_linear(), 6])
				var B := Bus.new()
				B.jalur = li
				B.no = bus.size() + 1
				B.dir = dir
				B.sd = 24430 + 977 * bus.size()
				B.lajur = l
				semua[-1].append(B)
				bus.append(B)
	jumlah = semua.size()
	for i in range(semua.size()):
		semua[i].insert(5, i)
	semua.sort_custom(func(a, b): return a[1] < b[1])
	for q in semua:
		var l: Lajur = q[0]
		if q[4] == 6:
			l.bus[l.n] = q[6]
		l.u.append(q[1])
		l.v0.append(q[2])
		l.v.append(q[2] * 0.8)
		l.warna.append(q[3])
		l.jenis.append(q[4])
		l.no.append(q[5])
		l.pan.append(2.0 * SETENGAH[q[4]] + 0.6)
		l.ac.append(0.0)
		l.gulir.append(0.0)
		l.ada.append(1)
		l.si.append(0)
		l.n += 1
	for l in lajur:
		if l.tipe == 0:
			var k := roundi(l.garis / Stasiun.ART)
			for m in SIM_M:
				_garis_henti(l, m * ART_Z - l.seg0, k, m, false)
		else:
			var m := roundi(l.garis / ART_Z)
			for k in range(26):
				if k != 13:
					_garis_henti(l, fposmod(k * Stasiun.ART - l.seg0, Stasiun.KEL), k, m, k == 0)
		l.henti.sort_custom(func(a, b): return a[0] < b[0])
	_halte(peta_l)
	for l in lajur:
		for j in range(l.n):
			l.si[j] = _berikut(l.henti, l.u[j], l.pj)
		for j in l.bus:
			l.bus[j].si = _berikut(l.halte, l.u[j], l.pj)
	_tampilan()
	_jam = GameState.jam()
	_kepadatan(true)
	for i in range(100):                                                   # 30 detik pertama supaya antreannya sudah wajar
		_langkah_semua(0.3, -30.0 + i * 0.3, true)
	_siap = true


func _garis_henti(l: Lajur, p: float, k: int, m: int, rel: bool) -> void:
	if p < 0.0 or p >= l.pj:
		return
	var uc := p if l.dir > 0.0 else l.pj - p
	l.henti.append([fposmod(uc - (25.5 if rel else 18.5), l.pj), k, m, SIM_M.find(m) if rel else -1])


static func _berikut(d: Array, u: float, pj: float) -> int:
	var b := 0
	var bd := 1e9
	for q in range(d.size()):
		var x := fposmod(d[q][0] - u, pj)
		if x < bd:
			bd = x
			b = q
	return b


## Halte dibaca dari perabot peta (72 halte); bus berhenti dengan pusat 5 m di belakang tiangnya.
func _halte(peta_l: Dictionary) -> void:
	var d: PackedFloat32Array = peta._set["p_busStop"]["data"]
	var urut := {}
	var semua: Array = []
	for i in range(0, d.size(), 16):
		var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
		semua.append([k.x, k.y])
	semua.sort_custom(func(a, b): return a[0] < b[0])
	for q in semua:
		for li in range(3):
			var dz: float = JALUR_BUS[li][0] - q[1]
			if absf(dz) > 20.0:
				continue
			var dir := 1.0 if dz > 0.0 else -1.0
			var l: Lajur = peta_l["1|%.2f|7.0|%d" % [JALUR_BUS[li][0], int(dir)]]
			var ds := peta.distrik(q[0], q[1])
			urut[ds] = urut.get(ds, 0) + 1
			var p := fposmod(q[0] - 5.0 * dir - l.seg0, Stasiun.KEL)
			l.halte.append([p if dir > 0.0 else l.pj - p, "%s %d" % [ds, urut[ds]], q[0], q[1]])
	for l in lajur:
		l.halte.sort_custom(func(a, b): return a[0] < b[0])


# ---------- simulasi (dipanggil di utas kerja) ----------
static func kepadatan(h: float) -> float:
	return 0.3 + 0.7 * smoothstep(5.0, 7.0, h) * (1.0 - smoothstep(21.0, 23.5, h)) - 0.25 * smoothstep(9.0, 10.0, h) * (1.0 - smoothstep(15.0, 16.0, h))


func _s_za(l: Lajur, u: float, lat: float) -> Vector2:
	var a := l.seg0 + (u if l.dir > 0.0 else l.pj - u)
	return Vector2(l.garis + lat * l.dir, a) if l.tipe == 0 else Vector2(a, l.garis - lat * l.dir)


## Jumlah mobil mengikuti jam; yang di dekat pemain tidak hilang atau muncul begitu saja.
func _kepadatan(paksa: bool) -> void:
	var t := kepadatan(_jam) * pengali
	for l in lajur:
		for j in range(l.n):
			if l.jenis[j] == 6:
				continue
			var mau := 1 if fmod(l.no[j] * 0.6180339, 1.0) <= t else 0
			if mau == l.ada[j]:
				continue
			var p := _s_za(l, l.u[j], l.lat)
			if not paksa and Vector2(Stasiun.bungkus(p.x - _titik.x), p.y - _titik.y).length() < 350.0:
				continue
			if mau == 1 and not _sisip(l, j, paksa):
				continue
			l.ada[j] = mau
			l.v[j] = l.v0[j] * 0.6 if mau else 0.0


## Letakkan mobil yang baru menyala di tengah celah antara tetangganya, supaya urutan lajurnya tetap (tidak ada yang menembus).
func _sisip(l: Lajur, j: int, paksa: bool) -> bool:
	var dp := -1
	var bl := -1
	for q in range(1, l.n):
		if dp < 0 and l.ada[(j + q) % l.n]:
			dp = (j + q) % l.n
		if bl < 0 and l.ada[posmod(j - q, l.n)]:
			bl = posmod(j - q, l.n)
	if dp < 0:
		return true
	var celah := fposmod(l.u[dp] - l.u[bl], l.pj) if dp != bl else l.pj
	if celah < (l.pan[dp] + l.pan[bl]) * 0.5 + l.pan[j] + 14.0:
		return false
	var dari := fposmod(l.u[j] - l.u[bl], l.pj)
	var aman := l.pan[bl] * 0.5 + l.pan[j] * 0.5 + 6.0
	if dari < aman or dari > celah - l.pan[dp] * 0.5 - l.pan[j] * 0.5 - 6.0:
		var u := fposmod(l.u[bl] + celah * 0.5, l.pj)
		var p := _s_za(l, u, l.lat)
		if not paksa and Vector2(Stasiun.bungkus(p.x - _titik.x), p.y - _titik.y).length() < 350.0:
			return false
		l.u[j] = u
	return true


func _langkah_semua(dt: float, t: float, semua := false) -> void:
	_halang = [[_titik.x, _titik.y, _titik.z, _titik.w, 0.6, _lebar_pemain, null]]
	for T in titipan:
		var c := T.tengah()
		var hd := (T.muka - T.blk).normalized() * (-T.v if T.mundur else T.v)
		_halang.append([c.x, c.y, hd.x, hd.y, 2.9, 0.95, T])
	for T in titipan:
		var n := ceili(dt / 0.12)
		for i in range(n):
			_langkah_titip(T, dt / n, t)
	for l in lajur:
		var d := absf(Stasiun.bungkus(l.garis - _titik.x)) if l.tipe == 0 else absf(l.garis - _titik.y)
		if semua or d < JAUH + 60.0:
			var x := dt + l.tunda
			l.tunda = 0.0
			var n := ceili(x / 0.12)
			for i in range(n):
				_langkah(l, x / n, t)
		else:                                                         # lajur di luar pandangan dihitung lebih jarang
			l.tunda += dt
			if l.tunda > 0.6:
				var x := l.tunda
				l.tunda = 0.0
				for i in range(3):
					_langkah(l, x / 3.0, t)


static func _rem(T: Titip, g: float, vl: float, s0: float) -> float:
	var ss := (s0 + maxf(0.0, T.v * 1.3 + T.v * (T.v - vl) / SQ)) / maxf(g, 0.05)
	return -A * ss * ss


## Pikap armada: laju IDM yang sama dengan mobil lain, belakangnya mengikuti poros depan seperti truk sungguhan.
func _langkah_titip(T: Titip, h: float, t: float) -> void:
	if T.diam:
		T.v = 0.0
		T.ac = 0.0
		return
	var r := T.v / T.v0
	r *= r
	var tambah := 0.0
	var l := T.lajur
	if l:
		for j in range(l.n):
			if l.ada[j]:
				var g := fposmod(l.u[j] - T.u, l.pj) - l.pan[j] * 0.5 - 0.9
				if g < PANDANG:
					tambah = minf(tambah, _rem(T, g, l.v[j], 2.0))
		for q in l.henti:
			var ds := fposmod(q[0] - T.u - 1.0, l.pj)
			if ds < PANDANG:
				var lm := lampu(q[1], q[2], 0, t)
				if (lm == 2 and ds > T.v * T.v / 14.0) or (lm == 1 and ds > T.v * T.v / 7.0 + 1.0):
					tambah = minf(tambah, _rem(T, ds, 0.0, 0.8))
		tambah = minf(tambah, _rem(T, maxf(T.tuju - T.u, 0.0) + 0.6, 0.0, 0.3))
	else:
		tambah = minf(tambah, _rem(T, T.pj - T.d + 0.4, 0.0, 0.2))
		if T._i < T.jeda.size():
			var q: Array = T.jeda[T._i]
			var sisa: float = q[0] - T.d
			if sisa < 0.8:
				T.lama += h
				if T.lama > 25.0 or _sepi(q):
					T._i += 1
					T.lama = 0.0
			if T._i < T.jeda.size():
				tambah = minf(tambah, _rem(T, maxf(sisa, 0.0) + 0.3, 0.0, 0.3))
	var hd := (T.muka - T.blk).normalized() * (-1.0 if T.mundur else 1.0)
	var uj := T.blk if T.mundur else T.muka
	for o in _halang:                                                     # pemain dan pikap lain di depan
		if o[6] == T:
			continue
		var k := Vector2(Stasiun.bungkus(o[0] - uj.x), o[1] - uj.y)
		var dp := k.dot(hd)
		if dp > 0.0 and dp < 40.0 and absf(k.x * hd.y - k.y * hd.x) < 1.0 + o[5]:
			tambah = minf(tambah, _rem(T, dp - o[4] - 0.9, maxf(Vector2(o[2], o[3]).dot(hd), 0.0), 1.5))
	var a := maxf(-9.0, A * (1.0 - r * r) + tambah)
	var vb := maxf(0.0, T.v + a * h)
	T.ac = (vb - T.v) / h
	T.v = vb
	T.gulir = fposmod(T.gulir + (-vb if T.mundur else vb) * h, 1000.0)
	var m: Vector2
	if l:
		T.u += vb * h
		m = Vector2(l.garis + l.lat * l.dir, l.seg0 + (T.u if l.dir > 0.0 else l.pj - T.u))
		if T.tuju - T.u < 0.8:
			T.diam = true
	else:
		T.d += vb * h
		m = T.pada(T.d)
		if T.pj - T.d < 0.5:
			T.diam = true
	if T.mundur:
		T.blk = m
		T.muka = m - (m - T.muka).normalized() * 3.55
	else:
		T.muka = m
		T.blk = m - (m - T.blk).normalized() * 3.55


## Aman menyeberang atau masuk jalur: tidak ada mobil yang akan lewat dalam empat detik, dan trem masih jauh.
func _sepi(q: Array) -> bool:
	for w in q[1]:
		var l: Lajur = w[0]
		for j in range(l.n):
			if l.ada[j]:
				var x := fposmod(l.u[j] - w[1] + l.pj * 0.5, l.pj) - l.pj * 0.5
				if x < 9.0 and x > -9.0 - l.v[j] * 4.0:
					return false
	return absf(trem_z.x - q[2]) > 25.0 + absf(trem_z.y) * 6.0


func _langkah(l: Lajur, h: float, t: float) -> void:
	var n := l.n
	var pj := l.pj
	var u := l.u
	var v := l.v
	var v0 := l.v0
	var pan := l.pan
	var ada := l.ada
	var ac := l.ac
	var si := l.si
	var gulir := l.gulir
	var hs := l.henti
	var nh := hs.size()
	var sumbu := l.tipe
	# pemain di lajur ini menjadi penghalang
	var pos_p := _s_za(l, 0.0, l.lat)
	var hal: Array = []                                                   # [u, laju, jarak depan]
	for o in _halang:
		var selisih := absf(Stasiun.bungkus(o[0] - pos_p.x)) if l.tipe == 0 else absf(o[1] - pos_p.y)
		if selisih < 1.35 + o[5]:
			var a: float = (o[1] if l.tipe == 0 else o[0]) - l.seg0
			a = a if l.tipe == 0 else fposmod(a, pj)
			hal.append([a if l.dir > 0.0 else pj - a, (o[3] if l.tipe == 0 else o[2]) * l.dir, o[4]])
	# mobil di depan yang menyala, dicari dari belakang ke depan supaya sekali jalan
	var depan := -1
	for q in range(n):
		if ada[q]:
			depan = q
			break
	if depan < 0:
		return
	for j in range(n - 1, -1, -1):
		if not ada[j]:
			continue
		var vj := v[j]
		var uj := u[j]
		var r := vj / v0[j]
		r *= r
		var tambah := 0.0
		if depan != j:
			var g := fposmod(u[depan] - uj, pj) - (pan[depan] + pan[j]) * 0.5
			if g < PANDANG:
				var ss := (2.0 + maxf(0.0, vj * 1.3 + vj * (vj - v[depan]) / SQ)) / maxf(g, 0.05)
				tambah = -A * ss * ss
		depan = j
		for o in hal:
			var g: float = fposmod(o[0] - uj, pj) - pan[j] * 0.5 - o[2]
			if g > -3.0 and g < 60.0:
				var ss := (1.5 + maxf(0.0, vj * 1.3 + vj * (vj - maxf(o[1], 0.0)) / SQ)) / maxf(g, 0.05)
				tambah = minf(tambah, -A * ss * ss)
		if nh > 0:
			var st: Array = hs[si[j]]
			var ds := fposmod(st[0] - uj, pj)
			if ds > pj - 40.0:
				si[j] = (si[j] + 1) % nh
				st = hs[si[j]]
				ds = fposmod(st[0] - uj, pj)
			if ds < PANDANG:
				var lm := lampu(st[1], st[2], sumbu, t)
				var halang := ds > vj * vj / 14.0 if (lm == 2 or (st[3] >= 0 and tutup[st[3]])) else (ds > vj * vj / 7.0 + 1.0 if lm == 1 else false)
				if halang:
					var ss := (0.8 + maxf(0.0, vj * 1.3 + vj * vj / SQ)) / maxf(ds, 0.05)
					tambah = minf(tambah, -A * ss * ss)
		if l.bus.has(j):
			tambah = _bus(l, l.bus[j], j, h, tambah)
		var a := maxf(-9.0, A * (1.0 - r * r) + tambah)
		var vb := maxf(0.0, vj + a * h)
		ac[j] = (vb - vj) / h
		v[j] = vb
		u[j] = fposmod(uj + vb * h, pj)
		gulir[j] = fmod(gulir[j] + vb * h, 1000.0)
	l.u = u
	l.v = v
	l.ac = ac
	l.si = si
	l.gulir = gulir


func _bus(l: Lajur, B: Bus, j: int, h: float, tambah: float) -> float:
	var hb := l.halte
	var nb := hb.size()
	if nb == 0:
		return tambah
	if B.tunggu > 0.0:
		B.tunggu -= h
		tambah = -9.0
		if B.sibuk and B.tunggu < 2.0 and B.ditahan < 25.0:
			B.tunggu = 2.0
			B.ditahan += h
		if B.tunggu < 2.0 and B.ditahan < 20.0 and _titik.x != 0.0 and Vector2(Stasiun.bungkus(_titik.x - hb[B.si][2]), _titik.y - hb[B.si][3]).length() < 6.0:
			B.tunggu = 2.0                                     # pintu ditahan untuk pemain di halte, paling lama 20 detik
			B.ditahan += h
		if B.tunggu <= 0.0:
			B.tunggu = 0.0
			B.si = (B.si + 1) % nb
	else:
		var ds := fposmod(hb[B.si][0] - l.u[j], l.pj)
		if ds > l.pj - 40.0:
			B.si = (B.si + 1) % nb
			ds = fposmod(hb[B.si][0] - l.u[j], l.pj)
		if ds < PANDANG:
			var ss := (0.4 + maxf(0.0, l.v[j] * 1.3 + l.v[j] * l.v[j] / SQ)) / maxf(ds, 0.05)
			tambah = minf(tambah, -A * ss * ss)
		if ds < 2.5 and l.v[j] < 0.6:
			B.sd = (B.sd * 16807) % 2147483647
			B.ditahan = 0.0
			B.tunggu = 15.0 + 10.0 * B.sd / 2147483647.0
	var k := 1.0
	if B.tunggu > 0.0:
		B.keluar = 0.0
	else:
		var d2 := fposmod(hb[B.si][0] - l.u[j], l.pj)
		B.keluar += l.v[j] * h
		k = maxf(1.0 - smoothstep(6.0, 30.0, d2) if d2 < l.pj - 40.0 else 0.0, 1.0 - smoothstep(0.0, 25.0, B.keluar))
	B.lat += clampf(7.0 + 3.38 * k - B.lat, -2.0 * h, 2.0 * h)
	return tambah


## Isi penyangga gambar untuk mobil di sekitar pemain.
func _susun() -> Dictionary:
	var buf := {}
	for t in range(5):
		for q in range(3):
			buf[t * 3 + q] = PackedFloat32Array()
	var bayang: Array = []
	for t in range(5):
		bayang.append(PackedFloat32Array())
	var sorot := PackedFloat32Array()
	var dekat := PackedFloat32Array()
	var taksi := PackedFloat32Array()
	var ps := _titik.x
	var pz := _titik.y
	for l in lajur:
		var dx := absf(Stasiun.bungkus(l.garis - ps)) if l.tipe == 0 else absf(l.garis - pz)
		if dx > JAUH:
			continue
		for j in range(l.n):
			if not l.ada[j] or l.jenis[j] == 6:
				continue
			var a := l.seg0 + (l.u[j] if l.dir > 0.0 else l.pj - l.u[j])
			var s := l.garis + l.lat * l.dir if l.tipe == 0 else a
			var za := a if l.tipe == 0 else l.garis - l.lat * l.dir
			var ds := Stasiun.bungkus(s - ps)
			var dz := za - pz
			var d := ds * ds + dz * dz
			if d > JAUH * JAUH:
				continue
			var t := l.jenis[j]
			var yaw := (0.0 if l.dir > 0.0 else PI) if l.tipe == 0 else (PI * 0.5 * l.dir)
			var h := peta.tinggi(s, za) if za > 2600.0 else 0.0
			var m := Stasiun.di(s, za, h, yaw)
			var b := m.basis
			var c := l.warna[j]
			var br := 1.0 if l.ac[j] < -0.6 or l.v[j] < 0.3 else 0.0
			var x := PackedFloat32Array([b.x.x, b.y.x, b.z.x, m.origin.x, b.x.y, b.y.y, b.z.y, m.origin.y, b.x.z, b.y.z, b.z.z, m.origin.z, c.r, c.g, c.b, 1.0, l.v[j], l.gulir[j], br, l.ac[j]])
			var u := 0 if t == 5 else t
			if d < DEKAT * DEKAT:
				buf[u * 3].append_array(x)
			elif d < SEDANG * SEDANG:
				buf[u * 3 + 1].append_array(x)
			else:
				buf[u * 3 + 2].append_array(x)
			if d < 55.0 * 55.0:
				bayang[u].append_array(x)
			if t == 5 and d < 160.0 * 160.0:
				taksi.append_array(x)
			if d < 350.0 * 350.0:
				x[12] = SETENGAH[t]
				sorot.append_array(x)
			if d < 45.0 * 45.0 and dekat.size() < 96:
				var hd := Vector2(0.0, l.dir) if l.tipe == 0 else Vector2(l.dir, 0.0)
				dekat.append_array([s, za, hd.x * l.v[j], hd.y * l.v[j], SETENGAH[t], 0.95, yaw, h])
	for T in titipan:                                                      # pikap armada: gambar, bayangan, sorot, dan kotak tabrakannya sama dengan pikap lain
		var c := T.tengah()
		var yaw := T.arah()
		var h := peta.tinggi(c.x, c.y)
		var hd := Vector2(sin(yaw), cos(yaw))
		var l := atan2(peta.tinggi(c.x + hd.x * 1.775, c.y + hd.y * 1.775) - peta.tinggi(c.x - hd.x * 1.775, c.y - hd.y * 1.775), 3.55)
		var m := Stasiun.di(c.x, c.y, h, yaw)
		m.basis = m.basis * Basis(Vector3.RIGHT, -l)
		var ar := -1.0 if T.mundur else 1.0
		T.kini = [m, T.v * ar, T.ac * ar]
		var d := Vector2(Stasiun.bungkus(c.x - ps), c.y - pz).length()
		if d > JAUH:
			continue
		var b := m.basis
		var br := 1.0 if not T.diam and (T.ac < -0.6 or T.v < 0.3) else 0.0
		var x := PackedFloat32Array([b.x.x, b.y.x, b.z.x, m.origin.x, b.x.y, b.y.y, b.z.y, m.origin.y, b.x.z, b.y.z, b.z.z, m.origin.z, T.warna.r, T.warna.g, T.warna.b, 1.0, T.v * ar, T.gulir, br, T.ac * ar])
		buf[12 if d < DEKAT else 13 if d < SEDANG else 14].append_array(x)
		if d < 55.0:
			bayang[4].append_array(x)
		if d < 350.0 and not T.diam:
			x[12] = SETENGAH[4]
			sorot.append_array(x)
		if d < 45.0 and dekat.size() < 96:
			dekat.append_array([c.x, c.y, hd.x * T.v * ar, hd.y * T.v * ar, SETENGAH[4], 0.95, yaw, h])
	var letak: Array = []                                                  # bus di mana pun tetap punya letak (untuk peta)
	for l in lajur:
		for j in l.bus:
			var B: Bus = l.bus[j]
			var p := _s_za(l, l.u[j], B.lat)
			letak.append([B, [p.x, p.y, l.v[j], l.ac[j], B.tunggu, l.gulir[j]]])
	return {"bus": letak, "buf": buf, "bayang": bayang, "sorot": sorot, "dekat": dekat, "taksi": taksi}


func _kerja(dt: float, t: float) -> void:
	var a := Time.get_ticks_usec()
	_langkah_semua(dt, t)
	_hasil = _susun()
	if orang:
		var b := Time.get_ticks_usec()
		orang.langkah(dt, t, _titik, _jam, _bebas)
		ms_orang = (Time.get_ticks_usec() - b) / 1000.0
	ms = (Time.get_ticks_usec() - a) / 1000.0


# ---------- tampilan ----------
func _tampilan() -> void:
	for t in range(5):
		var k := MobilAset.ambil(JENIS[t])
		var bh := MobilAset.bahan(peta.derau)
		bh.set_shader_parameter("jalan", true)
		bh.set_shader_parameter("atap", k["atap"])
		bh.set_shader_parameter("pelat", k["pelat"])
		bh.set_shader_parameter("roda_par", Vector4(k["ukuran"]["por"][0], k["ukuran"]["por"][1], k["ukuran"]["rr"], k["ukuran"]["jejak"] - 0.22))
		var kc := MobilAset.bahan_kaca(peta.derau)
		kc.set_shader_parameter("jalan", true)
		var nm: String = PerabotKota.MOBIL.keys()[t]
		var sil := PerabotKota.bahan(peta.derau, 0.0)
		sil.set_shader_parameter("jalan", Vector4(SETENGAH[t], k["ukuran"]["hw"], k["ukuran"]["bt"], 1.0))
		_mm[t * 3] = [_multi(k["p1"], bh), _multi(k["k1"], kc)]
		_mm[t * 3 + 1] = [_multi(k["p2"], bh)]
		_mm[t * 3 + 2] = [_multi(peta.perabot._mesh[nm][-1], sil)]
		var by := _multi(k["p2"], bh)
		by.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		_mm["b%d" % t] = [by]
		add_child(CerminKaca.kembaran(by))
	var tk := PerabotKota.bahan(peta.derau, 0.0)
	tk.set_shader_parameter("jalan", Vector4(9.0, 0.0, 0.0, 1.0))
	tk.set_shader_parameter("nyala_siang", 0.3)
	_mm["taksi"] = [_multi(peta.perabot._mesh[PerabotKota.LAMPU_TAKSI][-1], tk)]
	var q := PlaneMesh.new()
	q.size = Vector2(9.0, 18.0)
	q.subdivide_depth = 5
	q.subdivide_width = 2
	q.center_offset = Vector3(0, 0.05, 10.3)
	var ms_ := ShaderMaterial.new()
	ms_.shader = load("res://shaders/sorot_mobil.gdshader")
	_sorot = _multi(q, ms_)
	for i in range(12):
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.collision_layer = Peta.LAPIS
		b.collision_mask = 0
		var c := CollisionShape3D.new()
		var x := BoxShape3D.new()
		x.size = Vector3(1.9, 1.6, 4.6)
		c.shape = x
		c.position.y = 0.9
		c.disabled = true
		b.add_child(c)
		add_child(b)
		_badan.append([b, c])
	for B in bus:
		var x := AngkutanAset.new()
		add_child(x)
		x.pasang("bus", peta.derau, [-0.5, 4.75], 0.62, 1.281, [Vector3(1.06, 0.48, 3.3), Vector3(-1.06, 0.48, 3.3), Vector3(1.06, 0.48, -2.6), Vector3(-1.06, 0.48, -2.6)], 60.0)
		var w := Color(JALUR_BUS[B.jalur][1]).srgb_to_linear()
		x.bahan.set_shader_parameter("warna", Vector3(w.r, w.g, w.b))
		var tl := "%d  %s" % [B.jalur + 1, JALUR_BUS[B.jalur][2]]
		x.papan(tl, Transform3D(Basis(), Vector3(0, 2.55, 5.585)), 0.20)
		x.papan(tl, Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(1.165, 2.18, 3.5)), 0.13)
		x.visible = false
		B.simpul = x


func _multi(m: Mesh, bh: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = m
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = bh
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3(-1010, -1010, -4100), Vector3(2020, 2020, 8200))
	add_child(n)
	return n


static func _isi(d: Array, b: PackedFloat32Array) -> void:
	for n: MultiMeshInstance3D in d:
		var c := b.size() / 20
		n.visible = c > 0
		if c > 0:
			if n.multimesh.instance_count < c:                               # disediakan lebih supaya tidak sering dialokasi ulang
				n.multimesh.instance_count = c + 16
			var x := b
			if n.multimesh.instance_count > c:
				x = b.duplicate()
				x.resize(n.multimesh.instance_count * 20)
			n.multimesh.buffer = x
		n.multimesh.visible_instance_count = c                     # juga nol: kembaran di cermin ringan memakai isi yang sama


## Dipanggil tiap bingkai dari main.gd.
func perbarui(dt: float) -> void:
	if not _siap:
		return
	waktu += dt
	var rs := RenderingServer
	rs.global_shader_parameter_set("st_lampu", fposmod(waktu, 60.0))
	if _tugas >= 0 and WorkerThreadPool.is_task_completed(_tugas):
		WorkerThreadPool.wait_for_task_completion(_tugas)
		_tugas = -1
		_t_potret = _lewat
		for k in _hasil["buf"]:
			_isi(_mm[k], _hasil["buf"][k])
		for t in range(5):
			_isi(_mm["b%d" % t], _hasil["bayang"][t])
		_isi(_mm["taksi"], _hasil["taksi"])
		_isi([_sorot], _hasil["sorot"] if peta_malam() > 0.02 else PackedFloat32Array())
		_dekat = _hasil["dekat"]
		_catat_bus()
		if orang:
			orang.terapkan()
	if _tugas < 0 and waktu - _t_potret >= 0.085:
		if sela.is_valid():
			sela.call()
		var kk := Stasiun.koord(pemain.global_position)
		var gr := Vector2(Stasiun.bungkus(kk.x - _titik.x), kk.y - _titik.y) / maxf(waktu - _lewat, 0.05)
		if gr.length() > 60.0:
			gr = Vector2.ZERO
		_titik = Vector4(kk.x, kk.y, gr.x, gr.y)
		_lebar_pemain = 0.35 if pemain.kendaraan == null else 0.9
		if pemain.kendaraan is Trem or pemain.kendaraan is Tumpangan or kk.z > 6.0:
			_lebar_pemain = -9.0
		_bebas = kk.z < 6.0 and pemain.rumah.kini == null
		var h := GameState.jam()
		var lompat: bool = absf(fposmod(h - _jam + 12.0, 24.0) - 12.0) > 0.5
		_jam = h
		_kepadatan(lompat)
		if trem:
			tutup = trem.tutup.duplicate()
			trem_z = Vector2(trem.za, trem.laju)
		var d := waktu - _lewat
		_lewat = waktu
		if orang:
			orang.tamu_kini = orang.tamu + orang.tamu_alun + orang.tamu_kawasan + orang.tamu_toko + orang.tamu_gedung
		_tugas = WorkerThreadPool.add_task(_kerja.bind(minf(d, 1.0), waktu))
	rs.global_shader_parameter_set("st_lalu", waktu - _t_potret)
	_gerakkan(dt)


func _catat_bus() -> void:
	for q in _hasil["bus"]:
		q[0].kini = q[1]


func peta_malam() -> float:
	return get_parent().cahaya.malam


func _gerakkan(dt: float) -> void:
	var d := waktu - _t_potret
	for i in range(_badan.size()):
		var c: CollisionShape3D = _badan[i][1]
		if i * 8 >= _dekat.size():
			c.disabled = true
			continue
		c.disabled = false
		var q := i * 8
		_badan[i][0].global_transform = Stasiun.di(_dekat[q] + _dekat[q + 2] * d, _dekat[q + 1] + _dekat[q + 3] * d, _dekat[q + 7], _dekat[q + 6])
	for B in bus:
		if B.kini.is_empty():
			continue
		var g := (float(B.kini[2]) * d + float(B.kini[3]) * d * d) * B.dir
		var s: float = B.kini[0] + g
		var jr := Vector2(Stasiun.bungkus(s - _titik.x), B.kini[1] - _titik.y).length()
		var x: AngkutanAset = B.simpul
		x.visible = jr < JAUH
		if not x.visible:
			continue
		x.transform = Stasiun.di(s, B.kini[1], 0.0, PI * 0.5 * B.dir)
		if jr < 160.0:
			var bk := move_toward(B.pintu, 1.0 if B.kini[4] > 1.6 else 0.0, dt / 1.1)
			if bk != B.pintu:
				B.pintu = bk
				x.buka(smoothstep(0.0, 1.0, bk))
			x.putar(fposmod((B.kini[5] + absf(g)) / 0.48, TAU))
			x.bahan.set_shader_parameter("rem", 1.0 if B.kini[3] < -0.6 or B.kini[2] < 0.3 else 0.0)


## Selesaikan utas sebelum adegan ditutup.
func _exit_tree() -> void:
	if _tugas >= 0:
		WorkerThreadPool.wait_for_task_completion(_tugas)
		_tugas = -1
