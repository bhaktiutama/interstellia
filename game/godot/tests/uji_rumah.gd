extends Node
## Uji rumah pemain tanpa layar:
##   godot --headless --fixed-fps 60 --path game/godot res://tests/uji_rumah.tscn

var gagal := 0
var main: Node
var r: RumahPemain
var p


func cek(nama: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + nama + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func bingkai(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


## Jalan lurus ke arah (derajat) selama n bingkai.
func jalan(arah: float, n: int) -> void:
	p.arah = deg_to_rad(arah)
	p.gerak_uji = Vector2(0, -1)
	await bingkai(n)
	p.gerak_uji = Vector2.ZERO
	await bingkai(2)


func _ready() -> void:
	Setelan.uji = true
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await bingkai(3)
	GameState.speed = 0.0
	r = main.rumah
	p = main.player
	cek("dua rumah terpasang", r.daftar.size() == 2)
	var tp: RumahPemain.Rumah = r.daftar[0] if r.daftar[0].id == "tapak" else r.daftar[1]
	var ap: RumahPemain.Rumah = r.daftar[1] if r.daftar[0].id == "tapak" else r.daftar[0]

	# rumah tapak: masuk lewat pintu depan, dinding menahan
	p.pindah(tp.s - 2.5, tp.za - 8.0, 0.0)
	await bingkai(10)
	cek("di luar: belum di dalam rumah", r.kini == null)
	await jalan(0.0, 70)
	cek("pintu depan terbuka dan pemain masuk", r.kini == tp, "z %.2f" % r.lokal(tp, r.y).y)
	cek("lantai rata 0,3 m", absf(Stasiun.koord(p.global_position).z - 0.3) < 0.05, "%.3f" % Stasiun.koord(p.global_position).z)
	r.masuk_ke(tp, 0, 0.0, 0.0)
	await jalan(270.0, 200)
	cek("dinding kiri menahan", r.kini == tp and r.lokal(tp, r.y).x > -6.86, "x %.2f" % r.lokal(tp, r.y).x)

	# duduk, TV, berdiri
	r.masuk_ke(tp, 0, -0.75, -3.7)
	await bingkai(2)
	cek("di depan sofa: aksi duduk", not r.aksi().is_empty() and r.aksi()[0] in ["duduk", "rebah"], str(r.aksi()))
	r.lakukan()
	await bingkai(2)
	cek("duduk: mata turun", p.camera.position.y < 1.3)
	r.lakukan()
	cek("E saat duduk menyalakan TV", tp.tv == 1)
	r.lakukan()
	r.lakukan()
	cek("tiga saluran", tp.tv == 3)
	r.lakukan()
	cek("saluran 4 YouTube membuka panel link", tp.tv == 4 and r.pemain.get_parent().layar.layar == "youtube", r.pemain.get_parent().layar.layar)
	r.pemain.get_parent().layar.buka("")
	r.lakukan()
	cek("TV mati setelah saluran terakhir", tp.tv == 0)
	# link YouTube untuk saluran 4: bentuk link yang diterima versi web
	var lk := {"https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=3": "dQw4w9WgXcQ", "https://youtu.be/dQw4w9WgXcQ?si=x": "dQw4w9WgXcQ", "youtube.com/shorts/dQw4w9WgXcQ": "dQw4w9WgXcQ", " dQw4w9WgXcQ ": "dQw4w9WgXcQ", "https://example.com/": "", "dQw4w9WgXc": ""}
	cek("link YouTube terurai", lk.keys().all(func(x): return TvYoutube.urai(x) == lk[x]))
	tp.tv = 4
	cek("keras TV memudar dengan jarak", r._keras_tv(tp) > 0.05 and r._keras_tv(tp) <= 1.0)
	tp.tv = 0
	await jalan(90.0, 3)
	cek("gerak = berdiri", r.pose.is_empty() and absf(p.camera.position.y - 1.7) < 0.05, "%s %.3f" % [r.pose, p.camera.position.y])

	# masak lalu makan
	r.masuk_ke(tp, 0, 2.05, 3.7)
	await bingkai(2)
	cek("aksi masak", r.aksi()[0] == "masak", str(r.aksi()))
	r.lakukan()
	tp.masak["t"] = 0.05
	await bingkai(10)
	cek("masakan jadi", tp.makanan == "nasi goreng")
	r.masuk_ke(tp, 0, -4.85, 1.74)
	r._mulai_pose("duduk", r._titik(tp, Vector2(-4.85, 1.74)))
	cek("aksi makan di meja", r.aksi()[0] == "makan", str(r.aksi()))
	r.lakukan()
	cek("makanan habis", tp.makanan == "")
	r.berdiri()

	# lampu, tirai, garasi, kulkas, kamar mandi
	r.masuk_ke(tp, 0, -2.6, -4.85)
	await bingkai(2)
	cek("saklar lampu", r.aksi()[0] == "lampu", str(r.aksi()))
	r.lakukan()
	cek("lampu mati", not tp.lampu)
	r.lakukan()
	r.masuk_ke(tp, 0, 10.0, -4.4)
	await bingkai(2)
	cek("aksi pintu garasi", r.aksi()[0] == "garasi", str(r.aksi()))
	r.lakukan()
	await bingkai(250)
	cek("pintu garasi terbuka", tp.k_garasi > 0.99)
	await jalan(180.0, 60)
	cek("keluar lewat garasi", r.kini == null)

	# tidur sampai pagi
	r.masuk_ke(tp, 0, 4.3, 1.9)
	GameState.station_hours = 22.5
	r._mulai_pose("tidur", tp.d["spots"].filter(func(q): return q["kind"] == "bed")[0])
	cek("aksi tidur", r.aksi()[0] == "tidur")
	r.lakukan()
	await bingkai(330)
	cek("bangun pukul 07.00", absf(fposmod(GameState.station_hours, 24.0) - 7.0) < 0.02, GameState.clock_text())
	r.berdiri()

	# apartemen: lobi, lift, lantai 7
	p.pindah(ap.s - 5.0, ap.za - 9.0, 0.0)
	await bingkai(10)
	await jalan(0.0, 70)
	cek("masuk lobi apartemen", r.kini == ap and r.lvi == 0)
	r.masuk_ke(ap, 0, -8.6, 3.9)
	await bingkai(5)
	cek("aksi lift", r.aksi()[0] == "lift", str(r.aksi()))
	r.lakukan()
	await bingkai(640)
	cek("lift sampai lantai 7", r.lvi == 1 and absf(r.y - 19.52) < 0.02, "y %.2f" % r.y)
	await jalan(90.0, 60)
	cek("keluar kabin ke lorong", r.lokal(ap, r.y).x > -7.3, "x %.2f" % r.lokal(ap, r.y).x)
	var d := r.data_simpan()
	r._keluar()
	main.player.pindah(300.0, 7281.0)
	await bingkai(3)
	r.pulihkan(d)
	cek("simpanan memulihkan posisi di lantai 7", r.kini == ap and r.lvi == 1)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
