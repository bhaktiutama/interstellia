extends Node
## Keadaan permainan vertical slice 1: waktu stasiun, inventaris, simpan / muat.
## Autoload dengan nama GameState (lihat project.godot).

signal time_jumped(hours: float, place: String)
signal message(text: String)

## Sama dengan versi web: 1 menit nyata = 1 jam stasiun, jadi 1 hari = 24 menit.
const DAY_REAL_S := 1440.0
## Hari baru bagi ladang dan pemain mulai saat bangun, pukul 07.00.
const PAGI := 7.0
## Hari kalender per satu hari main. 1 = biasa. Diganti 9, satu hari main mewakili 9 hari: tanggal dan hitungan ekspedisi ikut, tempo bertani tidak berubah.
const KALENDER := 1
const HARGA_JUAL := 3          # kredit per tongkol
const HARGA_BENIH := 10        # kredit per paket, satu paket untuk satu petak
const MUAT_PETI := 48          # tongkol yang bisa dibawa sekali jalan
const ISI_PAGI := 16.0         # air dari pipa stasiun tiap pagi, per petak
## 1 jam di Millar = 7 tahun di luar (angka sama dengan versi web).
const MILLAR_DILATION := 61362.0
const SAVE_PATH := "user://slice1_save.json"

var jam_semu := -1.0                                      # jam tur sinematik (kurang dari 0 = tidak dipakai)
var station_hours := 7.0      # jam stasiun sejak awal (mulai hari 1 pukul 07.00)
var speed := 1.0              # pengali waktu (tombol T: 1x atau 60x)
var seeds := 3                # paket benih jagung (1 paket = 1 petak)
var harvested := 0            # tongkol tersimpan di peti samping ladang
var uang := 0                 # kredit
var muatan := 0               # tongkol di peti yang sedang dibawa
var terjual := 0              # tongkol yang pernah dijual, seluruh permainan
var water_tank := 100.0       # liter-ish, dipakai menyiram dan irigasi otomatis
var expeditions := 0
var materials := 0            # bahan dari ekspedisi, untuk upgrade
var tank_cap := 100.0
var storage_cap := 36         # kapasitas gudang (tongkol)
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
	{"name": "Gudang beku +36", "cost": 2},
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


# ---------- jual beli ----------
## Jual semua isi peti yang dibawa; hasil = kredit yang didapat.
func jual() -> int:
	var n := muatan * HARGA_JUAL
	uang += n
	terjual += muatan
	muatan = 0
	return n


## Beli satu paket benih. Yang kehabisan benih, uang, dan panen tidak boleh buntu: toko memberi satu paket cuma-cuma.
func beli_benih(boleh_gratis: bool) -> String:
	if uang >= HARGA_BENIH:
		uang -= HARGA_BENIH
		seeds += 1
		return "Benih jagung dibeli, %d kredit. Benihmu %d paket." % [HARGA_BENIH, seeds]
	if boleh_gratis:
		seeds += 1
		return "Satu paket benih dari toko untuk mulai lagi. Gratis."
	return "Uang kurang: satu paket benih %d kredit, uangmu %d." % [HARGA_BENIH, uang]


## Simpan n tongkol ke gudang; mengembalikan jumlah yang masuk.
func store(n: int) -> int:
	var ok: int = clamp(storage_cap - harvested, 0, n)
	harvested += ok
	return ok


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
			storage_cap += 36
		3:
			tank_cap += 400.0
	upgrade_index += 1
	return "Terpasang: " + str(u["name"]) + "."


func to_dict() -> Dictionary:
	return {
		"station_hours": station_hours, "seeds": seeds, "harvested": harvested,
		"water_tank": water_tank, "expeditions": expeditions, "materials": materials,
		"tank_cap": tank_cap, "storage_cap": storage_cap, "has_robot": has_robot, "upgrade_index": upgrade_index, "uang": uang, "muatan": muatan, "terjual": terjual, "tas": tas, "benih_rahasia": benih_rahasia,
	}


func from_dict(d: Dictionary) -> void:
	station_hours = float(d.get("station_hours", station_hours))
	seeds = int(d.get("seeds", seeds))
	harvested = int(d.get("harvested", harvested))
	water_tank = float(d.get("water_tank", water_tank))
	expeditions = int(d.get("expeditions", expeditions))
	materials = int(d.get("materials", materials))
	tank_cap = float(d.get("tank_cap", tank_cap))
	storage_cap = int(d.get("storage_cap", storage_cap))
	has_robot = bool(d.get("has_robot", has_robot))
	upgrade_index = int(d.get("upgrade_index", upgrade_index))
	uang = int(d.get("uang", uang))
	muatan = int(d.get("muatan", 0))
	terjual = int(d.get("terjual", terjual))
	benih_rahasia = int(d.get("benih_rahasia", benih_rahasia))
	tas = d.get("tas", {}) if d.get("tas", {}) is Dictionary else {}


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
