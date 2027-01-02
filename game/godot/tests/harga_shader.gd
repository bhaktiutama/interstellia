extends Node3D
## Menyusun tiap shader satu per satu di layar kosong, supaya penyusun kartu grafis bisa melaporkan harganya (jumlah perintah, tekstur, register).
## Tanpa kartu grafis: driver AMD Mesa dengan kartu semu sekelas GTX 1060. Cara pakai dan ringkasan: ekspor/harga_shader.sh.

func _ready() -> void:
	Setelan.uji = true
	var a := OS.get_cmdline_user_args()
	var pilih := PackedStringArray()
	if a.has("--shader"):
		pilih = a[a.find("--shader") + 1].split(",")
	var kam := Camera3D.new()
	add_child(kam)
	kam.make_current()
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	add_child(we)
	var l := DirectionalLight3D.new()
	l.shadow_enabled = true
	l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	add_child(l)
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)
	for i in range(4):
		await get_tree().process_frame
	var dasar := {"-kosong": "shader_type spatial; void fragment() { ALBEDO = vec3(0.5); }",
		"-tanpacahaya": "shader_type spatial; render_mode unshaded; void fragment() { ALBEDO = vec3(0.5); }",
		"-pantulsendiri": "shader_type spatial; void fragment() { ALBEDO = vec3(0.5); IRRADIANCE = vec4(0.5); RADIANCE = vec4(0.5); FOG = vec4(0.5); }",
		"-hitungverteks": "shader_type spatial; render_mode vertex_lighting; void fragment() { ALBEDO = vec3(0.5); }",
		"-tanpakilap": "shader_type spatial; render_mode specular_disabled, ambient_light_disabled; void fragment() { ALBEDO = vec3(0.5); }"}
	for f: String in Array(dasar.keys()).map(func(q: String) -> String: return q + ".gdshader") + Array(DirAccess.get_files_at("res://shaders")):
		if not f.ends_with(".gdshader") or (not pilih.is_empty() and not pilih.has(f.get_basename())):
			continue
		var s: Shader
		if dasar.has(f.get_basename()):
			s = Shader.new()
			s.code = dasar[f.get_basename()]
		else:
			s = load("res://shaders/" + f)
		if s.get_mode() != Shader.MODE_SPATIAL:
			continue
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		var b := ShaderMaterial.new()
		b.shader = s
		m.material_override = b
		m.position = Vector3(0, 0, -3)
		printerr("MULAI ", f.get_basename())
		add_child(m)
		for i in range(6):
			await get_tree().process_frame
		await get_tree().create_timer(0.5).timeout
		printerr("SELESAI ", f.get_basename())
		m.queue_free()
		await get_tree().process_frame
	get_tree().quit()
