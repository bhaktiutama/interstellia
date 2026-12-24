extends Node
## Uji Ekspres Skyway dan Lingkar Nol-G: godot --headless --path game/godot --fixed-fps 60 res://tests/uji_rel.tscn

var gagal := 0
var main


func cek(nama: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + nama + ("  (%s)" % ket if ket != "" else ""))
	if not ok:
		gagal += 1


## Jalankan sampai syarat benar; hasil = detik simulasi.
func jalan(r: Rel, syarat: Callable, batas: float) -> float:
	var t := 0.0
	while t < batas and not syarat.call():
		r.perbarui(0.05)
		if r.j:
			r.langkah(0.05)
		t += 0.05
	return t


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	main.set_process(false)
	var r: Rel = main.rel
	var p = main.player
	p.set_physics_process(false)
	cek("126 tiang seperti di web", Rel.tiang().size() == 126, str(Rel.tiang().size()))
	cek("3 stasiun Ekspres dan 2 stasiun Lingkar", r.sx.st.size() == 3 and r.lk.st.size() == 2)
	cek("laju puncak Lingkar 351 km/jam", absf(r.lk.vmax * 3.6 - 351.2) < 0.3, "%.1f" % (r.lk.vmax * 3.6))
	# Ekspres A ke B
	var c := r.kaki(r.sx, 0)
	p.pindah(c.x, c.y, -90.0, 0.0)
	var a: Array = main.aksi.aksi()
	cek("layar tujuan muncul di kaki lift", not a.is_empty() and a[0] == "rel_layar", str(a))
	var o := r.pilihan(r.sx, 0)
	cek("pilihan pertama ke Skyway B tanpa henti", o.size() == 3 and o[0][1] == 2 and o[0][4] == "ekspres", str(o.map(func(x): return x[0])))
	r.mulai(r.sx, 0, o[0])
	jalan(r, func(): return r.fase == "tunggu", 10.0)
	var k := Stasiun.koord(p.global_position)
	cek("lift sampai di peron 12,45 m", r.fase == "tunggu" and absf(k.z - 12.45) < 0.1, "%.2f m" % k.z)
	jalan(r, func(): return r.fase == "siap", 200.0)
	cek("kereta datang dan pintunya terbuka", r.fase == "siap" and absf(r.sx.z - 375.0) < 0.1)
	r.tombol(KEY_E)
	var puncak := [0.0]
	jalan(r, func(): return r.fase == "jalan", 60.0)
	r.berdiri = true
	r.geser = Vector2(0, 11.4)
	r.langkah(0.016)
	for i in range(40):
		r.perbarui(0.016)
	cek("pintu antargerbong terbuka di dekat pemain, ujung lain tertutup", r._antar[2][3] > 0.9 and r._antar[0][3] == 0.0, "%.2f" % r._antar[2][3])
	r.geser = Vector2(0, 0)
	r.berdiri = false
	var t := jalan(r, func(): puncak[0] = maxf(puncak[0], r.sx.u); return r.fase == "tiba", 400.0)
	cek("A ke B sekitar 139 detik", absf(t - 139.2 - 5.0) < 6.0, "%.1f detik" % t)
	cek("mencapai 360 km/jam", absf(puncak[0] - 100.0) < 0.5, "%.0f km/jam" % (puncak[0] * 3.6))
	k = Stasiun.koord(p.global_position)
	cek("tiba di Skyway B", absf(k.y - 7625.0) < 45.0 and r.get_meta("skyex", false), "za %.0f" % k.y)
	r.tombol(KEY_E)
	jalan(r, func(): return r.j == null, 12.0)
	k = Stasiun.koord(p.global_position)
	cek("turun ke tanah di kaki lift", r.j == null and p.kendaraan == null and k.z < 1.0 and absf(k.y - 7655.0) < 1.0, "za %.0f, tinggi %.1f" % [k.y, k.z])
	jalan(r, func(): return r.sx.u > 5.0, 60.0)
	cek("kereta jalan sendiri lagi", r.sx.u > 5.0)
	# Lingkar: wisata nol-g
	c = r.kaki(r.lk, 0)
	p.pindah(c.x, c.y, 0.0, 0.0)
	a = main.aksi.aksi()
	cek("layar Lingkar muncul", not a.is_empty() and a[0] == "rel_layar", str(a))
	o = r.pilihan(r.lk, 0)
	r.mulai(r.lk, 0, o[0])
	jalan(r, func(): return r.fase == "siap", 400.0)
	cek("kapsul datang", r.fase == "siap")
	r.tombol(KEY_E)
	var g := [9.0]
	jalan(r, func(): g[0] = minf(g[0], r.berat()); return r.bisa_melayang(), 90.0)
	cek("boleh lepas sabuk", r.bisa_melayang())
	r.tombol(KEY_E)
	jalan(r, func(): return r.p_layang.distance_to(Vector3(-5.2, 1.54, -0.2)) > 0.12, 6.0)
	cek("pemain melayang di kabin", r.melayang and r.p_layang.distance_to(Vector3(-5.2, 1.54, -0.2)) > 0.1)
	t = jalan(r, func(): g[0] = minf(g[0], r.berat()); return r.fase == "tiba", 150.0)
	cek("berat habis di laju puncak", g[0] < 0.002, "%.4f g" % g[0])
	cek("kembali ke stasiun yang sama, sabuk terpasang", r.fase == "tiba" and not r.melayang and absf(r.berat() - 0.985) < 0.02, "%.3f g" % r.berat())
	cek("cap nol-g", r.get_meta("nol", false))
	# pindah tempat di tengah perjalanan
	main.ke_tempat("nyc")
	cek("pindah tempat memutus perjalanan", r.j == null and p.kendaraan == null)
	# peron dan kereta tidak tertindih benda web
	var sisa := 0
	for n in main.peta.find_children("d_*", "MeshInstance3D", true, false):
		if n.mesh.get_surface_count() == 0:
			continue
		var b: AABB = n.mesh.get_aabb()
		if b.position.x > -970.0:
			continue
		var x: Array = n.mesh.surface_get_arrays(0)
		var v: PackedVector3Array = x[Mesh.ARRAY_VERTEX]
		for i in x[Mesh.ARRAY_INDEX]:
			if v[i].x < -960.0:
				var q := Stasiun.koord(v[i])
				if absf(q.x - Rel.S0) < 3.0 and q.z > 9.6 and q.z < 19.0 and q.y > 326.0 and q.y < 7674.0:
					sisa += 1
	cek("rel versi web sudah diganti", sisa == 0, str(sisa))
	# kursi putar: menghadap tujuan, penumpangnya ikut
	r.sx.antre = [0]
	r.sx.u = 0.0
	r.sx.z = r.sx.st[1]["za"]
	var ke: float = 1.0 if r.sx.st[0]["za"] > r.sx.z else 0.0
	r.sx.jeda = 6.0
	r._putar_kursi(1.0 - ke)
	for i in range(240):
		r.perbarui(1.0 / 60.0)
	var arah: Vector3 = r._duduk_kereta[0][0].basis.z       # jala banyak tidak menyimpan letak tanpa layar, jadi diukur dari penumpangnya
	cek("kursi kereta dan penumpangnya berputar ke arah tujuan", r._putar == ke and r._kursi.size() == 6 and r._duduk_kereta.size() == 54 and absf(arah.z - (1.0 if ke > 0.5 else -1.0)) < 0.01, "%.2f" % arah.z)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(gagal)
