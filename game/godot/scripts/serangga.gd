class_name Serangga
extends MultiMeshInstance3D
## Kunang-kunang malam hari serta kupu-kupu dan serbuk melayang siang hari di padang, taman, dan ladang (tambahan di luar versi web).
## Satu MultiMesh kecil, seluruh geraknya di shaders/serangga.gdshader.

const JUMLAH := [150, 14, 110]
var _b := ShaderMaterial.new()
var _ada := 0.0


func _ready() -> void:
	var a := RandomNumberGenerator.new()
	a.seed = 71
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	q.subdivide_width = 1                                  # lipatan tengah untuk sayap
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = q
	m.instance_count = JUMLAH[0] + JUMLAH[1] + JUMLAH[2]
	var n := 0
	for j in 3:
		for i in JUMLAH[j]:
			m.set_instance_transform(n, Transform3D.IDENTITY)
			m.set_instance_custom_data(n, Color(a.randf(), a.randf(), a.randf(), j))
			n += 1
	multimesh = m
	_b.shader = load("res://shaders/serangga.gdshader")
	Awan.bawah_awan(_b)
	material_override = _b
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-1100, -1100, -100), Vector3(2200, 2200, 8200))


## hijau = ada tumbuhan di sekitar (0 sampai 1); lembut supaya tidak muncul tiba-tiba.
func perbarui(dt: float, k: Vector3, tanah: float, hujan: float, hijau: bool) -> void:
	_ada = move_toward(_ada, 1.0 if hijau and hujan < 0.15 and k.z - tanah < 6.0 else 0.0, dt * 0.5)
	visible = _ada > 0.01
	if visible:
		_b.set_shader_parameter("mata", Vector2(k.x, k.y))
		_b.set_shader_parameter("tanah", tanah)
		_b.set_shader_parameter("ada", _ada)
