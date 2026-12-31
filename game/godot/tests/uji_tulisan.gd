extends Node
## Semua tulisan di dunia game harus Inggris, apa pun bahasa menunya; menu tetap dua bahasa.
## godot --headless --path game/godot --fixed-fps 60 res://tests/uji_tulisan.tscn

var main
var gagal := 0


func cek(nama: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + nama + ("  (%s)" % ket if ket != "" else ""))
	gagal += 0 if ok else 1


func _bingkai(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


func _ready() -> void:
	Setelan.isi["bahasa"] = "id"
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _bingkai(4)
	main.layar.buka("")
	# kata Indonesia = kata di kunci kamus yang tidak pernah muncul di sisi Inggris
	Bahasa._siapkan()
	var pisah := RegEx.create_from_string("[A-Za-z]{3,}")
	var indo := {}
	var ing := {}
	for k in Bahasa._en:
		for m in pisah.search_all(String(Bahasa._en[k]).to_lower()):
			ing[m.get_string()] = true
	for k in Bahasa._en:
		for m in pisah.search_all(String(k).to_lower()):
			if not ing.has(m.get_string()):
				indo[m.get_string()] = true
	for w in ["toko", "apotek", "bengkel", "sekolah", "sakit", "rumah", "pasar", "ladang", "taman", "kairo", "ukraina", "tengah", "barat", "lingkar", "stasiun", "dermaga", "pilih", "tujuan", "tamu", "babak", "gerbang", "naik", "tiba"]:
		indo[w] = true
	var lihat := {}
	var periksa := func(s: String) -> void: lihat[s.strip_edges()] = true
	var titik := [[300.0, 7281.0], [30.0, 846.0], [40.7, 657.0], [110.0, 218.0], [64.0, 1053.0], [6.0, 2125.0], [6.0, 2950.0], [6.0, 6650.0], [3163.0, 405.0], [3163.0, 3905.0], [25.0, 7975.0], [3171.0, 7975.0], [4382.0, 1625.0]]
	var tanda := titik.duplicate()
	for q in main.sipil.sekolah.slice(0, 6) + main.sipil.rumah_sakit.slice(0, 6):
		tanda.append([q[0], q[1] - 20.0])
	for q in tanda:
		main.player.pindah(q[0], q[1], 180.0, 0.0)
		main.peta.perbarui(main.player.global_position, true)
		await _bingkai(50)
		for n in main.find_children("*", "Label3D", true, false):
			periksa.call(n.text)
		periksa.call(main.nama_tempat(main.player.global_position))
	for l in main.lalu.lajur:
		for h in l.halte:
			periksa.call(Nama.t(h[1]))
	for q in Trem.HALTE:
		periksa.call(Nama.t(q[1]))
	for q in PetaM.TANDA:
		periksa.call(Bahasa.t(q[1]))
	for d in main.peta.h["distrik"]:
		periksa.call(Nama.t(String(d["name"]).to_upper()))
	for i in 6:
		main.pelabuhan._T += 60.0
		for b in main.pelabuhan.papan():
			for s in b:
				periksa.call(Nama.t(str(s)))
	for s in main.rumah.SALURAN:
		periksa.call(Nama.t(s))
	var sisa := []
	for s: String in lihat:
		for m in pisah.search_all(s.to_lower()):
			if indo.has(m.get_string()):
				sisa.append(s)
				break
	cek("tulisan dunia semuanya Inggris saat menu Indonesia", lihat.size() > 120 and sisa.is_empty(), "%d tulisan; tertinggal %s" % [lihat.size(), sisa])
	var kurang := []                                      # papan bergambar dari peta.bin yang harus sudah diganti gambar Inggris
	for i in [0, 15, 16, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 55]:
		var t: Texture2D = load("res://assets/kota/papan_peta/tex%d.png" % i) if ResourceLoader.exists("res://assets/kota/papan_peta/tex%d.png" % i) else null
		if t == null or not t.get_image().has_mipmaps() or main.peta._gambar("tex%d" % i, true) != t:
			kurang.append(i)
	cek("papan bergambar dari web sudah versi Inggris", kurang.is_empty(), str(kurang))
	var id := Bahasa.t("Setelan") + Bahasa.t("Naik trem") + Bahasa.t("Turun di %s" % "Pasar New York")
	cek("menu dan ajakan tetap Indonesia, nama tempatnya Inggris", id == "SetelanNaik tremTurun di New York Market", id)
	Setelan.isi["bahasa"] = "en"
	cek("menu Inggris tetap jalan", Bahasa.t("Setelan") == "Settings" and Bahasa.t("Turun di Pasar New York").ends_with("New York Market"), Bahasa.t("Turun di Pasar New York"))
	Setelan.isi["bahasa"] = "id"
	if OS.get_cmdline_user_args().has("--daftar"):
		print("LETAK sekolah ", main.sipil.sekolah.slice(0, 3), " rumah sakit ", main.sipil.rumah_sakit.slice(0, 2), " halte ", main.lalu.lajur.filter(func(l): return not l.halte.is_empty())[0].halte.slice(0, 2))
		for s in lihat:
			print("TULISAN ", s.c_escape())
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(int(gagal > 0))
