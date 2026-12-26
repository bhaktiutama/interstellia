class_name WarnaDaun
## Warna daun tiap jenis pohon. Letak pohon, jenisnya, dan warna musim mana yang dipakai tetap dari peta web; di sini warna palet itu diganti dengan warna daun aslinya.
## Semua angka pantulan linear, dipilih dengan mata dari uraian botani (docs/app/analisa-pohon.md), bukan dari tabel ukur.

## jenis: [hijau tua, hijau muda, muka bawah terhadap muka atas, kuat warna dalam, warna helai di dalam tajuk, renggang tajuk, tembus cahaya, lebar helai (cm)]
const JENIS := {
	"oak": [[0.060, 0.088, 0.031], [0.106, 0.132, 0.040], [1.70, 1.50, 2.70], 0.45, [0.36, 0.20, 0.060], 0.24, 0.80, 9.0],
	"elm": [[0.056, 0.086, 0.028], [0.104, 0.135, 0.036], [1.35, 1.25, 1.80], 0.30, [0.33, 0.30, 0.055], 0.26, 0.95, 5.5],
	"poplar": [[0.068, 0.098, 0.030], [0.124, 0.155, 0.038], [1.35, 1.25, 1.80], 0.25, [0.36, 0.35, 0.055], 0.26, 0.95, 5.5],
	"maple": [[0.061, 0.094, 0.029], [0.116, 0.150, 0.036], [1.45, 1.35, 2.00], 0.75, [0.47, 0.30, 0.048], 0.22, 1.10, 10.0],
	"birch": [[0.071, 0.104, 0.032], [0.124, 0.158, 0.040], [1.35, 1.25, 1.90], 0.0, [0.52, 0.395, 0.052], 0.30, 1.00, 5.0],
	"pine": [[0.064, 0.086, 0.037], [0.124, 0.144, 0.056], [0.94, 0.95, 1.05], 0.0, [0.0, 0.0, 0.0], 0.40, 0.75, 0.2],
	"willow": [[0.092, 0.128, 0.044], [0.161, 0.190, 0.052], [1.45, 1.38, 2.30], 0.25, [0.30, 0.34, 0.060], 0.22, 1.00, 2.6],
	"bunga": [[0.060, 0.104, 0.032], [0.105, 0.158, 0.040], [1.0, 1.0, 1.0], 0.0, [0.0, 0.0, 0.0], 0.12, 1.15, 4.5],
	"aspen": [[0.075, 0.110, 0.036], [0.128, 0.162, 0.046], [1.50, 1.38, 2.10], 0.45, [0.55, 0.39, 0.048], 0.30, 1.05, 5.0],
	"beech": [[0.055, 0.086, 0.026], [0.113, 0.142, 0.034], [1.30, 1.22, 1.70], 0.55, [0.44, 0.29, 0.062], 0.22, 1.05, 5.0],
	"basswood": [[0.061, 0.098, 0.030], [0.116, 0.152, 0.040], [1.40, 1.32, 2.00], 0.40, [0.30, 0.31, 0.055], 0.22, 1.00, 10.0],
	"chestnut": [[0.068, 0.098, 0.028], [0.124, 0.150, 0.036], [1.30, 1.22, 1.70], 0.40, [0.42, 0.32, 0.055], 0.22, 0.95, 6.0],
	"ash": [[0.060, 0.090, 0.030], [0.107, 0.138, 0.038], [1.65, 1.48, 2.50], 0.30, [0.40, 0.36, 0.070], 0.28, 0.95, 4.5],
	"walnut": [[0.078, 0.112, 0.030], [0.139, 0.168, 0.038], [1.28, 1.20, 1.70], 0.35, [0.35, 0.33, 0.055], 0.26, 0.95, 3.6],
	"hickory": [[0.069, 0.098, 0.028], [0.126, 0.148, 0.036], [1.28, 1.20, 1.70], 0.35, [0.50, 0.36, 0.050], 0.25, 0.95, 5.5],
	"blacklocust": [[0.060, 0.096, 0.040], [0.106, 0.142, 0.052], [1.45, 1.35, 1.80], 0.25, [0.30, 0.32, 0.070], 0.28, 1.00, 2.2],
	"honeylocust": [[0.089, 0.128, 0.032], [0.154, 0.188, 0.042], [1.22, 1.16, 1.60], 0.25, [0.38, 0.37, 0.050], 0.30, 1.05, 1.6],
	"fir": [[0.048, 0.076, 0.042], [0.096, 0.132, 0.062], [1.70, 1.60, 2.40], 0.0, [0.0, 0.0, 0.0], 0.26, 0.70, 0.25],
	"hemlock": [[0.054, 0.082, 0.039], [0.112, 0.146, 0.058], [1.60, 1.50, 2.20], 0.0, [0.0, 0.0, 0.0], 0.28, 0.70, 0.2],
	"arborvitae": [[0.068, 0.096, 0.036], [0.126, 0.152, 0.050], [1.15, 1.12, 1.30], 0.0, [0.0, 0.0, 0.0], 0.12, 0.50, 0.5],
	"redcedar": [[0.058, 0.078, 0.045], [0.110, 0.126, 0.062], [1.10, 1.08, 1.20], 0.0, [0.0, 0.0, 0.0], 0.14, 0.50, 0.4],
}
## Palet web ke warna daun asli: umum, lalu yang khas jenisnya.
const MUSIM := {"kuning": [0.52, 0.395, 0.052], "jingga": [0.50, 0.215, 0.038], "merah": [0.27, 0.046, 0.030], "cokelat": [0.28, 0.155, 0.055], "hijau_kuning": [0.36, 0.385, 0.065], "perunggu": [0.33, 0.165, 0.050]}
const KHAS := {
	"maple": {"kuning": [0.52, 0.340, 0.048], "merah": [0.265, 0.044, 0.030], "jingga": [0.44, 0.178, 0.038]},
	"oak": {"cokelat": [0.235, 0.098, 0.045], "jingga": [0.34, 0.135, 0.045]},
	"elm": {"kuning": [0.46, 0.345, 0.055]},
	"aspen": {"kuning": [0.57, 0.405, 0.046], "jingga": [0.53, 0.275, 0.040]},
	"beech": {"jingga": [0.42, 0.225, 0.050], "perunggu": [0.33, 0.165, 0.050], "cokelat": [0.30, 0.165, 0.065]},
	"basswood": {"kuning": [0.47, 0.385, 0.068]},
	"chestnut": {"kuning": [0.48, 0.335, 0.050]},
	"ash": {"kuning": [0.50, 0.390, 0.072]},
	"walnut": {"kuning": [0.45, 0.355, 0.060]},
	"hickory": {"kuning": [0.48, 0.320, 0.045]},
	"blacklocust": {"kuning": [0.44, 0.380, 0.070]},
	"honeylocust": {"kuning": [0.56, 0.420, 0.046]},
}
## Terang rata-rata gambar helai (linear): lembar helai dan gambar jauh, dihitung dari berkas gambarnya.
const RATA := {"oak": 0.081, "elm": 0.084, "poplar": 0.109, "maple": 0.084, "birch": 0.110, "pine": 0.108, "willow": 0.163, "bunga": 0.383, "aspen": 0.109, "beech": 0.079, "basswood": 0.089, "chestnut": 0.108, "ash": 0.104, "walnut": 0.134,
	"hickory": 0.111, "blacklocust": 0.110, "honeylocust": 0.151, "fir": 0.090, "hemlock": 0.095, "arborvitae": 0.096, "redcedar": 0.092}
const RATA_JAUH := {"oak": 0.200, "elm": 0.159, "poplar": 0.225, "maple": 0.155, "birch": 0.187, "pine": 0.153, "willow": 0.342, "bunga": 0.383, "aspen": 0.198, "beech": 0.157, "basswood": 0.177, "chestnut": 0.193, "ash": 0.217, "walnut": 0.219,
	"hickory": 0.188, "blacklocust": 0.208, "honeylocust": 0.226, "fir": 0.190, "hemlock": 0.150, "arborvitae": 0.124, "redcedar": 0.130}

## Terang pohon jauh terhadap kartu dahan di jarak pergantian, diukur dari foto (tests/foto_pohon.gd, sudut sedang dan jauh) supaya pergantiannya tidak terlihat.
const SAMA := {"pine": 1.38, "fir": 0.94, "hemlock": 0.90, "arborvitae": 1.46, "redcedar": 1.80, "willow": 1.0, "walnut": 1.42, "birch": 1.38, "ash": 1.68, "elm": 1.44}

static func v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


## Warna musim dari peta (palet web, linear) ke warna daun asli jenis itu.
static func musim(jenis: String, w: Vector3) -> Vector3:
	var dekat := ""
	var beda := 1e9
	for n in PohonNyata.PALET:
		var c: Color = PohonNyata.PALET[n].srgb_to_linear()
		var d := w.distance_to(Vector3(c.r, c.g, c.b))
		if d < beda:
			beda = d
			dekat = n
	return v3(KHAS.get(jenis, {}).get(dekat, MUSIM[dekat]))


## Bahan pohon dekat: L = panjang kartu ranting (m).
static func isi(m: ShaderMaterial, jenis: String, L: float) -> void:
	var j: Array = JENIS[jenis]
	m.set_shader_parameter("hijau_tua", v3(j[0]))
	m.set_shader_parameter("hijau_muda", v3(j[1]))
	m.set_shader_parameter("bawah", v3(j[2]))
	m.set_shader_parameter("dalam", Vector4(j[4][0], j[4][1], j[4][2], j[3]))
	m.set_shader_parameter("sifat", Vector4(RATA[jenis] * 0.955, j[5], j[6], 1.0 if j[6] > 0.78 else 0.0))
	var t: float = float(j[7]) * 0.01 * 460.0 / L                    # kartu ranting 512 titik; kartu dahan memuat ranting yang sama sekitar 0,55 kali lebih kecil
	m.set_shader_parameter("titik_helai", Vector2(maxf(t, 3.0), maxf(t * 0.55, 2.0)))


## Bahan pohon jauh: satu isian tiap model, urutannya sama dengan `nama`.
static func isi_jauh(m: ShaderMaterial, nama: Array) -> void:
	var a := PackedVector3Array()
	var b := PackedVector3Array()
	var c := PackedVector4Array()
	var d := PackedVector4Array()
	for x in nama:
		var n := String(x).trim_suffix("_b")
		var j: Array = JENIS.get(n, JENIS["birch"])
		n = n if JENIS.has(n) else "birch"
		a.append(v3(j[0]))
		b.append(v3(j[1]))
		c.append(Vector4(j[4][0], j[4][1], j[4][2], j[3]))
		d.append(Vector4(SAMA.get(n, 1.54), j[5], j[6], RATA_JAUH[n] * 0.561))
	m.set_shader_parameter("hijau_tua", a)
	m.set_shader_parameter("hijau_muda", b)
	m.set_shader_parameter("dalam", c)
	m.set_shader_parameter("sifat", d)
