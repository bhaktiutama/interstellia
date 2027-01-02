class_name Peta
extends Node3D
## Seluruh peta stasiun, dibaca dari data/peta.bin (hasil ekspor versi web, lihat game/ekspor/README.md).
## Lapis jauh: satu MultiMesh per jenis untuk seluruh stasiun. Lapis dekat: potongan per sel (241,66 m x 250 m) yang dibuat
## saat pemain mendekat: perabot kota, bayangan bangunan, dan kotak tabrakan.

const BERKAS := "res://data/peta.bin"
const TANAH_S := 28              # potongan tanah keliling (56 kolom peta tinggi, 224,4 m)
const JENIS_PETAK := ["tanah", "tanah_kota", "tanah_jalan"]
const PETAK_TANAH := "res://data/petak_tanah.bin"
const TANAH_Z := 40              # potongan tanah searah sumbu (50 baris, 200 m)
const JANGKAU := 720.0           # perabot di sel lebih jauh dari ini tidak dibuat
const JANGKAU_BAYANG := 230.0
const SEL_KOL := 64.0
const LAPIS := 1

var h := {}                      # header
var _f: FileAccess
var _dasar := 0
var isian := IsianKota.new()
var rumah_pemain := RumahPemain.new()
var _set := {}                   # nama -> {mesh, data, sel, jarak, lebar}
var _mat := {}
var denah_baseball: Texture2D       # gambar lapangan baseball, juga dibaca rumput
var halaman_cpu: Image                    # masker halaman (data/halaman.bin): r beton, g aspal parkir
var jalur_cpu: Image                      # jarak ke jalur kerikil taman (data/jalur.bin)
var lahan_cpu: Image              # peta warna lahan, untuk jenis permukaan jalan kendaraan
var _pijak: PackedByteArray      # tinggi pijakan (half float), dek jembatan = 0
var _sel_aktif := {}             # id sel -> Node3D
var _kol := {}                   # sel 64 m -> PackedInt32Array indeks kolisi
var _kol_data: PackedFloat32Array
var _kol_aktif := {}
var _kol_buang := {}              # indeks kolisi mobil yang sudah pergi dari tempat asalnya
var _antre: Array = []
var perabot := PerabotKota.new()
var _sel_rinci := {}              # id sel yang perabotnya sudah terdaftar di perabot_kota.gd
var bahan_lubang: ShaderMaterial                         # dinding lubang Skyway; dek_skyway.gd membuka jendelanya
var kota: KotaDekat               # muka gedung rinci di pusat New York
var kawasan: Kawasan              # kawasan cyberpunk dan modern future di New York
var rumah: RumahDekat             # rumah dan garasi rinci di seluruh stasiun
var gudang: GudangDekat           # kompleks utilitas dan spaceport rinci
var mahkota: Mahkota
var monumen := Monumen.new()      # masjid, gereja, dan balai distrik
var tek_tinggi: ImageTexture
var gambar_ladang: Image                                 # petak ladang versi web (B = jenis, G = fase, R = arah)
var derau: ImageTexture


func muat() -> void:
	_f = FileAccess.open(BERKAS, FileAccess.READ)
	assert(_f != null, "data/peta.bin tidak ada")
	_f.get_buffer(4)
	var n := _f.get_32()
	h = JSON.parse_string(_f.get_buffer(n).get_string_from_utf8())
	_dasar = _f.get_position()
	_buat_bahan()
	_buat_tanah()
	_buat_set()
	monumen.kumpulkan_lapak(blok("kolisi").to_float32_array())
	_buat_dasar()
	monumen.daftarkan_lapak(self)
	if isian.muat():
		isian.gabung(self)
		MobilRumah.gabung(self)
	perabot.muat(derau, self)
	_siapkan_kolisi()
	_buat_kaca()
	kota = KotaDekat.new()
	kota.name = "KotaDekat"
	add_child(kota)
	kota.pasang(self)
	kawasan = Kawasan.new()
	kawasan.name = "Kawasan"
	add_child(kawasan)
	kawasan.pasang(self)
	var penutup := Penutup.new()
	penutup.name = "Penutup"
	add_child(penutup)
	penutup.pasang(kota)
	rumah = RumahDekat.new()
	rumah.name = "RumahDekat"
	add_child(rumah)
	rumah.pasang(self)
	gudang = GudangDekat.new()
	gudang.name = "GudangDekat"
	add_child(gudang)
	gudang.pasang(self)
	monumen.name = "Monumen"
	add_child(monumen)
	monumen.pasang(self)
	mahkota = Mahkota.new()
	mahkota.name = "Mahkota"
	add_child(mahkota)
	mahkota.pasang(self)


func blok(nama: String) -> PackedByteArray:
	var b: Dictionary = h["blok"][nama]
	_f.seek(_dasar + int(b["o"]))
	return _f.get_buffer(int(b["z"])).decompress(int(b["n"]), FileAccess.COMPRESSION_DEFLATE)


func _shader(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % n)
	return m


const PAPAN := "res://assets/kota/papan_peta/"               # papan bertulisan versi Inggris (papan_peta.py), menggantikan gambar bernama sama dari web


func _gambar(nama: String, mip := false) -> Texture2D:
	if nama.begins_with("tex") and ResourceLoader.exists(PAPAN + nama + ".png"):
		return load(PAPAN + nama + ".png")
	var im := Image.new()
	im.load_png_from_buffer(blok(nama))
	if nama == "lahan":
		lahan_cpu = im.duplicate()
	if mip:
		im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


func _buat_bahan() -> void:
	for n in ["padat", "kaca", "gedung", "gedung_biasa"]:
		_mat[n] = _shader(n)
	_mat["gedung_bayang"] = _shader("gedung")
	_mat["gedung_bayang"].set_shader_parameter("susut", 0.42)
	_mat["kaca"].render_priority = 1


func _v3(b: PackedByteArray) -> PackedVector3Array:
	return b.to_vector3_array()


func _mesh(n: String, mat: Material) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = Peralihan.geser_dasar(n, _v3(blok(n + ".v")))
	a[Mesh.ARRAY_NORMAL] = _v3(blok(n + ".n"))
	a[Mesh.ARRAY_COLOR] = blok(n + ".w").to_color_array()
	a[Mesh.ARRAY_TEX_UV] = blok(n + ".u").to_vector2_array()
	a[Mesh.ARRAY_INDEX] = blok(n + ".i").to_int32_array()
	var m := ArrayMesh.new()
	# warna disimpan 8 bit per kanal: cukup untuk cat, kekasaran dan logam ada di UV
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.surface_set_material(0, mat)
	return m


# ---------- tanah ----------
func _kisi(nx: int, nz: int) -> ArrayMesh:
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var nr := PackedVector3Array()
	var ix := PackedInt32Array()
	for j in range(nz + 1):
		for i in range(nx + 1):
			v.append(Vector3.ZERO)
			nr.append(Vector3.UP)
			uv.append(Vector2(float(i) / nx, float(j) / nz))
	for j in range(nz):
		for i in range(nx):
			var a := j * (nx + 1) + i
			ix.append_array([a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1])
	# rok 3 m di keempat tepi menutup celah antara potongan dengan tingkat detail berbeda
	var tepi := []
	for i in range(nx):
		tepi.append([i, i + 1])
		tepi.append([nz * (nx + 1) + i + 1, nz * (nx + 1) + i])
	for j in range(nz):
		tepi.append([(j + 1) * (nx + 1), j * (nx + 1)])
		tepi.append([j * (nx + 1) + nx, (j + 1) * (nx + 1) + nx])
	for t in tepi:
		var k := v.size()
		for q in [t[0], t[1], t[0], t[1]]:
			v.append(Vector3(0, 3.0 if v.size() - k > 1 else 0.0, 0))
			uv.append(uv[q])
			nr.append(Vector3.UP)
		ix.append_array([k, k + 2, k + 1, k + 1, k + 2, k + 3])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = nr
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


func _derau() -> ImageTexture:
	var im := Image.create_empty(512, 512, false, Image.FORMAT_RGB8)
	var ims := []
	for k in range(3):
		var fn := FastNoiseLite.new()
		fn.seed = 11 + k
		fn.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		fn.frequency = [0.012, 0.03, 0.09][k]
		fn.fractal_octaves = [5, 5, 3][k]
		ims.append(fn.get_seamless_image(512, 512, false, false, 0.15, true))
	var d := PackedByteArray()
	d.resize(512 * 512 * 3)
	var a: PackedByteArray = ims[0].get_data()
	var b: PackedByteArray = ims[1].get_data()
	var c: PackedByteArray = ims[2].get_data()
	for i in range(512 * 512):
		d[i * 3] = a[i]
		d[i * 3 + 1] = b[i]
		d[i * 3 + 2] = c[i]
	im = Image.create_from_data(512, 512, false, Image.FORMAT_RGB8, d)
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


func _buat_tanah() -> void:
	var raw := blok("tinggi")
	_pijak = blok("pijak")
	tek_tinggi = ImageTexture.create_from_image(Image.create_from_data(1568, 2001, false, Image.FORMAT_RH, raw))
	var m := _shader("tanah")
	m.set_shader_parameter("tinggi", tek_tinggi)
	var lahan := _gambar("lahan", true)
	RenderingServer.global_shader_parameter_set("st_lahan", lahan)
	m.set_shader_parameter("lahan", lahan)
	var jalan := _gambar("jalan")
	var ladang := _gambar("ladang")
	gambar_ladang = ladang.get_image()
	m.set_shader_parameter("jalan", jalan)
	m.set_shader_parameter("teduh", load("res://assets/kota/T_Teduh.webp"))
	m.set_shader_parameter("ladang", ladang)
	RenderingServer.global_shader_parameter_set("st_tinggi", tek_tinggi)
	RenderingServer.global_shader_parameter_set("st_ladang", ladang)
	RenderingServer.global_shader_parameter_set("st_jalan", jalan)
	halaman_cpu = Image.create_from_data(6284, 2224, false, Image.FORMAT_RG8, FileAccess.get_file_as_bytes("res://data/halaman.bin").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP))
	var hm := halaman_cpu.duplicate()
	hm.generate_mipmaps()
	RenderingServer.global_shader_parameter_set("st_halaman", ImageTexture.create_from_image(hm))
	jalur_cpu = Image.create_from_data(3142, 1650, false, Image.FORMAT_R8, FileAccess.get_file_as_bytes("res://data/jalur.bin").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP))
	RenderingServer.global_shader_parameter_set("st_jalur", ImageTexture.create_from_image(jalur_cpu))
	derau = _derau()
	_mat["padat"].set_shader_parameter("derau", derau)
	_mat["padat"].set_shader_parameter("kota_dasar", load("res://assets/kota/T_Kota_Dasar.webp"))
	_mat["padat"].set_shader_parameter("kota_rinci", load("res://assets/kota/T_Kota_Rinci.webp"))
	for q in ["gedung", "gedung_biasa", "gedung_bayang"]:
		KotaDekat.isi_bahan(_mat[q], derau)
	m.set_shader_parameter("derau", derau)
	m.set_shader_parameter("jalan_dasar", load("res://assets/distrik_cooper/T_Jalan_Dasar.webp"))
	m.set_shader_parameter("jalan_rinci", load("res://assets/distrik_cooper/T_Jalan_Rinci.webp"))
	_mat["tanah"] = m
	for n in ["tanah_kota", "tanah_jalan"]:
		_mat[n] = m.duplicate()
		_mat[n].shader = load("res://shaders/%s.gdshader" % n)
	var petak_baca := FileAccess.get_file_as_bytes(PETAK_TANAH) if FileAccess.file_exists(PETAK_TANAH) else hitung_petak()
	var datar := _kisi(28, 1)
	var halus := _kisi(56, 50)
	var kasar := _kisi(28, 10)
	var f := raw
	var induk := Node3D.new()
	induk.name = "Tanah"
	add_child(induk)
	for iz in range(TANAH_Z):
		for i in range(TANAH_S):
			var maks := 0.0
			for z in range(iz * 50, iz * 50 + 51, 5):
				for x in range(i * 56, i * 56 + 57, 4):
					maks = maxf(maks, absf(f.decode_half((z * 1568 + (x % 1568)) * 2)))
			var s0 := i * Stasiun.KEL / TANAH_S
			var za0 := iz * 200.0
			var ps := Vector4(s0, za0, Stasiun.KEL / TANAH_S, 200.0)
			var kotak := AABB(Stasiun.pos(s0, za0), Vector3.ZERO)
			for q in [0.0, 0.5, 1.0]:
				for e in [-6.0, 22.0]:
					kotak = kotak.expand(Stasiun.pos(s0 + ps.z * q, za0, e))
					kotak = kotak.expand(Stasiun.pos(s0 + ps.z * q, za0 + 200.0, e))
			var mp: Material = _mat[JENIS_PETAK[petak_baca[iz * TANAH_S + i]]]
			if maks < 0.01:
				_tanah(induk, datar, mp, ps, kotak, 0.0, 0.0)
			else:
				_tanah(induk, halus, mp, ps, kotak, 0.0, 700.0)
				_tanah(induk, kasar, mp, ps, kotak, 700.0, 0.0)


## Program permukaan yang cukup untuk petak ini. Petak yang memuat air, ladang, hutan, atau cincin struktur memakai yang lengkap.
## Hasilnya disimpan di data/petak_tanah.bin (tests/peralihan_panggang.tscn) dan dicocokkan lagi oleh tests/uji_kota.gd.
func hitung_petak() -> PackedByteArray:
	var f := blok("tinggi")
	var h := PackedByteArray()
	for iz in range(TANAH_Z):
		for i in range(TANAH_S):
			h.append(JENIS_PETAK.find(_jenis_petak(lahan_cpu, i * Stasiun.KEL / TANAH_S, iz * 200.0, f, i, iz)))
	return h


func _jenis_petak(lh: Image, s0: float, za0: float, f: PackedByteArray, i: int, iz: int) -> String:
	if za0 + 200.0 > 3200.0 or absf(za0 + 100.0 - roundf((za0 + 100.0) / 1000.0) * 1000.0) < 112.0 and za0 > 500.0:
		return "tanah"
	var w := lh.get_width()
	var h := lh.get_height()
	for y in range(int((1.0 - (za0 + 206.0) / 8000.0) * h), int(ceilf((1.0 - (za0 - 6.0) / 8000.0) * h)) + 1):
		for x in range(int((s0 - 6.0) / Stasiun.KEL * w), int(ceilf((s0 + Stasiun.KEL / TANAH_S + 6.0) / Stasiun.KEL * w)) + 1):
			var c := lh.get_pixel(posmod(x, w), clampi(y, 0, h - 1)).srgb_to_linear()
			if c.b > c.r * 1.38 and c.b > c.g * 1.05:             # lebih longgar daripada air_awal(): ragu berarti yang lengkap
				return "tanah"
	for z in range(iz * 50, iz * 50 + 51):
		for x in range(i * 56 - 1, i * 56 + 58):
			if f.decode_half((z * 1568 + posmod(x, 1568)) * 2) < -2.5:
				return "tanah"
	for a in [0.0, 0.5, 1.0]:
		for b in [0.0, 0.5, 1.0]:
			if Kawasan.dekat(Stasiun.pos(s0 + a * Stasiun.KEL / TANAH_S, za0 + b * 200.0)):
				return "tanah_kota"
	return "tanah_jalan"


func _tanah(induk: Node3D, mesh: Mesh, m: Material, ps: Vector4, kotak: AABB, dari: float, sampai: float) -> void:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.custom_aabb = kotak
	n.set_instance_shader_parameter("petak", ps)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visibility_range_begin = dari
	n.visibility_range_end = sampai
	induk.add_child(n)


## Tinggi pijakan di (s, za), bilinear dari peta 4 m; dek jembatan = 0.
func tinggi(s: float, za: float) -> float:
	var x := fposmod(s, Stasiun.KEL) / Stasiun.KEL * 1568.0
	var y := clampf(za / 4.0, 0.0, 1999.999)
	var i := int(x)
	var j := int(y)
	var u := x - i
	var v := y - j
	var i2 := (i + 1) % 1568
	i = i % 1568
	var a := _pijak.decode_half((j * 1568 + i) * 2)
	var b := _pijak.decode_half((j * 1568 + i2) * 2)
	var c := _pijak.decode_half(((j + 1) * 1568 + i) * 2)
	var d := _pijak.decode_half(((j + 1) * 1568 + i2) * 2)
	return lerpf(lerpf(a, b, u), lerpf(c, d, u), v) + KotaDekat.naik(s, za)


## Jenis permukaan di (s, za) dari warna peta lahan, aturan sama dengan surfaceAt() versi web: keras, tanah, rumput, atau air.
const DANAU := [[900.0, 2950.0, 90.0, 60.0], [1800.0, 4300.0, 180.0, 110.0], [4100.0, 5600.0, 220.0, 140.0]]


static func sungai(s: float) -> float:
	var t := TAU * s / Stasiun.KEL
	return 2500.0 + 110.0 * sin(3.0 * t + 0.7) + 55.0 * sin(7.0 * t + 2.1)


## Air di titik itu: (tinggi permukaan, kedalaman); kedalaman 0 bila kering atau di atas jembatan (copper3.md 2.6).
func air(s: float, za: float) -> Vector2:
	if za > 2300.0 and za < 2700.0:
		var sl := (sungai(s + 1.0) - sungai(s - 1.0)) * 0.5
		var dd := absf(za - sungai(s)) / sqrt(1.0 + sl * sl)
		if dd < 20.0 and tinggi(s, za) < -1.2:
			return Vector2(tinggi(s, za), minf(2.5, (20.0 - dd) * 0.35))
	for d in DANAU:
		var q := Vector2(Stasiun.bungkus(s - d[0]) / d[2], (za - d[1]) / d[3]).length()
		if q < 1.0:
			return Vector2(0.0, minf(3.0, (1.0 - q) * minf(d[2], d[3]) * 0.15))
	return Vector2.ZERO


## Cakupan beton atau aspal halaman (pelataran toko, teras, parkiran) di titik itu, 0..1.
func halaman(s: float, za: float) -> float:
	if za <= 261.0 or za >= 2485.0:
		return 0.0
	var q := halaman_cpu.get_pixel(mini(int(fposmod(s, Stasiun.KEL)), 6283), int(za - 261.0))
	return maxf(q.r, q.g)


## Jarak ke tepi jalur kerikil taman (m), negatif di dalam jalur. Sama dengan jalur_d() di halaman.gdshaderinc.
func jalur(s: float, za: float) -> float:
	if za < 1.0 or za > 3298.0:
		return 6.0
	return (jalur_cpu.get_pixel(mini(int(fposmod(s, Stasiun.KEL) * 0.5), 3141), int(za * 0.5)).r - 0.5) * 12.0


## Trotoar kota 5 m di kedua sisi jalan arteri: jarak dari tepi jalan, -1 = bukan trotoar. Sama dengan trotoar_d() di halaman.gdshaderinc.
static func trotoar(s: float, za: float) -> float:
	if za < 225.0 or za > 2517.0 or absf(Stasiun.bungkus(s)) > Stasiun.KEL * 0.5 - 30.0:
		return -1.0
	var art := Stasiun.KEL / 26.0
	var ks := floorf(s / art + 0.5)
	var ds := absf(s - ks * art)
	var km := fposmod(ks, 26.0)
	var jl := 20.0 if km < 0.5 or km > 25.5 else 12.0
	var kz := floorf(za / 250.0 + 0.5)
	var dz := absf(za - kz * 250.0)
	var cincin := kz == 4.0 or kz == 8.0
	var ar := kz >= 1.0 and kz <= 10.0 and not cincin
	if ds < jl or (ar and dz < 12.0) or (cincin and dz < 8.5):
		return -1.0
	var d := minf(ds - jl if ds - jl < 5.0 else 1e3, dz - 12.0 if ar and dz - 12.0 < 5.0 else 1e3)
	return d if d < 5.0 else -1.0


## Tempat yang tidak boleh ditumbuhi atau diisi: halaman beton dan aspal, trotoar, jalur taman.
func terlarang(s: float, za: float) -> bool:
	return halaman(s, za) > 0.35 or trotoar(s, za) >= 0.0 or jalur(s, za) < 0.4


func jenis_tanah(s: float, za: float) -> String:
	if halaman(s, za) > 0.5 or trotoar(s, za) >= 0.0:
		return "keras"
	if jalur(s, za) < 0.0:
		return "tanah"
	var x := clampi(int(fposmod(s, Stasiun.KEL) / Stasiun.KEL * lahan_cpu.get_width()), 0, lahan_cpu.get_width() - 1)
	var y := clampi(int((1.0 - za / Stasiun.L) * lahan_cpu.get_height()), 0, lahan_cpu.get_height() - 1)
	var c := lahan_cpu.get_pixel(x, y)
	var mx := maxf(c.r, maxf(c.g, c.b))
	var sat := (mx - minf(c.r, minf(c.g, c.b))) / maxf(mx, 0.001)
	if za > 2250.0 and za < 2750.0:                       # sungai: alurnya turun 4 m; dek jembatan tetap 0
		if tinggi(s, za) < -1.2:
			return "air"
	elif c.b > c.r * 1.25 and c.b > c.g * 0.98 and sat > 0.2:
		return "air"
	return "keras" if sat < 0.15 else "tanah" if c.r > c.g and sat > 0.3 else "rumput"


# ---------- geometri tetap ----------
func _buat_dasar() -> void:
	var induk := Node3D.new()
	induk.name = "Dasar"
	add_child(induk)
	var tm := {}
	for d in h["dasar"]:
		var k: String = d["kelas"]
		var mat: Material
		if k.begins_with("t"):
			if not tm.has(k):
				var m := _shader("lapangan" if k == "t11" else "tekstur")
				if k == "t11":
					m.set_shader_parameter("derau", derau)
				m.set_shader_parameter("gambar", _gambar("tex" + k.trim_prefix("t").trim_suffix("x"), true))
				tm[k] = m
				if k == "t11":
					denah_baseball = m.get_shader_parameter("gambar")
			mat = tm[k]
		else:
			mat = _mat[k]
		var n := MeshInstance3D.new()
		n.mesh = _mesh(d["nama"], mat)
		if d["nama"] == "d_padat_0_0":
			n.mesh = _tanpa_kolam(n.mesh)
		if k == "padat":
			n.mesh = TerminalDalam.buang(monumen.buang(n.mesh))
		elif k == "kaca":
			n.mesh = TerminalDalam.buang(n.mesh, true)
		n.mesh = _tanpa_rel(_tanpa_gerak(rumah_pemain.buang(n.mesh)))
		if String(d["nama"]).ends_with("_-1"):
			n.mesh = _tanpa_dermaga(n.mesh)
		n.name = d["nama"]
		n.visible = k != "t34"                                # papan keberangkatan lama; yang hidup ada di terminal_dalam.gd
		if k == "kaca" or int(d["tri"]) < 40:
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		induk.add_child(n)


## Buang dermaga dan batangnya dari peta versi web: yang dibangun di Blender ada di pelabuhan.gd dan tidak ikut berputar, jadi salinan lamanya
## berputar menembus dermaga dan wahana yang sandar.
func _tanpa_dermaga(m: ArrayMesh) -> ArrayMesh:
	if m.get_surface_count() == 0:
		return m
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var baru := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var c := (v[ix[i]] + v[ix[i + 1]] + v[ix[i + 2]]) / 3.0
		if c.z > -4006.0 or Vector2(c.x, c.y).length() > 150.0:
			baru.append_array([ix[i], ix[i + 1], ix[i + 2]])
	if baru.size() == ix.size():
		return m
	a[Mesh.ARRAY_INDEX] = baru
	var b := ArrayMesh.new()
	if baru.size() > 0:
		b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		b.surface_set_material(0, m.surface_get_material(0))
	return b


## Buang benda yang di game bergerak sendiri: trem di halte New York, kabin lift di tanah, serta tiang dan palang perlintasan.
func _tanpa_gerak(m: ArrayMesh) -> ArrayMesh:
	if m.get_surface_count() == 0:
		return m
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var buang := PackedByteArray()
	buang.resize(v.size())
	var ada := false
	var w: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
	for i in range(v.size()):
		if v[i].x < 850.0:
			continue
		if v[i].x > 990.0 and w.size() > 0 and w[i].r + w[i].g + w[i].b < 0.01:      # bidang cahaya peron versi web (aditif, hitam di siang hari): di sini lampu sungguhan (lampu_lapak.gd)
			var kp := Stasiun.koord(v[i])
			var sp := Stasiun.bungkus(kp.x)
			if sp > 1.3 and sp < 6.3 and kp.z > 0.355 and kp.z < 0.372:
				for h in Trem.HALTE:
					if absf(kp.y - h[0]) < 8.2:
						buang[i] = 4
						ada = true
			if buang[i] > 0:
				continue
		if v[i].z > -1400.0:                                       # sisanya di za < 2.600 dekat s = 0
			continue
		var k := Stasiun.koord(v[i])
		var s := Stasiun.bungkus(k.x)
		if absf(s) < 1.45 and absf(k.y - 625.0) < 9.5 and k.z > -0.05 and k.z < 3.6:
			buang[i] = 1
		elif absf(s - 60.0) < 1.62 and absf(k.y - 4.0) < 1.62 and k.z > -0.3 and k.z < 3.3:
			buang[i] = 2
		elif absf(absf(s) - 21.7) < 1.5 and k.z < 14.5:
			for g in Trem.PALANG:
				if absf(absf(k.y - g * 250.0) - 13.5) < 1.45:
					buang[i] = 3
		ada = ada or buang[i] > 0
	if not ada:
		return m
	var baru := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var q := buang[ix[i]]
		if q == 0 or buang[ix[i + 1]] != q or buang[ix[i + 2]] != q:
			baru.append_array([ix[i], ix[i + 1], ix[i + 2]])
	if baru.size() == ix.size():
		return m
	a[Mesh.ARRAY_INDEX] = baru
	var b := ArrayMesh.new()
	if baru.size() > 0:
		b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		b.surface_set_material(0, m.surface_get_material(0))
	return b


## Buang rel, tiang, tabung, stasiun, dan kendaraan Ekspres Skyway serta Lingkar Nol-G; gantinya rel.gd.
func _tanpa_rel(m: ArrayMesh) -> ArrayMesh:
	if m.get_surface_count() == 0:
		return m
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var buang := PackedByteArray()
	buang.resize(v.size())
	var ada := false
	for i in range(v.size()):
		var q := v[i]
		if q.z > 3978.0:                                        # end cap B: rel r 985..986 dan dua stasiunnya
			var r := sqrt(q.x * q.x + q.y * q.y)
			if r > 983.5 and r < 986.6 and q.z > 3992.5 and q.z < 3999.75:
				buang[i] = 1
			else:
				var k := Stasiun.koord(q)
				for s0 in [25.0, Stasiun.KEL * 0.5 + 30.0]:
					if absf(Stasiun.bungkus(k.x - s0)) < 13.0 and k.z > -0.5 and k.z < 21.5 and k.y > 7980.5 and k.y < 7996.2:
						buang[i] = 2
		if buang[i] == 0 and q.x < -960.0:
			var k := Stasiun.koord(q)
			var x := k.x - Rel.S0
			if x > -3.2 and x < 11.3 and k.z > -0.5 and k.z < 20.0:
				if k.z > 9.4 or absf(k.y - 375.0) < 46.5 or absf(k.y - 3875.0) < 46.5 or absf(k.y - 7625.0) < 46.5 or absf(x - 7.5) < 0.95:
					buang[i] = 3
		ada = ada or buang[i] > 0
	if not ada:
		return m
	var baru := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var q := buang[ix[i]]
		if q == 0 or buang[ix[i + 1]] != q or buang[ix[i + 2]] != q:
			baru.append_array([ix[i], ix[i + 1], ix[i + 2]])
	a[Mesh.ARRAY_INDEX] = baru
	var b := ArrayMesh.new()
	if baru.size() > 0:
		b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		b.surface_set_material(0, m.surface_get_material(0))
	return b


## Buang kolam air mancur sederhana dari peta; gantinya AirMancur.glb (kota_dekat.gd).
func _tanpa_kolam(m: ArrayMesh) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var c := Stasiun.pos(KotaDekat.KOLAM.x, KotaDekat.KOLAM.y)
	var baru := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		if v[ix[i]].distance_squared_to(c) > 49.0:
			baru.append_array([ix[i], ix[i + 1], ix[i + 2]])
	a[Mesh.ARRAY_INDEX] = baru
	var b := ArrayMesh.new()
	b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	b.surface_set_material(0, m.surface_get_material(0))
	return b


func _multi(mesh: Mesh, data: PackedFloat32Array, lebar: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = lebar == 20
	mm.mesh = mesh
	mm.instance_count = data.size() / lebar
	mm.buffer = data
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	return n


func _buat_set() -> void:
	var induk := Node3D.new()
	induk.name = "Jauh"
	add_child(induk)
	var isi := {}
	for d in h["set"]:
		var nm: String = d["nama"]
		var data := blok(nm + ".b").to_float32_array()
		if d["custom"]:                                # alfa warna bangunan = benih 0..1023 / 1024 (kota_dekat.gd menambah 1 saat modul dekat tampil)
			for i in range(data.size() / 20):
				data[i * 20 + 15] = KotaDekat.benih(data[i * 20 + 3], data[i * 20 + 7], data[i * 20 + 11]) / 1024.0
			data = monumen.kumpulkan(nm, data, _jenis_distrik)
		isi[nm] = {"data": data, "lebar": 20 if d["custom"] else 16}
	Peralihan.terapkan(isi, h["distrik"])
	for d in h["set"]:
		var nm: String = d["nama"]
		var mat: Material = _mat["gedung"] if d["custom"] else (_mat["kaca"] if d["alfa"] < 1.0 else _mat["padat"])
		var data: PackedFloat32Array = isi[nm]["data"]
		var lebar: int = isi[nm]["lebar"]
		if nm == "gedung_flat":
			data = Mahkota.saring(data)
		if nm == "i585":                                  # bangku polos terminal, diganti kursi terminal_dalam.gd
			data.fill(0.0)
		var mesh := _mesh(nm, mat)
		var sel := {}
		for q in d["sel"]:
			sel[int(q[0])] = Vector2i(int(q[1]), int(q[2]))
		var jarak := float(d["jarak"])
		_set[nm] = {"mesh": mesh, "data": data, "sel": sel, "jarak": jarak, "lebar": lebar, "tri": int(d["tri"])}
		if jarak <= 0.0:
			var tri := int(d["tri"]) * data.size() / lebar
			# i58 = 15.074 tiang lampu setinggi 6 m: lewat 420 m tebalnya kurang dari sepertiga piksel dan hanya berkelip
			var k := Vector2i(13, 16) if nm == "i58" else Vector2i(8, 5) if tri > 80000 else Vector2i(6, 4) if tri > 30000 else Vector2i(1, 1)
			_set[nm]["jauh"] = Sektor.pecah(induk, nm, mesh, data, lebar, k.x, k.y, _mat["gedung_biasa"] if lebar == 20 else null, 420.0 if nm == "i58" else 0.0, 0.0, Kawasan.dekat if lebar == 20 else Callable(), _mat["gedung"] if lebar == 20 else null)


# ---------- kaca Skyway dan end cap ----------
func _buat_kaca() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tambah := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3, nr: Vector3, w: Color) -> void:
		for q in [a, b, c, b, d, c]:
			st.set_color(w)
			st.set_uv(Vector2(0.05, 1.0 if absf(nr.z) > 0.5 else 0.0))
			st.set_normal(nr)
			st.add_vertex(q)
	var sk := Stasiun.KEL * 0.5
	for i in range(32):
		for j in range(2):
			var s0 := sk - 15.0 + 15.0 * j
			tambah.call(Stasiun.pos(s0, i * 250.0), Stasiun.pos(s0 + 15.0, i * 250.0), Stasiun.pos(s0, i * 250.0 + 250.0), Stasiun.pos(s0 + 15.0, i * 250.0 + 250.0), Stasiun.atas(Stasiun.pos(sk, 0)), Color(0.02, 0.03, 0.04, 0.10))
	for z in [-4000.0, 4000.0]:
		for i in range(64):
			var a := TAU * i / 64.0
			var b := TAU * (i + 1) / 64.0
			tambah.call(Vector3(cos(a), sin(a), 0) * 1000.0 + Vector3(0, 0, z), Vector3(cos(b), sin(b), 0) * 1000.0 + Vector3(0, 0, z), Vector3(cos(a), sin(a), 0) * 45.0 + Vector3(0, 0, z), Vector3(cos(b), sin(b), 0) * 45.0 + Vector3(0, 0, z), Vector3(0, 0, -signf(z)), Color(0.11, 0.115, 0.13, 0.5))
	# dinding lubang Skyway menembus lambung 80 m: sudut dalam +-15 m, sudut luar +-44 m, dengan jendela dek yang menyala
	var sw := SurfaceTool.new()
	sw.begin(Mesh.PRIMITIVE_TRIANGLES)
	for sisi: float in [-1.0, 1.0]:
		var titik := func(f: float, za: float) -> Vector3:
			var a: float = PI + sisi * lerpf(15.0 / 1000.0, 44.0 / 1080.0, f)
			return Vector3(cos(a), sin(a), 0) * lerpf(1000.0, 1080.0, f) + Vector3(0, 0, za - 4000.0)
		for i in range(160):
			for t in [titik.call(0.0, i * 50.0), titik.call(1.0, i * 50.0), titik.call(0.0, i * 50.0 + 50.0), titik.call(1.0, i * 50.0), titik.call(1.0, i * 50.0 + 50.0), titik.call(0.0, i * 50.0 + 50.0)]:
				sw.set_normal(Vector3(-sin(PI + sisi * 0.027), cos(PI + sisi * 0.027), 0) * -sisi)
				sw.add_vertex(t)
	var dw := MeshInstance3D.new()
	dw.mesh = sw.commit()
	var bd := ShaderMaterial.new()
	bd.shader = load("res://shaders/penampang.gdshader")
	bd.set_shader_parameter("panel_n", load("res://assets/luar/T_Lambung_N.png"))
	bd.set_shader_parameter("panel_m", load("res://assets/luar/T_Lambung_M.png"))
	dw.material_override = bd
	bahan_lubang = bd
	dw.name = "DindingSkyway"
	dw.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dw)
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	n.material_override = _mat["kaca"]
	n.name = "KacaSkyway"
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)


# ---------- potongan dekat ----------
static func id_sel(s: float, za: float) -> int:
	return clampi(int(fposmod(s, Stasiun.KEL) / Stasiun.ART), 0, 25) * 40 + clampi(int(za / 250.0) + 1, 0, 39)


## Jarak datar dari titik ke kotak sel.
static func jarak_sel(id: int, s: float, za: float) -> float:
	var c := (id / 40 + 0.5) * Stasiun.ART
	var z := (id % 40 - 1 + 0.5) * 250.0
	return Vector2(maxf(absf(Stasiun.bungkus(s - c)) - Stasiun.ART * 0.5, 0.0), maxf(absf(za - z) - 125.0, 0.0)).length()


func perbarui(p: Vector3, semua := false) -> void:
	var k := Stasiun.koord(p)
	RenderingServer.global_shader_parameter_set("st_pemain", Vector2(k.x, k.y))
	kota.perbarui(p, semua)
	rumah.perbarui(p, semua)
	gudang.perbarui(p, semua)
	if k.z > 500.0:                                   # dekat sumbu: tidak ada potongan dekat
		return
	_kolisi_sekitar(k.x, k.y)
	for id in _sel_aktif.keys():
		if jarak_sel(id, k.x, k.y) > JANGKAU + 80.0:
			_sel_aktif[id].queue_free()
			_sel_aktif.erase(id)
	if _antre.is_empty():
		for i in range(26):
			for j in range(40):
				var id := i * 40 + j
				if not _sel_aktif.has(id) and jarak_sel(id, k.x, k.y) < JANGKAU:
					_antre.append(id)
		_antre.sort_custom(func(a, b): return jarak_sel(a, k.x, k.y) < jarak_sel(b, k.x, k.y))
	var kerja := _antre.size() if semua else 1
	while kerja > 0 and not _antre.is_empty():
		kerja -= 1
		_buat_sel(_antre.pop_front())
	_rinci_sekitar(k.x, k.y, semua)


## Data instans satu sel; yang berdiri di trotoar tinggi ikut naik.
func _perabot_sel(nm: String, id: int) -> PackedFloat32Array:
	var r: Vector2i = _set[nm]["sel"][id]
	var data: PackedFloat32Array = _set[nm]["data"].slice(r.x * 16, (r.x + r.y) * 16)
	for i in range(0, data.size(), 16):
		var p := Vector3(data[i + 3], data[i + 7], data[i + 11])
		var k := Stasiun.koord(p)
		var t := KotaDekat.naik(k.x, k.y)
		if t > 0.0 and (k.z < 0.5 or nm == "p_bulb"):
			p += Stasiun.atas(p) * t
			data[i + 3] = p.x
			data[i + 7] = p.y
	return data


## Perabot tingkat rinci di sel yang dekat.
func _rinci_sekitar(s: float, za: float, semua: bool) -> void:
	for id in _sel_rinci.keys():
		if jarak_sel(id, s, za) > 130.0:
			perabot.hapus(id)
			_sel_rinci.erase(id)
	for id in _sel_aktif:
		if _sel_rinci.has(id) or jarak_sel(id, s, za) > 100.0:
			continue
		_sel_rinci[id] = true
		for nm in PerabotKota.GANTI:
			if _set.has(nm) and _set[nm]["sel"].has(id):
				perabot.tambah(id, nm, _perabot_sel(nm, id))
		if not semua:
			break
	perabot.pilih(s, za, semua)


## Jarak tampil perabot jalan menurut mutu; mobil dan tangga darurat, yang besar dan terlihat dari jauh, dipendekkan lebih sedikit.
func _jarak_perabot(g: GeometryInstance3D) -> void:
	var nm: String = g.get_meta("set")
	var besar: bool = nm.contains("car") or nm.contains("fire") or nm.begins_with("isian") or nm.begins_with("lapak")
	g.visibility_range_end = float(g.get_meta("jarak")) * (lerpf(1.0, PerabotKota.faktor_jauh, 0.4) if besar else PerabotKota.faktor_jauh) + 170.0 * lerpf(1.0, PerabotKota.faktor_jauh, 0.5)
	if PerabotKota.GANTI[nm][4]:
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if besar or PerabotKota.faktor_jauh > 0.6 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func atur_mutu() -> void:
	for id in _sel_aktif:
		for g in _sel_aktif[id].get_children():
			if g.has_meta("jarak"):
				_jarak_perabot(g)


func _lampu_lalin() -> ShaderMaterial:
	if not _mat.has("lampu_lalin"):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/lampu_lalin.gdshader")
		_mat["lampu_lalin"] = m
	return _mat["lampu_lalin"]


func _buat_sel(id: int) -> void:
	if _sel_aktif.has(id):
		return
	var induk := Node3D.new()
	_sel_aktif[id] = induk
	for nm in _set:
		var d: Dictionary = _set[nm]
		if not d["sel"].has(id) or nm in PerabotKota.BUANG:
			continue
		var r: Vector2i = d["sel"][id]
		var w: int = d["lebar"]
		if PerabotKota.GANTI.has(nm):
			var g := perabot.jauh(nm, _perabot_sel(nm, id))
			g.set_meta("jarak", d["jarak"])
			_jarak_perabot(g)
			induk.add_child(g)
			continue
		var n := _multi(d["mesh"], d["data"].slice(r.x * w, (r.x + r.y) * w), w)
		var jr: float = d["jarak"]
		if jr <= 0.0:                                 # bangunan: gambar ada di lapis jauh, potongan ini hanya bayangannya
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			n.material_override = _mat["gedung_bayang"]
			n.visibility_range_end = JANGKAU_BAYANG + 180.0
		else:
			n.visibility_range_end = jr + 170.0
			if nm == "p_signalLamp":
				n.material_override = _lampu_lalin()
			if jr < 130.0:
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		induk.add_child(n)
	add_child(induk)


# ---------- tabrakan ----------
func _siapkan_kolisi() -> void:
	_kol_data = Peralihan.kolisi(blok("kolisi").to_float32_array())
	_kol_data.append_array(isian.kolisi(self))
	_kol_data.append_array(MobilRumah.kolisi())
	_petakan_kolisi(0)


## Kotak tabrakan tambahan (s, za, setengah s, setengah za, tinggi), dipanggil sebelum potongan dekat dibuat.
func tambah_kolisi(d: PackedFloat32Array) -> void:
	var awal := _kol_data.size() / 5
	_kol_data.append_array(d)
	_petakan_kolisi(awal)


func _petakan_kolisi(awal: int) -> void:
	for i in range(awal, _kol_data.size() / 5):
		var s := _kol_data[i * 5]
		var za := _kol_data[i * 5 + 1]
		var a := int((za - _kol_data[i * 5 + 3]) / SEL_KOL)
		var b := int((za + _kol_data[i * 5 + 3]) / SEL_KOL)
		for sx in range(int(floor((s - _kol_data[i * 5 + 2]) / SEL_KOL)), int(floor((s + _kol_data[i * 5 + 2]) / SEL_KOL)) + 1):
			for z in range(a, b + 1):
				var key := Vector2i(posmod(sx, 98), z)
				if not _kol.has(key):
					_kol[key] = PackedInt32Array()
				_kol[key].append(i)


func _kolisi_sekitar(s: float, za: float) -> void:
	var c := Vector2i(int(s / SEL_KOL), int(za / SEL_KOL))
	var perlu := {}
	for x in range(-1, 2):
		for z in range(-1, 2):
			perlu[Vector2i(posmod(c.x + x, 98), c.y + z)] = true
	for q in _kol_aktif.keys():
		if not perlu.has(q):
			_kol_aktif[q].queue_free()
			_kol_aktif.erase(q)
	for q in perlu:
		if _kol_aktif.has(q) or not _kol.has(q):
			continue
		var b := StaticBody3D.new()
		b.collision_layer = LAPIS
		for i in _kol[q]:
			if _kol_buang.has(i):
				continue
			var t := _kol_data[i * 5 + 4]
			var ss := _kol_data[i * 5]
			var zz := _kol_data[i * 5 + 1]
			var sh := CollisionShape3D.new()
			var bx := BoxShape3D.new()
			bx.size = Vector3(_kol_data[i * 5 + 2] * 2.0, t + 1.0, _kol_data[i * 5 + 3] * 2.0)
			sh.shape = bx
			sh.transform = Stasiun.di(ss, zz, tinggi(ss, zz) + t * 0.5 - 0.5)
			sh.set_meta("no", i)
			b.add_child(sh)
		_kol_aktif[q] = b
		add_child(b)


## Buang kotak tabrakan mobil parkir yang pusatnya di (s, za).
func buang_kolisi(s: float, za: float) -> void:
	for i in _kol.get(Vector2i(posmod(int(floor(s / SEL_KOL)), 98), int(za / SEL_KOL)), PackedInt32Array()):
		if absf(Stasiun.bungkus(_kol_data[i * 5] - s)) < 0.5 and absf(_kol_data[i * 5 + 1] - za) < 0.5 and maxf(_kol_data[i * 5 + 2], _kol_data[i * 5 + 3]) < 3.2:
			_kol_buang[i] = true
	for q in _kol_aktif:
		for c in _kol_aktif[q].get_children():
			if _kol_buang.has(c.get_meta("no", -1)):
				c.disabled = true
				c.queue_free()


func _jenis_distrik(s: float, za: float) -> String:
	var nm := distrik(s, za)
	for d in h["distrik"]:
		if d["name"] == nm:
			return d["kind"]
	return ""


func distrik(s: float, za: float) -> String:
	var kk := fposmod(s, Stasiun.KEL) / Stasiun.ART
	var k := kk - 26.0 if kk >= 24.0 else kk
	for d in h["distrik"]:
		if za < d["z0"] or za >= d["z1"]:
			continue
		if d["kind"] == "taman":
			if (0 if kk < 13.0 else 1) == int(d["half"]):
				return d["name"]
			continue
		if d["kind"] == "tani" or (k >= d["k0"] and k < d["k1"]):
			return d["name"]
	for z in [[0, 150, "Spaceport"], [6400, 6900, "Utilitas"], [6900, 7850, "Museum Cooper"], [7850, 8000, "Engineering"]]:
		if za >= z[0] and za < z[1]:
			return z[2]
	return ""
