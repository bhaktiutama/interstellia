extends Node3D
## Vertical slice 1: satu halaman tani kecil di stasiun.
## Adegan dibangun lewat kode supaya mudah dibaca dan diubah bersama Claude; aset dari game/blender (.glb).

const PlotScript := preload("res://scripts/plot.gd")
const PlayerScript := preload("res://scripts/player.gd")
const TerminalScript := preload("res://scripts/terminal.gd")
const ShuttleScript := preload("res://scripts/shuttle.gd")

var plots: Array = []
var player  # CharacterBody3D dengan player.gd
var hud: Label
var prompt_label: Label
var log_label: Label
var _log: Array = []
var _log_t := 0.0


func _ready() -> void:
	_build_environment()
	_build_ground()
	for i in range(3):
		var p := Node3D.new()
		p.set_script(PlotScript)
		p.name = "P%d" % (i + 1)
		p.position = Vector3(-4.0 + 4.0 * i, 0, -6.0)
		add_child(p)
		plots.append(p)
	var term := Node3D.new()
	term.set_script(TerminalScript)
	term.name = "Terminal"
	term.position = Vector3(6.5, 0, -4.0)
	term.rotation.y = -PI / 2
	add_child(term)
	var ship := Node3D.new()
	ship.set_script(ShuttleScript)
	ship.name = "KS07S"
	ship.position = Vector3(2.0, 0, 10.0)
	ship.rotation.y = PI * 0.15
	add_child(ship)
	player = CharacterBody3D.new() as CharacterBody3D
	player.set_script(PlayerScript)
	player.position = Vector3(0, 0.1, 2.0)
	add_child(player)
	player.interacted.connect(_say)
	_build_hud()
	GameState.message.connect(_say)
	GameState.time_jumped.connect(_on_jump)
	_say("Selamat datang di Copper Corn Station. Tanam jagung di petak (E), siram, lalu panen.")


func _build_environment() -> void:
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.32, 0.45, 0.62)
	sm.sky_horizon_color = Color(0.70, 0.74, 0.78)
	sm.ground_horizon_color = Color(0.55, 0.56, 0.52)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.ssao_enabled = true
	env.glow_enabled = true
	env.fog_enabled = true
	env.fog_density = 0.0015
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, 35, 0)
	sun.light_energy = 1.3
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	add_child(sun)


func _build_ground() -> void:
	var mesh := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(120, 120)
	mesh.mesh = pm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.30, 0.36, 0.22)
	m.roughness = 0.95
	mesh.material_override = m
	add_child(mesh)
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(120, 1, 120)
	shape.shape = b
	shape.position.y = -0.5
	body.add_child(shape)
	add_child(body)


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(16, 12)
	hud.add_theme_font_size_override("font_size", 18)
	hud.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	layer.add_child(hud)
	var cross := Label.new()
	cross.text = "+"
	cross.set_anchors_preset(Control.PRESET_CENTER)
	cross.add_theme_font_size_override("font_size", 22)
	layer.add_child(cross)
	prompt_label = Label.new()
	prompt_label.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	prompt_label.position.y -= 110
	prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt_label.add_theme_font_size_override("font_size", 18)
	prompt_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	layer.add_child(prompt_label)
	log_label = Label.new()
	log_label.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	log_label.position += Vector2(16, -150)
	log_label.add_theme_font_size_override("font_size", 16)
	log_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	layer.add_child(log_label)


func _say(text: String) -> void:
	if text == "":
		return
	_log.append(text)
	while _log.size() > 5:
		_log.pop_front()
	log_label.text = "\n".join(_log)
	_log_t = 12.0


func _on_jump(_hours: float, _place: String) -> void:
	# plot memproses lompatan lebih dulu (tersambung lebih awal); laporan robot dikumpulkan setelahnya
	await get_tree().process_frame
	var parts: Array = []
	for p in plots:
		var r: String = p.take_report()
		if r != "":
			parts.append(r)
	if parts.size() > 0:
		_say("Selama pergi: " + ", ".join(parts) + ".")


func _unhandled_input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	match k.physical_keycode:
		KEY_T:
			GameState.speed = 60.0 if GameState.speed < 2.0 else 1.0
			_say("Waktu stasiun %dx." % int(GameState.speed))
		KEY_F5:
			GameState.save_game(plots)
		KEY_F9:
			GameState.load_game(plots)


func _process(delta: float) -> void:
	hud.text = "%s  (waktu %dx, T)\nBenih: %d paket   Gudang: %d/%d tongkol   Air: %d/%d   Bahan: %d   Ekspedisi: %d%s" % [
		GameState.clock_text(), int(GameState.speed), GameState.seeds, GameState.harvested, GameState.storage_cap,
		int(GameState.water_tank), int(GameState.tank_cap), GameState.materials, GameState.expeditions,
		"   Robot panen: aktif" if GameState.has_robot else ""]
	var t = player.target()
	prompt_label.text = t.prompt() if t and t.has_method("prompt") else ""
	if _log_t > 0.0:
		_log_t -= delta
		if _log_t <= 0.0:
			log_label.text = ""
			_log.clear()
