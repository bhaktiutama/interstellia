class_name Usaha
## Angka usaha antar panen: isi kotak, muat kendaraan, lahan, tanaman, pembeli, dan harga. Dasar angkanya: docs/app/putaran-harian.md.

const KOTAK := 48                                         # satuan per kotak (jagung: tongkol)
const PER_PAKET := 12                                     # tanaman per paket benih

## kode = kanal B peta ladang (jenis yang digambar shader); buka = jumlah kotak yang harus sudah terjual
const TANAMAN := {
	"jagung": {"nama": "jagung", "kode": 0.784, "benih": 10, "buka": 0, "tinggi": 1.9},
	"gandum": {"nama": "gandum", "kode": 0.627, "benih": 8, "buka": 6, "tinggi": 0.95},
	"kedelai": {"nama": "kedelai", "kode": 0.690, "benih": 14, "buka": 18, "tinggi": 0.9},
	"sorgum": {"nama": "sorgum", "kode": 0.878, "benih": 9, "buka": 40, "tinggi": 1.3},
}
const URUT := ["jagung", "gandum", "kedelai", "sorgum"]

## Muat per kendaraan, dalam kotak. Mobil pinjaman hanya memakai kursi.
const MUAT := {"tangan": 1, "motor": 1, "mobil": 4, "pikap": 16}
const MUAT_MOTOR_RAK := 3

## Lahan sewa di ladang jagung sebelah halaman: tepi timur s 226,6, baris 0,76 m, tanaman tiap 0,25 m.
const LAHAN := [
	{"s0": 217.37, "s1": 226.49, "za0": 7290.0, "za1": 7293.0, "harga": 60},
	{"s0": 217.37, "s1": 226.49, "za0": 7294.5, "za1": 7300.5, "harga": 240},
	{"s0": 217.37, "s1": 226.49, "za0": 7302.0, "za1": 7314.0, "harga": 600},
	{"s0": 208.25, "s1": 226.49, "za0": 7315.5, "za1": 7327.5, "harga": 1200},
]

## Pembeli: harga per satuan, dan batas per tanaman per hari dalam kotak (0 = berapa pun).
const PEMBELI := {
	"toko": {"nama": "toko GROCER", "harga": {"jagung": 4, "gandum": 4, "kedelai": 6, "sorgum": 5}, "batas": 2, "ket": "harga terbaik, sedikit"},
	"pasar": {"nama": "New York Market", "harga": {"jagung": 3, "gandum": 3, "kedelai": 5, "sorgum": 4}, "batas": 8, "ket": "setengah pikap sehari"},
	"tani": {"nama": "Nile Park Farmers Market", "harga": {"jagung": 3, "gandum": 3, "kedelai": 5, "sorgum": 4}, "batas": 8, "ket": "setengah pikap sehari, lebih dekat"},
	"pabrik": {"nama": "Harvest Mill", "harga": {"jagung": 2, "gandum": 3, "kedelai": 3, "sorgum": 3}, "batas": 0, "ket": "berapa pun, paling dekat"},
}
const HARGA_PIKAP := 900
const HARGA_RAK := 60
## Armada: pikap kedua dan ketiga yang dikemudikan sopir. Upah dibayar tiap antaran dari hasil penjualannya.
const HARGA_ARMADA := [1000, 1400]
const UPAH := 40


## Tanaman yang benihnya sudah dijual, menurut jumlah kotak yang pernah terjual.
static func terbuka() -> Array:
	return URUT.filter(func(k: String) -> bool: return GameState.terjual / KOTAK >= int(TANAMAN[k]["buka"]))


## Tanaman berikutnya yang belum terbuka, atau "".
static func berikut() -> String:
	var n := terbuka().size()
	return URUT[n] if n < URUT.size() else ""


static func tanaman_lahan(i: int) -> int:
	var q: Dictionary = LAHAN[i]
	return int(roundf((q["s1"] - q["s0"]) / 0.76)) * int(roundf((q["za1"] - q["za0"]) / 0.25))


static func jml_kotak(isi: Dictionary) -> int:
	var n := 0
	for k in isi:
		n += ceili(float(isi[k]) / KOTAK)
	return n


static func satuan(isi: Dictionary) -> int:
	var n := 0
	for k in isi:
		n += int(isi[k])
	return n


## Pindahkan isi antar wadah, paling banyak `muat` kotak di tujuan. Hasil: satuan yang pindah.
static func pindah(dari: Dictionary, ke: Dictionary, muat: int) -> int:
	var total := 0
	for k in dari.keys():
		while int(dari[k]) > 0:
			var sisa := posmod(-int(ke.get(k, 0)), KOTAK)      # ruang di kotak yang belum penuh
			if sisa == 0:
				if jml_kotak(ke) >= muat:
					break
				sisa = KOTAK
			var n := mini(sisa, int(dari[k]))
			ke[k] = int(ke.get(k, 0)) + n
			dari[k] = int(dari[k]) - n
			total += n
		if int(dari[k]) <= 0:
			dari.erase(k)
	return total


## Yang bisa dibeli di buku usaha. Hasil: [{id, nama, ket, harga, bisa: "" atau alasan}]
static func daftar_beli() -> Array:
	var g := GameState
	var r := []
	r.append({"id": "kotak", "nama": "1 kotak panen", "ket": "Muat 48 tongkol. Kotakmu %d." % g.kotak, "harga": 8, "bisa": ""})
	r.append({"id": "kotak6", "nama": "6 kotak panen", "ket": "Lebih murah daripada satuan.", "harga": 42, "bisa": ""})
	if not g.rak_motor:
		r.append({"id": "rak", "nama": "Rak motor", "ket": "Motor memuat 3 kotak, bukan 1.", "harga": HARGA_RAK, "bisa": ""})
	if g.lahan_milik < LAHAN.size():
		var i := g.lahan_milik
		r.append({"id": "lahan", "nama": "Lahan %d" % (i + 1), "ket": "Muat %d tanaman, sekitar %d kotak sekali panen. Irigasi sudah termasuk." % [tanaman_lahan(i), tanaman_lahan(i) / KOTAK], "harga": int(LAHAN[i]["harga"]), "bisa": ""})
	if g.pikap == 0:
		r.append({"id": "pikap", "nama": "Pikap", "ket": "Milikmu sendiri, bak muat %d kotak. Diparkir di dekat ladang." % MUAT["pikap"], "harga": HARGA_PIKAP, "bisa": ""})
	elif g.pikap_pos.size() == 3 and Vector2(Stasiun.bungkus(g.pikap_pos[0] - 234.0), g.pikap_pos[1] - 7291.5).length() > 60.0:
		r.append({"id": "pulang", "nama": "Bawa pulang pikap", "ket": "Pikapmu tertinggal %.1f km dari ladang." % (Vector2(Stasiun.bungkus(g.pikap_pos[0] - 234.0), g.pikap_pos[1] - 7291.5).length() / 1000.0), "harga": 0, "bisa": ""})
	if g.pikap > 0 and g.armada.size() < HARGA_ARMADA.size():
		r.append({"id": "armada", "nama": "Pikap dengan sopir", "ket": "Mengantar sendiri, sampai %d kotak sekali jalan. Upah sopir %d kredit tiap antaran." % [MUAT["pikap"], UPAH], "harga": HARGA_ARMADA[g.armada.size()], "bisa": ""})
	return r
