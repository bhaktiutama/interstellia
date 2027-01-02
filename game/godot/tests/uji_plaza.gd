extends Node
## Uji plaza (tanpa layar): tidak ada benda yang menimpa pohon, tiang, atau bangku peta; setiap orang berdiri di tempat kosong; tiap plaza ramai pada siang hari.
##   godot --headless --path game/godot res://tests/uji_plaza.tscn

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
	var o := Orang.new()
	var al := AlunOrang.new()
	al.pasang(p, o)
	cek("delapan plaza dikenali", al._alun.size() == 8 and Plaza.orang.size() == 8, "%d" % al._alun.size())
	# kotak milik plaza = yang didaftarkan plaza.gd; sisanya dari peta
	var q := p._kol_data
	var milik := {}
	for no in range(Plaza.SUSUNAN.size()):
		var c: Vector2 = Plaza.SUSUNAN[no]["c"]
		for x in Plaza.SUSUNAN[no]["isi"]:
			for k in Plaza.PADAT.get(x[0], []):
				var w := Plaza._dunia(c + Vector2(x[1], x[2]), deg_to_rad(float(x[3])), k[0], k[1])
				for i in p._kol.get(Vector2i(posmod(int(floor(w.x / Peta.SEL_KOL)), 98), int(w.y / Peta.SEL_KOL)), PackedInt32Array()):
					if absf(Stasiun.bungkus(q[i * 5] - w.x)) < 0.01 and absf(q[i * 5 + 1] - w.y) < 0.01:
						milik[i] = [no, x]
	var timpa := 0
	for i: int in milik:
		for a in [-1, 0, 1]:
			for b in [-1, 0, 1]:
				for j in p._kol.get(Vector2i(posmod(int(floor(q[i * 5] / Peta.SEL_KOL)) + a, 98), int(q[i * 5 + 1] / Peta.SEL_KOL) + b), PackedInt32Array()):
					if milik.get(j, [-1, null])[1] == milik[i][1]:
						continue
					if absf(Stasiun.bungkus(q[i * 5] - q[j * 5])) < q[i * 5 + 2] + q[j * 5 + 2] + 0.05 and absf(q[i * 5 + 1] - q[j * 5 + 1]) < q[i * 5 + 3] + q[j * 5 + 3] + 0.05 and q[j * 5 + 2] < 12.0:
						timpa += 1
						print("   menimpa: ", milik[i], " dengan ", milik.get(j, "peta"), " di ", Vector2(Stasiun.bungkus(q[j * 5]), q[j * 5 + 1]) - Plaza.SUSUNAN[milik[i][0]]["c"])
	cek("benda plaza tidak menimpa apa pun", timpa == 0, "%d" % timpa)
	# pohon (batang dan tajuk rendah) di dalam plaza
	for no in range(8):
		var c: Vector2 = Plaza.SUSUNAN[no]["c"]
		var dlm := 0
		for f in Plaza.orang[no][1]:
			for i in p._kol.get(Vector2i(posmod(int(floor(f["s"] / Peta.SEL_KOL)), 98), int(f["za"] / Peta.SEL_KOL)), PackedInt32Array()):
				if f["naik"] == 0.0 and not f["pose"] in [2, Orang.MAKAN] and absf(Stasiun.bungkus(q[i * 5] - f["s"])) < q[i * 5 + 2] + 0.12 and absf(q[i * 5 + 1] - f["za"]) < q[i * 5 + 3] + 0.12:
					dlm += 1
					print("   orang di dalam benda: ", Vector2(Stasiun.bungkus(f["s"]) - c.x, f["za"] - c.y), " ", milik.get(i, "peta"))
		al._t = 0.0
		al.perbarui(0.1, Vector3(c.x, c.y, 1.0), 13.0, 0.0)
		var siang := o.tamu_alun.size()
		var giat := o.tamu_alun.filter(func(t): return t[3] >= Orang.GITAR).size()
		al._t = 0.0
		al.perbarui(0.1, Vector3(c.x, c.y, 1.0), 4.0, 0.0)
		cek("plaza %d ramai dan rapi" % (no + 1), dlm == 0 and siang > 24 and giat >= 4 and o.tamu_alun.size() < siang / 2, "siang %d orang, %d berkegiatan, pukul 4 %d" % [siang, giat, o.tamu_alun.size()])
	o.free()
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit()
