class_name HariTani
extends Node3D
## Satu hari di stasiun: tidur di Rumah Cooper, membawa peti panen, menjualnya di toko GROCER tepi New York, membeli benih,
## dan penunjuk langkah berikutnya yang dihitung dari keadaan ladang, bukan urutan tutorial. Rancangan: docs/app/gameplay-v2.md bagian 2, 3, dan 7 (G1).

signal pesan(teks: String)

const F := "res://assets/ladang/"
const RUMAH := Vector2(300.0, 7300.0)                     # pusat Rumah Cooper (s, za)
const RANJANG := Vector3(-5.55, 0.25, -2.35)              # di dalam rumah; kepala ke dinding -s
const BANGUN := Vector2(-4.1, -0.45)                      # berdiri di sini setelah bangun
const TOKO_DI := Vector2(33.9, 855.0)                     # gedung bata di tepi jalan trem; toko pojoknya GROCER
const NAMA_TOKO := "GROCER"
const KATA_TOKO := 25                                     # nomor kata papan nama (tulisan_kota.py)
const KASIR := Vector2(0.45, 3.0)                         # letak meja kasir di kerangka toko sudut
const PENJAGA := Vector2(-0.80, 3.18)
const T_GELAP := 2.5                                      # detik sampai jam melompat

var main
var peta: Peta
var pemain
var toko := {}                                            # toko tujuan antar, bentuknya sama dengan TokoIsi.ruang
var pintu_toko := Vector3.ZERO
var tidur := -1.0
var ringkas: PackedStringArray = []                       # isi kartu pagi
var _asal_tidur := Transform3D()
var _hadir: Node3D                                        # benda di toko
var _lampu: OmniLight3D
var _peti_toko: Array = []                                # peti yang sudah diantar, tampil di toko
var _bawa: Node3D
var _mm_bawa: Array = []
var _bawa_di := ""
var _tanda: Sprite3D
var _t := 0.0
var _langkah := {}
var _t_langkah := 0.0
var _kartu: Control
var _judul: Label
var _baris: Label


func pasang(m) -> void:
	main = m
	peta = m.peta
	pemain = m.player
	_pasang_ranjang()
	_cari_toko()
	_isi_toko()
	_buat_bawaan()
	_buat_tanda()
	_buat_kartu()
	GameState.time_jumped.connect(_catat_malam)


# ---------- benda ----------
func _pasang_ranjang() -> void:
	var d: DistrikCooper = main.cooper
	var n := d.aset("Ranjang", RUMAH.x, RUMAH.y, 0.0, F)
	n.global_transform = Stasiun.di(RUMAH.x, RUMAH.y, peta.tinggi(RUMAH.x, RUMAH.y)) * Transform3D(Basis(Vector3.UP, PI * 0.5), RANJANG)
	for g: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if g.visibility_range_end == 0.0 or g.visibility_range_end > 90.0:      # di dalam rumah, tidak terlihat dari jauh
			g.visibility_range_end = 90.0
	d._lantai(n, Vector3(0, 0.33, 0), Vector3(1.60, 0.66, 2.16))
	d._lantai(n, Vector3(1.10, 0.29, -0.84), Vector3(0.46, 0.58, 0.40))


## Toko tujuan: toko pojok dengan papan nama GROCER yang isinya memang bahan pangan. Dicari dari peta supaya letaknya selalu sama dengan kota.
func _cari_toko() -> void:
	var kt: KotaDekat = peta.kota
	var bd := 1e9
	for no in range(kt.gedung.size()):
		var x: KotaDekat.Gd = kt.gedung[no]
		if (x.g != 12 and x.g != 2) or x.naik > 1.0 or Vector2(Stasiun.bungkus(x.s - TOKO_DI.x), x.za - TOKO_DI.y).length() > 60.0:
			continue
		var dn := TokoIsi.denah(kt, x, no)
		for a: Vector2i in dn:
			if dn[a]["jenis"] != "sudut" or TokoIsi.kata(x, KotaDekat.nomor_toko(x, a.x, a.y)) != KATA_TOKO:
				continue
			var j := Vector2(Stasiun.bungkus(x.s - TOKO_DI.x), x.za - TOKO_DI.y).length() + (0.0 if a.x == 0 else 5.0)
			if j < bd:
				bd = j
				toko = TokoIsi.ruang(x, a, dn[a], dn)
	if toko.is_empty():
		push_warning("toko tujuan antar tidak ditemukan")
		return
	toko["buka"] = 1.0
	pintu_toko = toko["o"] + Stasiun.atas(toko["o"]) * 1.2


func _di(q: Vector2, y := 0.0) -> Vector3:
	return toko["tr"] * Vector3(q.x, y, -q.y)


## Benda di toko memakai ukuran sebenarnya, bukan skala ruangan (ruangan sedikit dimelarkan mengikuti lebar gedung).
func _pose(q: Vector2, y: float, yaw: float) -> Transform3D:
	var b: Basis = (toko["tr"].basis as Basis).orthonormalized()
	if b.determinant() < 0.0:
		b.x = -b.x
	return Transform3D(b * Basis(Vector3.UP, yaw), _di(q, y))


func _isi_toko() -> void:
	if toko.is_empty():
		return
	_hadir = Node3D.new()
	add_child(_hadir)
	var d: DistrikCooper = main.cooper
	var rak := _aset("RakBenih", _hadir)
	rak.global_transform = _pose(Vector2(0.02, 3.17), 1.004, 0.0)
	var gambar := ShaderMaterial.new()
	gambar.shader = load("res://shaders/tekstur.gdshader")
	gambar.set_shader_parameter("gambar", load(F + "T_Tani.webp"))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in range(3):                                      # muka bungkus benih; letaknya sama dengan letak_bungkus() di rak_benih.py
		for i in range(4):
			var c := Vector3(-0.165 + 0.11 * i, 0.088 + 0.118 * j, 0.128 - 0.082 * j)
			var u := Vector3(0, cos(-0.2), sin(-0.2))
			_bidang(st, c + Vector3.RIGHT.cross(u) * 0.0006, Vector3.RIGHT * 0.086, u * 0.120, Rect2(0, 0, 0.5, 0.6875))
	_bidang(st, Vector3(0, 0.468, -0.0812), Vector3.RIGHT * 0.462, Vector3.UP * 0.092, Rect2(0.006, 0.756, 0.988, 0.218))
	_tempel(st, gambar, rak, 14.0)
	var pj: Array = toko["kaca"][0]["pintu"]                 # papan lipat di trotoar, di seberang sisi pintu
	var px := -1.1 if float(pj[0]) + float(pj[1]) > 0.0 else 1.1
	var papan := _aset("PapanBeli", _hadir)
	papan.global_transform = _pose(Vector2(px, -1.25), 0.0, 0.22)
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s: float in [1.0, -1.0]:                            # dua daun papan; ukurannya dari papan_beli.py
		var u := Vector3(0, cos(0.20), -s * sin(0.20))
		var o := Vector3(0, 0.012, s * (sin(0.20) * 1.02 + 0.012))
		_bidang(st, o + u * 0.576 + Vector3(s, 0, 0).cross(u) * 0.0042, Vector3(s * 0.528, 0, 0), u * 0.778, Rect2(0.5108, 0.002, 0.4862, 0.7148))
	_tempel(st, gambar, papan, 60.0)
	for i in range(3):                                      # peti jagung yang sudah kamu antar, dipajang di bawah kaca depan
		var q := _peti(_hadir)
		q[0].global_transform = _pose(Vector2(px + [-0.34, 0.36, -0.30][i], -0.36), 0.203 if i == 2 else 0.0, [0.06, -0.05, -0.09][i])
		_peti_toko.append(q)
	_lampu = OmniLight3D.new()
	_hadir.add_child(_lampu)
	_lampu.global_position = _di(Vector2(0.0, 2.2), 2.7)
	_lampu.omni_range = 5.0
	_lampu.omni_attenuation = 1.2
	_lampu.light_color = Color(1.0, 0.90, 0.76)
	_lampu.light_volumetric_fog_energy = 0.0
	_hadir.visible = false


static func _bidang(st: SurfaceTool, c: Vector3, u: Vector3, v: Vector3, r: Rect2) -> void:
	for q in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]:
		st.set_color(Color(1, 1, 1, 0))
		st.set_uv(r.position + r.size * Vector2(q[0], 1.0 - q[1]))
		st.set_normal(u.cross(v).normalized())
		st.add_vertex(c + u * (q[0] - 0.5) + v * (q[1] - 0.5))


func _tempel(st: SurfaceTool, m: Material, induk: Node3D, jauh: float) -> void:
	var g := MeshInstance3D.new()
	g.mesh = st.commit()
	g.material_override = m
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.visibility_range_end = jauh
	induk.add_child(g)


func _aset(nama: String, induk: Node3D) -> Node3D:
	var n: Node3D = main.cooper.aset(nama, 0.0, 7000.0, 0.0, F)
	n.reparent(induk, false)
	return n


## Peti jagung: [simpul, multimesh]
func _peti(induk: Node3D) -> Array:
	var n := _aset("Peti", induk)
	n.set_meta("peti", 1)
	return [n, main.ladang.isi_peti(n)]


static func _isi(mm: Array, n: int) -> void:
	for k: MultiMesh in mm:
		k.visible_instance_count = clampi(n, 0, 48)


func _buat_bawaan() -> void:
	_bawa = Node3D.new()
	add_child(_bawa)
	var q := _peti(_bawa)
	q[0].transform = Transform3D.IDENTITY
	_mm_bawa = q[1]
	for i in range(2):                                      # tangan di kedua pegangan peti
		var g := ModeVR.sarung(i)
		g.set_meta("tangan", true)
		_bawa.add_child(g)
		var s := -1.0 if i == 0 else 1.0
		g.transform = Transform3D(Basis(Vector3.UP, s * 0.30) * Basis(Vector3.RIGHT, 1.95), Vector3(s * 0.322, 0.150, 0.015))
	for g in _bawa.find_children("*", "GeometryInstance3D", true, false):
		(g as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bawa.visible = false


## Peti ikut pemain: di tangan saat jalan, di belakang jok motor, di kursi samping mobil.
func _atur_bawaan() -> void:
	var ada := GameState.muatan > 0 and tidur < 0.0
	var di := ""
	if ada:
		if main.motor.dikendarai:
			di = "motor"
		elif main.mobil.dikendarai:
			di = "" if main.mobil.belakang else "mobil"
		elif pemain.kendaraan == null and not main.di_menu and not pemain.berenang:
			di = "tangan"
	_bawa.visible = di != ""
	if di == "":
		_bawa_di = ""
		return
	if di != _bawa_di:
		_bawa_di = di
		_isi(_mm_bawa, GameState.muatan)
		for g in _bawa.find_children("*", "MeshInstance3D", false, false):
			g.visible = di == "tangan" and not ModeVR.hidup
	match di:
		"tangan":
			var a: float = pemain.ayun["fase"]
			var k: float = pemain.ayun["amp"]
			_bawa.global_transform = pemain.global_transform * Transform3D(Basis(Vector3.RIGHT, 0.06), Vector3(0.012 * k * sin(PI * a), 1.02 + 0.014 * k * cos(TAU * a), -0.60))
		"motor":
			var r: Vector3 = main.motor._titik["lampu_rem"]
			_bawa.global_transform = main.motor._badan.global_transform * Transform3D(Basis(), Vector3(0, r.y + 0.10, minf(r.z + 0.16, -0.80)))
		"mobil":
			_bawa.global_transform = main.mobil._isi.global_transform * Transform3D(Basis(Vector3.UP, 0.05), Vector3(-main.mobil._mata.x, main.mobil._mata.y - 0.62, main.mobil._mata.z + 0.12))


# ---------- penunjuk ----------
func _buat_tanda() -> void:
	var n := 96
	var im := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in range(n):
		for x in range(n):
			var p := (Vector2(x, y) + Vector2(0.5, 0.5)) / n * 2.0 - Vector2.ONE
			var r := p.length()
			var e := 3.0 / n
			var cincin := smoothstep(0.62 - e, 0.62 + e, r) * (1.0 - smoothstep(0.78 - e, 0.78 + e, r))
			var inti := 1.0 - smoothstep(0.24 - e, 0.24 + e, r)
			var w := maxf(cincin, inti)
			var gelap := smoothstep(0.50, 0.60, r) * (1.0 - smoothstep(0.80, 0.95, r)) + 1.0 - smoothstep(0.25, 0.40, r)
			im.set_pixel(x, y, Color(Antarmuka.AKSEN, 1.0).lerp(Color(0.02, 0.03, 0.05), 1.0 - w) * Color(1, 1, 1, 0) + Color(0, 0, 0, maxf(w, clampf(gelap, 0.0, 1.0) * 0.55)))
	im.generate_mipmaps()
	_tanda = Sprite3D.new()
	_tanda.texture = ImageTexture.create_from_image(im)
	_tanda.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_tanda.fixed_size = true
	_tanda.no_depth_test = true
	_tanda.shaded = false
	_tanda.render_priority = 100
	_tanda.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_tanda.visible = false
	add_child(_tanda)


func tempat_ranjang() -> Vector3:
	return Stasiun.di(RUMAH.x, RUMAH.y, peta.tinggi(RUMAH.x, RUMAH.y)) * (RANJANG + Vector3(0, 0.9, 0))


## Langkah berikutnya: {judul, ket, tuju: Vector3 atau INF, tempat}. Dihitung dari keadaan, jadi selalu benar walau pemain melompat-lompat.
func langkah() -> Dictionary:
	var g := GameState
	var siap: Array = []
	var mati: Array = []
	var kosong: Array = []
	var kering: Array = []
	var sisa := 99
	for p in main.plots:
		match p.state:
			2: siap.append(p)
			3: mati.append(p)
			0: kosong.append(p)
			1:
				sisa = mini(sisa, p.sisa_pagi())
				if not p.cukup_air():
					kering.append(p)
	var jauh: float = pemain.global_position.distance_to(pintu_toko)
	if g.muatan > 0:
		var ket := "Masuk, lalu tekan E di meja kasir." if jauh < 60.0 else ("Lurus di jalan trem sampai New York." if pemain.kendaraan else "C memanggil motor. M membuka peta.")
		return {"judul": "Antar %d tongkol ke toko %s" % [g.muatan, NAMA_TOKO], "ket": ket, "tuju": pintu_toko, "tempat": "toko"}
	if jauh < 80.0 and g.seeds < kosong.size() and g.uang >= g.HARGA_BENIH:
		return {"judul": "Beli benih di toko %s" % NAMA_TOKO, "ket": "Satu paket %d kredit, cukup untuk satu petak." % g.HARGA_BENIH, "tuju": pintu_toko, "tempat": "toko"}
	if not siap.is_empty() and g.harvested < g.storage_cap:
		return {"judul": "Panen jagung", "ket": "Lihat petak yang siap, lalu tekan E.", "tuju": _petak(siap), "tempat": "ladang"}
	if not mati.is_empty():
		return {"judul": "Bersihkan petak yang mati", "ket": "Lihat petaknya, lalu tekan E.", "tuju": _petak(mati), "tempat": "ladang"}
	if not kosong.is_empty() and g.seeds > 0:
		return {"judul": "Tanam benih", "ket": "Lihat tanah di petak, lalu tekan E. Benihmu %d paket." % g.seeds, "tuju": _petak(kosong), "tempat": "ladang"}
	if not kering.is_empty() and g.water_tank >= 8.0:
		return {"judul": "Siram tanaman", "ket": "Tanah perlu basah sampai pagi. Lihat petaknya, lalu tekan E.", "tuju": _petak(kering), "tempat": "ladang"}
	if g.harvested > 0:
		return {"judul": "Angkat peti panen", "ket": "Petinya di samping ladang. Mendekat, lalu tekan E.", "tuju": tempat_peti(), "tempat": "peti"}
	if not kosong.is_empty() and g.uang >= g.HARGA_BENIH:
		return {"judul": "Beli benih di toko %s" % NAMA_TOKO, "ket": "Satu paket %d kredit, cukup untuk satu petak." % g.HARGA_BENIH, "tuju": pintu_toko, "tempat": "toko"}
	if kosong.size() == main.plots.size():
		return {"judul": "Minta benih di toko %s" % NAMA_TOKO, "ket": "Benih dan uangmu habis. Toko memberi satu paket untuk mulai lagi.", "tuju": pintu_toko, "tempat": "toko"}
	var r := _ranjang_dekat()
	return {"judul": "Tidur sampai pagi", "ket": ("Jagung siap besok pagi." if sisa <= 1 else "Jagung siap setelah %d kali tidur." % sisa) + " " + r[1], "tuju": r[0], "tempat": "ranjang"}


func _petak(a: Array) -> Vector3:
	var b: Vector3 = Vector3.INF
	var bd := 1e9
	for p in a:
		var d: float = p.global_position.distance_to(pemain.global_position)
		if d < bd:
			bd = d
			b = p.global_position + Stasiun.atas(p.global_position) * 0.7
	return b


func tempat_peti() -> Vector3:
	return Stasiun.pos(LadangTani.PETI.x, LadangTani.PETI.y + 0.34, peta.tinggi(LadangTani.PETI.x, LadangTani.PETI.y) + 0.6)


## Ranjang terdekat dari tiga yang ada: Rumah Cooper, apartemen, rumah tapak. Hasil: [letak, keterangan]
func _ranjang_dekat() -> Array:
	var a: Array = [tempat_ranjang(), "Ranjangmu di Rumah Cooper."]
	var bd: float = pemain.global_position.distance_to(a[0])
	for H in main.rumah.daftar:
		var q: Vector3 = Stasiun.pos(H.s, H.za, 1.6)
		if q.distance_to(pemain.global_position) < bd:
			bd = q.distance_to(pemain.global_position)
			a = [q, "Ranjang terdekat di apartemen lantai 7." if H.id == "apt" else "Ranjang terdekat di rumah tapak."]
	return a


func kini() -> Dictionary:
	return _langkah


## Di headset tombolnya lain: picu kanan untuk aksi, picu kiri untuk motor.
static func _tombol(L: Dictionary) -> Dictionary:
	if ModeVR.hidup:
		L["ket"] = String(L["ket"]).replace("tekan E", "tekan picu kanan").replace("C memanggil motor. M membuka peta.", "Picu kiri memanggil motor. X membuka menu tempat.")
	return L


# ---------- aksi E ----------
func _hadap(p: Vector3, jarak: float, kos: float) -> bool:
	var d: Vector3 = p - pemain.ray.global_position          # garis pandang; di headset arah tunjuk tangan kanan
	return d.length() < jarak and d.normalized().dot(-pemain.ray.global_basis.z) > kos


func di_toko() -> bool:
	var k: Dictionary = main.belanja.kini
	return not k.is_empty() and not toko.is_empty() and (k["o"] as Vector3).distance_to(toko["o"]) < 0.5


func aksi() -> Array:
	if tidur >= 0.0:
		return ["", "Tidur..."]
	if pemain.kendaraan:
		return []
	if di_toko():
		# menatap lurus meja atau penjaga: melayani jual beli, walau ada barang rak di belakangnya
		if _hadap(_di(KASIR, 1.15), 2.6, 0.93) or _hadap(_di(PENJAGA, 1.45), 2.6, 0.95):
			return _aksi_kasir()
		if main.belanja._sasar.is_empty() or main.belanja._sasar[0] == "kasir":
			if _hadap(_di(KASIR, 1.25), 2.6, 0.62) or _hadap(_di(PENJAGA, 1.35), 2.4, 0.75):
				return _aksi_kasir()
		return []
	var rl := Stasiun.di(RUMAH.x, RUMAH.y).affine_inverse() * (pemain.global_position as Vector3)
	if absf(rl.x) < 6.7 and absf(rl.z) < 4.7 and rl.y < 2.0 and _hadap(tempat_ranjang() - Stasiun.atas(pemain.global_position) * 0.55, 3.4, 0.45):
		return ["tidur", "Tidur sampai pagi"]
	if _hadap(tempat_peti() - Stasiun.atas(pemain.global_position) * 0.35, 2.7, 0.70):
		if GameState.muatan > 0:
			return ["taruh", "Taruh peti jagung"]
		if GameState.harvested > 0:
			return ["angkat", "Angkat peti jagung, %d tongkol" % mini(GameState.harvested, GameState.MUAT_PETI)]
	return []


func _aksi_kasir() -> Array:
	var g := GameState
	if g.muatan > 0:
		return ["jual", "Jual %d tongkol, %d kredit" % [g.muatan, g.muatan * g.HARGA_JUAL]]
	if g.uang >= g.HARGA_BENIH:
		return ["benih", "Beli benih jagung, %d kredit (uangmu %d, benih %d)" % [g.HARGA_BENIH, g.uang, g.seeds]]
	if _buntu():
		return ["benih", "Minta satu paket benih"]
	return ["", "Benih jagung %d kredit, uangmu %d" % [g.HARGA_BENIH, g.uang]]


## Tidak punya apa pun untuk mulai lagi: benih, uang, panen, dan tanaman.
func _buntu() -> bool:
	if GameState.seeds > 0 or GameState.uang >= GameState.HARGA_BENIH or GameState.harvested + GameState.muatan > 0:
		return false
	return main.plots.all(func(p): return p.state == 0 or p.state == 3)


func lakukan() -> bool:
	var a := aksi()
	if a.is_empty() or a[0] == "":
		return not a.is_empty()
	var g := GameState
	match a[0]:
		"tidur":
			mulai_tidur()
		"angkat":
			g.muatan = mini(g.harvested, g.MUAT_PETI)
			g.harvested -= g.muatan
			pesan.emit("Peti berisi %d tongkol diangkat. Peti ikut di motor, mobil, dan trem." % g.muatan)
			_bunyi("peti_angkat")
		"taruh":
			g.harvested += g.muatan
			g.muatan = 0
			pesan.emit("Peti ditaruh kembali di samping ladang.")
			_bunyi("peti_angkat")
		"jual":
			var n: int = g.muatan
			var k: int = g.jual()
			_isi_peti_toko()
			pesan.emit("%d tongkol terjual, %d kredit. Uangmu %d." % [n, k, g.uang])
			_bunyi("kasir")
			_simpan()
		"benih":
			var s0: int = g.seeds
			pesan.emit(g.beli_benih(_buntu()))
			if g.seeds > s0:
				_bunyi("benih")
				_simpan()
	_bawa_di = ""
	_t_langkah = 0.0
	return true


func _bunyi(n: String) -> void:
	if main.suara:
		main.suara.bunyi(n, pemain.global_position + pemain.global_basis * Vector3(0, 1.1, -0.6), -4.0, randf_range(0.96, 1.04))


func _simpan() -> void:
	if main.bertahap:
		main.simpan()


func _isi_peti_toko() -> void:
	var n := GameState.terjual
	if n > 0:                                               # tiga peti terakhir yang diantar
		n = n if n <= 144 else 97 + posmod(n - 1, 48)
	for i in range(_peti_toko.size()):
		var k := clampi(n - 48 * i, 0, 48)
		(_peti_toko[i][0] as Node3D).visible = k > 0
		_isi(_peti_toko[i][1], k)


# ---------- tidur ----------
func mulai_tidur() -> void:
	if tidur >= 0.0:
		return
	tidur = 0.0
	_asal_tidur = pemain.camera.global_transform
	pemain.set_physics_process(false)
	pemain.velocity = Vector3.ZERO
	main.rumah.gelap_luar = false


func _rebah(dt: float) -> void:
	var lalu := tidur
	tidur += dt
	if not ModeVR.hidup:                                    # layar biasa: kepala turun ke bantal, menatap plafon
		var k := smoothstep(0.0, 1.0, tidur / 1.5)
		var t := Stasiun.di(RUMAH.x, RUMAH.y, peta.tinggi(RUMAH.x, RUMAH.y)) * Transform3D(Basis(Vector3.UP, -PI * 0.5) * Basis(Vector3.RIGHT, 1.0), RANJANG + Vector3(-0.62, 0.82, 0.30))
		if tidur < T_GELAP + 1.0:
			pemain.camera.global_transform = Transform3D(_asal_tidur.basis.orthonormalized().slerp(t.basis.orthonormalized(), k), _asal_tidur.origin.lerp(t.origin, k))
	main.rumah.gelap_luar = tidur > 1.2 and tidur < 5.4
	if lalu < T_GELAP and tidur >= T_GELAP:
		GameState.tidur()
		_simpan()
	if lalu < 5.0 and tidur >= 5.0:
		var p := Stasiun.koord(Stasiun.di(RUMAH.x, RUMAH.y) * Vector3(BANGUN.x, 0.0, BANGUN.y))
		pemain.pindah(p.x, p.y, 100.0, 0.0)
		pemain.global_position = Stasiun.pos(p.x, p.y, peta.tinggi(p.x, p.y) + 0.27)
		pemain.camera.transform = Transform3D(Basis(), Vector3(0, 1.7, 0))
		pemain.set_physics_process(true)
	if tidur > 6.6:
		tidur = -1.0


## Isi kartu pagi dihitung setelah ladang maju; dipakai juga oleh ranjang di apartemen dan rumah tapak.
func _catat_malam(_jam: float, tempat: String) -> void:
	if tempat != "Tidur":
		return
	await get_tree().process_frame
	ringkas = PackedStringArray()
	var siap := 0
	var tumbuh := 0
	var kering := 0
	var sisa := 99
	for p in main.plots:
		if p.state == 2:
			siap += 1
		elif p.state == 1:
			tumbuh += 1
			sisa = mini(sisa, p.sisa_pagi())
			kering += 0 if p.water > 0.0 else 1
	if siap > 0:
		ringkas.append(Bahasa.t("%d petak siap panen") % siap)
	if tumbuh > 0:
		ringkas.append(Bahasa.t("%d petak tumbuh, panen %d pagi lagi") % [tumbuh, sisa])
	if kering > 0:
		ringkas.append(Bahasa.t("%d petak kering dan tidak tumbuh semalam") % kering)
	if siap + tumbuh == 0:
		ringkas.append(Bahasa.t("Ladangmu kosong"))
	_judul.text = "%s %d" % [Bahasa.t("Hari"), GameState.day()]
	_baris.text = "\n".join(ringkas)
	_t_kartu = 0.0
	pesan.emit("Selamat pagi! Pukul 07.00. %s." % ". ".join(ringkas))


var _t_kartu := -1.0


func _buat_kartu() -> void:
	var l := CanvasLayer.new()
	l.layer = 51
	add_child(l)
	_kartu = CenterContainer.new()
	_kartu.set_anchors_preset(Control.PRESET_FULL_RECT)
	_kartu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_kartu.visible = false
	l.add_child(_kartu)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	_kartu.add_child(v)
	_judul = Label.new()
	_judul.add_theme_font_override("font", load("res://assets/huruf/InterDisplay-SemiBold.otf"))
	_judul.add_theme_font_size_override("font_size", 58)
	_judul.add_theme_color_override("font_color", Color.WHITE)
	_baris = Label.new()
	_baris.add_theme_font_override("font", load("res://assets/huruf/Inter-Regular.otf"))
	_baris.add_theme_font_size_override("font_size", 21)
	_baris.add_theme_color_override("font_color", Antarmuka.AKSEN)
	for q: Label in [_judul, _baris]:
		q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(q)


# ---------- tiap bingkai ----------
func perbarui(dt: float) -> void:
	_t += dt
	if tidur >= 0.0:
		_rebah(dt)
	if _t_kartu >= 0.0:
		_t_kartu += dt
		_kartu.modulate.a = smoothstep(0.2, 0.9, _t_kartu) * (1.0 - smoothstep(2.3, 2.9, _t_kartu))
		_kartu.visible = _kartu.modulate.a > 0.0 and not ModeVR.hidup and not main.di_menu
		if _t_kartu > 3.0:
			_t_kartu = -1.0
			_kartu.visible = false
	if main.hujan.k > 0.3:                                  # hujan ikut menyiram ladang
		for p in main.plots:
			if p.state == 1 or p.state == 2:
				p.water = minf(1.0, p.water + dt * 0.03 * main.hujan.k)
	_t_langkah -= dt
	if _t_langkah <= 0.0:
		_t_langkah = 0.25
		_langkah = _tombol(langkah())
		_perbarui_toko()
	_atur_bawaan()
	_atur_tanda()


func _perbarui_toko() -> void:
	if toko.is_empty():
		return
	var d: float = pemain.global_position.distance_to(toko["o"])
	var dekat: bool = d < 70.0 and not main.di_menu
	if dekat and not _hadir.visible:
		_isi_peti_toko()
	_hadir.visible = dekat
	_lampu.visible = d < 30.0
	_lampu.light_energy = lerpf(0.9, 0.16, main.cahaya.malam)      # malam mata sudah menyesuaikan gelap
	var p := []
	if dekat and KotaDekat.jarak_toko > 0.0 and d < KotaDekat.jarak_toko + 4.0:
		var a := _di(PENJAGA)
		var k := Stasiun.koord(a)
		var b: Basis = toko["tr"].basis
		var up := Stasiun.atas(a)
		var hd := atan2(b.z.dot(Vector3(up.y, -up.x, 0.0)), b.z.z)
		if d < 7.0:                                         # menoleh ke pembeli
			var w := Stasiun.koord(pemain.global_position)
			hd = atan2(Stasiun.bungkus(w.x - k.x), w.y - k.y)
		p.append([k.x, k.y, hd, 3 if d < 5.0 else 1, 0.0, 0.3, 3, 77, k.z - peta.tinggi(k.x, k.y)])
	main.orang.tamu_toko = p


func _atur_tanda() -> void:
	var tuju: Vector3 = _langkah.get("tuju", Vector3.INF)
	var ya: bool = Setelan.isi["penunjuk"] and tuju != Vector3.INF and tidur < 0.0 and not main.di_menu and not main.layar.sembunyi and main.layar.hud.visible and not main.luar.aktif \
			and not main.pelabuhan.aktif() and not main.hub.melayang
	if ya:
		var d: float = pemain.camera.global_position.distance_to(tuju)
		ya = d > 2.6 and not (di_toko() and _langkah["tempat"] == "toko")
		_tanda.global_position = tuju + Stasiun.atas(tuju) * minf(d * 0.012, 14.0)
		_tanda.pixel_size = 0.00062 * (1.0 + 0.07 * sin(_t * 3.0))
		_tanda.modulate.a = smoothstep(2.6, 5.0, d) * 0.95
	_tanda.visible = ya
