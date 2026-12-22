extends Node3D
## Terminal stasiun: membeli upgrade dengan bahan dari ekspedisi (tombol E).

func _ready() -> void:
	var mesh := MeshInstance3D.new()
	var bx := BoxMesh.new()
	bx.size = Vector3(0.7, 1.3, 0.45)
	mesh.mesh = bx
	mesh.position.y = 0.65
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.2, 0.22, 0.25)
	m.roughness = 0.5
	mesh.material_override = m
	add_child(mesh)
	var screen := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.5, 0.32)
	screen.mesh = q
	screen.position = Vector3(0, 1.05, 0.231)
	var sm := StandardMaterial3D.new()
	sm.albedo_color = Color(0.1, 0.5, 0.6)
	sm.emission_enabled = true
	sm.emission = Color(0.2, 0.8, 1.0)
	sm.emission_energy_multiplier = 1.5
	screen.material_override = sm
	add_child(screen)
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = bx.size
	shape.shape = b
	shape.position.y = 0.65
	body.add_child(shape)
	body.set_meta("plot", self)
	add_child(body)


func interact() -> String:
	return GameState.buy_upgrade()


func prompt() -> String:
	return "Terminal | E: pasang %s | Bahan: %d" % [GameState.next_upgrade_text(), GameState.materials]
