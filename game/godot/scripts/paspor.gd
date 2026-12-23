class_name Paspor
## Cap paspor stasiun: 36 tempat dan kejadian versi web (copper8.md 2.8). Syarat dicek tiap 0,5 detik, disimpan di user://paspor.json.

const BERKAS := "user://paspor.json"
## [id, nama, fakta, kunci tempat atau "", jari-jari]
const DAFTAR := [
	["dek", "Dek pandang menara 175 m", "Berat 0,825 g; bola yang dijatuhkan melenceng 85,7 m melawan putaran.", "", 0],
	["hub", "Hub nol-g di sumbu", "Di sumbu tidak ada berat, semua benda melayang.", "", 0],
	["akuaduk", "Akuaduk Skyway dan pipa pompa", "Sungai melingkar tidak menurun, jadi airnya dipompa (sekitar 15,7 MW).", "aqueduct", 60],
	["pompa", "Rumah pompa utilitas", "2 pipa 3,6 m, panjang 4,2 dan 4,3 km.", "pump", 40],
	["danau", "Danau terbesar", "Muka air mengikuti lengkung silinder: lebar 440 m, melengkung 24 m.", "lake", 80],
	["cincin", "Jalan cincin struktur", "Jalan ini mengelilingi silinder: searah putaran terasa lebih berat, melawan putaran lebih ringan.", "ring", 60],
	["kapsul", "Kapsul ke dermaga despun", "Dermaga tidak ikut berputar (stasiun 63,4 detik per putaran).", "", 0],
	["capB", "Tepi end cap B", "Sinar Matahari masuk 25 derajat dari sumbu, jangkauannya 4,3 km.", "", 0],
	["cooper", "Rumah Cooper", "Di dalam silinder, arah atas selalu menunjuk ke sumbu stasiun, 1 km di atas kepala.", "cooper", 35],
	["bukit", "Puncak bukit", "Tiap 10 m lebih tinggi, berat turun 1%, karena gaya sentrifugal sebanding dengan jarak ke sumbu.", "hill", 40],
	["jagung", "Ladang jagung", "Lantai di bawah ladang bergerak 99 m/s mengelilingi sumbu, tapi kamu tidak merasakannya.", "corn", 60],
	["gandum", "Ladang gandum", "Ke arah keliling, tanah di kejauhan naik seperti dinding mangkuk dan bertemu lagi di atas kepala.", "wheat", 60],
	["skyway", "Skyway", "Lantai kaca: di bawah kaki adalah angkasa, dan bintang berputar satu kali tiap 63,4 detik.", "skyway", 40],
	["baseball", "Lapangan baseball", "Coriolis membelokkan bola lambung, jadi lemparan searah dan melawan putaran jatuh di tempat berbeda.", "baseball", 60],
	["terminal", "Terminal spaceport", "Pesawat sandar di dermaga sumbu yang tidak berputar, bukan di dinding yang bergerak 99 m/s.", "spaceport", 60],
	["airmancur", "Air mancur Coriolis", "Air yang naik ke arah sumbu bergeser searah putaran, jadi pancurannya tampak miring.", "fountain", 25],
	["hutan", "Hutan lebat", "Di puncak pohon setinggi 30 m, berat sekitar 3% lebih kecil daripada di tanah.", "forest", 120],
	["nyc", "Pusat New York", "Pusat kota terbesar stasiun. Di atap gedung tinggi, berat sedikit lebih kecil daripada di jalan.", "nyc", 50],
	["pasar", "Pasar New York", "Barang yang jatuh dari meja tidak jatuh tepat lurus: meleset sedikit melawan putaran.", "market", 40],
	["pasartani", "Pasar tani Taman Nil", "Hasil ladang di dalam stasiun dijual di sini.", "farmmarket", 40],
	["menara", "Menara ikon", "Tiap 100 m lebih tinggi, berat turun 10%.", "", 0],
	["lift", "Naik lift ke sumbu", "Berat turun perlahan dari 1 g di lantai ke 0 g di sumbu, 1 km di atas.", "", 0],
	["trem", "Naik trem", "Trem melaju sejajar sumbu, jadi beratmu tidak berubah selama perjalanan.", "", 0],
	["kokpit", "Kokpit pesawat", "Di dermaga despun kamu sudah keluar dari kerangka berputar.", "", 0],
	["terbang", "Terbang bebas", "Dilihat dari luar, stasiun berputar satu kali tiap 63,4 detik.", "", 0],
	["gerhana", "Gerhana Saturnus", "Stasiun masuk bayangan Saturnus sekitar 2,78 jam tiap orbit 37,57 jam.", "", 0],
	["motor150", "Motor 150 km/jam", "Pada 150 km/jam: 2,02 g searah putaran, 0,34 g melawan.", "", 0],
	["renang", "Berenang", "Permukaan air ikut melengkung mengikuti silinder.", "", 0],
	["luar", "Melihat stasiun dari luar", "Silinder 8 km x 2 km yang mengorbit Saturnus.", "", 0],
	["tur", "Tur sinematik", "Keliling stasiun dari udara.", "", 0],
	["skyex", "Ekspres Skyway", "360 km/jam sejajar sumbu, dan beratmu tetap.", "", 0],
	["pindah", "Pindah sisi end cap", "Setengah keliling lewat Lingkar Nol-G dalam 79 detik.", "", 0],
	["nolg", "Nol-g di Lingkar", "Melaju 351 km/jam melawan putaran, gaya sentrifugalnya habis.", "", 0],
	["busW", "Bus kota", "Bus berkeliling silinder penuh dan kembali dari arah sebaliknya.", "", 0],
	["busA", "Bus searah putaran", "Bus yang melaju searah putaran membuatmu sedikit lebih berat.", "", 0],
	["rumah", "Pulang ke rumah", "Lantai rumah rata, padahal tanah di bawahnya melengkung 5 cm.", "", 0]]

static var dapat := {}
static var _t := 0.0


static func muat() -> void:
	dapat = {}
	if FileAccess.file_exists(BERKAS):
		var d = JSON.parse_string(FileAccess.get_file_as_string(BERKAS))
		if d is Dictionary:
			dapat = d


## Kembali: baris cap yang baru didapat, atau kosong.
static func periksa(main, dt: float) -> Array:
	_t += dt
	if _t < 0.5:
		return []
	_t = 0.0
	for q in DAFTAR:
		if not dapat.has(q[0]) and _syarat(main, q):
			dapat[q[0]] = Time.get_datetime_string_from_system()
			var f := FileAccess.open(BERKAS, FileAccess.WRITE)
			if f:
				f.store_string(JSON.stringify(dapat))
			return q
	return []


static func _syarat(m, q: Array) -> bool:
	var pl = m.player
	var k := Stasiun.koord(pl.global_position)
	var tanah: bool = pl.kendaraan == null and k.z < 25.0
	if q[3] != "":
		if not tanah:
			return false
		for s in m.peta.h["spots"]:
			if s["k"] == q[3]:
				return Vector2(Stasiun.bungkus(k.x - s["s"]), k.y - s["za"]).length() < q[4]
		return false
	match q[0]:
		"dek": return m.hub.di_dek and k.z > 100.0
		"hub": return m.hub.melayang
		"capB": return tanah and k.y > 7700.0
		"menara": return tanah and Vector2(Stasiun.bungkus(k.x - Hub.DEK.x), k.y - Hub.DEK.y).length() < 70.0
		"lift": return m.hub.di_kabin
		"trem": return m.trem.naik
		"motor150": return m.motor.dikendarai and absf(m.motor.v) * 3.6 >= 149.5
		"busW": return m.aksi.naik_bus != null
		"busA": return m.aksi.naik_bus != null and m.aksi.naik_bus.dir > 0.0 and m.aksi.naik_bus.kini[2] > 6.0
		"rumah": return m.rumah.kini != null
	return m.has_method("syarat_paspor") and m.syarat_paspor(q[0])
