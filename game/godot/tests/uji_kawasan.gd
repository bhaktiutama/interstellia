extends Node
## Uji kawasan bergaya khusus di New York (scripts/kawasan.gd, docs/app/kawasan-new-york.md):
##   godot --headless --path game/godot res://tests/uji_kawasan.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


func _ready() -> void:
	Setelan.uji = true
	var p := Peta.new()
	add_child(p)
	p.muat()
	var kt := p.kota
	var kw := p.kawasan
	# tengara dan tempat yang harus tetap seperti versi web
	var bersih := true
	for q in [["alun-alun", 40.7, 657.0], ["menara ikon", 95.6, 539.0], ["apartemen pemain", -205.7, 534.8], ["rumah sakit", 410.0, 660.0], ["toko GROCER", 34.0, 861.0], ["pasar", 64.0, 1053.0], ["halte trem", 0.0, 625.0]]:
		var k := maxf(Kawasan.kadar(0, q[1], q[2]), Kawasan.kadar(1, q[1], q[2]))
		if k > 0.0:
			bersih = false
			print(q[0], " ", k)
	cek("tengara kota di luar kedua kawasan", bersih)
	# bangunan tidak pindah dan tidak berubah ukuran
	var asli := p.blok("gedung_flat.b").to_float32_array()
	var kini: PackedFloat32Array = p._set["gedung_flat"]["data"]
	var geser := 0
	for x in kt.gedung:
		if x.kw > 0:
			for i in range(12):
				if asli[x.i * 20 + i] != kini[x.i * 20 + i]:
					geser += 1
	cek("letak dan ukuran bangunan sama dengan versi web", geser == 0, "%d angka berbeda" % geser)
	# peralihan bertahap: bagian bergaya baru turun menurut kadar, tidak ada garis batas
	for j in range(2):
		var n := [0, 0, 0, 0]
		var b := [0, 0, 0, 0]
		for x in kt.gedung:
			if x.naik > 1.0 or not x.g in [0, 1, 2, 11, 12, 13] or x.za < 236.0:
				continue
			var k := Kawasan.kadar(j, x.s, x.za)
			if k <= 0.0:
				continue
			var i := 0 if k > 0.95 else 1 if k > 0.6 else 2 if k > 0.25 else 3
			n[i] += 1
			b[i] += 1 if x.kw == j + 1 else 0
		var r := []
		for i in range(4):
			r.append(float(b[i]) / maxf(n[i], 1.0))
		cek("peralihan kawasan %d bertahap" % (j + 1), r[0] > 0.95 and r[1] > r[2] and r[2] > r[3] and r[3] < 0.35, "bagian bergaya baru dari tengah ke tepi %.2f %.2f %.2f %.2f dari %s bangunan" % [r[0], r[1], r[2], r[3], n])
	# menara di atas podium segaya dengan podiumnya
	var beda := 0
	var tumpuk := 0
	for x in kt.gedung:
		if x.naik > 1.0 and x.g in Kawasan.G_KOTA and x.kw > 0:
			tumpuk += 1
			var ok := false
			for no: int in kt._petak.get(Vector2i(int(floor(x.s / 32.0)), int(floor(x.za / 32.0))), []):
				var y := kt.gedung[no]
				if y.naik < 1.0 and absf(x.s - y.s) <= y.w * 0.5 + 0.6 and absf(x.za - y.za) <= y.d * 0.5 + 0.6 and y.kw == x.kw:
					ok = true
			beda += 0 if ok else 1
	cek("menara segaya dengan podiumnya", beda == 0 and tumpuk > 20, "%d dari %d berbeda" % [beda, tumpuk])
	# papan dan bentangan di atas jalan tidak mengganggu mobil, bus, dan pejalan
	var rendah := 0
	var total := 0
	var bawah := {"cy_kabel": -1.1, "cy_lentera": -1.35, "cy_jembatan": -0.5, "md_jembatan": -1.0}
	for nm in p._set:
		if not (nm.begins_with("cy_b_") or nm.begins_with("cy_s_") or nm.begins_with("md_n_") or nm.begins_with("md_g_") or bawah.has(nm)):
			continue
		var d: PackedFloat32Array = p._set[nm]["data"]
		for i in range(0, d.size(), 16):
			total += 1
			var h: float = Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11])).z + bawah.get(nm, -0.1)
			if h < (5.2 if bawah.has(nm) else 3.6):
				rendah += 1
	cek("papan dan bentangan cukup tinggi", rendah == 0 and total > 200, "%d dari %d terlalu rendah" % [rendah, total])
	# benda di kaki dinding tidak menutup toko yang bisa dimasuki
	var tutup := 0
	for nm in ["cy_mesin_a", "cy_mesin_bb", "cy_sampah", "cy_trafo", "md_bangku"]:
		var d: PackedFloat32Array = p._set[nm]["data"]
		for i in range(0, d.size(), 16):
			var k := Stasiun.koord(Vector3(d[i + 3], d[i + 7], d[i + 11]))
			var x := kw._pemilik(Stasiun.bungkus(k.x), k.y, 1.0)
			if x != null and x.g in [2, 12]:
				tutup += 1
	cek("benda di kaki dinding tidak di depan toko", tutup == 0, "%d" % tutup)
	# orang kawasan: ramai pada jamnya, tidak ada yang berjalan di dalam bangunan
	var og := Orang.new()
	var ko := KawasanOrang.new()
	ko.pasang(p, og)
	for q in [[0, 22.0, 10.0], [1, 13.0, 23.9]]:
		var tengah := Vector3(Kawasan.PUSAT[q[0]].x, Kawasan.PUSAT[q[0]].y, 1.7)
		ko._t = 0.0
		ko.perbarui(0.1, tengah, q[1], 0.0)
		var ramai := og.tamu_kawasan.size()
		var dalam := 0
		for w in range(40):
			ko.perbarui(0.5, tengah, q[1], 0.0)
			for o in og.tamu_kawasan:
				dalam += 1 if kw._atap(Stasiun.bungkus(o[0]), o[1], -1) > 0.5 else 0
		ko._t = 0.0
		ko.perbarui(0.1, tengah, q[2], 0.9)
		cek("orang kawasan %d ramai pada jamnya" % (q[0] + 1), ramai > 45 and og.tamu_kawasan.size() < ramai, "%d, saat sepi dan hujan %d" % [ramai, og.tamu_kawasan.size()])
		cek("tidak ada orang menembus bangunan di kawasan %d" % (q[0] + 1), dalam == 0, "%d" % dalam)
	og.free()
	# peta cahaya neon dipanggang dari letak papan yang sekarang
	var md := JSON.stringify(kw.cahaya).md5_text()
	cek("peta cahaya neon cocok dengan letak papan", FileAccess.get_file_as_string("res://assets/kota/neon.md5.txt").strip_edges() == md, "panggang ulang dengan game/ekspor/kawasan_neon.py")
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
