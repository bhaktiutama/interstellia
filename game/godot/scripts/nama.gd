class_name Nama
## Satu tempat untuk semua nama yang mungkin diganti: stasiun, planet, lubang hitam, serta Rumah dan Museum Cooper.
## Kiri = nama di kode dan data peta (jangan diubah). Kanan = nama yang tampil. Ganti kolom kanan saja; HUD, peta, paspor, papan halte dan trem, papan stasiun rel,
## tur, bantuan, TV, layar muat, dan pesan ikut semua, dalam bahasa Indonesia maupun Inggris.
## Yang digambar sebagai tekstur tidak ikut dan perlu dibangun ulang dari skripnya: plakat perunggu (blender/scripts/distrik_cooper/tulisan_plakat.py)
## dan tulisan kecil di layar dasbor mobil (blender/scripts/mobil/jam_mobil.py). Daftar lengkap: docs/app/nama-dari-film.md.

const TAMPIL := {
	# stasiun
	"Copper Corn Station": "Copper Corn Station", "COPPER CORN STATION": "COPPER CORN STATION",
	"Radio Copper": "Radio Copper",
	"Kulit luar Copper": "Kulit luar Copper", "Copper's outer hull": "Copper's outer hull",
	# rumah dan museum
	"Museum Cooper Farm": "Museum Cooper Farm", "Cooper Farm Museum": "Cooper Farm Museum",
	"Museum Cooper": "Museum Cooper", "Cooper Museum": "Cooper Museum",
	"Rumah Cooper": "Rumah Cooper", "rumah Cooper": "rumah Cooper", "Cooper House": "Cooper House", "Cooper house": "Cooper house",
	"keluarga Cooper": "keluarga Cooper", "Cooper family": "Cooper family",
	# planet air dan lubang hitam
	"Millar": "Millar",
	"Gargantua": "Gargantua",
}

static var tampil := TAMPIL                               # uji mengganti ini untuk memastikan tidak ada nama yang tertinggal
static var _pola: RegEx = null
static var _untuk := {}


## Ganti semua nama di dalam tulisan s. Selama tidak ada yang diganti, tulisan dikembalikan apa adanya tanpa biaya.
static func t(s: String) -> String:
	if not is_same(_untuk, tampil):
		_untuk = tampil
		_pola = null
		var k: Array = tampil.keys().filter(func(a): return tampil[a] != a)
		k.sort_custom(func(a, b): return a.length() > b.length())
		if not k.is_empty():
			_pola = RegEx.create_from_string("|".join(k))
	if _pola == null or s == "":
		return s
	var r := ""
	var dari := 0
	for m in _pola.search_all(s):
		r += s.substr(dari, m.get_start() - dari) + String(tampil[m.get_string()])
		dari = m.get_end()
	return r + s.substr(dari)
