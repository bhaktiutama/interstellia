class_name Nama
## Satu tempat untuk semua nama tempat yang tampil. Nama tempat selalu bahasa Inggris, apa pun bahasa menu yang dipilih (permintaan 31 Des 2026).
## Kiri = nama di kode dan data peta (jangan diubah). Kanan = nama yang tampil. Ganti kolom kanan saja; HUD, peta, paspor, papan halte dan trem, papan stasiun rel,
## tur, bantuan, TV, layar muat, dan pesan ikut semua. Bentuk HURUF BESAR ikut sendiri.
## Yang digambar sebagai tekstur tidak ikut dan perlu dibangun ulang dari skripnya: plakat perunggu (blender/scripts/distrik_cooper/tulisan_plakat.py)
## dan tulisan kecil di layar dasbor mobil (blender/scripts/mobil/jam_mobil.py). Daftar lengkap: docs/app/nama-dari-film.md dan docs/app/tulisan-inggris.md.

const TAMPIL := {
	# --- nama dari film, menunggu pilihan nama baru ---
	# stasiun
	"Copper Corn Station": "Copper Corn Station",
	"Radio Copper": "Radio Copper",
	"Kulit luar Copper": "Copper's outer hull", "Copper's outer hull": "Copper's outer hull",
	# rumah dan museum
	"Museum Cooper Farm": "Cooper Farm Museum", "Cooper Farm Museum": "Cooper Farm Museum",
	"Museum Cooper": "Cooper Museum", "Cooper Museum": "Cooper Museum",
	"Rumah Cooper": "Cooper House", "rumah Cooper": "Cooper House", "Cooper House": "Cooper House", "Cooper house": "Cooper House",
	"keluarga Cooper": "keluarga Cooper", "Cooper family": "Cooper family",
	# planet air dan lubang hitam
	"Millar": "Millar",
	"Gargantua": "Gargantua",
	# --- tempat di peta ---
	"Puncak bukit": "Hilltop", "Tengah ladang jagung": "Middle of the corn field", "Ladang jagung": "Corn Field", "Ladang gandum dekat bukit": "Wheat field by the hill", "Ladang gandum": "Wheat Field",
	"Lapangan baseball": "Baseball Field", "Terminal spaceport": "Spaceport Terminal", "Air mancur Coriolis": "Coriolis Fountain", "Air Mancur Coriolis": "Coriolis Fountain", "air mancur Coriolis": "Coriolis Fountain",
	"Hutan lebat": "Dense Forest", "Lift ke sumbu": "Axis Lift", "Pusat New York": "Downtown New York", "Pasar New York": "New York Market", "Pasar tani Taman Nil": "Nile Park Farmers Market",
	"Jalan cincin struktur (C = motor)": "Structural Ring Road (C = motorbike)", "Skyway (jendela ke angkasa)": "Skyway (window to space)", "jendela ke angkasa": "window to space",
	"Stasiun Skyway A": "Skyway A Station", "Stasiun Skyway Tengah": "Skyway Central Station", "Stasiun Skyway B": "Skyway B Station", "Skyway Tengah": "Skyway Central",
	"Stasiun Cap B Barat": "Cap B West Station", "Stasiun Cap B Skyway": "Cap B Skyway Station", "Cap B Barat": "Cap B West",
	"Ekspres Skyway": "Skyway Express", "Lingkar Nol-G": "Zero-G Ring", "Akuaduk Skyway dan pipa pompa": "Skyway Aqueduct and pump pipes", "Akuaduk Skyway": "Skyway Aqueduct",
	"Dek pandang menara 175 m": "Tower Observation Deck, 175 m", "Hub nol-g di sumbu": "Zero-G Hub on the axis", "Rumah pompa utilitas": "Utility Pump House", "Dek bawah Skyway": "Skyway Lower Decks", "Danau terbesar": "Largest Lake",
	"Jalan cincin struktur": "Structural Ring Road", "Tepi end cap B (sinar Matahari)": "End Cap B Edge (sunlight)", "Tepi end cap B": "End Cap B Edge",
	"Menara ikon": "Landmark Tower", "Apartemen (rumahmu)": "Apartment (your home)", "Rumah tapak (rumahmu)": "House (your home)",
	# --- distrik dan halte ---
	"Kairo": "Cairo", "Taman Nil": "Nile Park", "Taman Mekong": "Mekong Park", "Ukraina": "Ukraine", "Utilitas": "Utilities",
	"Saturnus": "Saturn",
}

static var tampil := TAMPIL                               # uji mengganti ini untuk memastikan tidak ada nama yang tertinggal
static var _pola: RegEx = null
static var _ingat := {}
static var _untuk := {}
static var _isi := {}                                      # tampil, ditambah bentuk huruf besarnya


## Ganti semua nama di dalam tulisan s. Hasilnya diingat, jadi label yang ditulis ulang tiap bingkai tidak mencari lagi.
static func t(s: String) -> String:
	if not is_same(_untuk, tampil):
		_untuk = tampil
		_pola = null
		_ingat.clear()
		_isi = {}
		for a: String in tampil:
			if tampil[a] != a:
				_isi[a.to_upper()] = String(tampil[a]).to_upper()
				_isi[a] = tampil[a]
		var k: Array = _isi.keys()
		k.sort_custom(func(a, b): return a.length() > b.length())
		if not k.is_empty():
			_pola = RegEx.create_from_string("\\b(?:%s)" % "|".join(k.map(func(a): return Bahasa._lolos(a))))
	if _pola == null or s == "":
		return s
	var siap = _ingat.get(s)
	if siap != null:
		return siap
	var r := ""
	var dari := 0
	for m in _pola.search_all(s):
		r += s.substr(dari, m.get_start() - dari) + String(_isi[m.get_string()])
		dari = m.get_end()
	r += s.substr(dari)
	if _ingat.size() > 1500:
		_ingat.clear()
	_ingat[s] = r
	return r
