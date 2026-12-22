class_name KS07SModel
extends Node3D
## Model KS-07S v2 (game/blender/ks07s_v2): memasang jarak LOD, membuka / menutup bagian bergerak,
## dan memindahkan tabrakan ke lapis yang bisa dikenali sinar interaksi pemain.

const SCENE := preload("res://assets/wahana/ks07s/KS07S_v2.glb")
## Batas jarak tiap LOD dalam meter (panduan-visual-aset.md bagian 6).
const LOD_DIST := [0.0, 25.0, 70.0, 200.0, 4000.0]
const DETAIL_PARTS := ["Badan", "KakiHidung", "KakiL", "KakiR", "Kanopi", "Kokpit", "RotorL", "RotorR", "Tangga"]

var root: Node3D
var _rotors: Array[Node3D] = []
var rotor_speed := 0.0          # rad/detik


func _ready() -> void:
	root = SCENE.instantiate()
	add_child(root)
	for p in DETAIL_PARTS:
		_range(root.find_child("SM_KS07S_" + p, true, false), 0)
	for i in range(1, 4):
		_range(root.find_child("SM_KS07S_LOD%d" % i, true, false), i)
	for r in ["RotorL", "RotorR"]:
		_rotors.append(root.find_child("SM_KS07S_" + r, true, false))


func _range(n: Node, lod: int) -> void:
	var g := n as GeometryInstance3D
	if g == null:
		push_error("KS07S: bagian LOD %d tidak ditemukan" % lod)
		return
	g.visibility_range_begin = LOD_DIST[lod]
	g.visibility_range_end = LOD_DIST[lod + 1]
	g.visibility_range_begin_margin = 0.0
	g.visibility_range_end_margin = 0.0


func bodies() -> Array:
	return root.find_children("*", "StaticBody3D", true, false)


func _process(delta: float) -> void:
	if rotor_speed != 0.0:
		_rotors[0].rotate_y(rotor_speed * delta)
		_rotors[1].rotate_y(-rotor_speed * delta)
