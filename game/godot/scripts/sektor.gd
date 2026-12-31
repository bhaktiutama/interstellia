class_name Sektor
extends RefCounted
## Benda yang tersebar di seluruh stasiun dipecah menjadi potongan ruang, supaya kartu grafis hanya mengerjakan potongan yang masuk pandangan.
## Satu MultiMesh sepanjang 8 km selalu dikerjakan utuh, termasuk ribuan benda di belakang punggung kamera.

var simpul: Array[MultiMeshInstance3D] = []
var letak := PackedInt32Array()                           # nomor instans lama -> potongan x 65536 + nomor di dalamnya


## data = larik MultiMesh (lebar angka per instans, letak di kolom 3, 7, 11); keliling x panjang = jumlah potongan; jangkau > 0 = potongan yang lebih jauh tidak digambar.
static func pecah(induk: Node3D, nama: String, mesh: Mesh, data: PackedFloat32Array, lebar: int, keliling: int, panjang: int, bahan: Material = null, jangkau := 0.0, tumbuh := 0.0, khusus := Callable(), bahan_khusus: Material = null) -> Sektor:
	var x := Sektor.new()
	var n := data.size() / lebar
	x.letak.resize(n)
	var isi := {}
	for i in range(n):
		var o := i * lebar
		var p := Vector3(data[o + 3], data[o + 7], data[o + 11])
		var q := posmod(int(floor(atan2(p.y, p.x) / TAU * keliling)), keliling) * 64 + clampi(int((p.z + 4000.0) / 8000.0 * panjang), 0, panjang - 1)
		if khusus.is_valid() and khusus.call(p):              # benda yang butuh bahan lengkap dikumpulkan di potongan sendiri
			q += 4096
		if not isi.has(q):
			isi[q] = PackedInt32Array()
		isi[q].append(i)
	for q in isi:
		var ix: PackedInt32Array = isi[q]
		var b := PackedFloat32Array()
		for j in range(ix.size()):
			b.append_array(data.slice(ix[j] * lebar, (ix[j] + 1) * lebar))
			x.letak[ix[j]] = x.simpul.size() * 65536 + j
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = lebar == 20
		mm.mesh = mesh
		mm.instance_count = ix.size()
		mm.buffer = b
		var s := MultiMeshInstance3D.new()
		s.multimesh = mm
		s.name = "%s_%d" % [nama, q]
		s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if q >= 4096:
			s.material_override = bahan_khusus
		elif bahan:
			s.material_override = bahan
		if tumbuh > 0.0:                                      # ukuran sebenarnya baru dihitung di shader
			var bb := AABB(Vector3(b[3], b[7], b[11]), Vector3.ZERO)
			for j in range(1, ix.size()):
				bb = bb.expand(Vector3(b[j * lebar + 3], b[j * lebar + 7], b[j * lebar + 11]))
			s.custom_aabb = bb.grow(tumbuh)
		if jangkau > 0.0:
			var kotak := s.custom_aabb if tumbuh > 0.0 else mm.get_aabb()
			s.visibility_range_end = jangkau + kotak.size.length() * 0.5
		induk.add_child(s)
		x.simpul.append(s)
	return x


func warna(i: int, c: Color) -> void:
	var q := letak[i]
	simpul[q >> 16].multimesh.set_instance_color(q & 65535, c)
