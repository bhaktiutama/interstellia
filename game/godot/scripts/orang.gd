class_name Orang
extends Node3D
## Pejalan kaki stasiun: 15.126 orang versi web (data/orang.bin: letak, rute, jam ramai, payung) dengan 16 tokoh dari Blender.
## Dilangkahkan di utas kerja bersama lalu lintas (lalu_lintas.gd) sekitar 10 kali per detik; shader meneruskan geraknya di antaranya.

const JARAK := [7.0, 24.0, 70.0]                          # batas tingkat detail (m); setelahnya tingkat 3
const LELAKI := ["raka", "tomo", "surya", "adrian", "bagas", "harun", "joko"]
const PEREMPUAN := ["dewi", "sari", "lena", "amina", "marta", "nadia", "rosa"]
const FN := Vector2(40.70, 657.39)                         # air mancur (s, za)
## Kegiatan tamu: pose 10 ke atas = klip ke (pose - 2) di Gerak.bin; 13 dan 14 duduk. LAJU_GIAT = putaran klip per detik.
const GITAR := 10
const JOGET := 11
const TAICHI := 12
const MAKAN := 13
const KETIK := 14
const TEPUK := 15
const LUKIS := 16
const LAYAN := 17
const LARI := 18                                          # berlari di tempat (mesin lari)
const LAJU_GIAT := [0.23, 0.44, 0.055, 0.13, 0.17, 1.0, 0.12, 0.13]
enum {Z, S, KURVA, KELILING, KUNJUNG, RUAS, DIAM, PASANGAN}

var peta: Peta
var pemain
var pengali := 1.0                                        # setelan pejalan x kualitas gambar
var radius := 260.0
var hujan_k := 0.0                                        # diisi main tiap bingkai
var jumlah := 0
var ada := false
# data tetap
var F := {}
var A: PackedFloat32Array
var _lb := 0
var _silang: PackedFloat32Array
var _persegi: PackedFloat32Array
var _titik: PackedFloat32Array
var _kurva: Array
var _lajur := {}
var _topeng: PackedByteArray
var _grup: Array
var _fount: Array
var tokoh: PackedInt32Array
var skala: PackedFloat32Array
var langkah_p: PackedFloat32Array
var benih: PackedInt32Array
# keadaan (hanya disentuh utas kerja)
var s: PackedFloat32Array
var za: PackedFloat32Array
var hd: PackedFloat32Array
var u: PackedFloat32Array
var arah: PackedFloat32Array
var lat: PackedFloat32Array
var henti: PackedFloat32Array
var toleh: PackedFloat32Array
var halang: PackedFloat32Array
var fase: PackedFloat32Array
var laju: PackedFloat32Array
var pose: PackedInt32Array
var naik: PackedFloat32Array
var sisih: PackedFloat32Array
var lewat: PackedFloat32Array
var _si: PackedInt32Array
var _kj := {}                                             # keadaan pengunjung plaza
var dekat: PackedInt32Array
var _t_dekat := -9.0
var _pusat := Vector2(1e9, 0)
var _uk := 0.0
var _hk := 0.0
var _teduh := false
var _rn := RandomNumberGenerator.new()
var hasil := {}
var sekitar := PackedFloat32Array()                       # s, za, vs, vz orang dalam 6 m dari pemain (potret terakhir)
# gambar
var tamu: Array = []                                       # orang dari luar daftar (pertandingan baseball): [s, za, hd, pose, laju, fase, tokoh, benih, naik]
var tamu_alun: Array = []                                  # pengunjung alun-alun terdekat (alun_orang.gd), bentuk isinya sama
var tamu_kawasan: Array = []                               # orang di dua kawasan New York (kawasan_orang.gd); isian ke-10 = membawa payung terbuka
var tamu_toko: Array = []                                  # penjaga toko tujuan antar (hari_tani.gd)
var tamu_gedung: Array = []                                # orang di dalam gedung (gedung_dalam.gd)
var tamu_kini: Array = []                                  # salinan yang dibaca utas kerja; hanya diganti saat utas diam
var _mm: Array = []
var _bayang: Array = []
var _payung: MultiMeshInstance3D


func pasang(p: Peta, pl) -> void:
	peta = p
	pemain = pl
	var f := FileAccess.open("res://data/orang.bin", FileAccess.READ)
	if f == null:
		return
	var h: Dictionary = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	_lb = h["medan"].size()
	for i in range(_lb):
		F[h["medan"][i]] = i
	jumlah = int(h["n"])
	A = f.get_buffer(jumlah * _lb * 4).to_float32_array()
	_silang = f.get_buffer(int(h["cross"]) * 4).to_float32_array()
	_persegi = f.get_buffer(int(h["rect"]) * 4).to_float32_array()
	_titik = f.get_buffer(int(h["titik"]) * 4).to_float32_array()
	_topeng = f.get_buffer(int(h["topeng"]) * 2)
	_kurva = h["kurva"]
	_grup = h["grup"]
	_fount = h["fount"]
	for l in h["lajur"]:
		_lajur["%s|%.0f|%d" % [l["k"], float(l["ax"]), int(l["sg"])]] = [int(l["a"]), int(l["n"]), int(l["o"])]
	_rn.seed = 7771
	var nm := {}
	var daftar: Array = Tokoh.muat()["tokoh"]
	for i in range(daftar.size()):
		nm[daftar[i]["nama"]] = i
	for a in ["s", "za", "hd", "u", "arah", "lat", "henti", "toleh", "halang", "fase", "laju", "naik", "sisih", "lewat", "skala", "langkah_p"]:
		var x := PackedFloat32Array()
		x.resize(jumlah)
		set(a, x)
	tokoh.resize(jumlah)
	benih.resize(jumlah)
	pose.resize(jumlah)
	_si.resize(jumlah)
	for i in range(jumlah):
		var o := i * _lb
		var gen: int = int(h["gen"][int(A[o + F["model"]]) % h["gen"].size()])
		var md := int(A[o + F["model"]]) % 7
		var n: String = (PEREMPUAN if gen else LELAKI)[md]
		var desa: bool = A[o + F["za"]] > 2600.0
		if A[o + F["kid"]] > 0.5:
			n = "lili" if gen else "budi"
		elif desa and n in ["adrian", "nadia"] and i % 10 < 8:
			n = "harun" if n == "adrian" else "rosa"
		elif not desa and n == "rosa" and i % 10 < 7:
			n = "lena"
		elif A[o + F["pose"]] == 2.0 and n in ["sari", "amina", "marta"]:      # rok dan mantel tidak dirancang untuk duduk
			n = ["lena", "nadia", "dewi"][i % 3]
		tokoh[i] = nm.get(n, i % daftar.size())
		var sk: float = (A[o + F["scale"]] - 0.9) / 0.17 if A[o + F["kid"]] < 0.5 else (A[o + F["scale"]] - 0.55) / 0.1
		skala[i] = 0.96 + 0.08 * clampf(sk, 0.0, 1.0) if A[o + F["kid"]] < 0.5 else 0.86 + 0.18 * clampf(sk, 0.0, 1.0)
		langkah_p[i] = float(daftar[tokoh[i]]["langkah"]) * skala[i]
		benih[i] = (int(A[o + F["shirt"]]) + i * 3) % 16 + 16 * ((int(A[o + F["pants"]]) + i * 5) % 16)
		s[i] = A[o + F["s"]]
		za[i] = A[o + F["za"]]
		hd[i] = A[o + F["hd"]]
		u[i] = A[o + F["u"]]
		arah[i] = 1.0 if A[o + F["dir"]] >= 0.0 else -1.0
		lat[i] = A[o + F["fix"]] if A[o + F["jenis"]] < 2.0 else 0.0
		fase[i] = fmod(A[o + F["ph"]] * 0.159, 1.0)
		pose[i] = int(A[o + F["pose"]])
		naik[i] = A[o + F["elev"]]
		if int(A[o + F["jenis"]]) == KUNJUNG:
			_kj[i] = {"st": 2 if int(A[o + F["st"]]) == 2 else 0, "tm": A[o + F["tm"]], "g": int(A[o + F["lead"]]), "fa": 0.0, "duduk": false}
	for g in range(_grup.size()):
		var q: Dictionary = _grup[g]
		q["st"] = "bicara"
		q["datang"] = 0
		q["anggota"] = []
		for i in _kj:
			if _kj[i]["g"] == g:
				q["anggota"].append(i)
	_tampilan(daftar.size())
	ada = true


func _tampilan(n: int) -> void:
	for i in range(n):
		var b := []
		for l in range(4):
			b.append(_multi(Tokoh.jaring(i, l), l))
			for sf in range(b[l].multimesh.mesh.get_surface_count()):
				(b[l].multimesh.mesh.surface_get_material(sf) as ShaderMaterial).set_shader_parameter("derau", peta.derau)
		_mm.append(b)
		var by := _multi(Tokoh.jaring(i, 2), 2)
		by.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		_bayang.append(by)
		add_child(CerminKaca.kembaran(by))
	_payung = _multi(Payung.jaring(), 9)
	_payung.material_override = Payung.bahan(peta.derau)


func _multi(m: Mesh, _l: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = m
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3(-1010, -1010, -4100), Vector3(2020, 2020, 8200))
	add_child(n)
	return n


# ---------- rumus versi web ----------
static func _sm(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)


## Bagian orang yang tampil menurut jam: 0 kota, 1 taman, 2 terminal.
static func ramai(h: float, zona: int) -> float:
	var hari := _sm(5.5, 8.0, h) * (1.0 - _sm(19.0, 22.5, h))
	if zona == 1:
		return 0.03 + 0.97 * _sm(7.0, 9.0, h) * (1.0 - _sm(18.0, 20.5, h))
	if zona == 2:
		return 0.3 + 0.7 * hari
	return 0.08 + 0.62 * hari + 0.3 * minf(1.0, exp(-pow((h - 8.0) / 1.2, 2.0)) + exp(-pow((h - 17.5) / 1.5, 2.0)))


## Detik di siklus lampu untuk penyeberang (di bawah 12 = boleh jalan). sumbu 0: berjalan sejajar za.
static func _lampu_jalan(k: int, m: int, sumbu: int, t: float) -> float:
	var p := fposmod(t - m * 18.5 - k * 17.9, 60.0)
	return p if sumbu == 0 else fmod(p + 30.0, 60.0)


func _tertahan(i: int, o: int, x: float) -> bool:
	var kd := "z" if A[o + F["jenis"]] < 0.5 else "s"
	var l = _lajur.get("%s|%.0f|%d" % [kd, A[o + F["ax"]], int(A[o + F["sg"]])])
	if l == null:
		return false
	var j := roundi((absf(x - A[o + F["ax"]]) - 12.75) / 0.25)
	var q := roundi(u[i]) - int(l[0])
	if j < 0 or j > 15 or q < 0 or q >= int(l[1]):
		return false
	return (_topeng.decode_u16((int(l[2]) + q) * 2) >> j) & 1 == 1


func _kurva_titik(i: int, c: Array) -> Vector3:            # isi s, za; kembali (tx, tz, setengah lebar)
	var L: float = c[2]
	var x: float = fposmod(u[i], L) if int(c[3]) else clampf(u[i], 0.0, L)
	var o := int(c[0])
	var n := int(c[1])
	var j := mini(_si[i], n - 2)
	while j < n - 2 and _titik[(o + j + 1) * 4 + 3] < x:
		j += 1
	while j > 0 and _titik[(o + j) * 4 + 3] > x:
		j -= 1
	_si[i] = j
	var a := (o + j) * 4
	var pj := maxf(_titik[a + 7] - _titik[a + 3], 1e-6)
	var t := clampf((x - _titik[a + 3]) / pj, 0.0, 1.0)
	var d := Vector2(_titik[a + 4] - _titik[a], _titik[a + 5] - _titik[a + 1])
	var g := d.normalized()
	s[i] = _titik[a] + d.x * t + g.y * lat[i]
	za[i] = _titik[a + 1] + d.y * t - g.x * lat[i]
	return Vector3(g.x, g.y, lerpf(_titik[a + 2], _titik[a + 6], t))


## Titik di keliling persegi [s0, z0, w, d] dan arahnya.
static func _keliling(q: Array, x: float) -> Array:
	if x < q[2]:
		return [q[0] + x, q[1], 1.0, 0.0]
	x -= q[2]
	if x < q[3]:
		return [q[0] + q[2], q[1] + x, 0.0, 1.0]
	x -= q[3]
	if x < q[2]:
		return [q[0] + q[2] - x, q[1] + q[3], -1.0, 0.0]
	return [q[0], q[1] + q[3] - (x - q[2]), 0.0, -1.0]


func _rect(o: int) -> Array:
	var k := int(A[o + F["cv"]]) * 4
	return [_persegi[k], _persegi[k + 1], _persegi[k + 2], _persegi[k + 3]]


# ---------- langkah (utas kerja) ----------
func langkah(dt: float, t: float, pt: Vector4, jam: float, bebas: bool) -> void:
	if not ada:
		return
	var p := Vector2(pt.x, pt.y)
	var r := radius
	if t - _t_dekat > 0.7 or Vector2(Stasiun.bungkus(p.x - _pusat.x), p.y - _pusat.y).length() > 25.0:
		_t_dekat = t
		_pusat = p
		var d := PackedInt32Array()
		var rn := r + 55.0
		for i in range(jumlah):
			if absf(za[i] - p.y) < rn and absf(Stasiun.bungkus(s[i] - p.x)) < rn:
				d.append(i)
		dekat = d
	_uk = move_toward(_uk, 1.0 if hujan_k > (0.10 if _uk > 0.5 else 0.15) else 0.0, dt / 6.0)
	_teduh = hujan_k > (0.35 if _teduh else 0.45)
	_hk += (_sm(0.35, 0.6, hujan_k) - _hk) * minf(1.0, dt / 20.0)
	for i in dekat:
		var j := int(A[i * _lb + F["jenis"]])
		if j < DIAM:
			_satu(i, j, minf(t - lewat[i], 3.0) if t - lewat[i] < 30.0 else 3.0, t, p, bebas)
			lewat[i] = t
	_susun(p, jam, t)


func _satu(i: int, j: int, dt: float, t: float, p: Vector2, bebas: bool) -> void:
	if dt <= 0.0:
		return
	if j == KUNJUNG:
		_kunjung(i, dt)
		return
	var o := i * _lb
	var v0 := A[o + F["v0"]]
	var v := v0
	if hujan_k > 0.15 and A[o + F["umb"]] < 0.5 and A[o + F["roof"]] < 0.5:
		v *= 1.0 + 0.3 * minf(1.0, (hujan_k - 0.15) / 0.3)
	var dr := arah[i]
	match j:
		Z, S:
			var co := int(A[o + F["co"]])
			var di := false
			var dkt := false
			for q in range(int(A[o + F["cn"]])):
				var d := absf(u[i] - _silang[(co + q) * 4])
				di = di or d < 12.6
				dkt = dkt or d < 18.0
			if di:
				v = maxf(v0, 1.5)
			else:
				v *= 0.88 + 0.24 * sin(t * 0.13 + A[o + F["vm"]])
				if henti[i] > 0.0:
					henti[i] -= dt
					v = 0.0
				elif not dkt and _rn.randf() < dt / 40.0:
					henti[i] = 3.0 + 9.0 * _rn.randf()
				for q in range(int(A[o + F["cn"]])):
					var c := (co + q) * 4
					var d := (_silang[c] - u[i]) * dr
					if d > 12.6 and d < 13.2 + v * dt:
						if _lampu_jalan(int(_silang[c + 1]), int(_silang[c + 2]), int(_silang[c + 3]), t) >= 12.0:
							u[i] = _silang[c] - dr * 13.1
							v = 0.0
						break
			u[i] += dr * v * dt
			_ujung(i, o)
			dr = arah[i]
			var sg := A[o + F["sg"]]
			var fix := A[o + F["fix"]]
			var lk := maxf(A[o + F["lk"]], 1.0)
			var ph := A[o + F["ph"]]
			var gy := (sin(u[i] / lk * TAU + ph) + 0.5 * sin(u[i] / (lk * 0.41) * TAU + ph * 2.3)) * A[o + F["la"]]
			var tj := fix
			if halang[i] > 0.0:
				halang[i] -= dt
			elif sg == 0.0:
				tj = fix + gy * 0.5
			elif not dkt:
				tj = A[o + F["ax"]] + sg * ((15.2 if dr > 0.0 else 13.8) + (A[o + F["lp"]] - 0.5) * 1.4 + gy)
			var lama := lat[i]
			var lb := lama + clampf(minf(1.0, dt * 1.5) * (tj - lama), -0.8 * dt, 0.8 * dt)
			if sg != 0.0 and lb != fix and _tertahan(i, o, lb):
				lb = lama
				halang[i] = 1.5
			lat[i] = lb
			var lv := clampf((lb - lama) / dt, -0.7, 0.7)
			var fw := dr * maxf(v, 0.4)
			toleh[i] = move_toward(toleh[i], 0.0 if v > 0.0 else A[o + F["hf"]], 3.0 * dt)
			if j == Z:
				s[i] = lb
				za[i] = u[i]
				hd[i] = atan2(lv, fw) + toleh[i]
			else:
				s[i] = u[i]
				za[i] = lb
				hd[i] = atan2(fw, lv) + toleh[i]
		KURVA:
			var c: Array = _kurva[int(A[o + F["cv"]])]
			v *= 0.88 + 0.24 * sin(t * 0.13 + A[o + F["vm"]])
			if henti[i] > 0.0:
				henti[i] -= dt
				v = 0.0
			elif _rn.randf() < dt / 50.0:
				henti[i] = 3.0 + 9.0 * _rn.randf()
			u[i] += dr * v * dt
			if int(c[3]):
				u[i] = fposmod(u[i], c[2])
			else:
				_ujung(i, o)
			dr = arah[i]
			var g := _kurva_titik(i, c)
			var bt := maxf(0.0, g.z - 0.45)
			var tj := clampf(dr * 0.4 + 0.35 * sin(u[i] / maxf(A[o + F["lk"]], 1.0) * TAU + A[o + F["ph2"]]), -bt, bt)
			lat[i] += clampf((tj - lat[i]) * minf(1.0, dt * 1.5), -0.6 * dt, 0.6 * dt)
			toleh[i] = move_toward(toleh[i], 0.0 if v > 0.0 else A[o + F["hf"]], 3.0 * dt)
			hd[i] = atan2(g.x * dr, g.y * dr) + toleh[i]
		RUAS:
			u[i] += dr * v * dt / maxf(A[o + F["L"]], 1.0)
			if u[i] > 1.0:
				u[i] = 1.0
				arah[i] = -1.0
			elif u[i] < 0.0:
				u[i] = 0.0
				arah[i] = 1.0
			dr = arah[i]
			var a := Vector2(A[o + F["p0s"]], A[o + F["p0z"]])
			var b := Vector2(A[o + F["p1s"]], A[o + F["p1z"]])
			var q := a.lerp(b, u[i])
			s[i] = q.x
			za[i] = q.y
			hd[i] = atan2((b.x - a.x) * dr, (b.y - a.y) * dr)
		KELILING:
			var q := _rect(o)
			u[i] = fposmod(u[i] + dr * v * dt, 2.0 * (q[2] + q[3]))
			var k := _keliling(q, u[i])
			s[i] = k[0]
			za[i] = k[1]
			hd[i] = atan2(k[2] * dr, k[3] * dr)
	if bebas:
		v = _minggir(i, v, dt, p)
	pose[i] = 0 if v > 0.0 else 1
	laju[i] = v
	if v > 0.0:
		fase[i] = fmod(fase[i] + v * dt / langkah_p[i], 1.0)


func _ujung(i: int, o: int) -> void:
	if u[i] > A[o + F["b"]]:
		u[i] = A[o + F["b"]]
		arah[i] = -1.0
		henti[i] = 2.0 + 4.0 * _rn.randf()
	elif u[i] < A[o + F["a"]]:
		u[i] = A[o + F["a"]]
		arah[i] = 1.0
		henti[i] = 2.0 + 4.0 * _rn.randf()


## Menyingkir dari pemain paling jauh 0,8 m, dan berhenti sebentar bila pemain tepat di depan.
func _minggir(i: int, v: float, dt: float, p: Vector2) -> float:
	var ds := Stasiun.bungkus(s[i] - p.x)
	var dz := za[i] - p.y
	var d := sqrt(ds * ds + dz * dz)
	if d > 4.0 and sisih[i] == 0.0:
		return v
	var fs := sin(hd[i])
	var fz := cos(hd[i])
	var tj := 0.0
	if d < 4.0:
		var ka := ds * fz - dz * fs
		var dpn := -(ds * fs + dz * fz)
		tj = (1.0 if ka >= 0.0 else -1.0) * clampf((4.0 - d) * 0.45, 0.0, 0.8) * (1.0 if dpn > -1.0 else 0.4)
		if dpn > 0.0 and dpn < 1.3 and absf(ka) < 0.7:
			henti[i] = maxf(henti[i], 1.2)
			v = 0.0
	sisih[i] = move_toward(sisih[i], tj, 1.2 * dt)
	s[i] += fz * sisih[i]
	za[i] -= fs * sisih[i]
	return v


# ---------- pengunjung plaza ----------
func _ke(i: int, q: Dictionary, a: Vector2, st: int) -> void:
	q["st"] = st
	q["a0"] = Vector2(s[i], za[i])
	q["a1"] = a
	q["L"] = maxf(0.1, a.distance_to(q["a0"]))
	q["k"] = 0.0


func _lurus(a: Vector2, b: Vector2) -> bool:               # jalur lurus tidak masuk kolam
	var d := b - a
	var t := clampf((FN - a).dot(d) / maxf(d.length_squared(), 1e-4), 0.0, 1.0)
	return (a + d * t).distance_to(FN) >= 4.99


func _kunjung(i: int, dt: float) -> void:
	var o := i * _lb
	var q: Dictionary = _kj[i]
	var r := _rect(o)
	var kl: float = 2.0 * (r[2] + r[3])
	var G = _grup[q["g"]] if q["g"] >= 0 else null
	var v0 := A[o + F["v0"]]
	laju[i] = 0.0
	if _teduh:
		if G and i == G["anggota"][0]:
			G["st"] = "bubar"
		if G == null and q["st"] == 2:
			q["tm"] = 0.0
		if q["st"] == 0:
			q["tm"] = maxf(q["tm"], 4.0)
	if G and i == G["anggota"][0] and G["st"] != "bubar":
		G["tm"] -= dt
		if G["tm"] <= 0.0:
			if G["st"] == "kumpul":
				G["st"] = "bicara"
				G["tm"] = 60.0
			else:
				G["st"] = "bubar"
	match q["st"]:
		0:
			u[i] = fposmod(u[i] + arah[i] * v0 * dt, kl)
			var k := _keliling(r, u[i])
			s[i] = k[0]
			za[i] = k[1]
			hd[i] = atan2(k[2] * arah[i], k[3] * arah[i])
			_jalan(i, v0, dt)
			q["tm"] -= dt
			if q["tm"] > 0.0:
				return
			if G:
				if G["st"] == "bubar":
					for n in range(12):
						var c := Vector2(r[0] + r[2] * (0.5 + (_rn.randf() - 0.5) * 0.5), r[1] + r[3] * (0.5 + (_rn.randf() - 0.5) * 0.5))
						if c.distance_to(FN) > 8.5:
							G["c"] = [c.x, c.y]
							break
					G["st"] = "kumpul"
					G["datang"] = 0
					G["tm"] = 240.0
				var a := A[o + F["ga"]]
				var tj := Vector2(G["c"][0] + sin(a) * 0.75, G["c"][1] + cos(a) * 0.75)
				if _lurus(Vector2(s[i], za[i]), tj):
					_ke(i, q, tj, 1)
				else:
					q["tm"] = 3.0
			else:
				var a0 := atan2(Stasiun.bungkus(s[i] - FN.x), za[i] - FN.y)
				for n in range(8):
					var a := a0 + (_rn.randf() - 0.5) * 1.8
					var isi := false
					for m in _fount:
						var x: Dictionary = _kj.get(int(m), {})
						if int(m) != i and not x.is_empty() and x["st"] in [1, 2] and absf(angle_difference(x["fa"], a)) * 5.05 < 0.9:
							isi = true
					var tj := FN + Vector2(sin(a), cos(a)) * 5.05
					if not isi and _lurus(Vector2(s[i], za[i]), tj):
						q["fa"] = a
						q["duduk"] = _rn.randf() < 1.0 / 3.0
						_ke(i, q, tj, 1)
						return
				q["tm"] = 3.0
		1, 3:
			q["k"] = minf(1.0, q["k"] + v0 * dt / q["L"])
			var b: Vector2 = q["a0"].lerp(q["a1"], q["k"])
			var d: Vector2 = q["a1"] - q["a0"]
			s[i] = b.x
			za[i] = b.y
			hd[i] = atan2(d.x, d.y)
			_jalan(i, v0, dt)
			if q["k"] < 1.0:
				return
			if q["st"] == 3:
				var cs := clampf(s[i], r[0], r[0] + r[2])
				var cz := clampf(za[i], r[1], r[1] + r[3])
				var e := [cz - r[1], r[0] + r[2] - cs, r[1] + r[3] - cz, cs - r[0]]
				var m := e.find(e.min())
				u[i] = [cs - r[0], r[2] + cz - r[1], r[2] + r[3] + r[0] + r[2] - cs, 2.0 * r[2] + r[3] + r[1] + r[3] - cz][m]
				q["st"] = 0
				q["tm"] = 40.0 + 110.0 * _rn.randf() if G else 30.0 + 90.0 * _rn.randf()
				arah[i] = 1.0 if _rn.randf() < 0.5 else -1.0
				return
			q["st"] = 2
			pose[i] = 1
			laju[i] = 0.0
			if G:
				hd[i] = A[o + F["ga"]] + PI
				if G["st"] == "kumpul":
					G["datang"] += 1
					if G["datang"] >= G["anggota"].size():
						G["st"] = "bicara"
						G["tm"] = 180.0 + 300.0 * _rn.randf()
			else:
				q["tm"] = 20.0 + 70.0 * _rn.randf()
				if q["duduk"]:
					pose[i] = 2
					naik[i] = 0.08
					s[i] = FN.x + sin(q["fa"]) * 4.5
					za[i] = FN.y + cos(q["fa"]) * 4.5
					hd[i] = q["fa"]
				else:
					hd[i] = q["fa"] + PI
		2:
			if G:
				if G["st"] != "bubar":
					return
			else:
				q["tm"] -= dt
				if q["tm"] > 0.0:
					return
				if q["duduk"]:
					s[i] = FN.x + sin(q["fa"]) * 5.05
					za[i] = FN.y + cos(q["fa"]) * 5.05
					pose[i] = 1
					naik[i] = 0.0
			for n in range(12):
				var k := _keliling(r, _rn.randf() * kl)
				if _lurus(Vector2(s[i], za[i]), Vector2(k[0], k[1])):
					_ke(i, q, Vector2(k[0], k[1]), 3)
					return
			q["tm"] = 3.0


func _jalan(i: int, v: float, dt: float) -> void:
	pose[i] = 0
	naik[i] = 0.0
	laju[i] = v
	fase[i] = fmod(fase[i] + v * dt / langkah_p[i], 1.0)


# ---------- penyangga gambar ----------
func _susun(p: Vector2, jam: float, t: float) -> void:
	var n := _mm.size()
	var buf := []
	for i in range(n * 4):
		buf.append(PackedFloat32Array())
	var by := []
	for i in range(n):
		by.append(PackedFloat32Array())
	var py := PackedFloat32Array()
	var sk := PackedFloat32Array()
	var am := [ramai(jam, 0) * pengali, ramai(jam, 1) * pengali, ramai(jam, 2) * pengali]
	var luar := 1.0 - 0.4 * _hk
	var r2 := radius * radius
	var tampil := 0
	for i in dekat:
		var o := i * _lb
		var j := int(A[o + F["jenis"]])
		var roof := A[o + F["roof"]] > 0.5
		if A[o + F["thr"]] >= am[int(A[o + F["zone"]])] * (1.0 if roof or j == DIAM else luar):
			continue
		if j == PASANGAN:
			var l := int(A[o + F["lead"]])
			var fs := sin(hd[l])
			var fz := cos(hd[l])
			var mb := A[o + F["mb"]]
			var ms := A[o + F["ms"]]
			s[i] = s[l] - fs * mb + fz * ms
			za[i] = za[l] - fz * mb - fs * ms
			hd[i] = hd[l] + 0.05 * ms
			pose[i] = 0 if laju[l] > 0.0 else 1
			if laju[l] > 0.0:
				fase[i] = fmod(fase[i] + laju[l] * maxf(0.0, t - lewat[i]) / langkah_p[i], 1.0)
			laju[i] = laju[l]
			lewat[i] = t
		var ds := Stasiun.bungkus(s[i] - p.x)
		var dz := za[i] - p.y
		var d2 := ds * ds + dz * dz
		if d2 > r2:
			continue
		var bp := 0.0
		if _uk > 0.0 and not roof and A[o + F["umb"]] > 0.5:
			bp = clampf((_uk - A[o + F["ud"]] * 0.5) * 4.0, 0.0, 1.0)
		elif _teduh and not roof and A[o + F["bench"]] > 0.5:   # tanpa payung di hujan deras: pergi berteduh
			continue
		tampil += 1
		var ps := pose[i]
		var kl := 0
		var rate := 0.0
		var v := 0.0
		var f := fase[i]
		if ps == 0:
			v = laju[i]
			rate = v / langkah_p[i]
			kl = 5 if bp > 0.5 else 0
		elif ps == 2:
			kl = 7 if bp > 0.5 else 3
			rate = 0.12 + 0.05 * A[o + F["ud"]]
			f = fmod(f + t * rate, 1.0)
		else:
			kl = 6 if bp > 0.5 else (2 if A[o + F["vr"]] >= 2.0 else 1)
			rate = 0.10 + 0.05 * A[o + F["ud"]]
			f = fmod(f + t * rate, 1.0)
		var e := naik[i]
		var tg := maxf(peta.tinggi(s[i], za[i]), e) if e < 0.079 or e > 0.081 or ps != 2 else e
		if ps == 2:
			tg += 0.45 * (1.0 - skala[i])
		var m := Stasiun.di(s[i], za[i], tg, hd[i])
		var b := m.basis * skala[i]
		var x := PackedFloat32Array([b.x.x, b.y.x, b.z.x, m.origin.x, b.x.y, b.y.y, b.z.y, m.origin.y, b.x.z, b.y.z, b.z.z, m.origin.z, kl + 16 * benih[i], f, rate, v / skala[i]])
		var d := sqrt(d2)
		var l := 0 if d < JARAK[0] else (1 if d < JARAK[1] else (2 if d < JARAK[2] else 3))
		buf[tokoh[i] * 4 + l].append_array(x)
		if d < 38.0:
			by[tokoh[i]].append_array(x)
		if d < 7.0:
			sk.append_array([s[i], za[i], sin(hd[i]) * v, cos(hd[i]) * v])
		if bp > 0.02 and d < 160.0:
			x[12] = bp
			x[13] = 1.0 if ps == 2 else 0.0
			x[14] = float((benih[i] * 7) % 8)
			py.append_array(x)
	for q in tamu_kini:
		var d2 := pow(Stasiun.bungkus(q[0] - p.x), 2.0) + pow(q[1] - p.y, 2.0)
		if d2 > 160000.0:
			continue
		var tk: int = q[6] % n
		var ps: int = q[3]
		var pay: bool = q.size() > 9 and q[9] > 0.5
		var kl := (5 if ps == 0 else 6) if pay else 0 if ps == 0 else (3 if ps == 2 else (2 if ps == 3 else 1))
		var rate: float = q[4] / 1.25 if ps == 0 else 0.12
		if ps == LARI:
			kl = 0
			rate = 1.9
		elif ps >= GITAR:
			kl = ps - 2
			rate = LAJU_GIAT[ps - GITAR]
		var f: float = q[5] if ps == 0 else fmod(q[5] + t * rate, 1.0)
		var m := Stasiun.di(q[0], q[1], peta.tinggi(q[0], q[1]) + q[8], q[2])
		var x := PackedFloat32Array([m.basis.x.x, m.basis.y.x, m.basis.z.x, m.origin.x, m.basis.x.y, m.basis.y.y, m.basis.z.y, m.origin.y, m.basis.x.z, m.basis.y.z, m.basis.z.z, m.origin.z, kl + 16 * int(q[7]), f, rate, q[4]])
		var d := sqrt(d2)
		buf[tk * 4 + (0 if d < JARAK[0] else (1 if d < JARAK[1] else (2 if d < JARAK[2] else 3)))].append_array(x)
		if d < 38.0:
			by[tk].append_array(x)
		if pay:
			x[12] = 1.0
			x[13] = 0.0
			x[14] = float((int(q[7]) * 7) % 8)
			py.append_array(x)
		tampil += 1
	hasil = {"buf": buf, "bayang": by, "payung": py, "sekitar": sk, "tampil": tampil}


## Di utas utama, bersamaan dengan pergantian potret lalu lintas.
func terapkan() -> void:
	if hasil.is_empty():
		return
	for i in range(_mm.size()):
		for l in range(4):
			_isi(_mm[i][l], hasil["buf"][i * 4 + l])
		_isi(_bayang[i], hasil["bayang"][i])
	_isi(_payung, hasil["payung"])
	sekitar = hasil["sekitar"]


static func _isi(n: MultiMeshInstance3D, b: PackedFloat32Array) -> void:
	var c := b.size() / 16
	n.visible = c > 0
	if c == 0:
		n.multimesh.visible_instance_count = 0                 # kembaran di cermin ringan memakai isi yang sama
		return
	if n.multimesh.instance_count < c:
		n.multimesh.instance_count = c + 8
	var x := b
	if n.multimesh.instance_count > c:
		x = b.duplicate()
		x.resize(n.multimesh.instance_count * 16)
	n.multimesh.buffer = x
	n.multimesh.visible_instance_count = c


func umur() -> float:
	return get_parent().lalu.waktu - get_parent().lalu._t_potret


## Geser yang dibutuhkan supaya pemain tidak menembus orang (jarak 0,62 m); d = detik sejak potret.
func dorong(k: Vector3, d: float) -> Vector2:
	var g := Vector2.ZERO
	for i in range(0, sekitar.size(), 4):
		var q := Vector2(Stasiun.bungkus(k.x + g.x - sekitar[i] - sekitar[i + 2] * d), k.y + g.y - sekitar[i + 1] - sekitar[i + 3] * d)
		var j := q.length()
		if j < 0.62 and j > 0.001:
			g += q / j * (0.62 - j)
	return g
