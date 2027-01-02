extends Node
## Uji isi gedung (tanpa layar): setiap gedung berlobi bisa dimasuki, lift bisa dicapai dari pintu, dan lantai atasnya bisa dijelajahi.
##   godot --headless --path game/godot res://tests/uji_gedung.tscn

var gagal := 0


func cek(n: String, ok: bool, info := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("" if info == "" else "  (" + info + ")"))
	if not ok:
		gagal += 1


## Luas yang terjangkau dari titik a (petak 20 cm); [jumlah, kotak terjangkau]
func jelajah(gd: GedungDalam, L: Dictionary, g: Dictionary, a: Vector2) -> Dictionary:
	var lihat := {}
	var antre := [Vector2i(roundi(a.x * 5.0), roundi(a.y * 5.0))]
	lihat[antre[0]] = true
	while not antre.is_empty():
		var q: Vector2i = antre.pop_back()
		for e in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var v: Vector2i = q + e
			if not lihat.has(v) and v.y >= 0 and gd.boleh(L, Vector2(v) * 0.2, g) > 0:
				lihat[v] = true
				antre.append(v)
	return lihat


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 0.0
	GameState.station_hours += fposmod(12.0 - GameState.jam(), 24.0)
	var kt: KotaDekat = main.peta.kota
	var gd := kt.dalam
	var berlobi := 0
	var masuk := 0
	var tanpa_lift := 0
	var buntu := []
	var hitung := {}
	var contoh := {}
	for no in range(kt.gedung.size()):
		var x := kt.gedung[no]
		if x.g == 14 or not GedungDalam.berlobi(x):
			continue
		berlobi += 1
		var r := GedungDalam.rencana(kt, x, no)
		if r.is_empty():
			continue
		masuk += 1
		hitung[x.kw] = hitung.get(x.kw, 0) + 1
		var tr := GedungDalam.kerangka(x, r)
		var nx := maxi(1, int((r["W"] - 2.0 * GedungDalam.TEPI) / GedungDalam.SEL))
		var nz := maxi(1, int((r["D"] - 2.0 * GedungDalam.TEPI) / GedungDalam.SEL))
		var cx := clampi(int((r["px"] + r["W"] * 0.5) / r["W"] * nx), 0, nx - 1)
		var L := gd._lantai(x, tr, r["W"], r["D"], GedungDalam._denah_lobi(nx, nz, cx, x.n, r["D"]), GedungDalam.tema(x), x.n, 0.03, true)
		var g := {"r": r, "pintu": Vector2(r["px"], 0.0), "L": L, "x": x}
		var jl := jelajah(gd, L, g, Vector2(r["px"], 0.6))
		var lf: Vector3 = L["lift"]
		var k := Stasiun.koord(tr * Vector3(r["px"], 0, 3.0))
		if lf == Vector3.ZERO:
			tanpa_lift += 1
		elif not jl.has(Vector2i(roundi(lf.x * 5.0), roundi(maxf(lf.z - 0.75, 0.42) * 5.0))):
			if buntu.size() == 2:
				for zz in range(0, int(L["D"] * 5.0)):
					var b := ""
					for xx in range(int(-L["W"] * 5.0), int(L["W"] * 5.0) + 1):
						b += "L" if Vector2i(xx, zz) == Vector2i(roundi(lf.x * 5.0), roundi(maxf(lf.z - 0.75, 0.42) * 5.0)) else ("." if jl.has(Vector2i(xx, zz)) else "o" if gd.boleh(L, Vector2(xx, zz) * 0.2, g) > 0 else "#")
					print(b)
				print(L["sel"], lf)
			buntu.append("no %d %dx%d W %.1f D %.1f luas %d di %.0f:%.0f" % [no, nx, nz, r["W"], r["D"], jl.size(), Stasiun.bungkus(k.x), k.y])
		if nx * nz >= 4 and not contoh.has([x.kw, x.g]):
			contoh[[x.kw, x.g]] = "%.1f:%.1f %dx%d" % [Stasiun.bungkus(k.x), k.y, nx, nz]
	print("berlobi ", berlobi, " bisa dimasuki ", masuk, " tanpa lift ", tanpa_lift, " per kawasan ", hitung)
	print("contoh ", contoh)
	for b in buntu.slice(0, 12):
		print("  buntu ", b)
	var tanpa := 0
	for no in range(kt.gedung.size()):
		var x := kt.gedung[no]
		if x.g != 14 and GedungDalam.berlobi(x) and x.za < 600.0 and absf(x.s) < 480.0:
			var r := GedungDalam.rencana(kt, x, no)
			if not r.is_empty() and minf(x.w, x.d) > 11.5 and gd.perhentian({"x": x, "r": r}).size() < 2:
				tanpa += 1
	print("gedung besar di New York yang liftnya tidak ke mana-mana: ", tanpa)
	cek("sebagian besar gedung berlobi bisa dimasuki", masuk > berlobi * 0.7, "%d dari %d" % [masuk, berlobi])
	cek("lift tercapai dari pintu", buntu.is_empty(), "%d buntu" % buntu.size())
	# lantai atas satu gedung tiap kawasan
	for c in [Vector2(38.3, 704), Vector2(221.5, 286.2), Vector2(-298.5, 346.9)]:
		main.player.pindah(c.x, c.y, 0.0)
		kt.perbarui(main.player.global_position, true)
		gd.perbarui(0.0, main.player.global_position, 26.0, kt._aktif.keys(), kt._lobi)
		gd.detak(0.5)
		var g := gd._dekat(main.player.global_position, 40.0)
		cek("gedung di %s terpasang" % c, not g.is_empty())
		if g.is_empty():
			continue
		# jalan kaki dari trotoar lewat pintu, lalu naik lift dengan tombol E
		var tr: Transform3D = g["L"]["tr"]
		var luar := Stasiun.koord(tr * Vector3(g["r"]["px"], 0, 3.2))
		var ke := -tr.basis.z
		var at := Stasiun.atas(tr.origin)
		main.player.pindah(luar.x, luar.y, rad_to_deg(atan2(ke.dot(Vector3(at.y, -at.x, 0.0)), ke.z)))
		for f in range(30):
			await get_tree().physics_frame
		var q_awal := GedungDalam.lokal(g["L"], main.player.global_position)
		main.player.gerak_uji = Vector2(0, -1)
		for f in range(260):
			await get_tree().physics_frame
			if not gd.kini.is_empty() and GedungDalam.lokal(g["L"], main.player.global_position).y > 2.2:
				break
		main.player.gerak_uji = Vector2.ZERO
		cek("berjalan masuk lewat pintu", not gd.kini.is_empty(), "%s, pintu di %.2f, daun %.2f, mulai %s" % [GedungDalam.lokal(g["L"], main.player.global_position), g["r"]["px"], g["sudut"], q_awal])
		if not gd.kini.is_empty():
			var lf: Vector3 = g["L"]["lift"]
			main.player.global_position = tr * Vector3(lf.x, GedungDalam._tinggi(g["L"], Vector2(lf.x, lf.z - 0.7)), -(lf.z - 0.7))
			await get_tree().physics_frame
			var ak := gd.aksi()
			cek("ajakan lift muncul", not ak.is_empty(), str(ak))
			if not ak.is_empty() and gd.lakukan():
				for f in range(200):
					await get_tree().process_frame
				cek("lift sampai di lantai atas", not gd.lantai["dasar"], "tinggi %.1f" % Stasiun.koord(main.player.global_position).z)
				var og := gd.orang(1.0, 1.0)
				print("orang ", og.size(), " jam ", gd.jam, " tempat ", gd.lantai["orang"].size(), " ", og.slice(-2))
				cek("orang ada di lantai itu", og.any(func(o) -> bool: return o[8] > 3.0))
				for k in range(3):
					if gd.lantai["dasar"]:
						break
					gd.lakukan()
					for f in range(200):
						await get_tree().process_frame
				cek("lift kembali ke lobi", gd.lantai["dasar"])
			var pt: Vector2 = g["pintu"]
			main.player.global_position = tr * Vector3(pt.x, GedungDalam._tinggi(g["L"], Vector2(pt.x, 1.0)), -1.0)
			var kl := Stasiun.koord(main.player.global_position)
			main.player.arah = atan2((-ke).dot(Vector3(at.y, -at.x, 0.0)), (-ke).z)
			main.player._tegakkan()
			main.player.gerak_uji = Vector2(0, -1)
			for f in range(200):
				await get_tree().physics_frame
				if gd.kini.is_empty():
					break
			main.player.gerak_uji = Vector2.ZERO
			cek("berjalan keluar ke trotoar", gd.kini.is_empty())
		for i in range(gd.perhentian(g).size()):
			gd.taruh(g, i)
			var L: Dictionary = gd.lantai
			var q := GedungDalam.lokal(L, main.player.global_position)
			var jl := jelajah(gd, L, g, q)
			var d: MeshInstance3D = (L["induk"] if L.has("induk") else g["induk"]).get_node_or_null("Dinding")
			cek("lantai %s bisa dijelajahi" % gd.perhentian(g)[i]["nama"], jl.size() > 120, "%d petak, %dx%d, dinding %d segitiga, orang %d" % [jl.size(), L["nx"], L["nz"], d.mesh.surface_get_array_index_len(0) / 3 if d else 0, gd.orang(1.0, 1.0).size()])
		gd.keluar()
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(gagal)
