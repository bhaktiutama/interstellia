class_name Armada
extends Node3D
## Pikap kedua dan ketiga beserta sopirnya. Tiap pagi, atau begitu ada muatan penuh, pikap memuat kotak dari samping ladang, keluar lewat
## jalan rumput, ikut lalu lintas jalan trem ke pembeli yang dipilih di buku usaha, menjual, lalu pulang.
## Gerak dan gambarnya menumpang di lalu_lintas.gd (Titip); di sini hanya urutan langkah, muatan, dan uangnya.

enum {RUMAH, MUNDUR, KELUAR, ANTAR, MENEPI, BONGKAR, MASUK, PULANG, LADANG}

const PARKIR := [Vector2(238.4, 7290.0), Vector2(242.4, 7290.0)]      # menghadap +za, di sebelah pikapmu
const KELUAR_ZA := 7269.0                                 # jalan rumput dari halaman ke jalan trem: masuk dan keluar di sisi berlainan
const MASUK_ZA := 7263.0
const TEPI_S := 18.0                                      # pikap menepi di tepi jalan trem, sejajar pembeli
const CAT := [Color(0.30, 0.055, 0.035), Color(0.035, 0.085, 0.20)]
const LAJU := 13.0                                        # m/s rata-rata di jalan trem, untuk lompatan waktu
const WAKTU := {MUNDUR: 9.0, KELUAR: 40.0, MENEPI: 12.0, BONGKAR: 14.0, MASUK: 4.0, LADANG: 40.0}
const PENUH := 8                                          # berangkat di luar pagi kalau kotaknya sudah sebanyak ini
const TULIS := {RUMAH: "di ladang", MUNDUR: "berangkat ke %s", KELUAR: "berangkat ke %s", ANTAR: "di jalan ke %s", MENEPI: "sampai di %s", BONGKAR: "menurunkan kotak di %s", MASUK: "pulang dari %s", PULANG: "pulang dari %s", LADANG: "masuk halaman"}

signal pesan(t: String)
var main
var lalu: LaluLintas
var tani: HariTani
var truk: Array = []                                      # LaluLintas.Titip per pikap
var tumpuk: Array[TumpukanPeti] = []
var _pergi: LaluLintas.Lajur                              # lajur luar ke New York (za turun) dan ke ladang (za naik)
var _balik: LaluLintas.Lajur
var _silang: Array = []                                   # semua lajur jalan trem
var _lewat := -1.0


func pasang(m) -> void:
	main = m
	lalu = m.lalu
	tani = m.tani
	for l in lalu.lajur:
		if l.tipe == 0 and l.garis == 0.0:
			_silang.append(l)
			if l.lat > 13.0:
				if l.dir < 0.0:
					_pergi = l
				else:
					_balik = l
	lalu.sela = _sela
	GameState.dimuat.connect(pulihkan)
	GameState.time_jumped.connect(func(h: float, _t: String) -> void: _lompat(h * 60.0))
	pulihkan()


## Dipanggil juga setelah membeli pikap baru dan setelah simpanan dibaca.
func pulihkan() -> void:
	_tunggu_utas()
	while truk.size() > GameState.armada.size():
		lalu.titipan.erase(truk.pop_back())
		tumpuk.pop_back().queue_free()
	for i in range(GameState.armada.size()):
		if i >= truk.size():
			var t := LaluLintas.Titip.new()
			t.warna = CAT[i]
			truk.append(t)
			lalu.titipan.append(t)
			var p := TumpukanPeti.new()
			add_child(p)
			tumpuk.append(p)
		_letakkan(i)


func _tunggu_utas() -> void:
	if lalu._tugas >= 0:
		WorkerThreadPool.wait_for_task_completion(lalu._tugas)
		lalu._tugas = -1


# ---------- letak ----------
static func _u(l: LaluLintas.Lajur, za: float) -> float:
	return za - l.seg0 if l.dir > 0.0 else l.pj - (za - l.seg0)


func _za_tepi(i: int, p: String) -> float:
	return tani._titik(p).y - 8.0 - 7.5 * i


## Lajur-lajur jalan trem yang harus sepi di za ini.
func _beri(za: float, hanya: Array = []) -> Array:
	return (_silang if hanya.is_empty() else hanya).map(func(l): return [l, _u(l, za)])


func _letakkan(i: int) -> void:
	var a: Dictionary = GameState.armada[i]
	var t: LaluLintas.Titip = truk[i]
	match int(a["fase"]):
		RUMAH, MUNDUR, KELUAR:
			t.taruh(PARKIR[i].x, PARKIR[i].y, 0.0)
			if a["fase"] != RUMAH:
				_mulai(i, MUNDUR)
		ANTAR:
			t.jauh_lajur(_pergi, float(a["u"]))
			_mulai(i, ANTAR)
		MENEPI, BONGKAR, MASUK:
			t.taruh(TEPI_S, _za_tepi(i, a["ke"]), 0.0)
			_mulai(i, BONGKAR if a["fase"] != MASUK else MASUK)
		PULANG:
			t.jauh_lajur(_balik, float(a["u"]))
			_mulai(i, PULANG)
		LADANG:
			t.jauh_lajur(_balik, _u(_balik, MASUK_ZA - 9.0))
			_mulai(i, LADANG)
	t.kini = []


func _mulai(i: int, fase: int) -> void:
	var a: Dictionary = GameState.armada[i]
	var t: LaluLintas.Titip = truk[i]
	var p: Vector2 = PARKIR[i]
	a["fase"] = fase
	match fase:
		RUMAH:
			t.diam = true
		MUNDUR:
			t.jalur(PackedVector2Array([Vector2(p.x, 7279.0), Vector2(p.x + 0.8, 7274.5), Vector2(p.x + 3.2, 7271.0), Vector2(p.x + 8.0, KELUAR_ZA)]), 2.6, [], true)
		KELUAR:
			t.jalur(PackedVector2Array([Vector2(220.0, KELUAR_ZA), Vector2(22.5, KELUAR_ZA), Vector2(4.0, KELUAR_ZA - 0.5), Vector2(-6.0, 7266.0), Vector2(-12.0, 7260.0), Vector2(-14.4, 7254.0), Vector2(-14.8, 7249.0)]),
				7.0, [[t.muka.distance_to(Vector2(22.5, KELUAR_ZA)), _beri(7265.0), KELUAR_ZA]])
		ANTAR:
			var za := _za_tepi(i, a["ke"]) - 9.0
			t.di_lajur(_pergi, _u(_pergi, t.muka.y), _u(_pergi, za))
		MENEPI:
			var z := t.muka.y
			t.jalur(PackedVector2Array([Vector2(-13.6, z - 3.0), Vector2(-9.0, z - 6.5), Vector2(-2.0, z - 8.5), Vector2(6.0, z - 8.0), Vector2(12.5, z - 4.5), Vector2(16.6, z + 1.0), Vector2(TEPI_S, z + 7.0), Vector2(TEPI_S, z + 10.8)]),
				5.0, [[0.4, _beri(z - 6.0, _silang.filter(func(l): return l != _pergi)), z - 8.0]])
		BONGKAR:
			t.diam = true
			a["tunggu"] = WAKTU[BONGKAR]
		MASUK:
			var z := t.muka.y
			t.jalur(PackedVector2Array([Vector2(TEPI_S - 0.4, z + 4.0), Vector2(15.4, z + 11.0), Vector2(14.8, z + 16.0)]), 6.0, [[0.3, _beri(z + 6.0, [_balik]), INF]])
		PULANG:
			t.di_lajur(_balik, _u(_balik, t.muka.y), _u(_balik, MASUK_ZA - 9.0))
		LADANG:
			t.jalur(PackedVector2Array([Vector2(15.4, MASUK_ZA - 4.5), Vector2(18.0, MASUK_ZA - 1.2), Vector2(23.0, MASUK_ZA), Vector2(p.x - 10.0, MASUK_ZA + 1.0), Vector2(p.x - 4.0, MASUK_ZA + 3.5), Vector2(p.x - 0.8, MASUK_ZA + 8.5), Vector2(p.x, MASUK_ZA + 14.0), Vector2(p.x, p.y + 1.775)]), 7.0)


# ---------- urutan langkah ----------
func _sela() -> void:
	var dt := 0.0 if _lewat < 0.0 else lalu.waktu - _lewat
	_lewat = lalu.waktu
	for i in range(truk.size()):
		var a: Dictionary = GameState.armada[i]
		var t: LaluLintas.Titip = truk[i]
		match int(a["fase"]):
			RUMAH:
				if _isi_untuk(i):
					_mulai(i, MUNDUR)
			ANTAR, PULANG:
				a["u"] = t.u
				if t.diam:
					_mulai(i, int(a["fase"]) + 1)
			BONGKAR:
				a["tunggu"] = float(a["tunggu"]) - dt
				if a["tunggu"] <= 0.0:
					_jual(i)
					_mulai(i, MASUK)
			LADANG:
				if t.diam:
					_sampai(i)
			_:
				if t.diam:
					_mulai(i, int(a["fase"]) + 1)


## Muat menurut yang masih mau dibeli pembeli itu hari ini, dikurangi yang sedang diantar pikap lain. Benar bila berangkat.
func _isi_untuk(i: int) -> bool:
	var g := GameState
	var a: Dictionary = g.armada[i]
	var p: String = a["tujuan"]
	var jam := fposmod(g.station_hours, 24.0)
	if p == "" or jam < g.PAGI or jam > 17.0 or tani.tidur >= 0.0:
		return false
	var ambil := {}
	var urut := Usaha.URUT.duplicate()
	urut.sort_custom(func(x: String, y: String) -> bool: return Usaha.PEMBELI[p]["harga"][x] > Usaha.PEMBELI[p]["harga"][y])      # yang paling mahal dulu
	for k: String in urut:
		var mau: int = g.sisa_beli(p, k)
		for b in g.armada:
			if b != a and b["ke"] == p and int(b["fase"]) in [MUNDUR, KELUAR, ANTAR, MENEPI, BONGKAR]:
				mau -= int(b["muat"].get(k, 0))
		var n := mini(maxi(mau, 0), int(g.stok.get(k, 0)))
		var ruang := (int(Usaha.MUAT["pikap"]) - Usaha.jml_kotak(ambil)) * Usaha.KOTAK
		if n > 0 and ruang > 0:
			ambil[k] = mini(n, ruang)
	var jml := Usaha.jml_kotak(ambil)
	if jml == 0 or (jml < PENUH and jam > g.PAGI + 1.0):
		return false
	for k in ambil:
		g.stok[k] = int(g.stok[k]) - int(ambil[k])
		if g.stok[k] <= 0:
			g.stok.erase(k)
	a["muat"] = ambil
	a["ke"] = p
	pesan.emit("Pikap %d berangkat membawa %d kotak ke %s." % [i + 2, jml, Usaha.PEMBELI[p]["nama"]])
	return true


func _jual(i: int) -> void:
	var g := GameState
	var a: Dictionary = g.armada[i]
	var r: Array = g.jual(a["ke"], [a["muat"]])
	if r[0] > 0:
		g.catat("sopir", 1, -Usaha.UPAH)
		pesan.emit("Pikap %d menjual %d kotak ke %s: %d kredit, upah sopir %d." % [i + 2, r[2], Usaha.PEMBELI[a["ke"]]["nama"], r[1], Usaha.UPAH])


func _sampai(i: int) -> void:
	var a: Dictionary = GameState.armada[i]
	Usaha.pindah(a["muat"], GameState.stok, 1 << 20)          # yang tidak terbeli kembali ke samping ladang
	a["muat"] = {}
	_mulai(i, RUMAH)


## Tidur dan lompatan waktu: sisa perjalanan dijalani menurut jam stasiun (satu menit pemain = satu jam).
func _lompat(detik: float) -> void:
	_tunggu_utas()
	for i in range(truk.size()):
		var a: Dictionary = GameState.armada[i]
		var x := detik
		var pindah := false
		while x > 0.0 and int(a["fase"]) != RUMAH:
			var f := int(a["fase"])
			if f == ANTAR or f == PULANG:
				var l := _pergi if f == ANTAR else _balik
				var tuju := _u(l, _za_tepi(i, a["ke"]) - 9.0) if f == ANTAR else _u(l, MASUK_ZA - 9.0)
				var perlu := (tuju - float(a["u"])) / LAJU
				if perlu > x:
					a["u"] = float(a["u"]) + x * LAJU
					x = 0.0
					pindah = true
					break
				x -= perlu
			else:
				x -= float(WAKTU[f])
				if x <= 0.0:
					break
			pindah = true
			if f == BONGKAR:
				_jual(i)
			if f == LADANG:
				Usaha.pindah(a["muat"], GameState.stok, 1 << 20)
				a["muat"] = {}
				a["fase"] = RUMAH
			else:
				a["fase"] = f + 1
				if f + 1 == ANTAR:
					a["u"] = _u(_pergi, 7249.0)
				elif f + 1 == PULANG:
					a["u"] = _u(_balik, _za_tepi(i, a["ke"]) + 18.0)
		if pindah:
			_letakkan(i)


# ---------- buku usaha ----------
func beli() -> void:
	GameState.armada.append({"muat": {}, "tujuan": "pabrik", "ke": "pabrik", "fase": RUMAH, "u": 0.0, "tunggu": 0.0})
	pulihkan()


## Tujuan berikutnya: tiap pembeli, lalu "" (tidak mengantar). Pikap yang sedang di jalan menyelesaikan antarannya dulu.
func ganti_tujuan(i: int) -> void:
	var u: Array = Usaha.PEMBELI.keys() + [""]
	var a: Dictionary = GameState.armada[i]
	a["tujuan"] = u[(u.find(a["tujuan"]) + 1) % u.size()]


func keadaan(i: int) -> String:
	var a: Dictionary = GameState.armada[i]
	var t: String = TULIS[int(a["fase"])]
	t = Bahasa.t(t) % Bahasa.t(Usaha.PEMBELI[a["ke"]]["nama"]) if t.contains("%s") else Bahasa.t(t)
	return t[0].to_upper() + t.substr(1)


# ---------- tiap bingkai ----------
func perbarui() -> void:
	var d: float = lalu.waktu - lalu._t_potret
	for i in range(truk.size()):
		var k: Array = truk[i].kini
		var isi: Dictionary = GameState.armada[i]["muat"]
		tumpuk[i].visible = not isi.is_empty() and k.size() == 3
		if not tumpuk[i].visible:
			continue
		var m: Transform3D = k[0]
		m.origin += m.basis.z * (float(k[1]) * d + float(k[2]) * d * d)
		tumpuk[i].global_transform = m
		tumpuk[i].atur(isi, Muatan.letak("pikap"))
