class_name Payung
## Payung pejalan saat hujan: jaring dari Blender, warna dan bukaan per orang lewat INSTANCE_CUSTOM (bukaan, duduk, warna).

static var _m: Mesh


static func jaring() -> Mesh:
	if _m == null:
		var a: Node = load("res://assets/orang/Payung.glb").instantiate()
		_m = (a.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		a.free()
	return _m


static func bahan(derau: Texture2D) -> ShaderMaterial:
	var b := ShaderMaterial.new()
	b.shader = load("res://shaders/payung.gdshader")
	b.set_shader_parameter("derau", derau)
	return b
