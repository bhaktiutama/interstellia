class_name Hujan
extends Node3D
## Hujan lokal di bawah awan tebal, angka dari versi web (12c): kecepatan jatuh 7 m/s, hanyut Coriolis 0,99 m/s melawan putaran, tanah basah kering menurut jam stasiun.

const MAKS := 9000

var k := 0.0                                              # kekuatan hujan 0..1
var basah := 0.0
var lokal := 0.0                                          # hujan tepat di atas pemain (suara)
var _sasaran := 0.0
var _t := 0.0
var _mm: MultiMeshInstance3D
var _bahan: ShaderMaterial
var _suara: AudioStreamPlayer


func _ready() -> void:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.center_offset = Vector3(0, 0.5, 0)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = q
	mm.instance_count = MAKS
	var b := PackedFloat32Array()
	b.resize(MAKS * 16)
	var r := RandomNumberGenerator.new()
	r.seed = 777
	for i in range(MAKS):
		b[i * 16] = 1.0
		b[i * 16 + 5] = 1.0
		b[i * 16 + 10] = 1.0
		for j in range(4):
			b[i * 16 + 12 + j] = r.randf()
	mm.buffer = b
	_bahan = ShaderMaterial.new()
	_bahan.shader = load("res://shaders/hujan.gdshader")
	Awan.bawah_awan(_bahan)
	_mm = MultiMeshInstance3D.new()
	_mm.multimesh = mm
	_mm.material_override = _bahan
	_mm.custom_aabb = AABB(Vector3(-1100, -1100, -4100), Vector3(2200, 2200, 8200))
	_mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mm.visible = false
	add_child(_mm)
	_suara = AudioStreamPlayer.new()
	_suara.stream = RumahPemain._derau_suara()
	_suara.volume_db = -60.0
	add_child(_suara)


func perbarui(dt: float, awan: Awan, pemain: Node3D, jam: float) -> void:
	k += (smoothstep(0.6, 0.85, awan.pekat) - k) * minf(1.0, dt / 8.0)
	var j := fposmod(jam, 24.0)
	var laju := GameState.speed * 24.0 / GameState.DAY_REAL_S
	var surya := 0.6 + 0.8 * smoothstep(6.0, 9.0, j) * (1.0 - smoothstep(16.0, 19.0, j))
	basah = clampf(basah + ((k - basah) * (1.0 / 60.0 + laju / 0.3) if k > 0.05 else -basah * (1.0 / 300.0 + laju / 0.7) * surya) * dt, 0.0, 1.0)
	RenderingServer.global_shader_parameter_set("st_basah", basah)
	_t -= dt
	var p := Stasiun.koord(pemain.global_position)
	if _t <= 0.0:
		_t = 0.4
		_sasaran = smoothstep(0.02, 0.12, awan.tutupan(p.x, p.y))
	lokal += (_sasaran - lokal) * minf(1.0, dt / 3.0)
	var dalam: bool = (pemain.rumah != null and pemain.rumah.kini != null) or p.z < -3.0
	_mm.visible = k > 0.02 and not dalam
	if _mm.visible:
		_mm.multimesh.visible_instance_count = int(MAKS * minf(1.0, k * 1.2))
		_bahan.set_shader_parameter("kekuatan", k)
		_bahan.set_shader_parameter("angin", 1.4 + 2.1 * awan.pekat)
	var keras := k * lokal * (0.35 if dalam else 1.0)
	if keras > 0.01:
		if not _suara.playing:
			_suara.play()
		_suara.volume_db = linear_to_db(0.35 * keras)
	elif _suara.playing:
		_suara.stop()
