class_name Bahasa
## Dua bahasa: kunci = tulisan Indonesia. Tulisan yang belum ada padanannya tampil apa adanya.

const EN := {
	"Lanjutkan": "Continue", "Mulai baru": "New game", "Mulai": "Start", "Setelan": "Settings", "Bantuan": "Help", "Keluar": "Quit", "Kembali": "Back", "Kembali bermain": "Resume", "Simpan": "Save", "Peta": "Map",
	"Memuat stasiun": "Loading the station", "Jeda": "Paused", "Kualitas gambar": "Graphics quality", "Turun otomatis bila berat": "Lower automatically when slow", "Skala gambar menyesuaikan": "Dynamic resolution", "Suara": "Sound", "Bahasa": "Language",
	"Gerak kepala saat jalan": "Head bob while walking", "Kepekaan mouse": "Mouse sensitivity", "Sudut pandang": "Field of view", "Layar penuh": "Fullscreen", "Keterangan di layar": "On-screen info", "Orang di jalan": "Pedestrians", "Ultra": "Ultra", "Tinggi": "High", "Sedang": "Medium", "Rendah": "Low", "Hemat": "Saver",
	"Tempat": "Places", "Fisika": "Physics", "Distrik": "Districts", "Legenda": "Legend", "Paspor": "Passport", "Dasar": "Basics", "Kendaraan": "Vehicles", "Waktu dan cuaca": "Time and weather", "Bertani": "Farming", "Grafik dan suara": "Graphics and sound", "Pesawat": "Shuttle",
	"Cuaca": "Weather", "Berat": "Weight", "Waktu": "Time", "Cerah": "Clear", "Berawan": "Cloudy", "Mendung": "Overcast", "Hujan": "Rain", "Otomatis": "Automatic", "Klik di peta untuk pindah. Roda mouse memperbesar, seret untuk menggeser.": "Click the map to travel. Scroll to zoom, drag to pan.",
	"Trem": "Tram", "Ekspres Skyway": "Skyway Express", "Lingkar Nol-G": "Zero-G Ring", "Jalan": "Road", "Bus kota": "City bus", "Halte": "Stop", "Kamu di sini": "You are here", "Nama distrik": "District names", "Fasilitas": "Facilities", "Belum didapat": "Not earned yet",
	"Kualitas diturunkan ke %s supaya tetap lancar.": "Quality lowered to %s to stay smooth.", "Cap paspor": "Passport stamp", "%d dari %d cap": "%d of %d stamps", "Duduk": "Sit", "Berdiri": "Stand up", "Hari": "Day", "Pindah ke %s.": "Moved to %s.",
	"Rumah Cooper": "Cooper House", "Puncak bukit": "Hilltop", "Tengah ladang jagung": "Middle of the corn field", "Ladang gandum dekat bukit": "Wheat field by the hill", "Lapangan baseball": "Baseball field", "Pusat New York": "Downtown New York", "Hutan lebat": "Dense forest", "Air mancur Coriolis": "Coriolis fountain",
	"Danau terbesar": "Largest lake", "Pasar New York": "New York market", "Akuaduk Skyway dan pipa pompa": "Skyway aqueduct and pump pipes", "Rumah pompa utilitas": "Utility pump house", "Jalan cincin struktur": "Structural ring road", "Tepi end cap B": "Edge of end cap B", "Terminal spaceport": "Spaceport terminal"}


static var _en := {}                                       # EN + data/bahasa_en.json
static var _pola: Array = []                              # [RegEx, tulisan Inggris] untuk tulisan berisi angka atau nama
static var _ingat := {}


static func _siapkan() -> void:
	_en = EN.duplicate()
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/bahasa_en.json"))
	if d is Dictionary:
		_en.merge(d)
	var sandi := RegEx.create_from_string("%[0-9.]*[dsf]")
	var kunci: Array = _en.keys().filter(func(k): return k.contains("%"))
	kunci.sort_custom(func(a, b): return a.length() > b.length())      # pola terpanjang menang
	for k: String in kunci:
		var isi := ""
		var dari := 0
		for m in sandi.search_all(k):
			isi += _lolos(k.substr(dari, m.get_start() - dari)) + ("(.*?)" if m.get_string().ends_with("s") else "(-?[0-9.,]+)")
			dari = m.get_end()
		isi += _lolos(k.substr(dari))
		isi = isi.replace("%%", "%")
		_pola.append([RegEx.create_from_string("^" + isi + "$"), RegEx.create_from_string("%[0-9.]*[dsf]").sub(_en[k], "\u0001", true).replace("%%", "%")])


static func _lolos(s: String) -> String:
	var r := ""
	for c in s:
		r += "\\" + c if c in "\\.^$|?*+()[]{}" else c
	return r


## Terjemahan, lalu nama tempat menurut nama.gd.
static func t(s: String) -> String:
	return Nama.t(_t(s))


static func _t(s: String) -> String:
	if Setelan.isi["bahasa"] == "id" or s == "":
		return s
	if _en.is_empty():
		_siapkan()
	if _en.has(s):
		return _en[s]
	if _ingat.has(s):
		return _ingat[s]
	var r := s
	for q in _pola:
		var m: RegExMatch = q[0].search(s)
		if m:
			var b: PackedStringArray = (q[1] as String).split("\u0001")
			r = b[0]
			for i in range(1, b.size()):
				r += _t(m.get_string(i)) + b[i]
			break
	if _ingat.size() > 600:
		_ingat.clear()
	_ingat[s] = r
	return r
