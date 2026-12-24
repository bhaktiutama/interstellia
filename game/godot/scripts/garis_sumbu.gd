class_name GarisSumbu
extends Node3D
## Garis matahari: sumber cahaya utama stasiun, tabung bercahaya di sumbu dari za 80 sampai 7.920 (versi web tahap 5), dan pendarnya.
## Lima modul cincin di tulang sumbu sudah ada di data peta. Terang dan warnanya mengikuti jam lewat st_garis (waktu_cahaya.gd).


func _ready() -> void:
	name = "GarisSumbu"
	_tabung(1.0, 16, 160, "garis_sumbu", 0)
	_tabung(190.0, 40, 64, "pendar_sumbu", 3)


func _tabung(r: float, sisi: int, ruas: int, sh: String, urut: int) -> void:
	var m := CylinderMesh.new()
	m.top_radius = r
	m.bottom_radius = r
	m.height = 7840.0
	m.radial_segments = sisi
	m.rings = ruas
	var b := ShaderMaterial.new()
	b.shader = load("res://shaders/%s.gdshader" % sh)
	b.render_priority = urut
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = b
	n.rotation.x = PI / 2
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3(-200, -3930, -200), Vector3(400, 7860, 400))
	add_child(n)
