extends Node3D
## Siklus siang dan malam: rumus updateLighting() versi web. Mengisi uniform global st_* dan satu DirectionalLight3D
## yang arahnya selalu dari sumbu ke pemain (pembawa bayangan; warna dan arah sebenarnya dihitung di shader).

var matahari: DirectionalLight3D
var env: Environment
var angkasa := Angkasa.new()
var kabar := ""                                          # pemberitahuan gerhana, diambil main.gd
var jam := 10.0
var malam := 0.0
var luar := false                                        # kamera di luar silinder: tanpa kabut, ambien bintang dan pantulan Saturnus
var _sudut := 0.0


func _ready() -> void:
	env = Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/langit.gdshader")
	angkasa.pasang(sm)
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_white = 12.0
	env.ssao_enabled = true
	env.ssao_radius = 1.6
	env.ssao_intensity = 1.6
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_bloom = 0.03
	env.glow_hdr_threshold = 1.1
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	matahari = DirectionalLight3D.new()
	matahari.shadow_enabled = true
	matahari.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	matahari.directional_shadow_max_distance = 200.0
	matahari.directional_shadow_blend_splits = true
	matahari.shadow_blur = 1.6
	matahari.shadow_normal_bias = 1.4
	matahari.light_cull_mask = 0xFFFFFFFF & ~(3 << 18)
	add_child(matahari)


static func _ss(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)


func perbarui(h: float, p: Vector3, dt: float, tutup := 0.0, ov := 0.0) -> void:
	jam = fposmod(h, 24.0)
	var x := jam
	var day := _ss(5.5, 7.5, x) * (1.0 - _ss(17.5, 19.5, x))
	var senja := minf(1.0, exp(-pow((x - 18.2) / 1.1, 2.0)) + 0.6 * exp(-pow((x - 6.6) / 0.9, 2.0)))
	var kuat := (0.04 + 0.9 * day) * (1.0 - 0.5 * ov)          # mendung meredupkan garis matahari, cahaya jadi rata
	var warna := Vector3(1.0, 0.97 - 0.14 * senja, 0.92 - 0.32 * senja)
	var amb := Vector3(0.02, 0.025, 0.045).lerp(Vector3(0.196, 0.202, 0.149), day).lerp(Vector3(0.2, 0.14, 0.09), senja * 0.6 * (1.0 - 0.6 * ov))
	amb = amb.lerp(Vector3(0.16, 0.17, 0.19) * (0.15 + day), 0.6 * ov)
	var cap := 0.05 + 0.25 * day + 1.1 * senja * (1.0 - 0.35 * ov)
	malam = 1.0 - _ss(5.8, 7.2, x) * (1.0 - _ss(17.8, 19.4, x))
	var kb := Vector3(0.05, 0.06, 0.09).lerp(Vector3(0.68, 0.76, 0.86), day).lerp(Vector3(0.86, 0.66, 0.46), minf(1.0, senja * 0.75) * (1.0 - 0.5 * ov))
	kb = kb.lerp(Vector3(0.08 + 0.5 * day, 0.085 + 0.52 * day, 0.1 + 0.53 * day), 0.7 * ov)
	var kabut := Color(kb.x, kb.y, kb.z).srgb_to_linear()
	var pagi := _ss(4.8, 6.0, x) * (1.0 - _ss(7.2, 9.5, x)) * (1.0 - ov)
	var g := warna * kuat
	var seberang := (g * (1.0 - 0.35 * tutup) + amb + Vector3(1.0, 0.7, 0.36) * cap * 0.35) * Vector3(0.310, 0.350, 0.139)
	var rs := RenderingServer
	rs.global_shader_parameter_set("st_garis", g)
	rs.global_shader_parameter_set("st_ambien", amb)
	rs.global_shader_parameter_set("st_kabut", Vector3(kabut.r, kabut.g, kabut.b))
	rs.global_shader_parameter_set("st_kabut_k", 0.00015 * (1.0 + 0.25 * tutup + 0.9 * ov + 4.0 * pagi) * (0.12 if luar else 1.0))
	rs.global_shader_parameter_set("st_cap", cap)
	rs.global_shader_parameter_set("st_malam", malam)
	rs.global_shader_parameter_set("st_seberang", seberang)
	var kb_ := angkasa.perbarui(dt)
	if kb_ != "":
		kabar = kb_
	_sudut = fposmod(_sudut + Stasiun.OMEGA * dt, TAU)
	rs.global_shader_parameter_set("st_putar", _sudut)
	var c := cos(_sudut)
	var s := sin(_sudut)
	rs.global_shader_parameter_set("st_surya", Vector3(0.4226 * s, 0.4226 * c, 0.9063) * maxf(angkasa.k, 0.001))
	# benda berbahan standar (KS-07S, petak) memakai cahaya dan ambien biasa dengan nilai yang sama
	matahari.light_color = Color(warna.x, warna.y, warna.z).linear_to_srgb()
	matahari.light_energy = kuat * 1.0
	env.ambient_light_color = Color(amb.x, amb.y, amb.z).linear_to_srgb()
	env.ambient_light_energy = 1.0
	env.tonemap_exposure = 0.85 if luar else lerpf(1.5, 0.85, day)
	var up := Stasiun.atas(p)
	matahari.global_basis = Basis.looking_at(-up, Vector3(0, 0, 1))
