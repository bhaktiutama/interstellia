extends Node
## Armada: dua pikap bersopir berangkat pagi, ikut lalu lintas, menjual, pulang; juga lompatan waktu dan simpanan.
var gagal := 0
var main


func cek(nama: String, ok: bool, ket := "") -> void:
	print("%s  %s  %s" % ["LOLOS" if ok else "GAGAL", nama, ("(" + ket + ")") if ket != "" else ""])
	if not ok:
		gagal += 1


func _bingkai(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


func _ready() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	main.set("bertahap", false)
	add_child(main)
	await _bingkai(10)
	var g := GameState
	var ar: Armada = main.armada
	g.speed = 1.0
	g.lahan_milik = 4
	g.pikap = 1
	g.kotak = 60
	main.ladang.atur_lahan()
	main.tani.muatan.pasang_pikap()
	g.uang = 5000
	g.station_hours = 24.0 * 4 + 18.5
	main.player.pindah(231.5, 7286.0, 90.0)
	main.peta.perbarui(main.player.global_position, true)
	main.tani.beli("armada")
	main.tani.beli("armada")
	main.tani.beli("armada")
	cek("dua pikap bersopir terbeli, tidak lebih", g.armada.size() == 2 and g.uang == 2600 and ar.truk.size() == 2 and main.lalu.titipan.size() == 2, "%d %d" % [g.armada.size(), g.uang])
	ar.ganti_tujuan(1)                                    # pabrik -> tidak mengantar
	cek("tujuan bisa dimatikan", g.armada[1]["tujuan"] == "", str(g.armada[1]))
	g.stok = {"jagung": 20 * 48, "gandum": 12 * 48}
	await _bingkai(40)
	cek("malam tidak berangkat", g.armada[0]["fase"] == 0 and Usaha.jml_kotak(g.stok) == 32)
	g.jump(g.ke_pagi(), "Tidur")
	await _bingkai(20)
	cek("pagi berangkat dengan 16 kotak", g.armada[0]["fase"] > 0 and Usaha.jml_kotak(g.armada[0]["muat"]) == 16 and Usaha.jml_kotak(g.stok) == 16 and g.kotak_pakai() == 32, str(g.armada[0]))
	var tr: LaluLintas.Titip = ar.truk[0]
	var lama := 0
	var fase := 0
	var urut := []
	var dekat := 1e9
	var maju := 0.0
	var putar := 0.0
	var yaw := tr.arah()
	var k0 := tr.tengah()
	var w0: float = main.lalu._lewat
	var u0: int = g.uang
	while g.armada[0]["fase"] != 0 or urut.is_empty():
		await _bingkai(6)
		lama += 1
		if g.armada[0]["fase"] != fase:
			fase = g.armada[0]["fase"]
			urut.append(fase)
			print("  %5.1f s  fase %d  s %.1f za %.1f  arah %.0f  %s" % [lama * 0.1, fase, tr.tengah().x, tr.tengah().y, rad_to_deg(tr.arah()), ar.keadaan(0)])
		if main.lalu._tugas < 0 and main.lalu._lewat > w0 + 0.05:      # laju menurut jam simulasinya, bukan bingkai uji
			maju = maxf(maju, (tr.tengah().distance_to(k0) - 0.4) / (main.lalu._lewat - w0))
			putar = maxf(putar, absf(angle_difference(yaw, tr.arah())) / (main.lalu._lewat - w0))
			yaw = tr.arah()
			k0 = tr.tengah()
			w0 = main.lalu._lewat
		if tr.lajur and main.lalu._tugas < 0:
			for j in range(tr.lajur.n):
				if tr.lajur.ada[j]:
					var x := absf(fposmod(tr.lajur.u[j] - (tr.u - 1.775) + tr.lajur.pj * 0.5, tr.lajur.pj) - tr.lajur.pj * 0.5)
					dekat = minf(dekat, x - tr.lajur.pan[j] * 0.5 - 2.65)
		if lama > 6000:
			break
	cek("urutan langkah lengkap", urut == [1, 2, 3, 4, 5, 6, 7, 8, 0], "%s dalam %.0f detik" % [urut, lama * 0.1])
	cek("gerak mulus: tidak melompat, tidak berputar mendadak", maju < 15.5 and putar < 1.6, "%.1f m/detik, %.2f rad/detik" % [maju, putar])
	cek("tidak menyentuh mobil lain di lajurnya", dekat > 0.3, "%.1f m" % dekat)
	cek("pabrik membayar, upah sopir dipotong", g.uang - u0 == 16 * 48 * 2 - 40 or g.uang - u0 == 12 * 48 * 3 + 4 * 48 * 2 - 40, "%d" % (g.uang - u0))
	cek("kotak kosong kembali", Usaha.jml_kotak(g.armada[0]["muat"]) == 0 and g.kotak_pakai() == 16)
	cek("parkir di tempatnya lagi", tr.tengah().distance_to(Armada.PARKIR[0]) < 1.5, str(tr.tengah()))
	# ---------- lompatan waktu ----------
	g.jual_hari = {}
	g.armada[0]["tujuan"] = "pasar"
	g.stok = {"jagung": 16 * 48}
	g.station_hours = 24.0 * 8 + 6.99
	await _bingkai(80)
	cek("ke pasar hanya yang mau dibeli: 8 kotak", Usaha.jml_kotak(g.armada[0]["muat"]) == 8 and Usaha.jml_kotak(g.stok) == 8, str(g.armada[0]))
	u0 = g.uang
	g.jump(3.0, "uji")
	await _bingkai(6)
	cek("tiga jam kemudian masih di jalan trem", g.armada[0]["fase"] == 3 and tr.lajur != null and tr.tengah().y < 6500.0 and g.uang == u0, "za %.0f" % tr.tengah().y)
	var za := tr.tengah().y
	# ---------- simpanan di tengah jalan ----------
	main.simpan()
	g.armada = []
	ar.pulihkan()
	cek("tanpa armada tidak ada pikap", main.lalu.titipan.is_empty())
	main.muat()
	await _bingkai(6)
	cek("simpanan: pikap tetap di jalan beserta isinya", g.armada.size() == 2 and g.armada[0]["fase"] == 3 and absf(ar.truk[0].tengah().y - za) < 40.0 and Usaha.jml_kotak(g.armada[0]["muat"]) == 8, "za %.0f, %.0f" % [ar.truk[0].tengah().y, za])
	g.jump(7.0, "uji")
	await _bingkai(4)
	cek("tujuh jam lagi: terjual 8 kotak, sedang pulang", g.uang == u0 + 8 * 48 * 3 - 40 and g.armada[0]["fase"] >= 6, "%d %s" % [g.uang - u0, g.armada[0]])
	g.jump(12.0, "Tidur")
	await _bingkai(4)
	cek("sudah pulang", g.armada[0]["fase"] == 0 and ar.truk[0].tengah().distance_to(Armada.PARKIR[0]) < 1.5, str(g.armada[0]))
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
