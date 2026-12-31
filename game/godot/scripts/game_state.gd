extends Node
## Keadaan permainan vertical slice 1: waktu stasiun, inventaris, simpan / muat.
## Autoload dengan nama GameState (lihat project.godot).

signal time_jumped(hours: float, place: String)
signal message(text: String)
signal tanaman_baru(k: String)
signal dimuat                                              # sesudah keadaan dibaca dari simpanan, sebelum petak dipulihkan

## Sama dengan versi web: 1 menit nyata = 1 jam stasiun, jadi 1 hari = 24 menit.
const DAY_REAL_S := 1440.0
## Hari baru bagi ladang dan pemain mulai saat bangun, pukul 07.00.
const PAGI := 7.0
## Hari kalender per satu hari main. 1 = biasa. Diganti 9, satu hari main mewakili 9 hari: tanggal dan hitungan ekspedisi ikut, tempo bertani tidak berubah.
const KALENDER := 1
const HARGA_BENIH := 10        # kredit per paket benih jagung, satu paket untuk 12 tanaman
const ISI_PAGI := 16.0         # air dari pipa stasiun tiap pagi, per petak
## 1 jam di Millar = 7 tahun di luar (angka sama dengan versi web).
const MILLAR_DILATION := 61362.0
const SAVE_PATH := "user://slice1_save.json"

var jam_semu := -1.0                                      # jam tur sinematik (kurang dari 0 = tidak dipakai)
var station_hours := 7.0      # jam stasiun sejak awal (mulai hari 1 pukul 07.00)
var speed := 1.0              # pengali waktu (tombol T: 1x atau 60x)
var uang := 0                 # kredit
var terjual := 0              # satuan yang pernah dijual, seluruh permainan
# ---------- usaha antar panen (angka: usaha.gd) ----------
var benih := {"jagung": 3}    # tanaman -> paket
var stok := {}                # panen di samping ladang: tanaman -> satuan
var muat := {"tangan": {}, "motor": {}, "mobil": {}, "pikap": {}}      # yang sedang dibawa, per tempat
var kotak := 1                # kotak panen milikmu; kosong lagi begitu isinya terjual
var rak_motor := false
var lahan_milik := 0          # lahan sewa selain tiga petak halaman
var pikap := 0                # jumlah pikap milikmu
var armada := []              # pikap bersopir: {muat, tujuan, ke, fase, u, tunggu} (armada.gd)
var pikap_pos := []           # [s, za, arah] pikap yang kamu kemudikan sendiri, saat terparkir
var mobil_pos := []           # [s, za, arah] mobil pinjaman yang berisi kotakmu
var jual_hari := {}           # "pembeli:tanaman" -> satuan terjual sejak pukul 07.00
var _pagi_jual := 0
var buku := []                # riwayat uang, terbaru di belakang: [hari, kode, banyak, kredit]
const BUKU_MAKS := 60
## Singkatan lama, dipakai uji dan HUD: jagung saja.
var seeds: int:
	get: return int(benih.get("jagung", 0))
	set(v): benih["jagung"] = v
var harvested: int:
	get: return int(stok.get("jagung", 0))
	set(v): stok["jagung"] = v
var muatan: int:
	get: return muat.values().reduce(func(n: int, q: Dictionary) -> int: return n + Usaha.satuan(q), 0)
	set(v): muat = {"tangan": {"jagung": v} if v > 0 else {}, "motor": {}, "mobil": {}, "pikap": {}}
var storage_cap: int:
	get: return kotak * Usaha.KOTAK
var water_tank := 100.0       # liter-ish, dipakai menyiram dan irigasi otomatis
var expeditions := 0
var materials := 0            # bahan dari ekspedisi, untuk upgrade
var tank_cap := 100.0
var has_robot := false        # robot panen: memetik yang matang ke gudang beku dan menanam ulang

## Pilihan ekspedisi: makin dalam, makin banyak bahan, makin lama waktu stasiun lewat.
## Faktor Millar dari versi web; dua orbit lainnya angka permainan (usulan awal untuk diuji).
const EXPEDITIONS := [
	{"name": "Orbit tinggi (survei)", "factor": 1000.0, "minutes": 5.0, "materials": 1},
	{"name": "Orbit rendah Millar", "factor": 10000.0, "minutes": 5.0, "materials": 3},
	{"name": "Turun ke Millar", "factor": MILLAR_DILATION, "minutes": 5.0, "materials": 8},
]
## Upgrade yang dibeli di terminal, berurutan.
const UPGRADES := [
	{"name": "Robot panen + gudang beku", "cost": 3},
	{"name": "Tangki air +200", "cost": 2},
	{"name": "Dua kotak panen", "cost": 2},
	{"name": "Tangki air +400", "cost": 4},
]
var upgrade_index := 0
var benih_rahasia := 0       # letak acak benda di luar peta, tetap sepanjang satu simpanan
var tas := {}                 # barang dari toko: id (belanja.gd BARANG) -> jumlah


func _process(delta: float) -> void:
	station_hours += delta * speed * 24.0 / DAY_REAL_S


## Tanggal yang ditampilkan.
func day() -> int:
	return int(floor(station_hours / 24.0)) * KALENDER + 1


## Nomor pagi: bertambah satu tiap pukul 07.00.
static func nomor_pagi(jam: float) -> int:
	return int(floor((jam - PAGI) / 24.0 + 1e-6))


## Jam sampai pagi berikutnya; tepat pukul 07.00 berarti besok.
func ke_pagi() -> float:
	return float(nomor_pagi(station_hours) + 1) * 24.0 + PAGI - station_hours


## Tidur kapan saja: bangun pukul 07.00 berikutnya.
func tidur() -> void:
	var tuju := station_hours + ke_pagi()
	jump(ke_pagi(), "Tidur")
	station_hours = tuju


func isi_tangki(n: float) -> void:
	water_tank = minf(water_tank + n, maxf(tank_cap, water_tank))


func clock_text() -> String:
	var h := fmod(station_hours, 24.0)
	var hh := int(floor(h))
	var mm := int(floor((h - hh) * 60.0))
	return "Hari %d, %02d:%02d" % [day(), hh, mm]


## Ekspedisi pilihan i selama menit pemain di EXPEDITIONS. Waktu stasiun melompat sesuai dilatasi.
## Air dari Millar mengisi penuh tangki saat pulang (planet air).
func expedition(i: int) -> float:
	var e: Dictionary = EXPEDITIONS[i]
	var hours: float = float(e["minutes"]) / 60.0 * float(e["factor"])
	expeditions += 1
	time_jumped.emit(hours / KALENDER, e["name"])
	station_hours += hours / KALENDER
	materials += int(e["materials"])
	water_tank = tank_cap
	var days := hours / 24.0
	var lama := ("%d hari" % int(round(days))) if days >= 1.0 else ("%d jam" % int(round(hours)))
	message.emit("%s: %d menit bagimu, %s di stasiun. +%d bahan, tangki terisi." % [e["name"], int(e["minutes"]), lama, int(e["materials"])])
	return hours


## Lompatan waktu tanpa ekspedisi (tidur di rumah).
func jump(hours: float, place: String) -> void:
	time_jumped.emit(hours, place)
	station_hours += hours


# ---------- usaha ----------
func catat(kode: String, n: int, kredit: int) -> void:
	uang += kredit
	buku.append([day(), kode, n, kredit])
	if buku.size() > BUKU_MAKS:
		buku = buku.slice(buku.size() - BUKU_MAKS)


## Kotak yang sedang terisi, di ladang maupun di jalan.
func kotak_pakai() -> int:
	var n := Usaha.jml_kotak(stok)
	for q in muat.values():
		n += Usaha.jml_kotak(q)
	for q in armada:
		n += Usaha.jml_kotak(q["muat"])
	return n


## Satuan tanaman k yang masih muat di kotak-kotak di samping ladang.
func store_ruang(k: String) -> int:
	return posmod(-int(stok.get(k, 0)), Usaha.KOTAK) + maxi(kotak - kotak_pakai(), 0) * Usaha.KOTAK


## Simpan n satuan ke kotak di samping ladang; mengembalikan jumlah yang masuk.
func store(n: int, k := "jagung") -> int:
	var ok := clampi(store_ruang(k), 0, n)
	if ok > 0:
		stok[k] = int(stok.get(k, 0)) + ok
	return ok


## Satuan tanaman k yang masih mau dibeli hari ini.
func sisa_beli(p: String, k: String) -> int:
	var q: Dictionary = Usaha.PEMBELI[p]
	if not q["harga"].has(k):
		return 0
	if nomor_pagi(station_hours) != _pagi_jual:
		_pagi_jual = nomor_pagi(station_hours)
		jual_hari = {}
	return 1 << 30 if q["batas"] == 0 else int(q["batas"]) * Usaha.KOTAK - int(jual_hari.get(p + ":" + k, 0))


## Yang akan terjual ke pembeli p dari wadah-wadah ini: [satuan, kredit, kotak]
func tawar(p: String, wadah: Array) -> Array:
	var n := 0
	var u := 0
	var kt := {}
	var sisa := {}
	for w: Dictionary in wadah:
		for k in w:
			if not sisa.has(k):
				sisa[k] = sisa_beli(p, k)
			var b := mini(int(w[k]), sisa[k])
			sisa[k] -= b
			n += b
			kt[k] = int(kt.get(k, 0)) + b
			u += b * int(Usaha.PEMBELI[p]["harga"].get(k, 0))
	return [n, u, Usaha.jml_kotak(kt)]


func jual(p: String, wadah: Array) -> Array:
	var r := tawar(p, wadah)
	if r[0] == 0:
		return r
	for w: Dictionary in wadah:
		for k in w.keys():
			var b := mini(int(w[k]), sisa_beli(p, k))
			jual_hari[p + ":" + k] = int(jual_hari.get(p + ":" + k, 0)) + b
			w[k] = int(w[k]) - b
			if w[k] <= 0:
				w.erase(k)
	var buka0 := Usaha.terbuka().size()
	terjual += r[0]
	catat("jual_" + p, r[0], r[1])
	for k in Usaha.terbuka().slice(buka0):
		tanaman_baru.emit(k)
	return r


## Beli n paket benih. Yang kehabisan benih, uang, dan panen tidak boleh buntu: toko memberi satu paket cuma-cuma.
func beli_benih(boleh_gratis: bool, n := 1, k := "jagung") -> String:
	var h: int = Usaha.TANAMAN[k]["benih"]
	n = mini(n, uang / h)
	if n > 0:
		benih[k] = int(benih.get(k, 0)) + n
		catat("benih_" + k, n, -n * h)
		return "%d paket benih %s dibeli, %d kredit. Benihmu %d paket." % [n, Usaha.TANAMAN[k]["nama"], n * h, benih[k]]
	if boleh_gratis:
		seeds += 1
		return "Satu paket benih dari toko untuk mulai lagi. Gratis."
	return "Uang kurang: satu paket benih %d kredit, uangmu %d." % [h, uang]


func next_upgrade_text() -> String:
	if upgrade_index >= UPGRADES.size():
		return "Semua upgrade terpasang"
	var u: Dictionary = UPGRADES[upgrade_index]
	return "%s (%d bahan)" % [u["name"], int(u["cost"])]


func buy_upgrade() -> String:
	if upgrade_index >= UPGRADES.size():
		return "Semua upgrade sudah terpasang."
	var u: Dictionary = UPGRADES[upgrade_index]
	if materials < int(u["cost"]):
		return "Bahan kurang: perlu %d, ada %d. Ambil bahan lewat ekspedisi." % [int(u["cost"]), materials]
	materials -= int(u["cost"])
	match upgrade_index:
		0:
			has_robot = true
		1:
			tank_cap += 200.0
		2:
			kotak += 2
		3:
			tank_cap += 400.0
	upgrade_index += 1
	return "Terpasang: " + str(u["name"]) + "."


func to_dict() -> Dictionary:
	return {
		"station_hours": station_hours, "water_tank": water_tank, "expeditions": expeditions, "materials": materials,
		"tank_cap": tank_cap, "has_robot": has_robot, "upgrade_index": upgrade_index, "uang": uang, "terjual": terjual, "tas": tas, "benih_rahasia": benih_rahasia,
		"benih": benih, "stok": stok, "muat": muat, "kotak": kotak, "rak_motor": rak_motor, "lahan_milik": lahan_milik, "pikap": pikap, "pikap_pos": pikap_pos, "mobil_pos": mobil_pos, "armada": armada,
		"jual_hari": jual_hari, "pagi_jual": _pagi_jual, "buku": buku,
	}


func from_dict(d: Dictionary) -> void:
	station_hours = float(d.get("station_hours", station_hours))
	water_tank = float(d.get("water_tank", water_tank))
	expeditions = int(d.get("expeditions", expeditions))
	materials = int(d.get("materials", materials))
	tank_cap = float(d.get("tank_cap", tank_cap))
	has_robot = bool(d.get("has_robot", has_robot))
	upgrade_index = int(d.get("upgrade_index", upgrade_index))
	uang = int(d.get("uang", uang))
	terjual = int(d.get("terjual", terjual))
	benih_rahasia = int(d.get("benih_rahasia", benih_rahasia))
	tas = d.get("tas", {}) if d.get("tas", {}) is Dictionary else {}
	# simpanan sebelum ada usaha antar panen: satu angka jagung, kapasitas dalam tongkol
	benih = _bulat(d.get("benih", {"jagung": d.get("seeds", seeds)}))
	stok = _bulat(d.get("stok", {"jagung": d.get("harvested", 0)}))
	var mt: Dictionary = d.get("muat", {"tangan": {"jagung": d.get("muatan", 0)}})
	for q in muat:
		muat[q] = _bulat(mt.get(q, {}))
	kotak = int(d.get("kotak", 1 + 2 * int(float(d.get("storage_cap", 36)) > 36.0)))
	kotak = maxi(kotak, kotak_pakai())
	rak_motor = bool(d.get("rak_motor", false))
	lahan_milik = clampi(int(d.get("lahan_milik", 0)), 0, Usaha.LAHAN.size())
	pikap = int(d.get("pikap", 0))
	pikap_pos = d.get("pikap_pos", [])
	armada = []
	for q in d.get("armada", []):
		armada.append({"muat": _bulat(q.get("muat", {})), "tujuan": str(q.get("tujuan", "")), "ke": str(q.get("ke", "pabrik")), "fase": int(q.get("fase", 0)), "u": float(q.get("u", 0.0)), "tunggu": float(q.get("tunggu", 0.0))})
	mobil_pos = d.get("mobil_pos", [])
	jual_hari = _bulat(d.get("jual_hari", {}))
	_pagi_jual = int(d.get("pagi_jual", 0))
	buku = []
	for q in d.get("buku", []):
		buku.append([int(q[0]), str(q[1]), int(q[2]), int(q[3])])


static func _bulat(d) -> Dictionary:
	var r := {}
	for k in (d if d is Dictionary else {}):
		if int(d[k]) > 0:
			r[k] = int(d[k])
	return r


func save_game(plots: Array, rumah: RumahPemain = null, lain := {}) -> void:
	var data := {"state": to_dict(), "plots": [], "lain": lain}
	if rumah:
		data["rumah"] = rumah.data_simpan()
	for p in plots:
		data["plots"].append(p.to_dict())
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(data, "\t"))


func load_game(plots: Array, rumah: RumahPemain = null) -> Dictionary:
	if not FileAccess.file_exists(SAVE_PATH):
		message.emit("Belum ada simpanan.")
		return {}
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(parsed) != TYPE_DICTIONARY:
		message.emit("Simpanan rusak.")
		return {}
	from_dict(parsed.get("state", {}))
	dimuat.emit()
	var arr: Array = parsed.get("plots", [])
	for i in range(min(arr.size(), plots.size())):
		plots[i].from_dict(arr[i])
	if rumah and parsed.has("rumah"):
		rumah.pulihkan(parsed["rumah"])
	message.emit("Simpanan dimuat.")
	return parsed.get("lain", {})


## Jam dinding 0 sampai 24, atau jam semu selama tur.
func jam() -> float:
	return jam_semu if jam_semu >= 0.0 else fposmod(station_hours, 24.0)
