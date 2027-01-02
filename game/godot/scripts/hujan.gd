class_name Hujan
extends Node3D
## Hujan turun hanya di bawah awan yang lebat; angka jatuhnya dari versi web (12c): kecepatan 7 m/s, hanyut Coriolis 0,99 m/s melawan putaran, tanah basah
## kering menurut jam stasiun. Peta hujan dan basah (awan_basah.gdshader) dibaca garis hujan, percik, tirai di kejauhan, dan jalan basah, jadi semuanya sedaerah.

const MAKS := 9000
const PERCIK := 700
const AMBANG := Vector2(0.28, 0.62)                       # lebat awan saat hujan mulai dan saat penuh (sama dengan awan_basah.gdshader)

var kuat := 0.0                                           # kekuatan cuaca hujan 0..1 untuk seluruh stasiun
var k := 0.0                                              # hujan tepat di atas pemain 0..1
var basah := 0.0                                          # basah tertinggi yang mungkin ada; 0 = semua shader melewati hitungan basah
var lokal := 0.0                                          # bagian hujan di atas pemain menurut awannya
var _sasaran := 0.0
var _t := 0.0
var _t_peta := 0.0
var _dt_peta := 0.0
var _mm: MultiMeshInstance3D
var _percik: MultiMeshInstance3D
var _bahan: ShaderMaterial
var _bp: ShaderMaterial
var _suara: AudioStreamPlayer
var _kanvas: Array = []                                   # [[SubViewport, bahan], ...] dua peta basah bergantian, lalu salinan yang dibaca shader
var _giliran := 0
var _awan: Awan


func _ready() -> void:
	_mm = _butir(MAKS, "res://shaders/hujan.gdshader")
	_percik = _butir(PERCIK, "res://shaders/percik.gdshader")
	_bahan = _mm.material_override
	_bp = _percik.material_override
	_suara = AudioStreamPlayer.new()
	_suara.stream = RumahPemain._derau_suara()
	_suara.volume_db = -60.0
	add_child(_suara)


func _butir(n: int, shader: String) -> MultiMeshInstance3D:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.center_offset = Vector3(0, 0.5, 0)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = q
	mm.instance_count = n
	var b := PackedFloat32Array()
	b.resize(n * 16)
	var r := RandomNumberGenerator.new()
	r.seed = 777
	for i in range(n):
		b[i * 16] = 1.0
		b[i * 16 + 5] = 1.0
		b[i * 16 + 10] = 1.0
		for j in range(4):
			b[i * 16 + 12 + j] = r.randf()
	mm.buffer = b
	var m := ShaderMaterial.new()
	m.shader = load(shader)
	Awan.bawah_awan(m)
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.material_override = m
	g.custom_aabb = AABB(Vector3(-1100, -1100, -4100), Vector3(2200, 2200, 8200))
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.visible = false
	add_child(g)
	return g


func _siapkan(awan: Awan) -> void:
	_awan = awan
	for i in range(3):
		var v := SubViewport.new()
		v.size = Awan.PETA / 2
		v.disable_3d = true
		v.use_hdr_2d = true
		v.render_target_update_mode = SubViewport.UPDATE_ONCE
		add_child(v)
		var r := ColorRect.new()
		r.size = v.size
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/awan_basah.gdshader" if i < 2 else "res://shaders/awan_baur.gdshader")
		if i < 2:
			m.set_shader_parameter("awan", awan.peta_lebat)
		r.material = m
		v.add_child(r)
		_kanvas.append([v, m])
	_kanvas[0][1].set_shader_parameter("lalu", _kanvas[1][0].get_texture())
	_kanvas[1][1].set_shader_parameter("lalu", _kanvas[0][0].get_texture())
	RenderingServer.global_shader_parameter_set("st_basah_peta", _kanvas[2][0].get_texture())


## Hujan 0..1 yang sedang turun di (s, za).
func di(s: float, za: float) -> float:
	return kuat * smoothstep(AMBANG.x, AMBANG.y, _awan.lebat(s, za)) if _awan and kuat > 0.0 else 0.0


## Basahkan (0..1) seluruh stasiun tanpa menunggu hujan, untuk foto dan uji; -1 = kembali menurut awan.
func paksa_basah(b: float) -> void:
	basah = maxf(b, 0.0)
	for i in range(2):
		_kanvas[i][1].set_shader_parameter("paksa", b)


func _lukis_peta(jam: float) -> void:
	var laju := GameState.speed * 24.0 / GameState.DAY_REAL_S
	var j := fposmod(jam, 24.0)
	var surya := 0.6 + 0.8 * smoothstep(6.0, 9.0, j) * (1.0 - smoothstep(16.0, 19.0, j))
	var naik := minf(1.0, _dt_peta * (1.0 / 60.0 + laju / 0.3))
	var turun := minf(1.0, _dt_peta * (1.0 / 300.0 + laju / 0.7) * surya)
	basah = clampf(basah + ((kuat - basah) * naik if kuat > basah else -basah * turun), 0.0, 1.0)
	_dt_peta = 0.0
	_giliran = 1 - _giliran
	var q: Array = _kanvas[_giliran]
	q[1].set_shader_parameter("kuat", kuat)
	q[1].set_shader_parameter("naik", naik)
	q[1].set_shader_parameter("turun", turun)
	q[0].render_target_update_mode = SubViewport.UPDATE_ONCE
	_kanvas[2][1].set_shader_parameter("baru", q[0].get_texture())
	_kanvas[2][0].render_target_update_mode = SubViewport.UPDATE_ONCE


func perbarui(dt: float, awan: Awan, pemain: Node3D, jam: float) -> void:
	if _awan == null:
		_siapkan(awan)
	kuat += (smoothstep(0.6, 0.85, awan.pekat) - kuat) * minf(1.0, dt / 8.0)
	_dt_peta += dt
	_t_peta -= dt
	if _t_peta <= 0.0:
		_t_peta = 1.0
		_lukis_peta(jam)
	RenderingServer.global_shader_parameter_set("st_basah", basah)
	_t -= dt
	var p := Stasiun.koord(pemain.global_position)
	var turun: bool = kuat > 0.02
	if _t <= 0.0 and turun:
		_t = 0.4
		_sasaran = smoothstep(AMBANG.x, AMBANG.y, awan.lebat(p.x, p.y))
	lokal += (_sasaran - lokal) * minf(1.0, dt / 3.0)
	k = kuat * lokal
	var dalam: bool = (pemain.rumah != null and pemain.rumah.kini != null) or p.z < -3.0
	_mm.visible = turun and not dalam
	_percik.visible = _mm.visible and k > 0.02 and p.z < 60.0
	if _mm.visible:
		_mm.multimesh.visible_instance_count = int(MAKS * minf(1.0, 0.25 + kuat * 0.9))
		_bahan.set_shader_parameter("angin", 1.4 + 2.1 * awan.pekat)
		if _percik.visible and "peta" in get_parent() and get_parent().peta and _t == 0.4:
			alas(get_parent().peta, p)
	var keras := k * (0.35 if dalam else 1.0)
	if keras > 0.01:
		if not _suara.playing:
			_suara.play()
		_suara.volume_db = linear_to_db(0.35 * keras)
	elif _suara.playing:
		_suara.stop()


## Percik duduk di bidang tanah di sekitar pemain: tinggi di tempatnya dan kemiringannya ke dua arah.
func alas(peta: Peta, p: Vector3) -> void:
	var h := peta.tinggi(p.x, p.y)
	_bp.set_shader_parameter("pusat", Vector3(p.x, p.y, h))
	_bp.set_shader_parameter("miring", Vector2(peta.tinggi(p.x + 6.0, p.y) - peta.tinggi(p.x - 6.0, p.y), peta.tinggi(p.x, p.y + 6.0) - peta.tinggi(p.x, p.y - 6.0)) / 12.0)
