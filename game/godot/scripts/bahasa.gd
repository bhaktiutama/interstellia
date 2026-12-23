class_name Bahasa
## Dua bahasa: kunci = tulisan Indonesia. Tulisan yang belum ada padanannya tampil apa adanya.

const EN := {
	"Lanjutkan": "Continue", "Mulai baru": "New game", "Mulai": "Start", "Setelan": "Settings", "Bantuan": "Help", "Keluar": "Quit", "Kembali": "Back", "Kembali bermain": "Resume", "Simpan": "Save", "Peta": "Map",
	"Memuat stasiun": "Loading the station", "Jeda": "Paused", "Kualitas gambar": "Graphics quality", "Turun otomatis bila berat": "Lower automatically when slow", "Skala gambar menyesuaikan": "Dynamic resolution", "Suara": "Sound", "Bahasa": "Language",
	"Gerak kepala saat jalan": "Head bob while walking", "Kepekaan mouse": "Mouse sensitivity", "Layar penuh": "Fullscreen", "Keterangan di layar": "On-screen info", "Orang di jalan": "Pedestrians", "Ultra": "Ultra", "Tinggi": "High", "Sedang": "Medium", "Rendah": "Low", "Hemat": "Saver",
	"Tempat": "Places", "Fisika": "Physics", "Distrik": "Districts", "Legenda": "Legend", "Paspor": "Passport", "Dasar": "Basics", "Kendaraan": "Vehicles", "Waktu dan cuaca": "Time and weather", "Bertani": "Farming", "Grafik dan suara": "Graphics and sound", "Pesawat": "Shuttle",
	"Cuaca": "Weather", "Berat": "Weight", "Waktu": "Time", "Cerah": "Clear", "Berawan": "Cloudy", "Mendung": "Overcast", "Hujan": "Rain", "Otomatis": "Automatic", "Klik di peta untuk pindah. Roda mouse memperbesar, seret untuk menggeser.": "Click the map to travel. Scroll to zoom, drag to pan.",
	"Trem": "Tram", "Ekspres Skyway": "Skyway Express", "Lingkar Nol-G": "Zero-G Ring", "Jalan": "Road", "Bus kota": "City bus", "Halte": "Stop", "Kamu di sini": "You are here", "Nama distrik": "District names", "Fasilitas": "Facilities", "Belum didapat": "Not earned yet",
	"Kualitas diturunkan ke %s supaya tetap lancar.": "Quality lowered to %s to stay smooth.", "Cap paspor": "Passport stamp", "%d dari %d cap": "%d of %d stamps", "Duduk": "Sit", "Berdiri": "Stand up", "Hari": "Day", "Pindah ke %s.": "Moved to %s.",
	"Rumah Cooper": "Cooper House", "Puncak bukit": "Hilltop", "Tengah ladang jagung": "Middle of the corn field", "Ladang gandum dekat bukit": "Wheat field by the hill", "Lapangan baseball": "Baseball field", "Pusat New York": "Downtown New York", "Hutan lebat": "Dense forest", "Air mancur Coriolis": "Coriolis fountain",
	"Danau terbesar": "Largest lake", "Pasar New York": "New York market", "Akuaduk Skyway dan pipa pompa": "Skyway aqueduct and pump pipes", "Rumah pompa utilitas": "Utility pump house", "Jalan cincin struktur": "Structural ring road", "Tepi end cap B": "Edge of end cap B", "Terminal spaceport": "Spaceport terminal"}


static func t(s: String) -> String:
	return s if Setelan.isi["bahasa"] == "id" else EN.get(s, s)
