class_name Lahan
extends Node3D
## Satu lahan sewa di ladang jagung sebelah halaman. Tanamannya adalah tanaman ladang yang sudah ada (tumbuhan.gd): persegi ini hanya
## memberi tahu shader jenis, tinggi, dan bagian yang sudah dipotong. Antarmukanya sama dengan plot.gd supaya petunjuk dan simpanan memakai jalan yang sama.
## Irigasi sudah termasuk sewa, jadi tidak perlu disiram; tiga pagi sampai panen, sama dengan petak halaman.

const PANEN_PAGI := 3
const BUSUK_PAGI := 12

var nomor := 0
var milik := false
var ukuran: Dictionary                                    # baris di Usaha.LAHAN
var state := 0                                            # sama dengan plot.gd: 0 kosong, 1 tumbuh, 2 siap, 3 mati
var tanaman := "jagung"
var pilihan := "jagung"                                   # yang akan ditanam berikutnya
var tumbuh := 0.0                                         # dalam pagi, 0..3
var tua := 0                                              # pagi sejak siap panen
var isi_dari := 0.0                                       # bagian panjang yang masih berisi tanaman
var isi_sampai := 0.0
var sisa := 0                                             # satuan yang belum dipotong
var tanam_n := 0                                          # satuan saat ditanam
var memotong := false
var pagi := 0
var water := 1.0
var growth_h := 0.0                                       # disamakan dengan plot.gd: 24 per pagi
var berubah := true
var peta_baru := true                                     # dibaca ladang_tani.gd: shader perlu diperbarui
var _ambil := 0.0
var _kotak: BoxShape3D
var _letak: CollisionShape3D
var _papan: Label3D


func pasang(peta: Peta, distrik: DistrikCooper, i: int) -> void:
	nomor = i + 1
	name = "Lahan%d" % nomor
	ukuran = Usaha.LAHAN[i]
	var s: float = (ukuran["s0"] + ukuran["s1"]) * 0.5
	var za: float = (ukuran["za0"] + ukuran["za1"]) * 0.5
	global_transform = Stasiun.di(s, za, peta.tinggi(s, za))
	var b := StaticBody3D.new()
	b.collision_layer = 16
	b.collision_mask = 0
	_letak = CollisionShape3D.new()
	_kotak = BoxShape3D.new()
	_letak.shape = _kotak
	b.add_child(_letak)
	b.set_meta("plot", self)
	add_child(b)
	var p := distrik.aset("PapanLot", ukuran["s1"] + 0.75, ukuran["za0"] + 0.35, PI * 0.5, LadangTani.F)
	_papan = Label3D.new()
	_papan.font = load("res://assets/huruf/InterDisplay-SemiBold.otf")
	_papan.pixel_size = 0.0011
	_papan.font_size = 88
	_papan.outline_size = 0
	_papan.modulate = Color(0.90, 0.88, 0.80)
	_papan.shaded = true
	_papan.double_sided = false
	_papan.line_spacing = -6.0
	_papan.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	_papan.visibility_range_end = 40.0
	_papan.transform = Transform3D(Basis(Vector3.RIGHT, -0.16), Vector3(0, 0.86, 0.012) + Basis(Vector3.RIGHT, -0.16) * Vector3(0, 0, 0.0095))
	p.add_child(_papan)
	pagi = GameState.nomor_pagi(GameState.station_hours)
	GameState.time_jumped.connect(func(h: float, _t: String) -> void: simulate(h, GameState.station_hours))
	_segarkan()


func paket() -> int:
	return Usaha.tanaman_lahan(nomor - 1) / Usaha.PER_PAKET


func _process(dt: float) -> void:
	if not milik:
		return
	var dh := dt * GameState.speed * 24.0 / GameState.DAY_REAL_S
	simulate(dh, GameState.station_hours - dh)
	if memotong:
		_potong(dt)
	if berubah:
		berubah = false
		_segarkan()


func simulate(dh: float, t: float) -> void:
	var ke := GameState.nomor_pagi(t + dh)
	if ke <= pagi or not milik:
		pagi = maxi(pagi, ke)
		if state == 1:                                    # di antara dua pagi membesar pelan, tidak pernah melewati tahap berikutnya
			var f := clampf(1.0 - GameState.ke_pagi() / 24.0, 0.0, 0.96)
			var baru := maxf(tumbuh, floorf(tumbuh + 0.001) + f)
			if baru - tumbuh > 0.01:
				tumbuh = baru
				berubah = true
		return
	var n := ke - pagi
	pagi = ke
	berubah = true
	if state == 1:
		var tahap := floorf(tumbuh + 0.001) + n
		tumbuh = minf(tahap, PANEN_PAGI)
		if tahap >= PANEN_PAGI:
			state = 2
			tua = int(tahap) - PANEN_PAGI
	elif state == 2:
		tua += n
	if state == 2 and tua > BUSUK_PAGI:
		state = 3
		memotong = false
	growth_h = tumbuh * 24.0


## Memotong dari ujung papan nomor ke ujung lain; berhenti kalau semua kotak penuh.
func _potong(dt: float) -> void:
	_ambil += dt * (24.0 + Usaha.tanaman_lahan(nomor - 1) / 9.0)
	var mau := mini(int(_ambil), sisa)
	if mau <= 0:
		return
	_ambil -= mau
	var ok := GameState.store(mau, tanaman)
	sisa -= ok
	isi_dari = isi_sampai * (1.0 - float(sisa) / maxf(tanam_n, 1.0))
	berubah = true
	if sisa <= 0:
		memotong = false
		state = 0
		tumbuh = 0.0
		GameState.message.emit("Lahan %d selesai dipanen: %d kotak penuh di samping ladang." % [nomor, tanam_n / Usaha.KOTAK])
	elif ok < mau:
		memotong = false
		GameState.message.emit("Semua kotak penuh. Antar dulu, atau beli kotak lagi di buku usaha (P).")


func interact() -> String:
	if not milik:
		return "Sewa lahan ini lewat buku usaha (P), %d kredit." % int(ukuran["harga"])
	match state:
		0:
			var ada := int(GameState.benih.get(pilihan, 0))
			if ada <= 0:
				return "Benih %s habis. Beli di toko, pasar, atau pabrik." % Usaha.TANAMAN[pilihan]["nama"]
			var n := mini(ada, paket())
			GameState.benih[pilihan] = ada - n
			tanaman = pilihan
			tanam_n = n * Usaha.PER_PAKET
			sisa = tanam_n
			isi_dari = 0.0
			isi_sampai = float(n) / paket()
			tumbuh = 0.0
			tua = 0
			state = 1
			berubah = true
			return ("Lahan %d ditanami penuh, %d paket benih." % [nomor, n]) if n == paket() else "Lahan %d ditanami sebagian: %d dari %d paket." % [nomor, n, paket()]
		1:
			return "Irigasi lahan sudah berjalan sendiri. Panen %d pagi lagi." % sisa_pagi()
		2:
			if memotong:
				memotong = false
				return "Panen dihentikan."
			if GameState.kotak_pakai() >= GameState.kotak and posmod(-int(GameState.stok.get(tanaman, 0)), Usaha.KOTAK) == 0:
				return "Semua kotak penuh. Antar dulu, atau beli kotak lagi di buku usaha (P)."
			memotong = true
			_ambil = 0.0
			return "Lahan %d mulai dipanen." % nomor
		3:
			state = 0
			sisa = 0
			berubah = true
			return "Lahan dibersihkan."
	return ""


## Aksi kedua (G): ganti tanaman yang akan ditanam.
func toggle_irrigation() -> String:
	var ada := Usaha.terbuka()
	if state != 0 or not milik:
		return "Irigasi sudah termasuk sewa lahan."
	if ada.size() < 2:
		return "Baru jagung yang bisa ditanam. Benih %s dijual setelah %d kotak terjual." % [Usaha.TANAMAN[Usaha.berikut()]["nama"], int(Usaha.TANAMAN[Usaha.berikut()]["buka"])]
	pilihan = ada[(ada.find(pilihan) + 1) % ada.size()]
	return "Lahan %d akan ditanami %s." % [nomor, Usaha.TANAMAN[pilihan]["nama"]]


func prompt() -> String:
	if not milik:
		return "Lahan %d disewakan, %d kredit | P: buku usaha" % [nomor, int(ukuran["harga"])]
	match state:
		0:
			var q := [nomor, Usaha.TANAMAN[pilihan]["nama"], paket(), int(GameState.benih.get(pilihan, 0))]
			return ("Lahan %d | E: tanam %s, penuh dengan %d paket (kamu punya %d) | G: ganti tanaman" if Usaha.terbuka().size() > 1 else "Lahan %d | E: tanam %s, penuh dengan %d paket (kamu punya %d)") % q
		1:
			return "Lahan %d: %s, panen %d pagi lagi" % [nomor, Usaha.TANAMAN[tanaman]["nama"], sisa_pagi()]
		2:
			return ("Memanen, sisa %d kotak | E: berhenti" if memotong else "Siap panen, %d kotak | E: panen") % ceili(float(sisa) / Usaha.KOTAK)
		3:
			return "Mati (busuk) | E: bersihkan"
	return ""


func cukup_air() -> bool:
	return true


func sisa_pagi() -> int:
	return maxi(0, PANEN_PAGI - int(floorf(tumbuh + 0.001)))


func stage() -> int:
	return [0, 1 + int(tumbuh), 4, 3][state]


func take_report() -> String:
	return ""


## Titik tepi lahan yang dituju petunjuk.
func tepi() -> Vector2:
	return Vector2(ukuran["s1"] + 0.3, ukuran["za0"] + (ukuran["za1"] - ukuran["za0"]) * clampf(isi_dari + 0.12, 0.1, 0.9))


func kotak_peta() -> Vector4:
	return Vector4(ukuran["s0"] - 0.38, ukuran["s1"] + 0.38, ukuran["za0"], ukuran["za1"])


## Untuk shader: kode tanaman, tinggi, bagian yang berisi. Bibit di hari pertama sudah terlihat.
func data_peta() -> Vector4:
	if state == 0 or state == 3:
		return Vector4(0.502, 0, 0, 0)
	return Vector4(Usaha.TANAMAN[tanaman]["kode"], lerpf(0.10, 1.0, pow(tumbuh / PANEN_PAGI, 0.9)), isi_dari, isi_sampai)


func _segarkan() -> void:
	peta_baru = true
	var u := Vector2(ukuran["s1"] - ukuran["s0"], ukuran["za1"] - ukuran["za0"])
	var t := 0.3 if state in [0, 3] or not milik else maxf(0.3, data_peta().y * float(Usaha.TANAMAN[tanaman]["tinggi"]))
	_kotak.size = Vector3(u.x, t, u.y)
	_letak.position = Vector3(0, t * 0.5, 0)
	_papan.text = ("LOT %d" % nomor) if milik else "LOT %d\nFOR LEASE" % nomor


func to_dict() -> Dictionary:
	return {"state": state, "tanaman": tanaman, "pilihan": pilihan, "tumbuh": tumbuh, "tua": tua, "dari": isi_dari, "sampai": isi_sampai, "sisa": sisa, "tanam_n": tanam_n, "pagi": pagi}


func from_dict(d: Dictionary) -> void:
	state = int(d.get("state", 0))
	tanaman = str(d.get("tanaman", "jagung"))
	pilihan = str(d.get("pilihan", "jagung"))
	tumbuh = float(d.get("tumbuh", 0.0))
	tua = int(d.get("tua", 0))
	isi_dari = float(d.get("dari", 0.0))
	isi_sampai = float(d.get("sampai", 0.0))
	sisa = int(d.get("sisa", 0))
	tanam_n = int(d.get("tanam_n", sisa))
	pagi = int(d.get("pagi", GameState.nomor_pagi(GameState.station_hours)))
	memotong = false
	berubah = true
