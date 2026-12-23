extends Node3D
## Kotak kendali irigasi di tepi ladang: membeli upgrade dengan bahan dari ekspedisi (tombol E). Modelnya Kendali.glb;
## layarnya digambar dari keadaan permainan. Ukuran layar sama dengan LAYAR di game/blender/scripts/ladang/kendali.py.

const LAYAR := Vector3(0.0, 1.34, 0.1395)
const UKURAN := Vector2(0.235, 0.150)

var _vp: SubViewport
var _teks: Array[Label] = []
var _lama := ""


func _ready() -> void:
	_vp = SubViewport.new()
	_vp.size = Vector2i(752, 480)
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	_vp.disable_3d = true
	add_child(_vp)
	var latar := ColorRect.new()
	latar.color = Color(0.020, 0.032, 0.038)
	latar.size = Vector2(752, 480)
	_vp.add_child(latar)
	var pita := ColorRect.new()
	pita.color = Color(0.80, 0.33, 0.07)
	pita.size = Vector2(752, 8)
	pita.position = Vector2(0, 74)
	_vp.add_child(pita)
	for i in range(5):
		var l := Label.new()
		l.position = Vector2(30, [14, 104, 178, 252, 372][i])
		l.size = Vector2(700, 100)
		l.add_theme_font_size_override("font_size", [40, 40, 40, 36, 34][i])
		l.add_theme_color_override("font_color", [Color(0.92, 0.94, 0.92), Color(0.62, 0.86, 0.94), Color(0.62, 0.86, 0.94), Color(0.96, 0.78, 0.42), Color(0.55, 0.60, 0.60)][i])
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_vp.add_child(l)
		_teks.append(l)
	var g := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = UKURAN
	g.mesh = q
	g.position = LAYAR
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.01, 0.012, 0.014)
	m.roughness = 0.18
	m.emission_enabled = true
	m.emission_texture = _vp.get_texture()
	m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
	m.emission = Color.WHITE
	m.emission_energy_multiplier = 1.0
	m.disable_fog = true
	g.material_override = m
	g.visibility_range_end = 40.0
	add_child(g)
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(0.66, 1.80, 0.36)
	shape.shape = b
	shape.position = Vector3(0, 0.90, -0.02)
	body.add_child(shape)
	body.set_meta("plot", self)
	add_child(body)


func _process(_d: float) -> void:
	var baris := ["IRIGASI LADANG 1", "Air tangki  %d / %d" % [int(GameState.water_tank), int(GameState.tank_cap)],
		"Bahan  %d     Benih  %d" % [GameState.materials, GameState.seeds], "Berikutnya: " + GameState.next_upgrade_text(), GameState.clock_text()]
	var gab := "|".join(baris)
	if gab == _lama:
		return
	_lama = gab
	for i in range(5):
		_teks[i].text = baris[i]
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func interact() -> String:
	return GameState.buy_upgrade()


func prompt() -> String:
	return "Kotak kendali | E: pasang %s | Bahan: %d" % [GameState.next_upgrade_text(), GameState.materials]
