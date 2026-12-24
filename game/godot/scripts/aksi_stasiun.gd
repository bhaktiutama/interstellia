class_name AksiStasiun
extends Node3D
## Aksi E di tempat umum stasiun: trem, bus, bangku, lift, dek menara, plakat. Urutannya sama dengan versi web (copper3.md 2.12).

signal pesan(teks: String)
signal buka_tujuan(jalur, i: int)

const PLAKAT := [[303.0, 7291.0, 4.0, "Baca plakat", "Museum Cooper Farm. Replika rumah pertanian keluarga Cooper, dipindahkan ke stasiun sebagai museum."],
		[40.70, 663.79, 3.5, "Baca plakat air mancur Coriolis", "Air Mancur Coriolis. Semburan tengah naik lurus 10 m/s sampai sekitar 5,1 m, tetapi mendarat sekitar 1,37 m searah putaran stasiun (semburan kecil 6 m/s: 0,30 m)."]]

var peta: Peta
var pemain
var trem: Trem
var lalu: LaluLintas
var hub: Hub
var pelabuhan: Pelabuhan
var rel: Rel
var duduk: Tumpangan                                      # di bangku
var naik_bus: LaluLintas.Bus
var _bangku := {}
var _kursi_bus: Tumpangan


func pasang(p: Peta, pl, t: Trem, l: LaluLintas, h: Hub) -> void:
	peta = p
	pemain = pl
	trem = t
	lalu = l
	hub = h


func _jarak(s: float, za: float) -> float:
	var k := Stasiun.koord(pemain.global_position)
	return Vector2(Stasiun.bungkus(k.x - s), k.y - za).length()


## [kunci, tulisan], kosong bila tidak ada.
func aksi() -> Array:
	var k := Stasiun.koord(pemain.global_position)
	if trem.naik:
		return ["turun_trem", "Turun di %s" % _halte_kini()] if trem.diam > 0.0 else ["", "Trem menuju %s, %d km/jam" % [trem.berikut(), int(trem.laju * 3.6)]]
	if naik_bus:
		return ["turun_bus", "Turun di halte %s" % naik_bus.lajur.halte[naik_bus.si][1]] if naik_bus.kini[4] > 0.5 else ["", "Bus %s, berikutnya halte %s" % [LaluLintas.JALUR_BUS[naik_bus.jalur][2], naik_bus.lajur.halte[naik_bus.si][1]]]
	if rel.j:
		return rel.aksi()
	if pelabuhan.aktif():
		return pelabuhan.aksi()
	if pelabuhan.perjalanan and hub.di_kabin:
		return ["ke_dermaga", "Langsung ke pilihan wahana (lift %d m lagi)" % int(hub.r)]
	if hub.di_kabin:
		return ["", "Lift: %d m dari tanah, %d m/s, sisa %d detik" % [int(Stasiun.R - hub.r), int(hub.laju), int(hub.sisa_waktu())]]
	if hub.melayang:
		return ["kapsul", "Naik kapsul terowongan ke dermaga"] if hub.dekat_kapsul() else (["lift_turun", "Turun dengan lift ke tanah"] if hub.dekat_kabin() else [])
	if duduk:
		return ["berdiri", "Berdiri"]
	if pemain.kendaraan:
		return []
	if hub.di_dek:
		return ["dek_turun", "Turun ke lobi menara"] if k.z > 100.0 else []
	var lt := rel.dekat_layar()
	if not lt.is_empty():
		return ["rel_layar", "Layar %s: pilih tujuan dari %s" % [lt[0].nama, lt[0].st[lt[1]]["nama"]]]
	if trem.dekat(k.x, k.y):
		return ["trem", "Naik trem (berikutnya: %s)" % trem.berikut()]
	var b := _bus_dekat(k)
	if b:
		return ["bus", "Naik bus Lingkar %s" % LaluLintas.JALUR_BUS[b.jalur][2]]
	for q in PLAKAT:
		if _jarak(q[0], q[1]) < q[2]:
			return ["plakat", q[3]]
	if _jarak(Pelabuhan.GERBANG.x, Pelabuhan.GERBANG.y) < 4.0:
		return ["gerbang", "Gerbang B1: lift ke hub, terowongan, lalu wahana (otomatis)"]
	if _jarak(Hub.S, Hub.ZA) < 8.0:
		return ["lift", "Naik lift ke sumbu"]
	if absf(Stasiun.bungkus(k.x - Hub.DEK.x)) < 6.0 and absf(k.y - Hub.PINTU_DEK) < 4.0:
		return ["dek", "Naik ke dek pandang menara (175 m)"]
	if not bangku(k).is_empty():
		return ["duduk", "Duduk"]
	return []


func _halte_kini() -> String:
	var b := ""
	var d := 1e9
	for q in Trem.HALTE:
		if absf(q[0] - trem.za) < d:
			d = absf(q[0] - trem.za)
			b = q[1]
	return b


func lakukan() -> bool:
	var a := aksi()
	if a.is_empty():
		return false
	var k := Stasiun.koord(pemain.global_position)
	if pelabuhan.aktif():
		pelabuhan.lakukan(a[0])
		return true
	match a[0]:
		"trem":
			trem.masuk(pemain, k.y)
			trem.tumpang.tombol_lain = _tombol_naik
		"turun_trem":
			trem.keluar()
		"bus":
			_naik(_bus_dekat(k))
		"turun_bus":
			_turun_bus()
		"plakat":
			for q in PLAKAT:
				if _jarak(q[0], q[1]) < q[2]:
					pesan.emit(q[4])
		"rel_layar":
			var lt := rel.dekat_layar()
			buka_tujuan.emit(lt[0], lt[1])
		"gerbang":
			pelabuhan.mulai_perjalanan()
		"ke_dermaga":
			pelabuhan.ke_dermaga()
		"kapsul":
			hub.lepas()
			pelabuhan.masuk_kapsul(-1)
		"lift":
			hub.berangkat(true)
		"lift_turun":
			hub.turun()
		"dek":
			hub.ke_dek(true)
		"dek_turun":
			hub.ke_dek(false)
		"duduk":
			var q := bangku(k)
			duduk = Tumpangan.new()
			add_child(duduk)
			var t := Stasiun.di(q["s"], q["za"], q["h"], q["hd"])
			duduk.tombol_lain = _tombol_naik
			duduk.mulai(pemain, func(): return t, Vector3(0, 1.15, 0), 0.0, -0.08)
			duduk.set_meta("q", q)
		"berdiri":
			berdiri()
		"":
			return true
	return true


## E dan tombol gerak ketika duduk atau menumpang.
func _tombol_naik(t: int) -> bool:
	if t == KEY_E:
		lakukan()
	elif duduk and t in [KEY_W, KEY_A, KEY_S, KEY_D]:
		berdiri()
	elif t == KEY_V and naik_bus:
		_kursi_bus.ganti_kamera()
		naik_bus.simpul.kaca.set_shader_parameter("dalam", 0.0 if _kursi_bus.luar else 1.0)
		pesan.emit("Kamera: luar bus" if _kursi_bus.luar else "Kamera: mata penumpang")
	return true


func berdiri() -> void:
	if duduk == null:
		return
	var q: Dictionary = duduk.get_meta("q")
	duduk.turun(q["s"] + sin(q["hd"]) * 0.6, q["za"] + cos(q["hd"]) * 0.6)
	duduk.queue_free()
	duduk = null


## Bangku kota, halte bus, halte trem, kursi kafe, dan bibir air mancur dalam 1,2 m.
func bangku(k: Vector3) -> Dictionary:
	var r := {}
	var bd := 1.2
	var coba: Array = []
	for u: Dictionary in peta.perabot._isi["p_bench"].values():
		for c: Vector2i in u:
			if absf(Stasiun.bungkus((c.x + 0.5) * PerabotKota.UBIN - k.x)) < 13.0 and absf((c.y + 0.5) * PerabotKota.UBIN - k.y) < 13.0:
				coba.append([u[c][0], [-0.45, 0.45], 0.05])
	if _bangku.is_empty():
		_bangku["halte"] = [peta._set["p_busStop"]["data"], [-0.72, 0.0, 0.72], -0.45]
		_bangku["kafe"] = [peta._set["p_cafeChair"]["data"], [0.0], 0.0]
		_bangku["terminal"] = [TerminalDalam.kursi, [-0.66, 0.0, 0.66], 0.02]
	coba.append_array(_bangku.values())
	for q in coba:
		var d: PackedFloat32Array = q[0]
		for i in range(0, d.size(), 16):
			var o := Vector3(d[i + 3], d[i + 7], d[i + 11])
			if o.distance_squared_to(pemain.global_position) > 16.0:
				continue
			var bs := Basis(Vector3(d[i], d[i + 4], d[i + 8]), Vector3(d[i + 1], d[i + 5], d[i + 9]), Vector3(d[i + 2], d[i + 6], d[i + 10]))
			for x in q[1]:
				var w := Stasiun.koord(o + bs * Vector3(x, 0, q[2]))
				var j := Vector2(Stasiun.bungkus(w.x - k.x), w.y - k.y).length()
				if j < bd:
					bd = j
					var up := Stasiun.atas(o)
					r = {"s": w.x, "za": w.y, "h": w.z, "hd": atan2(bs.z.dot(Vector3(up.y, -up.x, 0.0)), bs.z.z)}
	for h in Trem.HALTE:
		for z in [-0.9, 0.9]:
			var j := Vector2(Stasiun.bungkus(5.5 - k.x), h[0] + z - k.y).length()
			if j < bd:
				bd = j
				r = {"s": 5.5, "za": h[0] + z, "h": 0.35, "hd": -PI * 0.5}
	var f := Vector2(Stasiun.bungkus(k.x - 40.70), k.y - 657.39)
	var jr := f.length()
	if jr > 3.9 and jr < 5.8 and absf(jr - 4.5) < bd:
		r = {"s": 40.70 + f.x / jr * 4.5, "za": 657.39 + f.y / jr * 4.5, "h": 0.08, "hd": atan2(f.x, f.y)}
	return r


func _bus_dekat(k: Vector3) -> LaluLintas.Bus:
	for B in lalu.bus:
		if B.kini.is_empty() or B.kini[4] < 1.2:
			continue
		for z in [4.75, -0.5]:
			var ds := Stasiun.bungkus(k.x - (B.kini[0] + z * B.dir))
			var dz: float = k.y - (B.kini[1] - 1.3 * B.dir)
			if Vector2(ds, dz).length() < 3.8:
				return B
	return null


func _naik(B: LaluLintas.Bus) -> void:
	naik_bus = B
	_kursi_bus = Tumpangan.new()
	add_child(_kursi_bus)
	_kursi_bus.goyang = 1.4
	_kursi_bus.tombol_lain = _tombol_naik
	_kursi_bus.mulai(pemain, func(): return B.simpul.transform, Vector3(0.93, 1.58, 1.42), 0.35, -0.05)
	B.simpul.kaca.set_shader_parameter("dalam", 1.0)


func _turun_bus() -> void:
	var B := naik_bus
	naik_bus = null
	B.simpul.kaca.set_shader_parameter("dalam", 0.0)
	_kursi_bus.turun(B.kini[0] - 0.5 * B.dir, B.kini[1] - 2.22 * B.dir)
	_kursi_bus.queue_free()


## Lepas dari apa pun yang sedang dinaiki, dipanggil sebelum pindah tempat.
func lepas() -> void:
	if trem.naik:
		trem.keluar()
	if naik_bus:
		_turun_bus()
	berdiri()
	rel.batal()
	hub.batal()
	pelabuhan.batal()
