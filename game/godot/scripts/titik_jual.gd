class_name TitikJual
extends Node3D
## Tempat menjual panen di luar toko: meja petani di dua pasar yang sudah ada, dan pabrik di gudang utilitas dekat jalan trem.
## Tiap titik: papan kapur, tumpukan kotak yang diantar hari ini, dan seorang penerima. Aksinya di hari_tani.gd.

const F := LadangTani.F
## Letak (s, za), arah muka (radian, 0 = +za), pose dan tokoh penerima. Pabrik dicari dari peta (gudang no 74 berpintu ke jalan trem).
const TEMPAT := {
	"pasar": {"s": 40.4, "za": 1053.5, "yaw": -PI * 0.5, "tokoh": 9, "benih": 31},
	"tani": {"s": 26.3, "za": 2931.5, "yaw": -PI * 0.5, "tokoh": 5, "benih": 58},
	"pabrik": {"s": 31.2, "za": 6673.2, "yaw": -PI * 0.5, "tokoh": 2, "benih": 12},
}
const GUDANG := Vector2(42.6, 6673.2)
const TERIMA := Vector3(-0.95, 0.0, 0.25)                 # penerima, di kerangka titik (muka +z)
const PAPAN := Vector3(0.15, 0.0, 0.35)

var main
var peta: Peta
var titik := {}                                           # id -> {o: Transform3D, simpul, tumpukan, k: (s, za)}


func pasang(m) -> void:
	main = m
	peta = m.peta
	var tulisan := ShaderMaterial.new()
	tulisan.shader = load("res://shaders/tekstur.gdshader")
	tulisan.set_shader_parameter("gambar", load(F + "T_Beli.webp"))
	for id: String in TEMPAT:
		var q: Dictionary = TEMPAT[id]
		var s: float = q["s"]
		var za: float = q["za"]
		var w := 0.0
		if id == "pabrik":
			var p := _pintu()
			s = p.x - 0.55
			za = p.y + 4.6
			_papan_nama(tulisan, p)
		var o := Stasiun.di(s, za, peta.tinggi(s, za), q["yaw"])
		var n := Node3D.new()
		n.name = "Jual_" + id
		add_child(n)
		n.global_transform = o
		var pp: Node3D = main.cooper.aset("PapanBeli", 0.0, 7000.0, 0.0, F)
		pp.reparent(n, false)
		pp.transform = Transform3D(Basis(Vector3.UP, 0.10), PAPAN)
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var r := Rect2(0.5078 + 0.002, 0.002, 0.488, 0.7148) if id == "pabrik" else Rect2(0.002, 0.002, 0.488, 0.7148)
		for sg: float in [1.0, -1.0]:                     # dua daun papan; ukurannya dari papan_beli.py
			var u := Vector3(0, cos(0.20), -sg * sin(0.20))
			HariTani._bidang(st, Vector3(0, 0.012, sg * (sin(0.20) * 1.02 + 0.012)) + u * 0.576 + Vector3(sg, 0, 0).cross(u) * 0.0042, Vector3(sg * 0.528, 0, 0), u * 0.778, r)
		_tempel(st, tulisan, pp, 60.0)
		var t := TumpukanPeti.new()
		n.add_child(t)
		var k := Stasiun.koord(o * TERIMA)
		titik[id] = {"o": o, "simpul": n, "tumpukan": t, "k": Vector2(s, za), "orang": k}


static func _tempel(st: SurfaceTool, m: Material, induk: Node3D, jauh: float) -> void:
	var g := MeshInstance3D.new()
	g.mesh = st.commit()
	g.material_override = m
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.visibility_range_end = jauh
	induk.add_child(g)


## Pintu gulung gudang yang menghadap jalan trem (gudang_dekat.gd _susun, muka ke-3). Hasil: (s, za) di muka dinding.
func _pintu() -> Vector2:
	var b: Object = null
	for x in peta.gudang.rumah:
		if Vector2(Stasiun.bungkus(x.s - GUDANG.x), x.za - GUDANG.y).length() < 1.5 and x.naik < 1.0 and x.t > 7.9:
			b = x
	if b == null:
		push_warning("gudang pabrik tidak ditemukan")
		return Vector2(32.0, 6673.2)
	return Vector2(b.s - b.w * 0.5, b.za + (float(KotaDekat.acak(b.n, 55)) - 0.5) * maxf(b.d - 9.0, 0.0))


func _papan_nama(m: Material, p: Vector2) -> void:
	var n: Node3D = main.cooper.aset("PapanPabrik", 0.0, 7000.0, 0.0, F)
	n.global_transform = Stasiun.di(p.x, p.y, peta.tinggi(p.x, p.y) + 6.1, -PI * 0.5) * Transform3D(Basis(), Vector3(0, 0, 0.05))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	HariTani._bidang(st, Vector3(0, 0, 0.1185), Vector3(6.34, 0, 0), Vector3(0, 1.54, 0), Rect2(0.002, 0.7442, 0.996, 0.246))
	_tempel(st, m, n, 400.0)
	for x: float in [-2.1, 0.0, 2.1]:
		var l := SpotLight3D.new()
		n.add_child(l)
		l.position = Vector3(x, 1.22, 0.92)
		l.rotation = Vector3(-1.116, 0, 0)
		l.spot_range = 3.4
		l.spot_angle = 58.0
		l.light_color = Color(1.0, 0.88, 0.68)
		l.light_volumetric_fog_energy = 0.0
		l.distance_fade_enabled = true
		l.distance_fade_begin = 70.0
		l.distance_fade_length = 15.0
		_lampu.append(l)


var _lampu: Array = []


## Kotak yang diantar hari ini ditumpuk di belakang papan, paling banyak sembilan.
static func _letak() -> Array:
	var r := []
	for i in range(9):
		r.append(Transform3D(Basis(Vector3.UP, 0.05 * sin(i * 2.1)), Vector3(1.02 + 0.66 * (i / 3), 0.204 * (i % 3), -0.10 + 0.02 * sin(i * 1.3))))
	return r


func perbarui(pemain: Vector3, malam: float) -> void:
	for l: SpotLight3D in _lampu:
		l.visible = malam > 0.02
		l.light_energy = 5.0 * malam
	for id: String in titik:
		var q: Dictionary = titik[id]
		var d: float = pemain.distance_to(q["o"].origin)
		q["simpul"].visible = d < 150.0
		if d > 150.0:
			continue
		var isi := {}
		for k: String in GameState.jual_hari:
			if k.begins_with(id + ":"):
				isi[k.get_slice(":", 1)] = int(GameState.jual_hari[k])
		(q["tumpukan"] as TumpukanPeti).atur(isi, _letak())


## Penerima di titik terdekat, bentuknya sama dengan Orang.tamu_toko.
func penerima(pemain: Vector3) -> Array:
	var r := []
	for id: String in titik:
		var q: Dictionary = titik[id]
		var d: float = pemain.distance_to(q["o"].origin)
		if d > 60.0:
			continue
		var k: Vector3 = q["orang"]
		var hd: float = TEMPAT[id]["yaw"]
		if d < 7.0:                                         # menoleh ke yang datang
			var w := Stasiun.koord(pemain)
			hd = atan2(Stasiun.bungkus(w.x - k.x), w.y - k.y)
		r.append([k.x, k.y, hd, 3 if d < 5.0 else 1, 0.0, 0.3, TEMPAT[id]["tokoh"], TEMPAT[id]["benih"], 0.0])
	return r


## Titik jual yang sedang dihadapi pemain, atau "".
func dihadapi(t: HariTani) -> String:
	for id: String in titik:
		var o: Transform3D = titik[id]["o"]
		if t.pemain.global_position.distance_to(o.origin) < 6.0:
			if t._hadap(o * (TERIMA + Vector3(0, 1.45, 0)), 3.6, 0.80) or t._hadap(o * (PAPAN + Vector3(0, 0.6, 0)), 3.6, 0.80):
				return id
	return ""
