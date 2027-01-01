class_name IsianKota
extends RefCounted
## Isi lahan kosong kota (data/isian.bin dari game/ekspor/isian.py): pagar dan isi halaman, taman, lapangan, parkir, kios, peti kemas, pohon tambahan.
## Hanya menambah pada data peta versi web, tidak memindah atau membuang apa pun. Daftar letaknya di docs/app/isian-kota.md.

const BERKAS := "res://data/isian.bin"
const JAUH := {"isian_kontainer": 900.0, "isian_kontainer_atas": 900.0, "isian_gazebo": 420.0, "isian_kios": 420.0, "isian_gudang_kebun": 320.0, "isian_rumah_kaca": 320.0, "isian_lapangan": 420.0, "isian_patung": 320.0, "isian_bermain": 260.0, "isian_aspal": 260.0, "isian_parkir": 200.0, "isian_semak": 200.0, "isian_pagar_kayu": 220.0, "isian_pagar_piket": 180.0, "isian_basket": 260.0}
const KECIL := [7, 7, 3, 8, 32, 9]             # templat pohon peta (jenis x 2 + varian) untuk halaman
const BESAR := [0, 6, 7, 3, 20, 18, 32, 24, 2]

var _h := {}
var _d := PackedFloat32Array()


func muat() -> bool:
	RenderingServer.global_shader_parameter_set("st_isian", ImageTexture.create_from_image(Image.create_empty(1, 1, false, Image.FORMAT_R8)))
	if not FileAccess.file_exists(BERKAS):
		return false
	var b := FileAccess.get_file_as_bytes(BERKAS).decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
	var n := b.decode_u32(0)
	_h = JSON.parse_string(b.slice(4, 4 + n).get_string_from_utf8())
	var u := Vector2i(int(_h["tanah"][0]), int(_h["tanah"][1]))
	var akhir := b.size() - u.x * u.y
	_d = b.slice(4 + n, akhir).to_float32_array()
	RenderingServer.global_shader_parameter_set("st_isian", ImageTexture.create_from_image(Image.create_from_data(u.x, u.y, false, Image.FORMAT_R8, b.slice(akhir))))
	return true


## Gabungkan semua benda isian ke set perabot peta; dipanggil sebelum perabot dan kotak tabrakan disiapkan.
func gabung(p: Peta) -> void:
	for nm in _h["jenis"]:
		var q: Array = _h["jenis"][nm]
		var isi := {}
		for i in range(int(q[1])):
			var o := int(q[0]) + i * 8
			var s := _d[o]
			var za := _d[o + 1]
			if p.terlarang(s, za):                    # pelataran toko dan parkiran versi web tetap kosong
				continue
			var t := Stasiun.di(s, za, p.tinggi(s, za) + (2.62 if nm == "isian_kontainer_atas" else 0.0), _d[o + 2])
			t.basis.x *= _d[o + 3]
			var id := Peta.id_sel(s, za)
			if not isi.has(id):
				isi[id] = PackedFloat32Array()
			isi[id].append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z, _d[o + 4], _d[o + 5], _d[o + 6], 1.0])
		sisip(p, nm, isi)


## Tambahkan benda (16 angka per benda, dikelompokkan per sel peta) ke satu set peta.
static func sisip(p: Peta, nm: String, isi: Dictionary) -> void:
	var lama: Dictionary = p._set.get(nm, {"mesh": null, "data": PackedFloat32Array(), "sel": {}, "jarak": JAUH.get(nm, 120.0), "lebar": 16, "tri": 0})
	var data := PackedFloat32Array()
	var sel := {}
	var semua := {}
	for id in lama["sel"]:
		semua[id] = true
	for id in isi:
		semua[id] = true
	for id in semua:
		var awal := data.size() / 16
		if lama["sel"].has(id):
			var r: Vector2i = lama["sel"][id]
			data.append_array(lama["data"].slice(r.x * 16, (r.x + r.y) * 16))
		if isi.has(id):
			data.append_array(isi[id])
		sel[id] = Vector2i(awal, data.size() / 16 - awal)
	lama["data"] = data
	lama["sel"] = sel
	p._set[nm] = lama


func kolisi(p: Peta) -> PackedFloat32Array:
	var q: Array = _h.get("kolisi", [0, 0])
	var r := PackedFloat32Array()
	for i in range(int(q[0]), int(q[0]) + int(q[1]) * 5, 5):
		if not p.terlarang(_d[i], _d[i + 1]):
			r.append_array(_d.slice(i, i + 5))
	return r


## Data pohon peta ditambah pohon isian: tiap pohon baru meniru satu pohon kota yang sudah ada (ukuran, warna musim, tajuk).
func pohon(data: PackedFloat32Array, p: Peta) -> PackedFloat32Array:
	if _h.is_empty():
		return data
	var contoh := {}
	for i in range(0, data.size(), 20):
		if data[i + 19] < 0.5:
			var j := int(data[i + 16] + 0.5)
			if not contoh.has(j):
				contoh[j] = PackedInt32Array()
			contoh[j].append(i)
	var q: Array = _h["pohon"]
	for i in range(int(q[1])):
		var o := int(q[0]) + i * 4
		if p.terlarang(_d[o], _d[o + 1]):
			continue
		var a := _d[o + 3]
		var kecil := _d[o + 2] < 0.5
		var daftar: Array = KECIL if kecil else BESAR
		var l: PackedInt32Array = contoh[daftar[int(a * 997.0) % daftar.size()]]
		var c := data.slice(l[int(a * 65536.0) % l.size()])
		c.resize(20)
		var x := Vector3(c[0], c[4], c[8]).length()
		var k := (0.62 if kecil else 0.9) + 0.25 * fposmod(a * 41.0, 1.0)
		var b := Stasiun.basis(_d[o], a * 60.0)
		b = Basis(b.x * x * k, b.y * Vector3(c[1], c[5], c[9]).length() * k, b.z * Vector3(c[2], c[6], c[10]).length() * k)
		var t := Stasiun.pos(_d[o], _d[o + 1], p.tinggi(_d[o], _d[o + 1]))
		for r in range(3):
			c[r * 4] = b.x[r]
			c[r * 4 + 1] = b.y[r]
			c[r * 4 + 2] = b.z[r]
			c[r * 4 + 3] = t[r]
		c[17] *= k
		c[18] *= k
		data.append_array(c)
	return data
