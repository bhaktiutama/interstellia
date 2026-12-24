extends Node
## Uji pejalan kaki: godot --headless --path game/godot --fixed-fps 60 res://tests/uji_orang.tscn

var gagal := 0
var main


func cek(nama: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + nama + ("  (%s)" % ket if ket != "" else ""))
	if not ok:
		gagal += 1


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	var o: Orang = main.orang
	var l: LaluLintas = main.lalu
	cek("jumlah orang sama dengan web", o.jumlah == 15126, str(o.jumlah))
	cek("16 tokoh", o._mm.size() == 16, str(o._mm.size()))
	await get_tree().process_frame
	main.set_process(false)
	if l._tugas >= 0:
		WorkerThreadPool.wait_for_task_completion(l._tugas)
		l._tugas = -1
	var F := o.F
	var pt := Vector4(48.0, 600.0, 0, 0)
	var t := 1000.0
	var lama := 0
	var lompat := 0.0
	var rusak := 0
	var langgar := 0
	var di_zebra := 0
	var kolam := 0
	var putus := 0
	var jarak := 0.0
	var ps := PackedFloat32Array()
	var pz := PackedFloat32Array()
	o.langkah(0.1, t, pt, 10.0, false)
	var mula_s := o.s.duplicate()
	var mula_z := o.za.duplicate()
	for n in range(1500):
		t += 0.1
		ps = o.s.duplicate()
		pz = o.za.duplicate()
		var a := Time.get_ticks_usec()
		o.langkah(0.1, t, pt, 10.0, false)
		lama += Time.get_ticks_usec() - a
		if n % 5 != 0:
			continue
		for i in o.dekat:
			var b := i * o._lb
			var j := int(o.A[b + F["jenis"]])
			var d := Vector2(o.s[i] - ps[i], o.za[i] - pz[i]).length()
			if not is_finite(d) or not is_finite(o.hd[i]):
				rusak += 1
				continue
			if j < Orang.DIAM and j != Orang.KUNJUNG:
				lompat = maxf(lompat, d)
			if j == Orang.KUNJUNG and Vector2(o.s[i], o.za[i]).distance_to(Orang.FN) < 4.4:
				kolam += 1
			if j == Orang.PASANGAN:
				var q := int(o.A[b + F["lead"]])
				if Vector2(o.s[i] - o.s[q], o.za[i] - o.za[q]).length() > 3.0 and o.A[b + F["thr"]] < 0.6:
					putus += 1
			if j <= Orang.S:                                       # mulai menyeberang hanya saat lampunya mengizinkan
				var co := int(o.A[b + F["co"]])
				for c in range(int(o.A[b + F["cn"]])):
					var x := (co + c) * 4
					var d1: float = absf(o.u[i] - o._silang[x])
					if d1 < 11.0:
						di_zebra += 1
						if Orang._lampu_jalan(int(o._silang[x + 1]), int(o._silang[x + 2]), int(o._silang[x + 3]), t) > 12.0 + 24.0 / 1.4:
							langgar += 1
	for i in o.dekat:
		jarak += Vector2(o.s[i] - mula_s[i], o.za[i] - mula_z[i]).length()
	cek("semua letak wajar", rusak == 0, str(rusak))
	cek("tidak ada yang melompat", lompat < 1.2, "%.2f m per langkah" % lompat)
	cek("orang benar-benar berjalan", jarak / o.dekat.size() > 10.0, "rata-rata %.1f m dalam 150 detik" % (jarak / o.dekat.size()))
	cek("penyeberang mematuhi lampu", di_zebra > 50 and langgar < di_zebra * 0.03, "%d dari %d" % [langgar, di_zebra])
	cek("tidak ada yang masuk kolam", kolam == 0, str(kolam))
	cek("pasangan tetap berdampingan", putus == 0, str(putus))
	cek("langkah di bawah 12 ms di utas kerja", lama / 1500.0 < 12000.0, "%.2f ms, %d orang di sekitar" % [lama / 1500000.0, o.dekat.size()])
	var siang: int = o.hasil["tampil"]
	o.langkah(0.1, t + 0.1, pt, 2.0, false)
	var malam: int = o.hasil["tampil"]
	cek("jalanan sepi pukul dua pagi", siang > 60 and malam < siang * 0.4, "%d siang, %d malam" % [siang, malam])
	o.hujan_k = 1.0
	for n in range(260):
		t += 0.1
		o.langkah(0.1, t, pt, 10.0, false)
	cek("payung terbuka saat hujan", o.hasil["payung"].size() / 16 > 5, "%d payung, %d orang" % [o.hasil["payung"].size() / 16, o.hasil["tampil"]])
	o.hujan_k = 0.0
	for n in range(150):
		t += 0.1
		o.langkah(0.1, t, pt, 10.0, false)
	cek("payung ditutup setelah hujan", o.hasil["payung"].size() == 0, str(o.hasil["payung"].size() / 16))
	o.terapkan()
	var ada := 0
	for m in o._mm:
		for x in m:
			if x.visible:
				ada += x.multimesh.visible_instance_count
	cek("semua yang tampil masuk gambar", ada == o.hasil["tampil"], "%d dari %d" % [ada, o.hasil["tampil"]])
	# menyingkir dan mendorong
	var i0 := -1
	for i in o.dekat:
		if int(o.A[i * o._lb + F["jenis"]]) <= Orang.S and o.laju[i] > 0.8 and o.henti[i] <= 0.0:
			i0 = i
			break
	var hw: float = o.hd[i0]
	var p1 := Vector2(o.s[i0] + sin(hw) * 3.0, o.za[i0] + cos(hw) * 3.0)
	var dkt := 9.0
	for n in range(60):
		t += 0.1
		o.langkah(0.1, t, Vector4(p1.x, p1.y, 0, 0), 10.0, true)
		dkt = minf(dkt, Vector2(o.s[i0], o.za[i0]).distance_to(p1))
	cek("orang tidak menabrak pemain yang diam", dkt > 0.45, "paling dekat %.2f m" % dkt)
	o.sekitar = PackedFloat32Array([10.0, 10.0, 0.0, 0.0])
	cek("pemain tidak menembus orang", absf(o.dorong(Vector3(10.2, 10.0, 0.0), 0.0).x - 0.42) < 0.01)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(gagal)
