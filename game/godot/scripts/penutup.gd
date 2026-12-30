class_name Penutup
extends Node3D
## Penyaring benda tertutup: gedung jadi penutup pandangan (occluder), jadi pohon, mobil, orang, rumput, dan gedung yang seluruhnya di balik gedung lain
## tidak dikirim ke kartu grafis. Penutupnya balok yang sedikit lebih kecil dari gedungnya, supaya tidak ada yang hilang padahal masih terlihat di tepinya.
## Letak dan ukuran dari peta yang sama dengan KotaDekat; tidak ada yang digambar.

const SEL := 200.0
const GAYA := [0, 1, 2, 3, 4, 8, 10, 11, 12, 13]
const INTI_TOKO := 6.8                                    # lantai bawah gedung bertoko: hanya inti di belakang ruang toko yang menutup

static var aktif := true

var _kota: KotaDekat
var _t := 0.0


func pasang(kota: KotaDekat) -> void:
	_kota = kota
	var sel := {}                                             # sel -> [titik, indeks]
	for x: KotaDekat.Gd in kota.gedung:
		if not x.g in GAYA or minf(x.w, x.d) < 5.0 or x.t < 3.0:
			continue
		var q := Vector2i(int(floor(x.s / SEL)), int(floor(x.za / SEL)))
		if not sel.has(q):
			sel[q] = [PackedVector3Array(), PackedInt32Array()]
		var toko := 0.0
		if x.naik < 1.0:
			toko = 4.4 if x.g == 12 else 3.8 if x.g == 2 else 0.0
		if toko > 0.0:
			if minf(x.w, x.d) > 2.0 * INTI_TOKO + 2.0:
				_balok(sel[q], x.tr, x.w * 0.5 - INTI_TOKO, x.d * 0.5 - INTI_TOKO, 0.0, toko)
			if x.t > toko + 2.0:
				_balok(sel[q], x.tr, x.w * 0.5 - 0.7, x.d * 0.5 - 0.7, toko, x.t - 0.4)
		else:
			_balok(sel[q], x.tr, x.w * 0.5 - 0.7, x.d * 0.5 - 0.7, 0.0, x.t - 0.4)
	for q in sel:
		var o := ArrayOccluder3D.new()
		o.set_arrays(sel[q][0], sel[q][1])
		var n := OccluderInstance3D.new()
		n.occluder = o
		add_child(n)


static func _balok(isi: Array, tr: Transform3D, w: float, d: float, y0: float, y1: float) -> void:
	var v: PackedVector3Array = isi[0]
	var f: PackedInt32Array = isi[1]
	var n := v.size()
	for y in [y0, y1]:
		for c in [Vector2(-w, -d), Vector2(w, -d), Vector2(w, d), Vector2(-w, d)]:
			v.append(tr * Vector3(c.x, y, c.y))
	for s in [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]:
		f.append_array([n + s[0], n + s[1], n + s[2], n + s[0], n + s[2], n + s[3]])
	isi[0] = v
	isi[1] = f


## Penyaring dimatikan selama kamera berada di dalam sebuah gedung (rumah pemain, terminal), karena dari dalam semua akan dianggap tertutup.
func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or _kota == null:
		return
	_t = 0.2
	var vp := get_viewport()
	var k := vp.get_camera_3d()
	vp.use_occlusion_culling = aktif and k != null and not ModeVR.hidup and not di_gedung(k.global_position)


func di_gedung(p: Vector3) -> bool:
	var k := Stasiun.koord(p)
	var s := Stasiun.bungkus(k.x)
	for j: int in _kota._petak.get(Vector2i(int(floor(s / 32.0)), int(floor(k.y / 32.0))), []):
		var x := _kota.gedung[j]
		var q := x.tr.affine_inverse() * p
		if x.naik < 1.0 and (x.g == 12 or x.g == 2) and q.y < 3.4 and maxf(absf(q.x) - x.w * 0.5, absf(q.z) - x.d * 0.5) > -INTI_TOKO:      # di dalam toko: balok penutup ada di atas dan di belakang ruangan
			continue
		if absf(q.x) < x.w * 0.5 and absf(q.z) < x.d * 0.5 and q.y > -1.0 and q.y < x.t + 0.3:
			return true
	return false
