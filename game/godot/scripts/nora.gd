class_name Nora
extends Node3D
## Nora Vale, 28 tahun, teknisi lampu stasiun (docs/app/nora.md). Satu tokoh dekat dengan rangka sendiri: tiga baju, dua tatanan rambut, ekspresi wajah, kedipan,
## dan tatapan yang mengikuti pemain. Bentuk dan teksturnya dari Blender (game/blender/scripts/nora). Belum dipasang di dunia: tahap ini hanya tokohnya.

const FOLDER := "res://assets/nora/"
const BAJU := ["kerja", "harian", "kencan"]
const TEMPO := {"jalan": 1.0, "diam": 0.22, "bicara": 0.30, "duduk": 0.16, "lambai": 0.55}      # laju klip 30 gambar per detik
## Ekspresi = bentuk kunci dan kuatnya. Bentuk kunci lain kembali ke nol dengan lembut.
const EKSPRESI := {
	"tenang": {"senyum": 0.16, "sipit": 0.24}, "senyum": {"senyum": 0.55, "sipit": 0.26, "alis_naik": 0.08}, "tertawa": {"senyum_lebar": 0.80, "buka": 0.16, "sipit": 0.38, "alis_naik": 0.15},
	"heran": {"alis_naik": 0.75, "lebar": 0.55, "buka": 0.14}, "ragu": {"alis_turun": 0.35, "alis_dalam": 0.30, "manyun": 0.25, "sipit": 0.15}, "sedih": {"alis_dalam": 0.80, "sedih": 0.55, "sipit": 0.12},
	"marah": {"alis_turun": 0.80, "katup": 0.45, "sipit": 0.30, "hidung": 0.25},
}
const BICARA := [{"buka": 0.10}, {"buka": 0.34}, {"manyun": 0.45, "buka": 0.12}, {"tarik": 0.40, "buka": 0.10}, {"katup": 0.45}, {"buka": 0.22, "tarik": 0.15}]

var baju := "harian"
var ekspresi := "tenang"
var bicara := false
var tujuan_pandang = null                                 # titik dunia yang ditatap (Vector3) atau null
var info := {}
var rangka: Skeleton3D
var pemutar: AnimationPlayer
var _bagian := {}
var _bahan := {}
var _bentuk := {}                                         # nama bentuk kunci -> [[jaring, nomor]]
var _kuat := {}
var _tatap := Vector2.ZERO
var _tatap_mau := Vector2.ZERO
var _kepala := Vector2.ZERO
var _klip := Vector2.ZERO                              # arah kepala dari klip geraknya sendiri, sebelum ditambah tolehan
var _t := 0.0
var _kedip := 2.0
var _t_kedip := -1.0
var _sakade := 0.0
var _geser_mata := Vector2.ZERO
var _i_kepala := 0
var _i_leher := 0
var _dalam := Color(0, 0, 0)
var _luar := 1.0


func _init(derau: Texture2D = null) -> void:
	name = "Nora"
	var g: Node3D = load(FOLDER + "Nora.glb").instantiate()
	add_child(g)
	info = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "Nora.json"))
	rangka = g.find_children("*", "Skeleton3D", true, false)[0]
	pemutar = g.find_children("*", "AnimationPlayer", true, false)[0]
	_i_kepala = rangka.find_bone("head")
	_i_leher = rangka.find_bone("neck_01")
	for n: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		_bagian[String(n.name)] = n
		n.material_override = _bahan_untuk(String(n.name), derau)
		for i in range(n.get_blend_shape_count()):
			var b := String(n.mesh.get_blend_shape_name(i))
			if not _bentuk.has(b):
				_bentuk[b] = []
				_kuat[b] = 0.0
			_bentuk[b].append([n, i])
	pemutar.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for a in pemutar.get_animation_list():
		pemutar.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	pakai(baju)
	main_klip("diam", 0.0)


func _bahan_untuk(n: String, derau: Texture2D) -> ShaderMaterial:
	var kunci := n
	if n.begins_with("Rambut"):
		kunci = "Rambut"
	elif n.begins_with("Keras"):
		kunci = "Keras"
	elif n.begins_with("Badan"):
		kunci = "Badan"
	if _bahan.has(kunci):
		return _bahan[kunci]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/nora_%s.gdshader" % ("mata" if n.begins_with("Mata") else "bulu" if n == "Bulu" else "rambut" if n.begins_with("Rambut") else "kain" if n.begins_with("Kain") or n.begins_with("Keras") or n == "Gigi" else "kulit"))
	m.set_shader_parameter("derau", derau)
	var gambar := func(nama: String) -> Texture2D: return load(FOLDER + "T_Nora_%s.png" % nama)
	if n == "Wajah" or n.begins_with("Badan"):
		var q := "Wajah" if n == "Wajah" else "Badan"
		m.set_shader_parameter("warna", gambar.call(q + "_warna"))
		m.set_shader_parameter("rinci", gambar.call(q + "_normal"))
		if n == "Wajah":
			m.set_shader_parameter("kerut", gambar.call("Wajah_kerut"))
	elif n.begins_with("Kain"):
		m.set_shader_parameter("warna", gambar.call(n.substr(5) + "_warna"))
		m.set_shader_parameter("rinci", gambar.call(n.substr(5) + "_normal"))
	elif n.begins_with("Rambut"):
		m.set_shader_parameter("helai", gambar.call("Rambut"))
	elif n == "Gigi":
		m.set_shader_parameter("keras", 2.0)
	elif n.begins_with("Keras"):
		m.set_shader_parameter("keras", 1.0)
	if n.begins_with("Rambut"):                              # lapis kedua: tepi helai yang lembut, dicampur di atas helai padatnya
		var l := ShaderMaterial.new()
		l.shader = load("res://shaders/nora_rambut_lembut.gdshader")
		l.set_shader_parameter("helai", gambar.call("Rambut"))
		l.render_priority = 1
		m.next_pass = l
		_bahan["Rambut2"] = l
	_bahan[kunci] = m
	return m


func pakai(b: String) -> void:
	baju = b
	for n: String in _bagian:
		if n.contains("_") and not n.begins_with("Mata"):
			_bagian[n].visible = n.ends_with("_" + b.capitalize())
	get_child(0).position.y = float(info["naik"].get(b, 0.0))


func main_klip(k: String, campur := 0.35) -> void:
	pemutar.play(k, campur, TEMPO.get(k, 1.0))


## Letak mata di dunia.
func mata() -> Vector3:
	return (rangka.global_transform * rangka.get_bone_global_pose(_i_kepala) * rangka.get_bone_global_rest(_i_kepala).affine_inverse()) * Vector3(0.0, float(info["tinggi_mata"]), float(info["mata"][0][2]))


## Cahaya di dalam ruangan: warna cahaya rata dan seberapa jauh cahaya sumbu masih masuk.
func ruang(cahaya: Color, luar: float) -> void:
	_dalam = cahaya
	_luar = luar
	for m: ShaderMaterial in _bahan.values():
		m.set_shader_parameter("cahaya_ruang", Vector3(cahaya.r, cahaya.g, cahaya.b))
		m.set_shader_parameter("luar_ruang", luar)


## Pasang ekspresi seketika (foto dan uji).
func langsung() -> void:
	for b: String in _kuat:
		_kuat[b] = float(EKSPRESI[ekspresi].get(b, 0.0))
	_t_kedip = -1.0
	_kedip = 9.0
	_terapkan()
	_kepala = _sasaran_kepala()
	_arah_pandang()
	_tatap = _tatap_mau
	_terapkan()


func _process(dt: float) -> void:
	dt = minf(dt, 0.1)
	_t += dt
	var mau: Dictionary = EKSPRESI[ekspresi].duplicate()
	if bicara:                                              # bentuk mulut berganti tiap sekitar 0,11 detik, tidak pernah dua kali sama
		var i := int(_t / 0.11)
		var a: Dictionary = BICARA[(i * 7 + int(i / 5)) % BICARA.size()]
		var jeda := fposmod(_t, 3.1) > 2.6
		for b in a:
			mau[b] = maxf(float(mau.get(b, 0.0)) * 0.6, 0.0 if jeda else float(a[b]) * (0.7 + 0.5 * absf(sin(_t * 2.3))))
	for b: String in _kuat:
		_kuat[b] = lerpf(_kuat[b], float(mau.get(b, 0.0)), 1.0 - exp(-dt * (16.0 if bicara and b in ["buka", "manyun", "tarik", "katup"] else 6.0)))
	# kedipan: menutup 70 ms, membuka 150 ms, kadang dua kali berturut-turut
	_kedip -= dt
	if _kedip <= 0.0:
		_t_kedip = 0.0
		_kedip = 0.28 if randf() < 0.14 else randf_range(2.2, 5.6)
	if _t_kedip >= 0.0:
		_t_kedip += dt
		if _t_kedip > 0.24:
			_t_kedip = -1.0
	_sakade -= dt
	if _sakade <= 0.0:                                       # mata tidak pernah diam sempurna: loncatan kecil di sekitar titik pandang
		_sakade = randf_range(0.25, 1.5)
		_geser_mata = Vector2(randf_range(-0.035, 0.035), randf_range(-0.022, 0.018))
	_arah_pandang()
	_tatap = _tatap.lerp(_tatap_mau + _geser_mata, 1.0 - exp(-dt * 26.0))
	_kepala = _kepala.lerp(_sasaran_kepala(), 1.0 - exp(-dt * 3.2))
	_terapkan(dt)


## Sudut titik pandang dari sumbu badan (ke kiri, ke atas) dibagi antara kepala dan mata.
func _sudut() -> Vector2:
	if tujuan_pandang == null:
		return Vector2(0.10 * sin(_t * 0.31), 0.03 * sin(_t * 0.23))
	var d: Vector3 = global_transform.affine_inverse().basis * ((tujuan_pandang as Vector3) - mata())
	return Vector2(atan2(d.x, d.z), atan2(d.y, Vector2(d.x, d.z).length()))


func _sasaran_kepala() -> Vector2:
	var s := _sudut()
	if absf(s.x) > 1.9:                                      # di belakangnya: tidak memutar leher seperti burung hantu
		return Vector2.ZERO
	return Vector2(clampf(s.x * 0.76, -0.95, 0.95), clampf(s.y * 0.60, -0.45, 0.35)) - _klip * 0.8


func _arah_pandang() -> void:
	var s := _sudut()
	_tatap_mau = Vector2(clampf(s.x - _kepala.x - _klip.x, -0.55, 0.55), clampf(s.y - _kepala.y - _klip.y, -0.40, 0.32)) if absf(s.x) < 1.9 else Vector2.ZERO


func _terapkan(dt := 0.0) -> void:
	pemutar.advance(dt)                                     # klip dulu, lalu kepala dan wajah di atasnya
	var hk := (rangka.get_bone_global_pose(_i_kepala).basis * rangka.get_bone_global_rest(_i_kepala).basis.inverse()).orthonormalized() * Vector3.BACK
	_klip = Vector2(atan2(hk.x, hk.z), asin(clampf(hk.y, -1.0, 1.0)))
	var k := 0.0
	if _t_kedip >= 0.0:
		k = smoothstep(0.0, 0.07, _t_kedip) * (1.0 - smoothstep(0.09, 0.24, _t_kedip))
	var turun := clampf(-_tatap.y * 0.9, -0.10, 0.45)          # kelopak mengikuti arah mata ke bawah
	for b: String in _bentuk:
		var w: float = _kuat[b]
		if b == "kedip_l" or b == "kedip_r":
			w = clampf(maxf(k, w + maxf(turun, 0.0) * (1.0 - k)), 0.0, 1.0)
		elif b == "lebar":
			w = clampf(w + maxf(-turun, 0.0) * 1.5, 0.0, 1.0) * (1.0 - k)
		elif b == "sipit":
			w *= 1.0 - k
		for q in _bentuk[b]:
			q[0].set_blend_shape_value(q[1], w)
	for q in [[_i_leher, 0.40], [_i_kepala, 0.60]]:            # leher dan kepala menoleh bersama, ditambahkan di atas gerak klip
		var dasar_ := rangka.get_bone_global_rest(q[0]).basis.get_rotation_quaternion()
		var putar := Quaternion(Vector3.UP, _kepala.x * q[1]) * Quaternion(Vector3.RIGHT, -_kepala.y * q[1])
		var lokal := dasar_.inverse() * putar * dasar_
		rangka.set_bone_pose_rotation(q[0], rangka.get_bone_pose_rotation(q[0]) * lokal)
	_bahan["Gigi"].set_shader_parameter("mulut", smoothstep(0.05, 0.30, maxf(maxf(float(_kuat.get("buka", 0.0)) * 2.0, float(_kuat.get("senyum_lebar", 0.0))), float(_kuat.get("tarik", 0.0)))))
	_bahan["Wajah"].set_shader_parameter("kerut_kuat", Vector3(maxf(_kuat.get("senyum", 0.0), _kuat.get("senyum_lebar", 0.0)), maxf(_kuat.get("alis_naik", 0.0), _kuat.get("alis_dalam", 0.0) * 0.7), _kuat.get("alis_turun", 0.0)))
	var bk: Basis = (rangka.global_transform.basis * rangka.get_bone_global_pose(_i_kepala).basis * rangka.get_bone_global_rest(_i_kepala).basis.inverse()).orthonormalized()
	var dk := 0.0                                              # kedua mata bertemu di titik yang dilihat
	if tujuan_pandang != null:
		dk = atan(0.5 * absf(float(info["mata"][0][0]) - float(info["mata"][1][0])) / maxf(0.25, ((tujuan_pandang as Vector3) - mata()).length()))
	for s in ["Mata_L", "Mata_R"]:
		_bahan[s].set_shader_parameter("kepala", bk)
		_bahan[s].set_shader_parameter("tatap", _tatap - Vector2(dk if s == "Mata_L" else -dk, 0.0))
