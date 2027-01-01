class_name MobilRumah
## Mobil parkir di jalan perumahan, di depan rumah-rumah di luar inti kota (permintaan Bhakti 1 Januari 2027; di versi web mobil parkir hanya ada di New York).
## Letaknya dihitung sekali oleh tests/mobil_rumah_panggang.tscn: [jenis, s, za, arah, r, g, b] per mobil. Bisa dikemudikan seperti mobil parkir lain.

const BERKAS := "res://data/mobil_rumah.bin"
const JENIS := ["p_r22carP", "p_r24carP1", "p_r24carP2", "p_r24carP3", "p_r24carP4"]
static var lewati := false                                # dipakai pemanggang: peta tanpa mobil ini


static func data() -> PackedFloat32Array:
	return PackedFloat32Array() if lewati or not FileAccess.file_exists(BERKAS) else FileAccess.get_file_as_bytes(BERKAS).to_float32_array()


static func gabung(p: Peta) -> void:
	var d := data()
	var isi := {}
	for i in range(0, d.size(), 7):
		var nm: String = JENIS[int(d[i])]
		var s := d[i + 1]
		var za := d[i + 2]
		var a := d[i + 3]
		var l := atan2(p.tinggi(s + sin(a) * 1.4, za + cos(a) * 1.4) - p.tinggi(s - sin(a) * 1.4, za - cos(a) * 1.4), 2.8)
		var t := Stasiun.di(s, za, p.tinggi(s, za), a)
		var b := t.basis * Basis(Vector3.RIGHT, -l)
		var id := Peta.id_sel(s, za)
		if not isi.has(nm):
			isi[nm] = {}
		if not isi[nm].has(id):
			isi[nm][id] = PackedFloat32Array()
		isi[nm][id].append_array([b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z, d[i + 4], d[i + 5], d[i + 6], 1.0])
	for nm in isi:
		IsianKota.sisip(p, nm, isi[nm])


static func kolisi() -> PackedFloat32Array:
	var d := data()
	var r := PackedFloat32Array()
	for i in range(0, d.size(), 7):
		var q := absf(sin(d[i + 3])) > 0.7
		r.append_array([d[i + 1], d[i + 2], 2.3 if q else 0.95, 0.95 if q else 2.3, 1.5])
	return r
