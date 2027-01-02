class_name Rahasia
extends Node3D
## Benda dan kejadian yang tidak ada di peta. SPOILER: isinya di docs/app/SPOILER-rahasia.md. Letaknya acak per permainan (GameState.benih_rahasia), jadi tiap pemain menemukannya di tempat lain.
## Hanya yang dekat dengan pemain yang dipasang; selebihnya cuma daftar titik.

signal pesan(teks: String)
signal halaman(teks: String)                              # selembar catatan, ditampilkan sebagai kertas

const F := "res://assets/rahasia/Rahasia.glb"
const JUMLAH := {"telepon": 34, "mesin": 34, "pintu": 14, "astronot": 7, "peti": 3, "robot": 6, "bebek": 2}
const TAMPIL := {"telepon": 130.0, "mesin": 110.0, "pintu": 220.0, "astronot": 45.0, "peti": 70.0, "robot": 90.0, "bebek": 700.0}
const KATA_TELEPON := [
	"\"Halo? Oh, bukan kamu. Atau justru kamu? Kalau begitu, jangan lupa menyiram.\"", "\"...rekaman ini berumur empat puluh tahun. Kalau kamu mendengarnya, berarti stasiunnya jadi. Bagus.\"",
	"\"Salah sambung. Tapi suaramu ramah. Semoga harimu menyenangkan.\"", "\"Ikuti cahaya kecil yang terbang di malam hari. Mereka tahu jalan yang tidak ada di peta.\"",
	"\"Tujuh orang kecil berpakaian putih. Kumpulkan semuanya dan kakimu akan ingat cara meninggalkan tanah.\"", "\"Ada pintu yang tidak menempel di rumah mana pun. Aku masuk lewat sana. Aku belum yakin ini sisi yang mana.\"",
	"Hanya suara ombak, lama sekali. Lalu seseorang berkata, \"Di sini tingginya sebukit.\"", "\"Nomor yang Anda tuju sedang mengorbit. Silakan coba tujuh tahun lagi.\"", "Seseorang bersiul lagu pengantar tidur, lalu menutup telepon pelan-pelan."]
const KATA_KERTAS := ["\"Lihat ke atas. Ada yang menyiram kebun di atas kepalamu.\"", "\"Kalau kamu lempar pesawat ini, ia akan membelok. Bukan salahmu, itu stasiunnya.\"", "\"Aku menulis ini dari sisi seberang. Kamu terlihat seperti titik yang baik.\"",
	"\"Resep bahagia: roti hangat, sepatu kering, dan satu orang yang menunggumu pulang.\"", "\"Yang menemukan ini: tolong lempar lagi.\""]
const KALENG := [["angin", "Kaleng berisi angin pagi"], ["selasa", "Soda rasa hari Selasa"], ["hujan", "Air hujan bersoda"], ["senyap", "Kaleng yang isinya sunyi"], ["bintang", "Permen bintang dalam kaleng"], ["kopi_dingin", "Kopi dingin yang mencurigakan"]]

## Benang yang menyambung semuanya: tiap jenis temuan memberi satu halaman dari orang yang membuatnya. Kalau lengkap, pintu berikutnya menuju ruang kerjanya.
const HALAMAN := {
	"telepon": "S, kalau telepon ini berdering, aku sedang tidak di rumah. Ada tiga puluh empat, semuanya tersambung ke satu meja. Di mana pun kamu berdiri, selalu ada satu yang cukup dekat untuk kamu angkat.",
	"mesin": "Kamu pernah bertanya seperti apa rasa hujan. Aku butuh sebelas percobaan, dan masih terlalu manis. Mesinnya gratis. Pertanyaanmu juga gratis.",
	"astronot": "Aku membuat tujuh, satu untuk tiap ulang tahun yang akan kulewatkan kalau hitunganku benar. Di tempatku nanti, tujuh tahun itu cuma satu jam.",
	"robot": "Ia menyapu supaya kelihatan berguna. Pekerjaan sebenarnya: berjalan di samping siapa pun yang sendirian. Di samping, tidak pernah di depan.",
	"kertas": "Semua yang dilempar di sini membelok. Kulipat ratusan, supaya satu saja mendarat tepat di depan kakimu.",
	"bebek": "Umur dua tahun kamu takut air. Jadi kubuat bebek sebesar rumah, supaya danaunya yang kelihatan kecil.",
	"balon": "Dari keranjang itu aku menghafal atap rumah kita. Di tempat airnya setinggi bukit, aku butuh sesuatu untuk dibayangkan.",
	"kunang": "Hati dulu, lalu bintang, lalu paus. Baru anak panah. Aku ingin kamu senang dulu sebelum disuruh ke mana-mana.",
	"peti": "Koinnya cokelat, karena koin sungguhan tidak bisa dimakan. Apelnya dari pohon yang kita tanam berdua. Semoga pohonnya masih ada.",
	"teropong": "Teropong ini kuarahkan sebelum berangkat. Ada titik kecil di tepi yang gelap, hampir tidak bergerak. Itu aku, sedang melambai pelan sekali.",
	"pintu": "Pintu adalah yang terakhir kubuat. Empat belas daun pintu, satu ruangan di baliknya. Ruangan itu baru mau terbuka untuk orang yang sudah mengenal semua yang lain."}
const REKAMAN := ["(pita berderak) S. Kalau kamu mendengar ini, berarti kamu menemukan semuanya, dan berarti kamu sudah besar.", "Di kusen pintu ada tanda tinggimu waktu umur dua. Garis putus di atasnya cuma tebakanku. Tolong betulkan.", "Di tempatku baru lewat beberapa menit. Sepatuku bahkan belum kering. Aku tidak menghilang. Aku cuma lambat.", "Ada foto di meja ini. Di baliknya kutulis tempatku. Jangan buru-buru. Selama apa pun kamu bersiap, aku belum sempat ke mana-mana."]
const RUANG_Z := 1408.0
const RUANG_H := -40.0

var peta: Peta
var dek: DekSkyway                                         # meminjamkan model ruangannya
var di_ruang := false
var _ruang: Node3D
var _halang_ruang: Array = []
var _rekam := -1
var _t_rekam := 0.0
var pemain: CharacterBody3D
var malam := 0.0
var hijau := PackedByteArray()                            # petak 16 m berumput (tumbuhan.gd)
var titik := {}                                            # jenis -> Array[Dictionary] {s, za, arah, no}
var ada := {}                                              # "jenis no" -> Node3D
var temu := {}                                             # yang sudah ditemukan, ikut simpanan
var _rn := RandomNumberGenerator.new()
var _model := {}
var _bunyi := {}
var _t := 0.0
var _benih := 0
var _dekat: Array = []
var _dering := 0.0
var _jeda_dering := 40.0
var _kucing := {}                                          # robot yang sedang mengikuti
var _kertas := {}
var _jeda_kertas := 240.0
var _balon: Node3D
var _kunang: MultiMeshInstance3D
var _kunang_o := Transform3D()
var _kunang_t := -1.0
var _jeda_kunang := 50.0
var _kunang_benih := PackedVector3Array()
var _bentuk: Array = []
var _pintu_t := -1.0
var _suara: AudioStreamPlayer3D


func pasang(p: Peta, pm: CharacterBody3D) -> void:
	peta = p
	pemain = pm
	pemain.rahasia = self
	Belanja.tambahan["apel_emas"] = ["Apel emas", 0, "apel"]
	Belanja.tambahan["astronot"] = ["Astronot keramik", 0, ""]
	Belanja.tambahan["foto_lama"] = ["Foto lama dua orang", 0, ""]
	for k in KALENG:
		Belanja.tambahan[k[0]] = [k[1], 0, "kaleng"]
	_susun()
	_suara = AudioStreamPlayer3D.new()
	_suara.unit_size = 5.0
	_suara.max_distance = 70.0
	add_child(_suara)


# ---------- letak ----------
func _susun() -> void:
	if GameState.benih_rahasia == 0:
		GameState.benih_rahasia = 1 + randi() % 1000000
	_rn.seed = GameState.benih_rahasia
	_benih = GameState.benih_rahasia
	titik = {}
	for k in ada:
		(ada[k] as Node).queue_free()
	ada = {}
	var kait: Array = []
	for q in peta.h["spots"]:
		if q["za"] > 40.0 and q["za"] < 7950.0:
			kait.append(Vector2(q["s"], q["za"]))
	var kota: Array = peta.kota.gedung.filter(func(x: KotaDekat.Gd) -> bool: return x.g in [0, 1, 2, 12, 13] and x.naik < 1.0 and minf(x.w, x.d) > 7.0)
	for jenis in JUMLAH:
		titik[jenis] = []
		for no in range(JUMLAH[jenis]):
			for _coba in range(400):
				var q: Dictionary = _di_dinding(kota, jenis) if jenis in ["telepon", "mesin"] else _di_alam(kait, jenis, no)
				if not q.is_empty() and jenis in ["telepon", "mesin"] and _depan_pintu(q["s"], q["za"]):      # dipindah dengan acakan lain, supaya letak benda sesudahnya tetap
					var utama := _rn
					_rn = RandomNumberGenerator.new()
					_rn.seed = GameState.benih_rahasia * 97 + no + (500 if jenis == "mesin" else 0)
					for _lagi in range(300):
						q = _di_dinding(kota, jenis)
						if not q.is_empty() and not _depan_pintu(q["s"], q["za"]):
							break
					_rn = utama
				if not q.is_empty():
					q["no"] = no
					titik[jenis].append(q)
					break


## Di trotoar, merapat ke pojok muka gedung supaya tidak menghalangi pintu toko.
func _di_dinding(kota: Array, jenis: String) -> Dictionary:
	var x: KotaDekat.Gd = kota[_rn.randi() % kota.size()]
	if x.za > 1400.0 and _rn.randf() < 0.6:                    # lebih sering di kota tempat pemain mulai
		return {}
	var m: Array = TokoIsi._muka(x)[_rn.randi() % 4]
	var sisi := -1.0 if _rn.randf() < 0.5 else 1.0
	var u: float = sisi * (m[4] * 0.5 - (0.62 if jenis == "telepon" else 0.55))
	var keluar := 0.92 if jenis == "telepon" else 0.55
	var p: Vector3 = m[1] * (m[2] + keluar) + m[0] * u
	var s := Stasiun.bungkus(x.s + p.x)
	var za := x.za + p.z
	for e in [Vector2(0, 0), Vector2(m[1].x, m[1].z) * 1.5, Vector2(m[0].x, m[0].z) * 0.6, Vector2(m[0].x, m[0].z) * -0.6]:
		if peta.kota._tertutup(s + e.x, za + e.y, -1) > 0.1 or peta.jenis_tanah(s + e.x, za + e.y) != "keras" or absf(peta.tinggi(s + e.x, za + e.y) - peta.tinggi(s, za)) > 0.12:
			return {}
	if not _bebas(s, za, 1.1):
		return {}
	return {"s": s, "za": za, "arah": atan2(m[1].x, m[1].z)}


## Ada pintu toko atau lobi dalam 2 m.
func _depan_pintu(s: float, za: float) -> bool:
	for e in [Vector2(3, 3), Vector2(-3, 3), Vector2(3, -3), Vector2(-3, -3)]:
		for no: int in peta.kota._petak.get(Vector2i(int(floor((s + e.x) / 32.0)), int(floor((za + e.y) / 32.0))), []):
			var x: KotaDekat.Gd = peta.kota.gedung[no]
			if absf(s - x.s) > x.w * 0.5 + 3.0 or absf(za - x.za) > x.d * 0.5 + 3.0 or x.naik >= 1.0:
				continue
			for d: Vector2 in TokoIsi.titik_pintu(peta.kota, no):
				if Vector2(s, za).distance_to(d) < 2.0:
					return true
	return false


func _bebas(s: float, za: float, r: float) -> bool:
	for id in [Peta.id_sel(s, za)]:
		for nm in peta._set:
			var d: Dictionary = peta._set[nm]
			if d["lebar"] != 16 or not d["sel"].has(id):
				continue
			var c: Vector2i = d["sel"][id]
			var p := Stasiun.pos(s, za)
			for i in range(c.x, c.x + c.y):
				if Vector3(d["data"][i * 16 + 3], d["data"][i * 16 + 7], d["data"][i * 16 + 11]).distance_squared_to(p) < r * r:
					return false
	return true


func _di_alam(kait: Array, jenis: String, no: int) -> Dictionary:
	var k: Vector2 = kait[(no * 5 + _rn.randi() % 3) % kait.size()] if jenis == "astronot" else kait[_rn.randi() % kait.size()]
	var a := _rn.randf() * TAU
	var r := _rn.randf_range(12.0, 60.0) if jenis == "astronot" else _rn.randf_range(35.0, 420.0 if jenis == "bebek" else 210.0)
	var s := Stasiun.bungkus(k.x + cos(a) * r)
	var za := k.y + sin(a) * r
	if za < 30.0 or za > 7960.0:
		return {}
	var lb := 6.0 if jenis == "bebek" else 1.6
	var h := peta.tinggi(s, za)
	for i in range(9):
		var e := Vector2.ZERO if i == 0 else Vector2(cos(i * PI / 4.0), sin(i * PI / 4.0)) * lb
		var w := peta.air(s + e.x, za + e.y)
		if jenis == "bebek":
			if w.y < 0.7:
				return {}
			h = w.x
			continue
		if w.y > 0.0 or peta.jenis_tanah(s + e.x, za + e.y) != "rumput" or absf(peta.tinggi(s + e.x, za + e.y) - h) > 0.25 or peta.kota._tertutup(s + e.x, za + e.y, -1) > 0.0:
			return {}
	if jenis != "bebek" and (hijau[mini(int(za / 16.0), 499) * 393 + posmod(int(floor(s / 16.0)), 393)] != 1 or not _bebas(s, za, 1.8)):      # hijau = petak berumput; ladang tidak termasuk
		return {}
	return {"s": s, "za": za, "arah": _rn.randf() * TAU, "h": h}


# ---------- pasang dan lepas ----------
func _ambil(nama: String) -> Node3D:
	if _model.is_empty():
		var g: Node = load(F).instantiate()
		for c in g.get_children():
			g.remove_child(c)
			c.owner = null
			(c as Node3D).transform = Transform3D.IDENTITY
			for n: Node in c.find_children("*", "", true, false):
				n.owner = null
			_model[String(c.name)] = c
		g.free()
	return (_model[nama] as Node3D).duplicate()


func _exit_tree() -> void:
	for k in _model:
		(_model[k] as Node).free()
	_model = {}


func _muncul(jenis: String, q: Dictionary) -> Node3D:
	var n := _ambil(jenis)
	add_child(n)
	n.global_transform = Stasiun.di(q["s"], q["za"], q.get("h", peta.tinggi(q["s"], q["za"])), q["arah"])
	if jenis in ["telepon", "mesin", "pintu"]:                 # muka model menghadap +z sesudah diimpor
		var b := StaticBody3D.new()
		b.collision_layer = Peta.LAPIS
		for k in ([[Vector3(0, 1.2, -0.44), Vector3(0.98, 2.4, 0.08)], [Vector3(-0.44, 1.2, 0), Vector3(0.08, 2.4, 0.98)], [Vector3(0.44, 1.2, 0), Vector3(0.08, 2.4, 0.98)]] if jenis == "telepon"
				else [[Vector3(0, 0.95, 0), Vector3(0.98, 1.9, 0.78)]] if jenis == "mesin" else [[Vector3(-0.53, 1.1, 0), Vector3(0.14, 2.2, 0.24)], [Vector3(0.53, 1.1, 0), Vector3(0.14, 2.2, 0.24)]]):
			var c := CollisionShape3D.new()
			var x := BoxShape3D.new()
			x.size = k[1]
			c.shape = x
			c.position = k[0]
			b.add_child(c)
		n.add_child(b)
	if jenis == "bebek":
		n.scale = Vector3.ONE * 2.6
	if jenis == "peti" and temu.has("peti %d" % q["no"]):
		_simpul(n, "tutup").rotation.x = -1.9
		_simpul(n, "isi").visible = false
	n.set_meta("q", q)
	n.set_meta("jenis", jenis)
	return n


static func _simpul(n: Node, nama: String) -> Node3D:
	return n.find_child(nama, true, false) as Node3D


func _segarkan() -> void:
	var p := pemain.global_position
	_dekat = []
	var jr := 3.0
	for jenis in titik:
		for q in titik[jenis]:
			var k := "%s %d" % [jenis, q["no"]]
			if jenis == "astronot" and temu.has(k):
				continue
			var d := Stasiun.pos(q["s"], q["za"], q.get("h", 0.0)).distance_to(p)
			if d < TAMPIL[jenis] and not ada.has(k):
				ada[k] = _muncul(jenis, q)
			elif d > TAMPIL[jenis] + 25.0 and ada.has(k) and _kucing.get("k", "") != k:
				ada[k].queue_free()
				ada.erase(k)
			var dk: float = d if not ada.has(k) else (ada[k] as Node3D).global_position.distance_to(p)
			var bts := {"telepon": 1.7, "mesin": 1.9, "pintu": 1.7, "astronot": 2.0, "peti": 2.0, "robot": 1.8, "bebek": 9.0}[jenis] as float
			if dk < bts and dk < jr + (6.0 if jenis == "bebek" else 0.0):
				jr = dk
				_dekat = [jenis, q, k]


# ---------- aksi ----------
func aksi() -> Array:
	if pemain.kendaraan:
		return []
	if di_ruang:
		return _aksi_ruang()
	if not _kertas.is_empty() and _kertas["t"] >= 1.0 and (_kertas["n"] as Node3D).global_position.distance_to(pemain.global_position) < 2.2:
		return ["kertas", "Baca pesawat kertas"]
	if _dekat.is_empty():
		return []
	match _dekat[0]:
		"telepon": return ["telepon", "Angkat telepon"]
		"mesin": return ["mesin", "Tekan tombol acak"]
		"pintu": return ["pintu", "Buka pintu"]
		"astronot": return ["astronot", "Ambil patung kecil ini"]
		"peti": return [] if temu.has(_dekat[2]) else ["peti", "Buka peti"]
		"robot": return ["robot", "Elus" if _kucing.get("k", "") == _dekat[2] else "Panggil"]
		"bebek": return ["bebek", "Pencet"]
	return []


func lakukan() -> bool:
	var a := aksi()
	if a.is_empty():
		return false
	if di_ruang:
		return _lakukan_ruang(a[0])
	if a[0] == "kertas":
		_catat("kertas")
		pesan.emit(KATA_KERTAS[randi() % KATA_KERTAS.size()])
		_jeda_kertas = 420.0 + randf() * 600.0
		(_kertas["n"] as Node).queue_free()
		_kertas = {}
		return true
	var n: Node3D = ada.get(_dekat[2])
	if n == null:
		return false
	if a[0] != "pintu":
		_catat(a[0])
	match a[0]:
		"telepon":
			var i: int = int(temu.get("kata", _dekat[1]["no"]))
			temu["kata"] = i + 1
			pesan.emit(KATA_TELEPON[i % KATA_TELEPON.size()] if _dering > 0.0 or randf() < 0.75 else "Nada sambung. Tidak ada siapa-siapa.")
			_dering = 0.0
			_jeda_dering = 200.0 + randf() * 300.0
			_putar(n, "klik")
		"mesin":
			var k: Array = KALENG[randi() % KALENG.size()]
			GameState.tas[k[0]] = int(GameState.tas.get(k[0], 0)) + 1
			pesan.emit("Klotak. %s. Gratis, katanya." % k[1])
			pemain.belanja._pegang("kaleng")
			_putar(n, "klotak")
		"pintu":
			_putar(n, "derit")
			_pintu_t = 0.0
			set_meta("pintu", _dekat)
		"astronot":
			temu[_dekat[2]] = true
			n.queue_free()
			ada.erase(_dekat[2])
			var c := temu.keys().filter(func(x: String) -> bool: return x.begins_with("astronot")).size()
			GameState.tas["astronot"] = c
			_putar(null, "lonceng")
			if c >= JUMLAH["astronot"]:
				pemain.lompat_kali = 2.6
				pesan.emit("Yang ketujuh. Kakimu terasa ringan. Coba melompat.")
			else:
				pesan.emit("Astronot keramik kecil, melambai. Yang ke-%d." % c)
			_dekat = []
		"peti":
			temu[_dekat[2]] = true
			var t := create_tween()
			t.tween_property(_simpul(n, "tutup"), "rotation:x", -1.9, 1.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			GameState.tas["apel_emas"] = int(GameState.tas.get("apel_emas", 0)) + 1
			_putar(n, "lonceng")
			pesan.emit("Koin cokelat, dan di antaranya satu apel emas. Apelnya masuk tas.")
		"robot":
			if _kucing.get("k", "") == _dekat[2]:
				_putar(n, "dengkur")
				_kucing["senang"] = 1.6
			else:
				_kucing = {"k": _dekat[2], "n": n, "p": n.global_position, "senang": 1.2, "v": 0.0}
				_putar(n, "pip")
				pesan.emit("Robot penyapu bertelinga kucing. Sepertinya ia memilihmu.")
		"bebek":
			_putar(n, "cit")
			var t := create_tween()
			t.tween_property(n, "scale", Vector3(2.8, 2.1, 2.8), 0.10)
			t.tween_property(n, "scale", Vector3.ONE * 2.6, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	return true


# ---------- tiap bingkai ----------
func perbarui(dt: float) -> void:
	if peta == null:
		return
	_t -= dt
	if _t <= 0.0:
		_t = 0.25
		if pemain.kendaraan == null or _balon == null or randf() < 0.3:
			_segarkan()
	_telepon(dt)
	_ikut(dt)
	_terbang(dt)
	_lewat_pintu(dt)
	_melayang()
	_cahaya_kecil(dt)
	_putar_rekaman(dt)
	for k in ada:
		var n: Node3D = ada[k]
		if k.begins_with("bebek"):
			var w := GameState.station_hours * 25.0
			var q: Dictionary = n.get_meta("q")
			var sk := n.scale
			n.global_transform = Stasiun.di(q["s"], q["za"], q["h"] - 0.42 + 0.06 * sin(w * 2.1), q["arah"] + 0.25 * sin(w * 0.33))
			n.rotate_object_local(Vector3.FORWARD, 0.035 * sin(w * 1.7))
			n.scale = sk


func _telepon(dt: float) -> void:
	_jeda_dering -= dt
	if _dering > 0.0:
		_dering -= dt
		return
	if _jeda_dering > 0.0:
		return
	_jeda_dering = 6.0
	for k in ada:
		if k.begins_with("telepon") and (ada[k] as Node3D).global_position.distance_to(pemain.global_position) < 28.0:
			_putar(ada[k], "dering")
			_dering = 14.0
			_jeda_dering = 150.0 + randf() * 260.0
			return


func _ikut(dt: float) -> void:
	if _kucing.is_empty():
		return
	var n: Node3D = _kucing["n"]
	if not is_instance_valid(n):
		_kucing = {}
		return
	var p: Vector3 = _kucing["p"]
	var tuju := pemain.global_position - pemain.global_basis.z * -1.1 + pemain.global_basis.x * 0.9
	var d := tuju - p
	d -= Stasiun.atas(p) * d.dot(Stasiun.atas(p))
	if d.length() > 60.0 or pemain.kendaraan:                 # tertinggal: menunggu di tempatnya
		return
	var v := clampf((d.length() - 0.7) * 1.6, 0.0, 5.5)
	_kucing["v"] = lerpf(_kucing["v"], v, 1.0 - exp(-dt * 4.0))
	if d.length() > 0.05:
		p += d.normalized() * _kucing["v"] * dt
	var k := Stasiun.koord(p)
	p = Stasiun.pos(k.x, k.y, peta.tinggi(k.x, k.y))
	_kucing["p"] = p
	var up := Stasiun.atas(p)
	var maju := (d if _kucing["v"] > 0.15 else pemain.global_position - p)
	maju = (maju - up * maju.dot(up)).normalized()
	if maju.length() > 0.5:                                     # hidung model = +x
		var b := Basis(maju, up, maju.cross(up))
		n.global_transform = Transform3D(n.global_basis.orthonormalized().slerp(b, 1.0 - exp(-dt * 6.0)), p)
	_kucing["senang"] = maxf(_kucing["senang"] - dt, 0.0)
	var w := Time.get_ticks_msec() * 0.001
	var kp := _simpul(n, "kepala")
	kp.rotation = Vector3(0.12 * sin(w * 1.3), 0.35 * sin(w * 0.7), 0.0)
	_simpul(n, "mata").scale = Vector3(1, 0.12 if fmod(w, 3.7) < 0.12 or _kucing["senang"] > 0.0 else 1.0, 1)
	_simpul(n, "ekor").rotation.x = sin(w * (9.0 if _kucing["senang"] > 0.0 else 2.2)) * 0.45


func _terbang(dt: float) -> void:
	if _kertas.is_empty():
		_jeda_kertas -= dt
		if _jeda_kertas < 0.0 and not di_ruang and pemain.berpijak and pemain.kendaraan == null and pemain.belanja.kini.is_empty() and pemain.gedung.kini.is_empty() and pemain.dek.kini.is_empty() and (pemain.rumah == null or pemain.rumah.kini == null):
			var k := Stasiun.koord(pemain.global_position)
			var ah: float = pemain.arah + randf_range(-0.5, 0.5)
			var e := Vector2(k.x + sin(ah) * 5.0, k.y + cos(ah) * 5.0)
			_jeda_kertas = 30.0
			if peta.kota._tertutup(e.x, e.y, -1) > 0.0 or peta.air(e.x, e.y).y > 0.0 or k.z > 5.0:
				return
			var n := _ambil("kertas")
			add_child(n)
			var a := Stasiun.pos(k.x + sin(ah) * 46.0 + 9.0, k.y + cos(ah) * 46.0, 15.0)
			_kertas = {"n": n, "t": 0.0, "a": a, "b": Stasiun.pos(e.x, e.y, peta.tinggi(e.x, e.y) + 0.06), "l": a}
		return
	var n: Node3D = _kertas["n"]
	if _kertas["t"] >= 1.0:
		if n.global_position.distance_to(pemain.global_position) > 70.0:
			n.queue_free()
			_kertas = {}
			_jeda_kertas = 200.0
		return
	_kertas["t"] = minf(_kertas["t"] + dt / 9.0, 1.0)
	var t: float = _kertas["t"]
	var up := Stasiun.atas(_kertas["b"])
	var sm := up.cross(Vector3(0, 0, 1)).normalized()
	var p: Vector3 = (_kertas["a"] as Vector3).lerp(_kertas["b"], t) + sm * sin(t * 9.0) * 3.2 * (1.0 - t) + up * sin(t * 13.0) * 0.8 * (1.0 - t)
	var d: Vector3 = p - _kertas["l"]
	_kertas["l"] = p
	if d.length() > 1e-4:
		d = d.normalized()
		var sp := d.cross(up).normalized()
		n.global_transform = Transform3D(Basis(d, sp.cross(d), sp).rotated(d, sin(t * 9.0 + 1.2) * 0.5 * (1.0 - t)), p)


func _lewat_pintu(dt: float) -> void:
	if _pintu_t < 0.0:
		return
	var sebelum := _pintu_t
	_pintu_t += dt
	var q: Array = get_meta("pintu")
	var n: Node3D = ada.get(q[2])
	if n:
		_simpul(n, "daun").rotation.y = -1.5 * smoothstep(0.0, 0.9, _pintu_t)
	if sebelum < 1.0 and _pintu_t >= 1.0:
		if lengkap() and (not temu.has("rekaman") or randf() < 0.3):
			_masuk_ruang()
			return
		var lain: Array = titik["pintu"].filter(func(x: Dictionary) -> bool: return x["no"] != q[1]["no"])
		var x: Dictionary = lain[randi() % lain.size()]
		var a: float = x["arah"]
		pemain.pindah(x["s"] + sin(a) * 1.5, x["za"] + cos(a) * 1.5, rad_to_deg(a))
		peta._antre.clear()
		peta.perbarui(pemain.global_position, true)
		_segarkan()
		_putar(null, "lonceng")
		pesan.emit(["Ini bukan tempat yang tadi.", "Sisi sebaliknya ternyata di sini.", "Pintunya tidak punya alasan. Kamu juga tidak perlu."][randi() % 3])
		_catat("pintu")
	if _pintu_t > 2.4:
		_pintu_t = -1.0
		if n and is_instance_valid(n):
			_simpul(n, "daun").rotation.y = 0.0


func _melayang() -> void:
	var j := GameState.station_hours
	var hari := int(j / 24.0)
	var jam := fmod(j, 24.0)
	var h := float((hash(hari * 7 + GameState.benih_rahasia)) % 1000) / 1000.0
	var tampil := jam > 6.2 and jam < 18.5 and h < 0.75
	if not tampil:
		if _balon:
			_balon.queue_free()
			_balon = null
		return
	if _balon == null:
		_balon = _ambil("balon")
		add_child(_balon)
	var t := (jam - 6.2) / 12.3
	var s := 80.0 + h * 420.0 + 260.0 * sin(t * 5.0 + h * 9.0)
	var za := 420.0 + t * 1500.0 + h * 300.0
	_balon.global_transform = Stasiun.di(s, za, 74.0 + 16.0 * sin(t * 11.0) + 12.0, t * 4.0)
	_simpul(_balon, "semburan").visible = fmod(jam * 40.0, 7.0) < 1.6
	if _balon.global_position.distance_to(pemain.global_position) < 150.0 and not pemain.kendaraan:
		_catat("balon")


# ---------- cahaya kecil di malam hari ----------
func _cahaya_kecil(dt: float) -> void:
	if _kunang_t < 0.0:
		if malam < 0.75 or pemain.kendaraan:
			return
		_jeda_kunang -= dt
		if _jeda_kunang > 0.0:
			return
		_jeda_kunang = 20.0
		var k := Stasiun.koord(pemain.global_position)
		for i in range(40):
			var a := randf() * TAU
			var r := randf_range(14.0, 38.0)
			var q := Vector2(k.x + cos(a) * r, k.y + sin(a) * r)
			if peta.jenis_tanah(q.x, q.y) == "rumput" and peta.kota._tertutup(q.x, q.y, -1) <= 0.0 and peta.air(q.x, q.y).y <= 0.0:
				_kunang_o = Stasiun.di(q.x, q.y, peta.tinggi(q.x, q.y))
				_kunang_t = 0.0
				_siap_kunang()
				break
		return
	_kunang_t += dt
	var u := _kunang_t
	if u > 74.0 or _kunang_o.origin.distance_to(pemain.global_position) > 130.0:
		_kunang_t = -1.0
		_jeda_kunang = 260.0 + randf() * 400.0
		_kunang.visible = false
		return
	_kunang.visible = true
	# lima babak: bertebaran, tiga bentuk, lalu anak panah ke peti terdekat
	var b := clampf(u / 13.0, 0.0, 4.999)
	var i0 := int(b)
	if i0 == 4 and _kunang_o.origin.distance_to(pemain.global_position) < 90.0:
		_catat("kunang")
	var f := smoothstep(0.0, 0.42, b - i0)
	var la: PackedVector3Array = _bentuk[i0]
	var lb: PackedVector3Array = _bentuk[i0 - 1] if i0 > 0 else _kunang_benih
	var hidup := smoothstep(0.0, 5.0, u) * (1.0 - smoothstep(68.0, 74.0, u))
	var mm := _kunang.multimesh
	for i in range(mm.instance_count):
		var g := float(i)
		var p := lb[i].lerp(la[i], clampf(f * 1.5 - fmod(g * 0.381, 0.5), 0.0, 1.0))
		p += Vector3(sin(u * 1.3 + g), sin(u * 1.7 + g * 2.1), sin(u * 1.1 + g * 0.7)) * (0.05 + 0.35 * (1.0 - f) * float(i0 < 4))
		var sk := hidup * (0.55 + 0.45 * sin(u * 3.0 + g * 1.9))
		mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * maxf(sk, 0.001)), p))


func _siap_kunang() -> void:
	var n := 220
	if _kunang == null:
		_kunang = MultiMeshInstance3D.new()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		var b := SphereMesh.new()
		b.radius = 0.028
		b.height = 0.056
		b.radial_segments = 6
		b.rings = 3
		mm.mesh = b
		mm.instance_count = n
		_kunang.multimesh = mm
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(2.6, 3.2, 0.9)
		_kunang.material_override = m
		_kunang.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_kunang.custom_aabb = AABB(Vector3(-9, -1, -9), Vector3(18, 12, 18))
		add_child(_kunang)
	_kunang.global_transform = _kunang_o
	var hd := _kunang_o.affine_inverse() * pemain.global_position      # bentuk menghadap pemain
	var y := atan2(hd.x, hd.z)
	var pt := Basis(Vector3.UP, y)
	_kunang_benih = PackedVector3Array()
	var sebar := PackedVector3Array()
	var hati := PackedVector3Array()
	var bintang := PackedVector3Array()
	var paus := PackedVector3Array()
	var panah := PackedVector3Array()
	var dekat := {}
	var jr := 1e9
	for q in titik["peti"]:
		var d := Stasiun.pos(q["s"], q["za"]).distance_to(pemain.global_position)
		if d < jr and not temu.has("peti %d" % q["no"]):
			jr = d
			dekat = q
	var ar := Vector3(0, 0, 1)
	if not dekat.is_empty():
		var v := _kunang_o.affine_inverse() * Stasiun.pos(dekat["s"], dekat["za"])
		ar = Vector3(v.x, 0.0, v.z).normalized()
	var sp := ar.cross(Vector3.UP)
	for i in range(n):
		var t := float(i) / n
		_kunang_benih.append(Vector3(randf_range(-7, 7), randf_range(0.2, 0.6), randf_range(-7, 7)))
		sebar.append(Vector3(randf_range(-6, 6), randf_range(0.6, 4.5), randf_range(-6, 6)))
		var a := t * TAU
		hati.append(pt * Vector3(16.0 * pow(sin(a), 3.0) * 0.13, 3.4 + (13.0 * cos(a) - 5.0 * cos(2.0 * a) - 2.0 * cos(3.0 * a) - cos(4.0 * a)) * 0.13, 0.0))
		var ng := fmod(t * 5.0, 1.0)
		var i5 := int(t * 5.0)
		var v0 := Vector2(sin(i5 * TAU * 0.4), cos(i5 * TAU * 0.4))
		var v1 := Vector2(sin((i5 + 1) * TAU * 0.4), cos((i5 + 1) * TAU * 0.4))
		var vb := v0.lerp(v1, ng) * 2.4
		bintang.append(pt * Vector3(vb.x, 3.4 + vb.y, 0.0))
		var wp := Vector2(cos(a) * 2.6, sin(a) * (1.1 if sin(a) > 0.0 else 0.7)) if t < 0.72 else Vector2(-2.6 - fmod(t * 9.0, 1.0) * 1.3, (fmod(t * 9.0, 1.0)) * (1.1 if i % 2 == 0 else -0.5))
		if t > 0.93:
			wp = Vector2(0.9 + (float(i % 5) - 2.0) * 0.10 * (1.0 + float(i % 3)), 1.2 + float(i % 3) * 0.35)
		paus.append(pt * Vector3(wp.x, 3.3 + wp.y, 0.0))
		var l := fmod(t * 3.0, 1.0)
		panah.append((ar * (l * 7.0 - 3.5) if t < 0.5 else ar * (3.5 - l * 1.9) + sp * l * 1.6 * (1.0 if i % 2 == 0 else -1.0)) + Vector3.UP * 2.2)
	_bentuk = [sebar, hati, bintang, paus, panah]


# ---------- bunyi buatan ----------
func _putar(n: Node3D, nama: String) -> void:
	_suara.global_position = n.global_position + Stasiun.atas(n.global_position) if n else pemain.global_position + Stasiun.atas(pemain.global_position)
	_suara.stream = _nada(nama)
	_suara.play()


func _nada(nama: String) -> AudioStreamWAV:
	if _bunyi.has(nama):
		return _bunyi[nama]
	const R := 22050
	var lama: float = {"dering": 13.0, "klik": 0.12, "klotak": 0.7, "derit": 1.1, "lonceng": 1.8, "pip": 0.35, "dengkur": 1.6, "cit": 0.42}[nama]
	var b := PackedByteArray()
	b.resize(int(lama * R) * 2)
	var f := 0.0
	var a := 0.0
	for i in range(int(lama * R)):
		var t := float(i) / R
		var x := 0.0
		match nama:
			"dering":
				var g := fmod(t, 4.0)
				x = (sin(TAU * 1180.0 * t) + 0.6 * sin(TAU * 1490.0 * t) + 0.3 * sin(TAU * 2950.0 * t)) * (0.55 + 0.45 * signf(sin(TAU * 11.0 * t))) * 0.22 * float(g < 1.7) * minf(g * 60.0, 1.0)
			"klik":
				x = randf_range(-1, 1) * exp(-t * 90.0) * 0.5
			"klotak":
				for q in [0.0, 0.11, 0.19, 0.34]:
					if t > q:
						x += (sin(TAU * 310.0 * (t - q)) + 0.7 * sin(TAU * 873.0 * (t - q)) + randf_range(-0.4, 0.4)) * exp(-(t - q) * 38.0) * 0.32
			"derit":
				f += (210.0 + 90.0 * sin(t * 7.0) + 60.0 * sin(t * 23.0)) / R
				x = (fmod(f, 1.0) * 2.0 - 1.0) * 0.10 * sin(PI * t / lama) * (0.6 + 0.4 * sin(t * 61.0))
			"lonceng":
				for q in [[0.0, 1046.5], [0.10, 1318.5], [0.20, 1568.0], [0.34, 2093.0]]:
					if t > q[0]:
						x += (sin(TAU * q[1] * (t - q[0])) + 0.25 * sin(TAU * q[1] * 2.76 * (t - q[0]))) * exp(-(t - q[0]) * 4.5) * 0.17
			"pip":
				x = sin(TAU * (900.0 + 700.0 * floorf(t * 9.0)) * t) * 0.20 * float(fmod(t * 9.0, 1.0) < 0.7)
			"dengkur":
				a = lerpf(a, randf_range(-1, 1), 0.10)
				x = a * (0.5 + 0.5 * sin(TAU * 25.0 * t)) * 0.9 * sin(PI * t / lama)
			"cit":
				f += (1250.0 + 900.0 * sin(PI * t / lama) + 40.0 * sin(t * 190.0)) / R
				x = (sin(TAU * f) + 0.4 * sin(TAU * f * 2.0)) * 0.3 * sin(PI * t / lama)
		b.encode_s16(i * 2, int(clampf(x, -1.0, 1.0) * 30000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = R
	w.data = b
	_bunyi[nama] = w
	return w


# ---------- halaman dan ruang kerja ----------
func jumlah_halaman() -> int:
	return HALAMAN.keys().filter(func(k: String) -> bool: return temu.has("hal " + k)).size()


func lengkap() -> bool:
	return jumlah_halaman() == HALAMAN.size()


## Halaman yang sudah ditemukan, menurut urutan ditemukannya.
func buku() -> Array:
	return temu.keys().filter(func(k: String) -> bool: return k.begins_with("hal ") and HALAMAN.has(k.substr(4))).map(func(k: String) -> String: return HALAMAN[k.substr(4)])


func _catat(jenis: String) -> void:
	if not HALAMAN.has(jenis) or temu.has("hal " + jenis):
		return
	temu["hal " + jenis] = true
	halaman.emit(HALAMAN[jenis])
	pesan.emit("Selembar halaman terselip di sini. Kamu menyimpannya di buku biru." if not lengkap() else "Semua halamannya lengkap. Tinggal satu pintu lagi.")


func teropong() -> void:
	pesan.emit("Saturnus memenuhi lensa. Di tepinya ada satu titik yang tidak ikut bergeser.")
	_catat("teropong")


static func kerangka_ruang() -> Transform3D:
	return Stasiun.di(PI * 1000.0 + 300.0, RUANG_Z, RUANG_H)


func _masuk_ruang() -> void:
	if _ruang == null:
		_ruang = dek.benda("bengkel")
		_ruang.name = "Ruang"
		add_child(_ruang)
		_ruang.global_transform = kerangka_ruang()
		_halang_ruang = dek._isi["bengkel"]["halang"].filter(func(b: Array) -> bool: return b[0] < 0.5)
	di_ruang = true
	_pintu_t = -1.0
	pemain.global_position = kerangka_ruang() * Vector3(0, 0.0, -0.9)
	pemain.velocity = Vector3.ZERO
	pemain.berpijak = true
	pemain.arah = PI                                         # menghadap ke dalam
	pemain._tegakkan()
	_putar(null, "lonceng")
	pesan.emit("Ruangan ini berbau kayu dan cat. Lampunya masih menyala.")


func keluar_ruang() -> void:
	di_ruang = false
	_rekam = -1
	if _ruang:
		_ruang.queue_free()
		_ruang = null


func langkah(delta: float, gerak: Vector3) -> bool:
	if not di_ruang:
		return false
	var t := kerangka_ruang()
	var q := t.affine_inverse() * (pemain.global_position + gerak * delta)
	var q0 := t.affine_inverse() * pemain.global_position
	var p := Vector2(q0.x, -q0.z)
	for c in [Vector2(q.x, -q.z), Vector2(q.x, -q0.z), Vector2(q0.x, -q.z)]:
		if _lega_ruang(c):
			p = c
			break
	pemain.global_position = t * Vector3(p.x, 0.0, -p.y)
	pemain.velocity = gerak
	pemain.berpijak = true
	return true


func _lega_ruang(p: Vector2) -> bool:
	if absf(p.x) > 2.68 or p.y < 0.32 or p.y > 5.68:
		return false
	for b in _halang_ruang:
		if Vector2(maxf(maxf(b[1] - p.x, p.x - b[2]), 0.0), maxf(maxf(b[3] - p.y, p.y - b[4]), 0.0)).length() < 0.24:
			return false
	return true


func _aksi_ruang() -> Array:
	var q := kerangka_ruang().affine_inverse() * pemain.global_position
	if Vector2(q.x - 1.9, -q.z - 2.0).length() < 1.35:
		if temu.has("rekaman") and _rekam < 0:
			return ["foto", "Balik fotonya"] if not temu.has("foto") else ["rekam", "Putar rekaman"]
		return ["rekam", "Putar rekaman"] if _rekam < 0 else []
	if absf(q.x) < 0.9 and -q.z < 1.2:
		return ["keluar", "Keluar lewat pintu"]
	return []


func _lakukan_ruang(a: String) -> bool:
	match a:
		"rekam":
			_rekam = 0
			_t_rekam = 0.0
			_putar(null, "klik")
		"foto":
			temu["foto"] = true                            # bekal untuk misi utama: ada orang yang menunggu, dan tempatnya
			GameState.tas["foto_lama"] = 1
			halaman.emit("Di baliknya: S dan aku, seminggu sebelumnya. Punggung bukit ketiga, lampu merah, satu pasang sesudah pintu ditutup. Datanglah kalau sudah siap.")
		"keluar":
			keluar_ruang()
			var x: Dictionary = titik["pintu"][randi() % titik["pintu"].size()]
			pemain.pindah(x["s"] + sin(x["arah"]) * 1.5, x["za"] + cos(x["arah"]) * 1.5, rad_to_deg(x["arah"]))
			peta._antre.clear()
			peta.perbarui(pemain.global_position, true)
			_segarkan()
	return true


func _putar_rekaman(dt: float) -> void:
	if _rekam < 0:
		return
	_t_rekam -= dt
	if _t_rekam > 0.0:
		return
	if _rekam >= REKAMAN.size():
		_rekam = -1
		temu["rekaman"] = true
		return
	halaman.emit(REKAMAN[_rekam])
	_t_rekam = 5.5 + String(REKAMAN[_rekam]).length() * 0.055
	_rekam += 1


func data_simpan() -> Dictionary:
	return temu


func pulihkan(d: Dictionary) -> void:
	if GameState.benih_rahasia != _benih:                     # simpanan lama membawa letak acaknya sendiri
		_susun()
	temu = d.duplicate()
	if temu.keys().filter(func(x: String) -> bool: return x.begins_with("astronot")).size() >= JUMLAH["astronot"]:
		pemain.lompat_kali = 2.6
