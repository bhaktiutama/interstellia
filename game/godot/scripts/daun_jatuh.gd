class_name DaunJatuh
extends MultiMeshInstance3D
## Daun gugur dari pohon terdekat: turun berayun, terbawa angin dan Coriolis, lalu diam di tanah (versi web FALL, copper4.md).

const MAKS := 3000
const POHON := 48
var peta: Peta
var pohon: PohonNyata
var _bh: ShaderMaterial
var _akhir := Vector3(1e9, 0, 0)


func pasang(p: Peta) -> void:
	peta = p
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]:
		st.set_uv(Vector2(q[0] * 0.5 + 0.5, q[1] * 0.5 + 0.5))
		st.set_normal(Vector3.UP)
		st.add_vertex(Vector3(q[0] * 0.040, 0, q[1] * 0.030))
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = st.commit()
	multimesh.instance_count = MAKS
	for i in range(MAKS):
		multimesh.set_instance_transform(i, Transform3D.IDENTITY)
		multimesh.set_instance_custom_data(i, Color(randf(), randf(), randf(), i % POHON))
	_bh = ShaderMaterial.new()
	_bh.shader = load("res://shaders/daun_jatuh.gdshader")
	material_override = _bh
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 16384.0
	jumlah(2200)


func jumlah(n: int) -> void:
	multimesh.visible_instance_count = n


func perbarui(k: Vector3) -> void:
	if pohon == null or Vector2(Stasiun.bungkus(k.x - _akhir.x), k.y - _akhir.y).length() < 12.0:
		return
	_akhir = k
	var a := pohon.sumber_daun(k, 110.0, POHON)
	visible = not a.is_empty() and k.z < 80.0
	if not visible:
		return
	var s := PackedVector4Array()
	var w := PackedVector4Array()
	for i in range(POHON):
		var q: Array = a[i % a.size()]
		s.append(Vector4(q[1], q[2], q[3] + q[4] * 0.62, q[5]))
		w.append(Vector4(q[6].r, q[6].g, q[6].b, q[3]))
	_bh.set_shader_parameter("sumber", s)
	_bh.set_shader_parameter("rona", w)
