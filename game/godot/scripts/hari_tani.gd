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
var _peti_toko: TumpukanPeti                              # tiga kotak terakhir yang diantar, tampil di toko
var _letak_toko: Array = []
var muatan: Muatan
var titik: TitikJual
var benih_pilih := ""                                     # benih yang diminta di meja penjual; kosong = menurut kebutuhan lahan
var _kabar_benih := ""
var _bawa: Node3D
var _tumpuk_tangan: TumpukanPeti
var _tanda: Sprite3D
var _t := 0.0
var _langkah := {}
var _t_hujan := 0.0
var _hujan := 0.0
var _t_langkah := 0.0
var _kartu: Control
var _judul: Label
var _baris: Label


func pasang(m) -> void:
	main = m
	peta = m.peta
	pemain = m.player
	muatan = Muatan.new()
	muatan.name = "Muatan"
	add_child(muatan)
	muatan.pasang(m)
	titik = TitikJual.new()
	titik.name = "TitikJual"
	add_child(titik)
	titik.pasang(m)
	_pasang_ranjang()
	GameState.tanaman_baru.connect(func(k: String) -> void: _kabar_benih = k)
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
	_peti_toko = TumpukanPeti.new()                         # dipajang di bawah kaca depan
	_hadir.add_child(_peti_toko)
	_peti_toko.global_transform = _pose(Vector2.ZERO, 0.0, 0.0)
	for i in range(3):
		_letak_toko.append(_peti_toko.global_transform.affine_inverse() * _pose(Vector2(px + [-0.34, 0.36, -0.30][i], -0.36), 0.203 if i == 2 else 0.0, [0.06, -0.05, -0.09][i]))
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


func _buat_bawaan() -> void:
	_bawa = Node3D.new()
	add_child(_bawa)
	_tumpuk_tangan = TumpukanPeti.new()
	_bawa.add_child(_tumpuk_tangan)
	for i in range(2):                                      # tangan di kedua pegangan peti
		var g := ModeVR.sarung(i)
		g.set_meta("tangan", true)
		_bawa.add_child(g)
		var s := -1.0 if i == 0 else 1.0
		g.transform = Transform3D(Basis(Vector3.UP, s * 0.30) * Basis(Vector3.RIGHT, 1.95), Vector3(s * 0.322, 0.150, 0.015))
	_bawa.visible = false


## Satu kotak di tangan saat jalan; yang di kendaraan digambar oleh muatan.gd.
func _atur_bawaan() -> void:
	var isi: Dictionary = GameState.muat["tangan"]
	_bawa.visible = Usaha.satuan(isi) > 0 and tidur < 0.0 and pemain.kendaraan == null and not main.di_menu and not pemain.berenang
	if not _bawa.visible:
		return
	_tumpuk_tangan.atur(isi, Muatan.letak("tangan"))
	for g in _bawa.find_children("*", "MeshInstance3D", false, false):
		g.visible = not ModeVR.hidup
	var a: float = pemain.ayun["fase"]
	var k: float = pemain.ayun["amp"]
	_bawa.global_transform = pemain.global_transform * Transform3D(Basis(Vector3.RIGHT, 0.06), Vector3(0.012 * k * sin(PI * a), 1.02 + 0.014 * k * cos(TAU * a), -0.60))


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
	var di_ladang: float = pemain.global_position.distance_to(tempat_peti())
	var bawa: int = g.muatan
	var stok := Usaha.jml_kotak(g.stok)
	var kn := muatan.bisa_dimuati(LadangTani.PETI)
	if bawa > 0 and stok > 0 and di_ladang < 25.0 and kn != "":
		return {"judul": "Muat kotak lagi ke %s" % Muatan.NAMA[kn], "ket": "Masih ada %d kotak di samping ladang. Tekan E di tumpukannya." % stok, "tuju": tempat_peti(), "tempat": "peti"}
	if bawa > 0:
		var ada := _kotak_dibawa()
		var pb := _pembeli_terbaik()
		if pb == "":
			return {"judul": "Pembelian hari ini sudah penuh", "ket": "Semua pembeli membeli lagi besok setelah pukul 07.00. %d kotak masih kamu bawa." % ada, "tuju": Vector3.INF, "tempat": "toko"}
		var ke := _letak_pembeli(pb)
		var dk: bool = pemain.global_position.distance_to(ke) < 60.0
		var ket := ("Masuk, lalu tekan E di meja kasir." if pb == "toko" else "Tekan E di papannya. Isi kendaraan dalam 60 m ikut terjual.") if dk else ("Lurus di jalan trem." if pemain.kendaraan else "C memanggil motor. M membuka peta.")
		return {"judul": "Antar %d kotak ke %s" % [ada, Usaha.PEMBELI[pb]["nama"]], "ket": ket, "tuju": ke, "tempat": pb}
	var bk := _benih_kurang()
	if bk != "" and g.uang >= _harga_benih(bk):
		var dekat := "toko" if jauh < 80.0 else ""
		for id: String in titik.titik:
			if pemain.global_position.distance_to(titik.titik[id]["o"].origin) < 80.0:
				dekat = id
		if dekat != "":
			return _langkah_benih(bk, dekat)
	var bisa := siap.filter(func(p): return g.store_ruang(_tanaman(p)) > 0)
	if not bisa.is_empty():
		return {"judul": "Panen %s" % Usaha.TANAMAN[_tanaman(_terdekat(bisa))]["nama"], "ket": "Lihat petak yang siap, lalu tekan E.", "tuju": _petak(bisa), "tempat": "ladang"}
	if not siap.is_empty() and g.uang >= 8 and di_ladang < 120.0:
		return {"judul": "Beli kotak panen", "ket": "Semua kotakmu penuh. Tekan P untuk membuka buku usaha.", "tuju": Vector3.INF, "tempat": "buku"}
	if not mati.is_empty():
		return {"judul": "Bersihkan petak yang mati", "ket": "Lihat petaknya, lalu tekan E.", "tuju": _petak(mati), "tempat": "ladang"}
	var tanam := kosong.filter(func(p): return int(g.benih.get(_pilihan(p), 0)) > 0)
	if not tanam.is_empty():
		return {"judul": "Tanam benih", "ket": "Lihat tanah di petak, lalu tekan E. Benihmu %d paket." % g.benih.values().reduce(func(a, b): return a + b, 0), "tuju": _petak(tanam), "tempat": "ladang"}
	if not kering.is_empty() and g.water_tank >= 8.0:
		return {"judul": "Siram tanaman", "ket": "Tanah perlu basah sampai pagi. Lihat petaknya, lalu tekan E.", "tuju": _petak(kering), "tempat": "ladang"}
	if di_ladang < 120.0:
		var bl := _saran_beli(stok)
		if not bl.is_empty():
			return {"judul": bl["judul"], "ket": bl["ket"] + " Tekan P untuk membuka buku usaha.", "tuju": bl.get("tuju", Vector3.INF), "tempat": "buku"}
	if stok > 0:
		if kn != "":
			return {"judul": "Muat kotak ke %s" % Muatan.NAMA[kn], "ket": "%d kotak di samping ladang. Tekan E di tumpukannya." % stok, "tuju": tempat_peti(), "tempat": "peti"}
		return {"judul": "Angkat kotak panen", "ket": "%d kotak di samping ladang. Parkir kendaraan di dekatnya untuk memuat lebih banyak." % stok if stok > 1 else "Kotaknya di samping ladang. Mendekat, lalu tekan E.", "tuju": tempat_peti(), "tempat": "peti"}
	if not kosong.is_empty() and bk != "" and g.uang >= _harga_benih(bk):
		return _langkah_benih(bk, "toko" if g.lahan_milik == 0 else "pabrik")
	if kosong.size() == main.plots.size():
		return {"judul": "Minta benih di toko %s" % NAMA_TOKO, "ket": "Benih dan uangmu habis. Toko memberi satu paket untuk mulai lagi.", "tuju": pintu_toko, "tempat": "toko"}
	var r := _ranjang_dekat()
	return {"judul": "Tidur sampai pagi", "ket": ("Tanaman siap besok pagi." if sisa <= 1 else "Tanaman siap setelah %d kali tidur." % sisa) + " " + r[1], "tuju": r[0], "tempat": "ranjang"}


func _kotak_dibawa() -> int:
	return GameState.muat.values().reduce(func(n: int, q: Dictionary) -> int: return n + Usaha.jml_kotak(q), 0)


## Pembeli untuk muatan sekarang: hasil terbesar, dikurangi ongkos waktu di jalan. Yang sudah dekat diutamakan.
func _pembeli_terbaik() -> String:
	var a := Stasiun.koord(pemain.global_position)
	var baik := ""
	var nilai := 0.0
	for p: String in Usaha.PEMBELI:
		if p != "toko" and GameState.lahan_milik == 0:      # sampai lahan pertama, ajaran jalannya satu: toko
			continue
		var t: Array = GameState.tawar(p, GameState.muat.values())
		var k := _titik(p)
		var n: float = t[1] - 0.022 * Vector2(Stasiun.bungkus(k.x - a.x), k.y - a.y).length()
		if t[0] > 0 and (baik == "" or n > nilai):
			nilai = n
			baik = p
	return baik


## Pembelian yang masuk akal sekarang: rak atau pikap bila kotaknya sudah lebih banyak dari yang bisa diangkut, lalu lahan berikutnya.
func _saran_beli(stok: int) -> Dictionary:
	var g := GameState
	if g.pikap == 0 and stok > 4 and g.uang >= Usaha.HARGA_PIKAP:
		return {"judul": "Beli pikap", "ket": "Bak pikap memuat %d kotak sekali jalan." % Usaha.MUAT["pikap"]}
	if not g.rak_motor and g.pikap == 0 and stok > 1 and g.uang >= Usaha.HARGA_RAK:
		return {"judul": "Beli rak motor", "ket": "Motor memuat 3 kotak, bukan 1."}
	if g.lahan_milik < Usaha.LAHAN.size():
		var q: Dictionary = Usaha.LAHAN[g.lahan_milik]
		if g.uang >= int(q["harga"]) + 5 * Usaha.tanaman_lahan(g.lahan_milik) / Usaha.PER_PAKET:      # sisa untuk benih setengah lahan
			var h: Lahan = main.ladang.lahan[g.lahan_milik]
			var t := h.tepi()
			return {"judul": "Sewa lahan %d" % h.nomor, "ket": "Uangmu cukup, %d kredit." % int(q["harga"]), "tuju": Stasiun.pos(t.x, t.y, peta.tinggi(t.x, t.y) + 1.0)}
	return {}


static func _harga_benih(k: String) -> int:
	return int(Usaha.TANAMAN[k]["benih"])


static func _tanaman(p) -> String:
	return p.tanaman if p is Lahan else "jagung"


static func _pilihan(p) -> String:
	return p.pilihan if p is Lahan else "jagung"


func _langkah_benih(k: String, p: String) -> Dictionary:
	var nm: String = Usaha.TANAMAN[k]["nama"]
	return {"judul": "Beli benih di %s" % Usaha.PEMBELI[p]["nama"] if k == "jagung" else "Beli benih %s di %s" % [nm, Usaha.PEMBELI[p]["nama"]], "ket": "Satu paket %d kredit, cukup untuk 12 tanaman." % _harga_benih(k), "tuju": _letak_pembeli(p), "tempat": p}


## Paket benih tanaman k yang kurang untuk menanami semua petak dan lahan yang memilihnya.
func _butuh_benih(k := "jagung") -> int:
	var n: int = -int(GameState.benih.get(k, 0))
	for p in main.plots:
		if _pilihan(p) == k:
			n += p.paket() if p is Lahan else 1
	return maxi(n, 0)


## Tanaman yang benihnya kurang, menurut urutan; "" bila cukup semua.
func _benih_kurang() -> String:
	for k: String in Usaha.terbuka():
		if _butuh_benih(k) > 0:
			return k
	return ""


## Benih yang ditawarkan di meja penjual: pilihan pemain (G), atau yang sedang kurang.
func _benih_meja() -> String:
	if benih_pilih != "":
		return benih_pilih
	var k := _benih_kurang()
	return "jagung" if k == "" else k


func _jml_benih(k: String) -> int:
	return clampi(_butuh_benih(k), 1, maxi(GameState.uang / _harga_benih(k), 1))


## G di meja penjual: benih tanaman lain. Benar bila tombolnya dipakai di sini.
func ganti_benih() -> bool:
	var a := aksi()
	if a.is_empty() or not (a[0] == "benih" or a[0] == "") or Usaha.terbuka().size() < 2 or not (di_toko() or titik.dihadapi(self) != ""):
		return false
	var ada := Usaha.terbuka()
	benih_pilih = ada[(ada.find(_benih_meja()) + 1) % ada.size()]
	return true


func _terdekat(a: Array):
	var b = a[0]
	for p in a:
		if p.global_position.distance_to(pemain.global_position) < b.global_position.distance_to(pemain.global_position):
			b = p
	return b


func _petak(a: Array) -> Vector3:
	var b: Vector3 = Vector3.INF
	var bd := 1e9
	for p in a:
		var d: float = p.global_position.distance_to(pemain.global_position)
		if d < bd:
			bd = d
			b = p.global_position + Stasiun.atas(p.global_position) * 0.7
			if p is Lahan:
				var q: Vector2 = p.tepi()
				b = Stasiun.pos(q.x, q.y, peta.tinggi(q.x, q.y) + 0.9)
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
		var kd := muatan.di()
		if kd == "tangan" or absf(pemain.kendaraan.v) > 1.0 or muatan.jarak(kd, LadangTani.PETI) > 9.0:
			return []
		var bisa := mini(Muatan.muat_maks(kd) - Usaha.jml_kotak(GameState.muat[kd]), Usaha.jml_kotak(GameState.stok))
		return ["muat_" + kd, "Muat %d kotak ke %s" % [bisa, Muatan.NAMA[kd]]] if bisa > 0 else []
	if di_toko():
		# menatap lurus meja atau penjaga: melayani jual beli, walau ada barang rak di belakangnya
		if _hadap(_di(KASIR, 1.15), 2.6, 0.93) or _hadap(_di(PENJAGA, 1.45), 2.6, 0.95):
			return _aksi_kasir()
		if main.belanja._sasar.is_empty() or main.belanja._sasar[0] == "kasir":
			if _hadap(_di(KASIR, 1.25), 2.6, 0.62) or _hadap(_di(PENJAGA, 1.35), 2.4, 0.75):
				return _aksi_kasir()
		return []
	var tj := titik.dihadapi(self)
	if tj != "":
		return _aksi_jual(tj, _titik(tj))
	var rl := Stasiun.di(RUMAH.x, RUMAH.y).affine_inverse() * (pemain.global_position as Vector3)
	if absf(rl.x) < 6.7 and absf(rl.z) < 4.7 and rl.y < 2.0 and _hadap(tempat_ranjang() - Stasiun.atas(pemain.global_position) * 0.55, 3.4, 0.45):
		return ["tidur", "Tidur sampai pagi"]
	if _lihat_tumpukan():
		return _aksi_tumpukan()
	return []


## Berdiri di dekat tumpukan kotak (makin banyak kotak makin lebar) dan melihat ke arahnya.
func _lihat_tumpukan() -> bool:
	var k := Stasiun.koord(pemain.global_position)
	var kol := maxi(ceili(main.ladang.tumpukan.jumlah() / 4.0), 1)
	var a := Vector2(LadangTani.PETI.x - 0.22, LadangTani.PETI.y - 0.31)
	var b := Vector2(LadangTani.PETI.x + 0.22 + 0.47 * ((kol - 1) / 4), LadangTani.PETI.y + 0.31 + 0.655 * (clampi(kol, 1, 4) - 1))
	var d := Vector2(k.x, k.y).clamp(a, b)
	var tj := Stasiun.pos(d.x, d.y, peta.tinggi(d.x, d.y) + 0.4)
	return Vector2(k.x, k.y).distance_to(d) < 2.4 and _hadap(tj, 3.4, 0.62)


func _aksi_tumpukan() -> Array:
	var g := GameState
	var kn := muatan.bisa_dimuati(LadangTani.PETI)
	var stok := Usaha.jml_kotak(g.stok)
	if Usaha.satuan(g.muat["tangan"]) > 0:
		return ["pindah_" + kn, "Taruh kotak di %s" % Muatan.NAMA[kn]] if kn != "" else ["taruh", "Taruh kotak di samping ladang"]
	if stok > 0 and kn != "":
		return ["muat_" + kn, "Muat %d kotak ke %s" % [mini(stok, Muatan.muat_maks(kn) - Usaha.jml_kotak(g.muat[kn])), Muatan.NAMA[kn]]]
	if stok > 0:
		return ["angkat", "Angkat satu kotak (%d di sini)" % stok]
	for k in ["pikap", "mobil", "motor"]:
		if muatan.jarak(k, LadangTani.PETI) < Muatan.JARAK_MUAT and Usaha.satuan(g.muat[k]) > 0:
			return ["turun_" + k, "Turunkan %d kotak dari %s" % [Usaha.jml_kotak(g.muat[k]), Muatan.NAMA[k]]]
	return []


func _titik(p: String) -> Vector2:
	if p != "toko":
		return titik.titik[p]["k"]
	var k := Stasiun.koord(toko["o"])
	return Vector2(k.x, k.y)


func _letak_pembeli(p: String) -> Vector3:
	return pintu_toko if p == "toko" else titik.titik[p]["o"] * Vector3(0, 1.3, 0.4)


func _aksi_kasir() -> Array:
	return _aksi_jual("toko", _titik("toko"))


## Jual dulu, lalu benih. Pembeli yang sudah cukup hari ini mengatakannya.
func _aksi_jual(p: String, k: Vector2) -> Array:
	var g := GameState
	var w := muatan.wadah(k)
	var t: Array = g.tawar(p, w)
	if t[0] > 0:
		return ["jual_" + p, "Jual %d kotak ke %s, %d kredit" % [t[2], Usaha.PEMBELI[p]["nama"], t[1]]]
	var ket := ""
	if w.any(func(q: Dictionary) -> bool: return Usaha.satuan(q) > 0):
		ket = "Pembelian hari ini sudah penuh. "
	var b := _benih_meja()
	var nm: String = Usaha.TANAMAN[b]["nama"]
	var n := _jml_benih(b)
	var lain := " | G: benih lain" if Usaha.terbuka().size() > 1 else ""
	if g.uang >= _harga_benih(b):
		return ["benih", ket + "Beli %d paket benih %s, %d kredit (uangmu %d, benih %d)" % [n, nm, n * _harga_benih(b), g.uang, int(g.benih.get(b, 0))] + lain]
	if _buntu():
		return ["benih", "Minta satu paket benih"]
	return ["", ket + "Benih %s %d kredit, uangmu %d" % [nm, _harga_benih(b), g.uang] + lain]


## Tidak punya apa pun untuk mulai lagi: benih, uang, panen, dan tanaman.
func _buntu() -> bool:
	if GameState.benih.values().any(func(n) -> bool: return int(n) > 0) or GameState.uang >= GameState.HARGA_BENIH or Usaha.satuan(GameState.stok) + GameState.muatan > 0:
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
			Usaha.pindah(g.stok, g.muat["tangan"], 1)
			if g.muat["tangan"].has("jagung"):
				pesan.emit("Satu kotak berisi %d tongkol diangkat. Kotaknya ikut ke motor, mobil, dan trem." % Usaha.satuan(g.muat["tangan"]))
			else:
				pesan.emit("Satu kotak %s diangkat." % Usaha.TANAMAN[g.muat["tangan"].keys()[0]]["nama"])
			_bunyi("peti_angkat")
		"taruh":
			Usaha.pindah(g.muat["tangan"], g.stok, 1 << 20)
			pesan.emit("Kotak ditaruh kembali di samping ladang.")
			_bunyi("peti_angkat")
		"benih":
			var b := _benih_meja()
			var s0: int = g.benih.values().reduce(func(x, y): return x + y, 0)
			pesan.emit(g.beli_benih(_buntu(), _jml_benih(b), b))
			if g.benih.values().reduce(func(x, y): return x + y, 0) > s0:
				benih_pilih = ""
				_bunyi("benih")
				_simpan()
		_:
			var k := String(a[0]).get_slice("_", 1)
			if String(a[0]).begins_with("jual_"):
				var t: Array = g.jual(k, muatan.wadah(_titik(k)))
				_isi_peti_toko()
				pesan.emit("%d kotak terjual ke %s, %d kredit. Uangmu %d." % [t[2], Usaha.PEMBELI[k]["nama"], t[1], g.uang])
				if _kabar_benih != "":
					pesan.emit("Benih %s kini dijual. Tekan G di lahan yang kosong untuk memilih tanamannya." % Usaha.TANAMAN[_kabar_benih]["nama"])
					_kabar_benih = ""
				_bunyi("kasir")
				_simpan()
			elif String(a[0]).begins_with("muat_"):
				var n := muatan.muati(k)
				pesan.emit("%d kotak dimuat. Isi %s sekarang %d dari %d kotak." % [n, Muatan.NAMA[k], Usaha.jml_kotak(g.muat[k]), Muatan.muat_maks(k)])
			elif String(a[0]).begins_with("pindah_"):
				Usaha.pindah(g.muat["tangan"], g.muat[k], Muatan.muat_maks(k))
			elif String(a[0]).begins_with("turun_"):
				Usaha.pindah(g.muat[k], g.stok, 1 << 20)
				pesan.emit("Kotak diturunkan di samping ladang.")
			if not String(a[0]).begins_with("jual_"):
				_bunyi("peti_angkat")
	return true


## Pembelian dari buku usaha.
func beli(id: String) -> void:
	var g := GameState
	for q in Usaha.daftar_beli():
		if q["id"] != id or q["bisa"] != "" or g.uang < int(q["harga"]):
			continue
		var h := int(q["harga"])
		match id:
			"kotak", "kotak6":
				var n := 1 if id == "kotak" else 6
				g.kotak += n
				g.catat("kotak", n, -h)
				pesan.emit("%d kotak baru ditumpuk di samping ladang. Kotakmu %d." % [n, g.kotak])
			"rak":
				g.rak_motor = true
				g.catat("rak", 1, -h)
				pesan.emit("Rak terpasang. Motor memuat 3 kotak.")
			"lahan":
				g.lahan_milik += 1
				g.catat("lahan", 1, -h)
				main.ladang.atur_lahan()
				pesan.emit("Lahan %d disewa. Papannya di tepi ladang, sebelah tumpukan kotak." % g.lahan_milik)
			"pikap":
				g.pikap = 1
				g.catat("pikap", 1, -h)
				muatan.pasang_pikap()
				pesan.emit("Pikapmu diparkir di dekat ladang. Baknya memuat %d kotak." % Usaha.MUAT["pikap"])
			"armada":
				g.catat("armada", 1, -h)
				main.armada.beli()
				pesan.emit("Pikap %d dan sopirnya siap di samping ladang. Tujuannya dipilih di buku usaha." % (g.armada.size() + 1))
			"pulang":
				muatan.panggil_pikap()
				pesan.emit("Pikapmu dibawa pulang ke dekat ladang.")
		_bunyi("kasir")
		_t_langkah = 0.0
		_simpan()
		return


func _bunyi(n: String) -> void:
	if main.suara:
		main.suara.bunyi(n, pemain.global_position + pemain.global_basis * Vector3(0, 1.1, -0.6), -4.0, randf_range(0.96, 1.04))


func _simpan() -> void:
	if main.bertahap:
		main.simpan()


func _isi_peti_toko() -> void:
	var n: int = GameState.terjual
	if n > 144:                                             # tiga kotak terakhir yang diantar
		n = 97 + posmod(n - 1, 48)
	var isi := {}
	for k in Usaha.URUT.slice(1):                            # panen lain yang diantar hari ini ikut dipajang
		if GameState.jual_hari.has("toko:" + k):
			isi[k] = int(GameState.jual_hari["toko:" + k])
	if not isi.is_empty() and GameState.jual_hari.has("toko:jagung"):
		n = int(GameState.jual_hari["toko:jagung"])
	elif not isi.is_empty():
		n = 0
	if n > 0:
		isi["jagung"] = n
	_peti_toko.atur(isi, _letak_toko)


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
	_t_hujan -= dt
	if _t_hujan <= 0.0:
		_t_hujan = 1.0
		_hujan = main.hujan.di(LadangTani.PUSAT.x, LadangTani.PUSAT.y)
	if _hujan > 0.3:                                        # hujan ikut menyiram ladang, kalau awannya memang di atas ladang
		for p in main.plots:
			if p.state == 1 or p.state == 2:
				p.water = minf(1.0, p.water + dt * 0.03 * _hujan)
	_t_langkah -= dt
	if _t_langkah <= 0.0:
		_t_langkah = 0.25
		_langkah = _tombol(langkah())
		_perbarui_toko()
	muatan.perbarui()
	_atur_bawaan()
	_atur_tanda()


func _perbarui_toko() -> void:
	titik.perbarui(pemain.global_position, main.cahaya.malam)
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
	p.append_array(titik.penerima(pemain.global_position))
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
