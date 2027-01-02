class_name Kawasan
extends Node3D
## Kawasan bergaya khusus di New York: cyberpunk (1) dan modern future (2). Rancangan dan aturannya di docs/app/kawasan-new-york.md.
##
## Tidak ada garis batas. Tiap kawasan punya medan kadar 0..1 yang penuh di tengah dan habis sekitar 80 sampai 115 m di luarnya dengan tepi bergelombang. Tiap bangunan
## memilih gayanya menurut kadar di tempatnya, jadi di peralihan bangunan lama dan baru berselang-seling; bangunan lama pun ikut kusam, ditempeli papan, pipa,
## dan kabel sesuai kadar itu. Jalan, letak bangunan, tinggi, toko, dan halte tidak berubah. kadar() sama dengan shaders/kawasan.gdshaderinc.

const PUSAT := [Vector2(-121.0, 375.0), Vector2(362.0, 375.0)]      # (s, za)
const PENUH := [84.0, 78.0]
const HABIS := [161.0, 192.0]                             # modern future memudar lebih panjang supaya melewati jalan besar di baratnya
const G_KOTA := [0, 1, 2, 8, 11, 12, 13, 14]
const F := "res://assets/kota/"

## Papan dan benda kawasan cyberpunk: nama set -> [batas jarak rinci, jarak tampil, rona, bayangan]. Meshnya di KawasanCyber.glb.
const BENDA_CY := {"cy_b_hotel": [44.0, 620.0, 0.0, false], "cy_b_mi": [40.0, 420.0, 0.0, false], "cy_b_karaoke": [40.0, 520.0, 0.0, false], "cy_b_24": [36.0, 380.0, 0.0, false], "cy_b_ngengat": [44.0, 560.0, 0.0, false],
	"cy_b_baterai": [36.0, 420.0, 0.0, false], "cy_b_kapsul": [40.0, 480.0, 0.0, false], "cy_b_gadai": [36.0, 380.0, 0.0, false],
	"cy_m_volt": [36.0, 340.0, 0.0, false], "cy_m_suku": [36.0, 340.0, 0.0, false], "cy_m_pasang": [36.0, 340.0, 0.0, false], "cy_m_jahit": [36.0, 300.0, 0.0, false], "cy_m_sekring": [36.0, 340.0, 0.0, false],
	"cy_m_data": [36.0, 340.0, 0.0, false], "cy_m_mandi": [36.0, 340.0, 0.0, false], "cy_m_kamar": [36.0, 340.0, 0.0, false],
	"cy_a_perigee": [70.0, 1500.0, 0.0, false], "cy_a_tenaga": [70.0, 1500.0, 0.0, false], "cy_a_ngengat": [70.0, 1500.0, 0.0, false],
	"cy_s_tegak": [40.0, 900.0, 0.0, false], "cy_s_lebar": [40.0, 900.0, 0.0, false], "cy_s_pita": [36.0, 420.0, 0.0, false],
	"cy_lampu": [26.0, 420.0, 0.0, true], "cy_mesin_a": [16.0, 130.0, 0.0, true], "cy_mesin_bb": [16.0, 130.0, 0.0, true], "cy_lapak": [20.0, 170.0, 0.0, true], "cy_trafo": [18.0, 130.0, 0.0, true], "cy_sampah": [14.0, 90.0, 0.0, true],
	"cy_kabel": [34.0, 210.0, 0.0, false], "cy_lentera": [30.0, 320.0, 0.0, false], "cy_jembatan": [44.0, 620.0, 0.0, true], "cy_pipa": [30.0, 260.0, 0.0, false], "cy_antena": [40.0, 520.0, 0.0, false], "cy_tandon": [40.0, 420.0, 0.0, false],
	"cy_terminal": [18.0, 140.0, 0.0, true], "cy_kanopi": [24.0, 170.0, 0.0, true]}
## Papan dan benda kawasan modern future, meshnya di KawasanModern.glb.
const BENDA_MD := {"md_n_utara": [30.0, 420.0, 0.0, false], "md_n_pakis": [30.0, 420.0, 0.0, false], "md_n_air": [30.0, 420.0, 0.0, false], "md_n_kebun": [30.0, 420.0, 0.0, false], "md_n_layang": [30.0, 420.0, 0.0, false],
	"md_n_bersama": [30.0, 420.0, 0.0, false], "md_n_tenun": [30.0, 420.0, 0.0, false], "md_n_pagi": [30.0, 420.0, 0.0, false],
	"md_g_daun": [24.0, 260.0, 0.0, false], "md_g_kopi": [24.0, 260.0, 0.0, false], "md_g_buku": [24.0, 260.0, 0.0, false], "md_g_ombak": [24.0, 260.0, 0.0, false],
	"md_lampu": [26.0, 420.0, 0.0, true], "md_bangku": [18.0, 150.0, 0.0, true], "md_pohon": [30.0, 320.0, 0.0, true], "md_pengisi": [16.0, 120.0, 0.0, true], "md_totem": [16.0, 160.0, 0.0, true], "md_kios": [22.0, 200.0, 0.0, true],
	"md_kanopi": [24.0, 170.0, 0.0, true], "md_jembatan": [40.0, 620.0, 0.0, true], "md_turbin": [40.0, 700.0, 0.0, false], "md_surya": [40.0, 520.0, 0.0, false], "md_kaca": [40.0, 600.0, 0.0, false], "md_taman": [40.0, 600.0, 0.0, true]}
const NAMA_MD := [["md_n_utara", 5.4], ["md_n_pakis", 4.4], ["md_n_air", 5.0], ["md_n_kebun", 4.8], ["md_n_layang", 4.8], ["md_n_bersama", 5.4], ["md_n_tenun", 5.0], ["md_n_pagi", 5.2]]
## Cahaya tiap papan untuk peta cahaya neon: [warna, daya, tinggi titik cahaya, jarak dari dinding].
const CAHAYA := {"cy_b_hotel": [Color(1.0, 0.36, 0.10), 9.0, 2.5, 1.0], "cy_b_mi": [Color(1.0, 0.24, 0.10), 7.0, 1.5, 1.0], "cy_b_karaoke": [Color(0.42, 1.0, 0.14), 7.0, 2.0, 0.9], "cy_b_24": [Color(0.14, 0.72, 1.0), 6.0, 1.0, 1.2],
	"cy_b_ngengat": [Color(0.62, 0.22, 1.0), 8.0, 2.5, 0.9], "cy_b_baterai": [Color(0.46, 1.0, 0.10), 6.0, 1.5, 0.8], "cy_b_kapsul": [Color(0.55, 0.78, 1.0), 9.0, 2.0, 0.9], "cy_b_gadai": [Color(1.0, 0.55, 0.10), 6.0, 1.5, 0.9],
	"cy_m_volt": [Color(1.0, 0.14, 0.12), 5.5, 0.5, 0.8], "cy_m_suku": [Color(1.0, 0.34, 0.05), 9.0, 0.5, 0.8], "cy_m_pasang": [Color(0.10, 0.60, 1.0), 9.0, 0.5, 0.8], "cy_m_jahit": [Color(0.62, 0.42, 1.0), 7.0, 0.5, 0.8],
	"cy_m_sekring": [Color(1.0, 0.52, 0.08), 8.0, 0.5, 0.8], "cy_m_data": [Color(0.40, 1.0, 0.14), 8.0, 0.5, 0.8], "cy_m_mandi": [Color(0.12, 0.90, 0.85), 10.0, 0.5, 0.8], "cy_m_kamar": [Color(1.0, 0.14, 0.42), 8.0, 0.5, 0.8],
	"cy_s_tegak": [Color(0.55, 0.42, 0.60), 13.0, 2.0, 1.2], "cy_s_lebar": [Color(0.35, 0.52, 0.60), 18.0, 1.0, 1.2], "cy_s_pita": [Color(1.0, 0.60, 0.20), 5.0, 0.3, 0.8],
	"cy_mesin_a": [Color(1.0, 0.72, 0.48), 2.6, 1.1, 0.7], "cy_mesin_bb": [Color(0.38, 0.78, 1.0), 2.6, 1.1, 0.7], "cy_lapak": [Color(1.0, 0.36, 0.12), 5.0, 1.8, 0.4], "cy_lentera": [Color(1.0, 0.32, 0.08), 7.0, -0.6, 0.0],
	"cy_jembatan": [Color(0.12, 0.70, 1.0), 5.0, -0.3, 0.0], "cy_kanopi": [Color(1.0, 0.20, 0.45), 2.6, -0.2, 1.0], "cy_terminal": [Color(0.6, 0.5, 0.5), 1.4, 1.5, 0.0],
	"md_n_utara": [Color(1.0, 0.80, 0.56), 4.0, 0.2, 0.7], "md_n_pakis": [Color(1.0, 0.80, 0.56), 4.0, 0.2, 0.7], "md_n_air": [Color(0.70, 0.88, 1.0), 4.0, 0.2, 0.7], "md_n_kebun": [Color(1.0, 0.80, 0.56), 4.0, 0.2, 0.7],
	"md_n_layang": [Color(1.0, 0.80, 0.56), 4.0, 0.2, 0.7], "md_n_bersama": [Color(1.0, 0.80, 0.56), 4.0, 0.2, 0.7], "md_n_tenun": [Color(0.70, 0.88, 1.0), 4.0, 0.2, 0.7], "md_n_pagi": [Color(1.0, 0.80, 0.56), 4.0, 0.2, 0.7],
	"md_g_daun": [Color(0.75, 1.0, 0.62), 2.0, 0.4, 0.9], "md_g_kopi": [Color(1.0, 0.76, 0.48), 2.0, 0.4, 0.9], "md_g_buku": [Color(0.85, 0.92, 1.0), 2.0, 0.4, 0.9], "md_g_ombak": [Color(0.35, 0.85, 0.90), 2.0, 0.4, 0.9],
	"md_bangku": [Color(1.0, 0.78, 0.50), 2.2, 0.4, 0.4], "md_pohon": [Color(1.0, 0.82, 0.60), 9.0, 3.6, 0.0], "md_kios": [Color(1.0, 0.76, 0.48), 5.0, 1.8, 0.6], "md_jembatan": [Color(1.0, 0.80, 0.56), 6.0, -0.5, 0.0],
	"md_kanopi": [Color(1.0, 0.80, 0.56), 2.0, -0.2, 1.0], "md_pengisi": [Color(0.40, 0.95, 0.85), 0.8, 1.2, 0.1], "md_totem": [Color(0.75, 0.92, 1.0), 1.0, 1.4, 0.0]}
const PAPAN_BILAH := [["cy_b_hotel", 9.7], ["cy_b_mi", 6.6], ["cy_b_karaoke", 7.5], ["cy_b_24", 2.8], ["cy_b_ngengat", 9.4], ["cy_b_baterai", 5.5], ["cy_b_kapsul", 6.5], ["cy_b_gadai", 5.1]]
const PAPAN_MUKA := [["cy_m_volt", 5.8], ["cy_m_suku", 6.2], ["cy_m_pasang", 5.0], ["cy_m_jahit", 5.4], ["cy_m_sekring", 6.0], ["cy_m_data", 4.4], ["cy_m_mandi", 4.0], ["cy_m_kamar", 6.0]]

const SISI := [[Vector2(1, 0), Vector2(0, 1), 0.0], [Vector2(-1, 0), Vector2(0, -1), PI], [Vector2(0, -1), Vector2(1, 0), PI * 0.5], [Vector2(0, 1), Vector2(-1, 0), -PI * 0.5]]      # kanan, luar (s, za), putar; urutan sama dengan kota_dekat.gd

var peta: Peta
var kota: KotaDekat
var cahaya: Array = []                                    # titik cahaya neon: [s, za, tinggi, nx, nz, r, g, b, daya]
var _isi := {}                                            # nama set -> {id sel: PackedFloat32Array}
var _kol := PackedFloat32Array()
var drone: Array = []
var _papan_di := {}                                       # nama papan -> letak yang sudah dipakai


## Kadar kawasan j (0 cyberpunk, 1 modern future) di (s, za).
## Titik dunia p berada di dalam atau di tepi salah satu kawasan (jangkauan peralihannya)?
static func dekat(p: Vector3) -> bool:
	var k := Stasiun.koord(p)
	for q: Vector2 in PUSAT:
		if absf(Stasiun.bungkus(k.x - q.x)) < 240.0 and absf(k.y - q.y) < 240.0:
			return true
	return false


static func kadar(j: int, s: float, za: float) -> float:
	var d := Vector2(Stasiun.bungkus(s - PUSAT[j].x), za - PUSAT[j].y)
	if absf(d.x) > 226.0 or absf(d.y) > 226.0:
		return 0.0
	var a := absf(d.x) / 1.06
	var b := absf(d.y)
	var r := pow(a * a * a + b * b * b, 1.0 / 3.0)               # bujur sangkar yang membulat, mengikuti blok
	r += 11.0 * sin(s * 0.047 + 1.7 * j) * sin(za * 0.041 + 0.6) + 6.0 * sin(s * 0.093 - za * 0.071 + 2.0 * j)
	return 1.0 - smoothstep(PENUH[j], HABIS[j], r)


# ---------- gaya tiap bangunan ----------
const CAT_CY := [Color(0.150, 0.146, 0.140), Color(0.085, 0.092, 0.100), Color(0.190, 0.178, 0.160), Color(0.060, 0.082, 0.086), Color(0.130, 0.078, 0.054), Color(0.105, 0.098, 0.118), Color(0.215, 0.200, 0.172), Color(0.072, 0.074, 0.078)]
const CAT_MD := [Color(0.62, 0.61, 0.58), Color(0.56, 0.53, 0.47), Color(0.50, 0.51, 0.51), Color(0.66, 0.66, 0.64), Color(0.44, 0.31, 0.22), Color(0.40, 0.44, 0.37), Color(0.60, 0.55, 0.46), Color(0.34, 0.36, 0.38)]


## Dipanggil sesudah kota.pasang(): tentukan gaya dan warna, lalu susun semua papan dan perabot.
func pasang(p: Peta) -> void:
	peta = p
	kota = p.kota
	var data: PackedFloat32Array = p._set["gedung_flat"]["data"]
	var alas := {}                                            # nomor bangunan yang menumpang -> bangunan alasnya
	for no in range(kota.gedung.size()):
		var x := kota.gedung[no]
		if x.g in G_KOTA and x.naik > 1.0 and maxf(kadar(0, x.s, x.za), kadar(1, x.s, x.za)) > 0.0:
			for j: int in kota._petak.get(Vector2i(int(floor(x.s / 32.0)), int(floor(x.za / 32.0))), []):
				var b := kota.gedung[j]
				if b.naik < 1.0 and absf(x.s - b.s) <= b.w * 0.5 + 0.6 and absf(x.za - b.za) <= b.d * 0.5 + 0.6:
					alas[no] = j
					break
	for no in range(kota.gedung.size()):
		var x := kota.gedung[no]
		if not x.g in G_KOTA or x.za < 236.0:
			continue
		var b := kota.gedung[alas.get(no, no)]
		var c := kadar(0, b.s, b.za)
		var m := kadar(1, b.s, b.za)
		if c <= 0.0 and m <= 0.0:
			continue
		var u := KotaDekat.acak(b.n + 7, 90)
		x.kw = 1 if u < c else 2 if u < m else 0
		if x.kw == 1:
			var w: Color = CAT_CY[int(KotaDekat.acak(b.n, 91) * CAT_CY.size())]
			x.warna = w * (1.6 + 0.5 * KotaDekat.acak(b.n, 92)) if x.g != 14 else w
		elif x.kw == 2:
			x.warna = CAT_MD[int(KotaDekat.acak(b.n, 91) * CAT_MD.size())] * (0.88 + 0.2 * KotaDekat.acak(b.n, 92))
		elif m > 0.0:                                         # bangunan lama di peralihan modern: dibersihkan dan dicat lebih terang
			x.warna = x.warna.lerp(Color(0.52, 0.49, 0.43), m * (0.30 + 0.35 * KotaDekat.acak(b.n, 93)))
		elif c > 0.0:                                         # bangunan lama di peralihan: jelaga dan cat yang makin gelap
			var k := c * (0.45 + 0.35 * KotaDekat.acak(b.n, 93))
			var abu := x.warna.r * 0.35 + x.warna.g * 0.45 + x.warna.b * 0.20
			x.warna = x.warna.lerp(Color(abu * 0.50, abu * 0.49, abu * 0.50), k)
		var o := x.i * 20
		data[o + 12] = x.warna.r; data[o + 13] = x.warna.g; data[o + 14] = x.warna.b
		data[o + 15] = x.n / 1024.0 + 2.0 * x.kw
	p._set["gedung_flat"]["data"] = data
	for id in kota._sel:
		kota._tandai(id, false)
	_susun_cyber()
	_susun_modern()
	_perabot_lama()
	Plaza.susun(self)
	_daftarkan()
	RenderingServer.global_shader_parameter_set("st_neon", load(F + "T_Neon.webp"))
	_uap()
	_ngengat()
	_drone()
	_kawanan()


## Tinggi atap yang menutup titik di tanah; < 1 berarti jalan atau halaman terbuka.
func _atap(s: float, za: float, no: int) -> float:
	return kota._tertutup(s, za, no)


func _taruh(nm: String, s: float, za: float, h: float, putar: float, skala := Vector3.ONE, warna := Color.WHITE) -> void:
	var t := Stasiun.di(s, za, h, putar)
	t.basis = Basis(t.basis.x * skala.x, t.basis.y * skala.y, t.basis.z * skala.z)
	var id := Peta.id_sel(s, za)
	if not _isi.has(nm):
		_isi[nm] = {}
	if not _isi[nm].has(id):
		_isi[nm][id] = PackedFloat32Array()
	_isi[nm][id].append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z, warna.r, warna.g, warna.b, 1.0])


## Papan di muka dinding: u = geser sepanjang dinding, y = tinggi pangkal, z = jarak tambahan dari dinding.
func _di_dinding(nm: String, x: KotaDekat.Gd, q: int, u: float, y: float, z := 0.0, skala := Vector3.ONE) -> void:
	var kn: Vector2 = SISI[q][0]
	var lr: Vector2 = SISI[q][1]
	var j := (x.d if q < 2 else x.w) * 0.5 + z
	var p: Vector2 = Vector2(x.s, x.za) + kn * u + lr * j
	_taruh(nm, p.x, p.y, y, SISI[q][2], skala)
	if CAHAYA.has(nm):
		var c: Array = CAHAYA[nm]
		var w: Color = c[0]
		cahaya.append([p.x + lr.x * c[3], p.y + lr.y * c[3], maxf(y + c[2], 1.0), lr.x, lr.y, w.r, w.g, w.b, c[1]])


## Lebar jalan di depan muka q pada geser u: jarak sampai bangunan seberang, atau 0 bila langsung terhalang.
func _jalan(x: KotaDekat.Gd, no: int, q: int, u: float, y := 0.5) -> Array:
	var kn: Vector2 = SISI[q][0]
	var lr: Vector2 = SISI[q][1]
	var a: Vector2 = Vector2(x.s, x.za) + kn * u + lr * ((x.d if q < 2 else x.w) * 0.5)
	var t := 1.0
	while t < 40.0:
		var h := _atap(a.x + lr.x * t, a.y + lr.y * t, no)
		if h > y:
			return [t, h]
		t += 0.5
	return [t, 0.0]


## Pilih satu dari daftar papan supaya yang sama tidak berdekatan: mulai dari undian k, geser ke berikutnya selama kembarannya ada dalam jarak r meter.
func _terlihat(x: KotaDekat.Gd, no: int, q: int, u: float, y: float) -> bool:
	var lebar := x.w if q < 2 else x.d
	for k: float in [-1.0, 1.0]:                             # kedua ujung papan harus menghadap jalan, tidak terpotong bangunan sebelah
		if absf(u + k * y) > lebar * 0.5 or _jalan(x, no, q, u + k * y)[0] < 4.0:
			return false
	return true


func _pilih(daftar: Array, k: float, x: KotaDekat.Gd, q: int, u: float, r: float, muat := 1e6) -> Array:
	var p: Vector2 = Vector2(x.s, x.za) + SISI[q][0] * u + SISI[q][1] * ((x.d if q < 2 else x.w) * 0.5)
	var mulai := int(k * daftar.size())
	var terbaik := []
	var jauh := -1.0
	for i in range(daftar.size()):
		var c: Array = daftar[(mulai + i) % daftar.size()]
		if c[1] > muat:
			continue
		var d := 1e6
		for o: Vector2 in _papan_di.get(c[0], []):
			d = minf(d, o.distance_to(p))
		if d > jauh:
			jauh = d
			terbaik = c
		if d > r:
			break
	if not terbaik.is_empty():
		if not _papan_di.has(terbaik[0]):
			_papan_di[terbaik[0]] = []
		_papan_di[terbaik[0]].append(p)
	return terbaik


func _susun_cyber() -> void:
	var ac := func(n: int, k: int) -> float: return KotaDekat.acak(n, k)
	for no in range(kota.gedung.size()):
		var x := kota.gedung[no]
		if x.naik > 1.0:
			if x.kw == 1 and x.g != 14 and x.t + x.naik > 34.0:
				_atap_cyber(x, no, 1.0)
			continue
		if not x.g in [0, 1, 2, 11, 12, 13]:
			continue
		var kd := kadar(0, x.s, x.za)
		if kd < 0.03:
			continue
		var lama := x.kw != 1                                 # bangunan lama di peralihan ditempeli lebih jarang
		var gk := kd * (0.75 if lama else 1.0)
		var lw := KotaDekat.lembar_kw(1, x.g, x.n) if not lama else 0
		var tonjol: float = 0.0 if lama else {16: 0.95, 17: 0.95, 19: 0.95, 20: 0.56, 21: 0.48}.get(lw, 0.1)      # tonjolan dinding lantai atas
		var rata: float = 0.0 if lama else 0.56 if lw == 20 else 0.48 if lw == 21 else 0.13
		var ds: float = KotaDekat.tata(x.g, x.n, x.w, x.t, x.p1, false)["ds"]
		for q in range(4):
			var lebar := x.w if q < 2 else x.d
			var jl := _jalan(x, no, q, 0.0)
			if jl[0] < 5.0 or lebar < 5.0:
				continue
			var b := x.n * 4 + q
			var dekat_jalan: float = jl[0]
			# papan bilah: menonjol ke jalan, bawahnya paling rendah 4,6 m
			var slot := int(lebar / 7.0)
			for i in range(slot):
				if ac.call(b * 9 + i, 101) > 0.62 * gk:
					continue
				var pl := _pilih(PAPAN_BILAH, ac.call(b * 9 + i, 102), x, q, -lebar * 0.5 + (i + 0.08) * lebar / slot, 60.0, x.t - 4.0)
				if pl.is_empty():
					continue
				var y := ds + 0.5 + floorf(ac.call(b * 9 + i, 103) * 3.0) * 2.2
				if y + pl[1] > x.t - 1.0:
					y = ds + 0.5
				if y < 4.6:
					y = 4.6
				if y + pl[1] > x.t + 0.5:
					continue
				_di_dinding(pl[0], x, q, -lebar * 0.5 + (i + 0.08) * lebar / slot, y, 0.0)
			# papan mendatar di atas deretan toko
			var ada_papan := false
			if lebar > 7.5 and ac.call(b, 105) < 0.75 * gk:
				var pm := _pilih(PAPAN_MUKA, ac.call(b, 106), x, q, 0.0, 75.0, lebar - 1.0) if x.t > ds + 3.0 else []
				if not pm.is_empty() and _terlihat(x, no, q, (ac.call(b, 107) - 0.5) * (lebar - pm[1] - 1.0), pm[1] * 0.5):
					_di_dinding(pm[0], x, q, (ac.call(b, 107) - 0.5) * (lebar - pm[1] - 1.0), ds + 0.86, rata)
					ada_papan = true
			# layar iklan
			if lebar > 10.5 and x.t > 21.0 and ac.call(b, 108) < 0.42 * gk and dekat_jalan > 7.0:
				if ac.call(b, 109) < 0.5:
					_di_dinding("cy_s_tegak", x, q, (0.5 - ac.call(b, 110)) * (lebar - 6.0), ds + 5.0, tonjol)
				else:
					_di_dinding("cy_s_lebar", x, q, (0.5 - ac.call(b, 110)) * maxf(lebar - 9.6, 0.0), ds + 6.0, tonjol)
			elif not ada_papan and lebar > 9.0 and ac.call(b, 111) < 0.60 * gk:
				_di_dinding("cy_s_pita", x, q, 0.0, ds + 0.95, rata)
			# rumpun pipa di tepi muka
			for sg in [-1.0, 1.0]:
				if ac.call(b * 2 + int(sg > 0.0), 112) < 0.40 * gk and (lama or lw in [16, 20]):
					var y2 := ds + 0.1
					for t in range(3):
						if y2 + 10.0 > x.t + 1.0:
							break
						_di_dinding("cy_pipa", x, q, sg * (lebar * 0.5 - 0.95), y2, 0.0)
						y2 += 10.0
			# benda di kaki dinding lobi
			if not x.g in [12, 2] and lebar > 6.0:
				var u := -lebar * 0.5 + 1.4
				for t in range(int(lebar / 6.0)):
					var h: float = ac.call(b * 13 + t, 113)
					u = -lebar * 0.5 + 1.2 + (t + 0.8 * ac.call(b * 13 + t, 114)) * 6.0
					if u > lebar * 0.5 - 1.2 or h > 0.8 * gk:
						continue
					var pw: Vector2 = Vector2(x.s, x.za) + SISI[q][0] * u + SISI[q][1] * ((x.d if q < 2 else x.w) * 0.5 + 0.62)
					var pm2 := _pemilik(pw.x, pw.y, 1.0)
					if pm2 != null and pm2.g in [2, 12]:         # sudut dengan toko sebelah
						continue
					var r: float = h / maxf(0.8 * gk, 0.01)
					var nm: String = "cy_mesin_a" if r < 0.24 else "cy_mesin_bb" if r < 0.46 else "cy_sampah" if r < 0.74 else "cy_trafo"
					_di_dinding(nm, x, q, u, 0.0, 0.62)
					_kolisi_dinding(x, q, u, 0.62, Vector2(0.60, 0.42) if r < 0.46 else Vector2(1.15, 0.42) if r < 0.74 else Vector2(0.85, 0.45), 1.8 if r < 0.46 or r >= 0.74 else 0.5)
			if lebar > 9.0 and dekat_jalan > 8.0 and ac.call(b, 132) < 0.30 * gk:
				var ut: float = (ac.call(b, 133) - 0.5) * (lebar - 3.0)
				_di_dinding("cy_terminal", x, q, ut, 0.0, 2.15)
				_kolisi_dinding(x, q, ut, 2.15, Vector2(0.44, 0.30), 2.3)
			# melintang jalan: kabel, lampion, jembatan
			if q in [0, 2]:
				for t in range(maxi(1, int(lebar / 8.0))):
					var u := -lebar * 0.5 + (t + 0.5) * lebar / maxi(1, int(lebar / 8.0))
					var ln := _jalan(x, no, q, u)
					var L: float = ln[0]
					if L < 7.0 or L > 24.0:
						continue
					var atas: float = minf(ln[1], x.t)
					var h: float = ac.call(b * 17 + t, 115)
					var lr: Vector2 = SISI[q][1]
					var p: Vector2 = Vector2(x.s, x.za) + SISI[q][0] * u + lr * ((x.d if q < 2 else x.w) * 0.5 + L * 0.5)
					var pt: float = SISI[q][2] + PI * 0.5
					if h < 0.55 * gk:
						_taruh("cy_kabel", p.x, p.y, clampf(8.0 + 9.0 * ac.call(b * 17 + t, 116), 8.0, maxf(atas - 1.0, 8.0)), pt, Vector3(L / 10.0, 1.0, 1.0))
					if ac.call(b * 17 + t, 117) < 0.34 * gk and L < 18.0:
						_taruh("cy_lentera", p.x, p.y, 7.4, pt, Vector3(L / 10.0, 1.0, 1.0))
						cahaya.append([p.x, p.y, 6.6, 0.0, 0.0, 1.0, 0.32, 0.08, 6.0])
					if t == int(lebar / 16.0) and atas > 21.0 and L < 19.0 and ac.call(b, 118) < 0.40 * gk:
						var yj := 11.5 + 3.4 * floorf(3.0 * ac.call(b, 119))
						if yj + 4.0 < atas:
							_taruh("cy_jembatan", p.x, p.y, yj, pt, Vector3((L + 0.3) / 10.0, 1.0, 1.0))
							cahaya.append([p.x, p.y, yj - 0.5, 0.0, 0.0, 0.12, 0.70, 1.0, 7.0])
		if x.w > 7.0 and x.d > 7.0:
			_atap_cyber(x, no, gk)


func _susun_modern() -> void:
	var ac := func(n: int, k: int) -> float: return KotaDekat.acak(n, k)
	for no in range(kota.gedung.size()):
		var x := kota.gedung[no]
		if x.naik > 1.0:
			if x.kw == 2 and x.g != 14 and x.t + x.naik > 24.0:
				_atap_modern(x, no, 1.0)
			continue
		if not x.g in [0, 1, 2, 11, 12, 13]:
			continue
		var kd := kadar(1, x.s, x.za)
		if kd < 0.03:
			continue
		var lama := x.kw != 2
		var gk := kd * (0.75 if lama else 1.0)
		var lw := KotaDekat.lembar_kw(2, x.g, x.n) if not lama else 0
		var rata: float = {25: 0.47, 28: 0.35}.get(lw, 0.0)
		var ds: float = KotaDekat.tata(x.g, x.n, x.w, x.t, x.p1, false, x.kw)["ds"]
		for q in range(4):
			var lebar := x.w if q < 2 else x.d
			var jl := _jalan(x, no, q, 0.0)
			if jl[0] < 5.0 or lebar < 5.0:
				continue
			var b := x.n * 4 + q
			var dekat_jalan: float = jl[0]
			# satu nama per muka, di pita rata di atas lobi atau toko
			if lebar > 6.5 and x.t > ds + 3.0 and ac.call(b, 161) < 0.75 * gk:
				var pm := _pilih(NAMA_MD, ac.call(b, 162), x, q, 0.0, 75.0, lebar - 0.8)
				if not pm.is_empty() and _terlihat(x, no, q, (ac.call(b, 163) - 0.5) * (lebar - pm[1] - 0.8), pm[1] * 0.5):
					_di_dinding(pm[0], x, q, (ac.call(b, 163) - 0.5) * (lebar - pm[1] - 0.8), maxf(ds + 0.16, 3.85), rata)
			# lambang bulat menggantung di atas trotoar
			for i in range(int(lebar / 8.0)):
				if ac.call(b * 9 + i, 164) < 0.45 * gk:
					_di_dinding(["md_g_daun", "md_g_kopi", "md_g_buku", "md_g_ombak"][int(ac.call(b * 9 + i, 165) * 4.0)], x, q, -lebar * 0.5 + (i + 0.9) * lebar / int(lebar / 8.0) - 0.4, maxf(ds + 0.25, 3.95), rata)
			# trotoar: bak tanaman dengan bangku di kaki dinding lobi; pohon surya, pengisi daya, dan penunjuk arah di sisi jalan
			var u := -lebar * 0.5 + 2.2
			var t := 0
			while u < lebar * 0.5 - 2.0:
				var h: float = ac.call(b * 13 + t, 166)
				t += 1
				if h < 0.62 * gk and not x.g in [12, 2]:
					var pw: Vector2 = Vector2(x.s, x.za) + SISI[q][0] * u + SISI[q][1] * ((x.d if q < 2 else x.w) * 0.5 + 0.62)
					var pm2 := _pemilik(pw.x, pw.y, 1.0)
					if pm2 == null or not pm2.g in [2, 12]:
						_di_dinding("md_bangku", x, q, u, 0.0, 0.52 + rata)
						_kolisi_dinding(x, q, u, 0.72 + rata, Vector2(1.4, 0.70), 0.55)
				u += 5.2 + 3.0 * ac.call(b * 13 + t, 167)
			if dekat_jalan > 8.0 and lebar > 8.0:
				u = -lebar * 0.5 + 3.0 + 3.0 * ac.call(b, 168)
				t = 0
				while u < lebar * 0.5 - 2.0:
					var h: float = ac.call(b * 19 + t, 169)
					t += 1
					if h < 0.34 * gk:
						if _bebas(x, no, q, u, 2.3, 2.3):
							_di_dinding("md_pohon", x, q, u, 0.0, 2.3, Vector3.ONE * 0.84)
							_kolisi_dinding(x, q, u, 2.3, Vector2(0.38, 0.38), 3.0)
					elif h < 0.60 * gk:
						_di_dinding("md_pengisi", x, q, u, 0.0, 2.35)
						_kolisi_dinding(x, q, u, 2.35, Vector2(0.26, 0.16), 1.6)
					elif h < 0.74 * gk:
						_di_dinding("md_totem", x, q, u, 0.0, 2.15)
						_kolisi_dinding(x, q, u, 2.15, Vector2(0.38, 0.14), 2.6)
					u += 7.0 + 4.0 * ac.call(b * 19 + t, 170)
			# jembatan taman melintang jalan
			if q in [0, 2] and lebar > 8.0:
				var um: float = (ac.call(b, 171) - 0.5) * (lebar - 6.0)
				var ln := _jalan(x, no, q, um)
				var L: float = ln[0]
				var atas: float = minf(ln[1], x.t)
				if L > 7.0 and L < 21.0 and atas > 16.0 and ac.call(b, 172) < 0.42 * gk:
					var yj := 9.6 + 3.6 * floorf(3.0 * ac.call(b, 173))
					if yj + 2.5 < atas:
						var p: Vector2 = Vector2(x.s, x.za) + SISI[q][0] * um + SISI[q][1] * ((x.d if q < 2 else x.w) * 0.5 + L * 0.5)
						_taruh("md_jembatan", p.x, p.y, yj, SISI[q][2] + PI * 0.5, Vector3((L + 0.3) / 10.0, 1.0, 1.0))
						cahaya.append([p.x, p.y, yj - 1.0, 0.0, 0.0, 1.0, 0.80, 0.56, 5.0])
		if x.w > 7.0 and x.d > 7.0:
			_atap_modern(x, no, gk)


## Benar bila tidak ada bangunan dalam jarak r dari titik sejauh z di depan muka q, selain muka itu sendiri.
func _bebas(x: KotaDekat.Gd, no: int, q: int, u: float, z: float, r: float) -> bool:
	var p: Vector2 = Vector2(x.s, x.za) + SISI[q][0] * u + SISI[q][1] * ((x.d if q < 2 else x.w) * 0.5 + z)
	for a in range(8):
		var o := Vector2.from_angle(a * PI / 4.0) * r
		if _atap(p.x + o.x, p.y + o.y, no) > 0.5:
			return false
	return true


func _ada_menara(x: KotaDekat.Gd, no: int) -> bool:
	for no2: int in kota._petak.get(Vector2i(int(floor(x.s / 32.0)), int(floor(x.za / 32.0))), []):
		var y := kota.gedung[no2]
		if no2 != no and y.naik + y.t > x.naik + x.t + 0.8 and absf(y.s - x.s) < (y.w + x.w) * 0.5 - 0.5 and absf(y.za - x.za) < (y.d + x.d) * 0.5 - 0.5:
			return true
	return false


## Atap dipakai: kebun, rumah kaca, panel surya, turbin. Tiap atap dibagi petak 7 x 5 m.
func _atap_modern(x: KotaDekat.Gd, no: int, gk: float) -> void:
	if _ada_menara(x, no):
		return
	var h := x.naik + x.t
	var ns := maxi(1, int((x.w - 1.5) / 7.2))
	var nz := maxi(1, int((x.d - 1.5) / 5.0))
	for i in range(mini(ns, 4)):
		for j in range(mini(nz, 4)):
			var u := KotaDekat.acak(x.n * 37 + i * 5 + j, 175) / maxf(gk, 0.05)
			var nm: String = "md_taman" if u < 0.36 else "md_surya" if u < 0.66 else "md_kaca" if u < 0.76 else "md_turbin" if u < 0.84 else ""
			if nm != "":
				_taruh(nm, x.s + (i + 0.5 - ns * 0.5) * (x.w - 1.5) / ns, x.za + (j + 0.5 - nz * 0.5) * (x.d - 1.5) / nz, h, 0.0 if KotaDekat.acak(x.n + i, 176) < 0.5 else PI)


## Isi atap: tandon, menara antena, dan sesekali papan besar menghadap jalan.
func _atap_cyber(x: KotaDekat.Gd, no: int, gk: float) -> void:
	var h := x.naik + x.t
	var ada := false
	for no2: int in kota._petak.get(Vector2i(int(floor(x.s / 32.0)), int(floor(x.za / 32.0))), []):
		var y := kota.gedung[no2]
		if no2 != no and y.naik + y.t > h + 0.8 and absf(y.s - x.s) < (y.w + x.w) * 0.5 - 0.5 and absf(y.za - x.za) < (y.d + x.d) * 0.5 - 0.5:
			ada = true
	if ada:                                                  # ada menara di atasnya
		return
	var r := func(k: int) -> float: return KotaDekat.acak(x.n + 31, k)
	if r.call(121) < 0.55 * gk:
		_taruh("cy_antena", x.s + (r.call(122) - 0.5) * (x.w - 5.0), x.za + (r.call(123) - 0.5) * (x.d - 5.0), h, r.call(124) * TAU)
	if r.call(125) < 0.65 * gk:
		_taruh("cy_tandon", x.s + (r.call(126) - 0.5) * (x.w - 6.0), x.za + (r.call(127) - 0.5) * (x.d - 5.0), h, PI * 0.5 * floorf(r.call(128) * 4.0))
	if h > 18.0 and h < 90.0 and r.call(129) < 0.30 * gk:
		var nm: String = ["cy_a_perigee", "cy_a_tenaga", "cy_a_ngengat"][int(r.call(130) * 3.0)]
		var q := int(r.call(131) * 4.0)
		var lb := x.w if q < 2 else x.d
		if lb > (8.0 if nm == "cy_a_ngengat" else 13.5):
			var j := (x.d if q < 2 else x.w) * 0.5 - 0.5
			var o: Vector2 = Vector2(x.s, x.za) + SISI[q][1] * j
			_taruh(nm, o.x, o.y, h, SISI[q][2])


func _kolisi_dinding(x: KotaDekat.Gd, q: int, u: float, z: float, h: Vector2, t: float) -> void:
	var p: Vector2 = Vector2(x.s, x.za) + SISI[q][0] * u + SISI[q][1] * ((x.d if q < 2 else x.w) * 0.5 + z)
	var a := h if q < 2 else Vector2(h.y, h.x)
	_kol.append_array([fposmod(p.x, Stasiun.KEL), p.y, a.x, a.y, t])


## Perabot versi kota di kawasan diganti: tiang lampu, kanopi, kios; yang menempel di dinding gaya baru (penyejuk, tangga darurat, papan kain) dilepas.
func _perabot_lama() -> void:
	for nm in ["i414", "p_r22awning", "p_r22blade", "p_r22ac", "p_r22fireA", "p_r22fireB", "p_r22fireT", "p_r22ladder", "p_planter", "p_kioskA", "p_kioskB", "p_o36fboxA", "p_o36fboxB", "p_g34para", "p_g34fan", "p_g34slat", "p_g34rod"]:
		if not peta._set.has(nm):
			continue
		var d: Dictionary = peta._set[nm]
		var data := PackedFloat32Array()
		var sel := {}
		for id in d["sel"]:
			var r: Vector2i = d["sel"][id]
			var ptg: PackedFloat32Array = d["data"].slice(r.x * 16, (r.x + r.y) * 16)
			if minf(_jarak_pusat(0, id), _jarak_pusat(1, id)) < 420.0:
				var isi := PackedFloat32Array()
				for i in range(0, ptg.size(), 16):
					if not _ganti(nm, ptg.slice(i, i + 16)):
						isi.append_array(ptg.slice(i, i + 16))
				ptg = isi
			if ptg.size() > 0:
				sel[id] = Vector2i(data.size() / 16, ptg.size() / 16)
				data.append_array(ptg)
		d["data"] = data
		d["sel"] = sel


func _jarak_pusat(j: int, id: int) -> float:
	return Vector2(Stasiun.bungkus((id / 40 + 0.5) * Stasiun.ART - PUSAT[j].x), (id % 40 - 0.5) * 250.0 - PUSAT[j].y).length()


## Bangunan yang memiliki benda tempel di (s, za): kotaknya paling dekat.
func _pemilik(s: float, za: float, h: float) -> KotaDekat.Gd:
	var hasil: KotaDekat.Gd = null
	var dekat := 2.2
	for a in range(-1, 2):
		for b in range(-1, 2):
			for j: int in kota._petak.get(Vector2i(int(floor((s + a * 2.0) / 32.0)), int(floor((za + b * 2.0) / 32.0))), []):
				var x := kota.gedung[j]
				if h > x.naik + x.t + 2.0 or h < x.naik - 1.0:
					continue
				var q := maxf(absf(s - x.s) - x.w * 0.5, absf(za - x.za) - x.d * 0.5)
				if q < dekat:
					dekat = q
					hasil = x
	return hasil


func _ganti(nm: String, d: PackedFloat32Array) -> bool:
	var o := Vector3(d[3], d[7], d[11])
	var k := Stasiun.koord(o)
	var s := Stasiun.bungkus(k.x)
	var kd := kadar(0, s, k.y)
	if kd <= 0.0:
		return _ganti_modern(nm, d, s, k)
	var u := fposmod(sin(floorf(s) * 12.9898 + floorf(k.y) * 78.233) * 43758.5453, 1.0)
	if nm == "i414":
		if u >= kd:
			return false
		_salin("cy_lampu", s, k.y, d)
		return true
	if nm in ["p_kioskA", "p_kioskB"]:
		if u >= kd:
			return false
		_salin("cy_lapak", s, k.y, d)
		cahaya.append([s, k.y, 2.0, 0.0, 0.0, 1.0, 0.36, 0.12, 6.0])
		return true
	if nm == "p_planter":
		return u < kd
	var x := _pemilik(s, k.y, k.z)
	if x == null:
		return false
	if nm == "p_r22awning" and (x.kw == 1 or u < kd * 0.7):
		_salin("cy_kanopi", s, k.y, d)
		cahaya.append([s, k.y, 3.0, 0.0, 0.0, 1.0, 0.20, 0.45, 2.4])
		return true
	return x.kw == 1


func _ganti_modern(nm: String, d: PackedFloat32Array, s: float, k: Vector3) -> bool:
	var kd := kadar(1, s, k.y)
	if kd <= 0.0:
		return false
	var u := fposmod(sin(floorf(s) * 12.9898 + floorf(k.y) * 78.233) * 43758.5453, 1.0)
	if nm in ["i414", "p_kioskA", "p_kioskB"]:
		if u >= kd:
			return false
		_salin("md_lampu" if nm == "i414" else "md_kios", s, k.y, d)
		if nm != "i414":
			cahaya.append([s, k.y, 2.0, 0.0, 0.0, 1.0, 0.76, 0.48, 5.0])
		return true
	var x := _pemilik(s, k.y, k.z)
	if x == null or nm == "p_planter":
		return false
	if nm == "p_r22awning" and (x.kw == 2 or u < kd * 0.7):
		_salin("md_kanopi", s, k.y, d)
		cahaya.append([s, k.y, 3.0, 0.0, 0.0, 1.0, 0.80, 0.56, 2.0])
		return true
	return x.kw == 2


func _salin(nm: String, s: float, za: float, d: PackedFloat32Array) -> void:
	var id := Peta.id_sel(s, za)
	if not _isi.has(nm):
		_isi[nm] = {}
	if not _isi[nm].has(id):
		_isi[nm][id] = PackedFloat32Array()
	_isi[nm][id].append_array(d)


func _daftarkan() -> void:
	for nm in _isi:
		var data := PackedFloat32Array()
		var sel := {}
		for id in _isi[nm]:
			sel[id] = Vector2i(data.size() / 16, _isi[nm][id].size() / 16)
			data.append_array(_isi[nm][id])
		peta._set[nm] = {"mesh": null, "data": data, "sel": sel, "jarak": (BENDA_CY if BENDA_CY.has(nm) else BENDA_MD if BENDA_MD.has(nm) else Plaza.BENDA)[nm][1], "lebar": 16, "tri": 0}
	peta.tambah_kolisi(_kol)
	_isi.clear()


# ---------- yang bergerak: uap, hologram, drone ----------
const JALAN_S := [-186.0, -113.5, -57.0]                      # as jalan dalam kawasan cyberpunk (peta)
const JALAN_ZA := [319.5, 376.0, 439.0]


func _uap() -> void:
	var tt: Array[Transform3D] = []
	for i in range(26):
		var a := KotaDekat.acak(i, 141)
		var b := KotaDekat.acak(i, 142)
		var c := KotaDekat.acak(i, 143)
		var p := Vector2(JALAN_S[int(a * 3.0)] + (c - 0.5) * 5.0, 262.0 + b * 228.0) if i % 2 == 0 else Vector2(-226.0 + b * 210.0, JALAN_ZA[int(a * 3.0)] + (c - 0.5) * 5.0)
		if KotaDekat.acak(i, 144) < kadar(0, p.x, p.y) and _atap(p.x, p.y, -1) < 0.0:
			tt.append(Stasiun.di(p.x, p.y, 0.05))
	var q := ArrayMesh.new()
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-1, 0, 0), Vector3(1, 0, 0), Vector3(1, 4, 0), Vector3(-1, 4, 0)])
	ar[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	ar[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/uap.gdshader")
	Awan.bawah_awan(m)
	m.set_shader_parameter("derau", peta.derau)
	for t in tt:
		var n := MeshInstance3D.new()
		n.mesh = q
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.custom_aabb = AABB(Vector3(-2.5, 0, -2.5), Vector3(5, 4.5, 5))
		n.visibility_range_end = 75.0
		add_child(n)
		n.global_transform = t


## Ngengat cahaya 14 m di atas persimpangan tengah, di antara gedung (bukan di atas atap), dengan berkas proyektor dari aspal: tepi sayapnya sama dengan papan LUNA MOTH.
func _ngengat() -> void:
	var tepi := [[Vector2(0.05, 0.10), Vector2(0.35, 0.62), Vector2(0.95, 0.86), Vector2(1.20, 0.72), Vector2(0.98, 0.28), Vector2(0.55, 0.02), Vector2(0.05, 0.0)],
		[Vector2(0.05, -0.02), Vector2(0.60, -0.06), Vector2(0.80, -0.32), Vector2(0.62, -0.62), Vector2(0.70, -1.05), Vector2(0.58, -1.28), Vector2(0.48, -0.95), Vector2(0.30, -0.52), Vector2(0.05, -0.22)]]
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var ix := PackedInt32Array()
	for sisi: float in [-1.0, 1.0]:
		for w in range(2):
			var k := Curve2D.new()
			var P: Array = tepi[w]
			for i in range(P.size()):
				var g: Vector2 = (P[mini(i + 1, P.size() - 1)] - P[maxi(i - 1, 0)]) * 0.16
				k.add_point(P[i], -g, g)
			var o := v.size()
			for a in range(33):
				var e := k.sample_baked(k.get_baked_length() * a / 32.0, true)
				for r in range(9):
					var c: Vector2 = Vector2(0.05, 0.02).lerp(e, r / 8.0) * 5.0
					v.append(Vector3(sisi * c.x, c.y, 0.0))
					uv.append(Vector2(r / 8.0, a / 32.0))
					uv2.append(Vector2(sisi, w))
			for a in range(32):
				for r in range(8):
					var q := o + a * 9 + r
					ix.append_array([q, q + 1, q + 9, q + 1, q + 10, q + 9])
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV] = uv; ar[Mesh.ARRAY_TEX_UV2] = uv2; ar[Mesh.ARRAY_INDEX] = ix
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	var n := MeshInstance3D.new()
	n.mesh = am
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/holo_ngengat.gdshader")
	Awan.bawah_awan(m)
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visibility_range_end = 900.0
	n.custom_aabb = AABB(Vector3(-9, -9, -7), Vector3(18, 16, 14))
	add_child(n)
	var t := Stasiun.di(JALAN_S[1], JALAN_ZA[1], 19.0, PI * 0.25)
	n.global_transform = Transform3D(t.basis * Basis(Vector3.RIGHT, -0.9), t.origin)


## Wahana pengantar berputar mengitari blok di atas jalan, 20 sampai 34 m; hanya digerakkan bila pemain dekat. Tiap kawasan punya bentuknya sendiri.
const JALAN_MD_S := [307.5, 367.0, 424.0]                     # as jalan dalam kawasan modern future
const JALAN_MD_ZA := [305.5, 367.5, 433.5]


func _drone() -> void:
	for kw in range(2):
		var g: Node = load(F + ["KawasanCyber.glb", "KawasanModern.glb"][kw]).instantiate()
		var bh := PerabotKota.bahan(peta.derau, 0.0)
		bh.set_shader_parameter("nyala_siang", 1.6 if kw == 0 else 0.8)
		bh.set_shader_parameter("aus_cat", 1.0 - kw)
		var mesh: Array[ArrayMesh] = []
		for l in range(2):
			mesh.append(PerabotKota.mesh_custom((g.find_child("SM_%s_drone_LOD%d" % [["cy", "md"][kw], l], true, false) as MeshInstance3D).mesh))
		g.free()
		for i in range([9, 7][kw]):
			var n := Node3D.new()
			for l in range(2):
				var x := MeshInstance3D.new()
				x.mesh = mesh[l]
				x.material_override = bh
				x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				x.visibility_range_begin = 28.0 * l
				x.visibility_range_end = 28.0 if l == 0 else 260.0
				n.add_child(x)
			add_child(n)
			drone.append([n, i % 2, (i / 2) % 2, 20.0 + 14.0 * KotaDekat.acak(i + kw * 50, 151), KotaDekat.acak(i + kw * 50, 152) * 300.0, 7.0 + 4.0 * KotaDekat.acak(i + kw * 50, 153), 1.0 if i % 3 else -1.0, kw])


## Kawanan cahaya di atas persimpangan modern future: 120 titik lampu yang beriring seperti kawanan kunang-kunang, malam saja. Semua geraknya di shader.
func _kawanan() -> void:
	var v := PackedVector3Array([Vector3(-1, -1, 0), Vector3(1, -1, 0), Vector3(-1, 1, 0), Vector3(1, 1, 0)])
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v
	ar[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 1, 3, 2])
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = am
	mm.instance_count = 120
	for i in range(120):
		mm.set_instance_transform(i, Transform3D())
		mm.set_instance_custom_data(i, Color(KotaDekat.acak(i, 181), KotaDekat.acak(i, 182), KotaDekat.acak(i, 183), KotaDekat.acak(i, 184)))
	mm.custom_aabb = AABB(Vector3(-16, -8, -16), Vector3(32, 16, 32))
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/kawanan.gdshader")
	Awan.bawah_awan(m)
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visibility_range_end = 700.0
	add_child(n)
	n.global_transform = Stasiun.di(JALAN_MD_S[1], JALAN_MD_ZA[1], 21.0)


func _process(_dt: float) -> void:
	var k := get_viewport().get_camera_3d()
	if k == null or drone.is_empty():
		return
	var q := Stasiun.koord(k.global_position)
	var dekat := [false, false]
	for j in range(2):
		dekat[j] = k.global_position.length_squared() > 0.0 and absf(Stasiun.bungkus(q.x - PUSAT[j].x)) < 420.0 and absf(q.y - PUSAT[j].y) < 420.0
	var w := Time.get_ticks_msec() * 0.001
	for d in drone:
		var n: Node3D = d[0]
		n.visible = dekat[d[7]]
		if not dekat[d[7]]:
			continue
		var js: Array = JALAN_S if d[7] == 0 else JALAN_MD_S
		var jz: Array = JALAN_ZA if d[7] == 0 else JALAN_MD_ZA
		var s0: float = js[d[1]]
		var s1: float = js[d[1] + 1]
		var z0: float = jz[d[2]]
		var z1: float = jz[d[2] + 1]
		var kl := 2.0 * (s1 - s0 + z1 - z0)
		var f := func(u: float) -> Vector2:
			u = fposmod(u, kl)
			if u < s1 - s0:
				return Vector2(s0 + u, z0)
			u -= s1 - s0
			if u < z1 - z0:
				return Vector2(s1, z0 + u)
			u -= z1 - z0
			return Vector2(s1 - u, z1) if u < s1 - s0 else Vector2(s0, z1 - (u - (s1 - s0)))
		var u: float = d[4] + w * d[5] * d[6]
		var a: Vector2 = (f.call(u - 2.0) + f.call(u) + f.call(u + 2.0)) / 3.0
		var b: Vector2 = (f.call(u + 1.0 * d[6]) + f.call(u + 3.0 * d[6]) + f.call(u + 5.0 * d[6])) / 3.0
		n.global_transform = Stasiun.di(a.x, a.y, d[3] + 0.4 * sin(w * 1.3 + d[4]), atan2(b.x - a.x, b.y - a.y)) * Transform3D(Basis(Vector3.RIGHT, 0.12), Vector3.ZERO)
