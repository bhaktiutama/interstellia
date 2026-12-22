extends Node
## Ambil screenshot dari dalam game (butuh layar atau Xvfb):
##   godot --path game/godot res://tests/foto.tscn -- --out /folder/tujuan

var out := "user://"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--out")
	if i >= 0 and i + 1 < args.size():
		out = args[i + 1]
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	GameState.speed = 1.0
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var pl = main.player
	# petak 1 siap panen, petak 2 berbunga, petak 3 baru ditanam
	main.plots[0].interact()
	main.plots[0].auto_irrigation = true
	main.plots[0].simulate(150.0)
	main.plots[1].interact()
	main.plots[1].auto_irrigation = true
	main.plots[1].simulate(80.0)
	main.plots[2].interact()
	main.plots[2].interact()

	# 1: pemandangan halaman tani dan shuttle
	_aim(pl, Vector3(13.0, 0.1, 15.0), Vector3(-1.0, 0.5, -3.0))
	await _shot("game-1-halaman.png")
	# 1b, 1c: KS-07S dari depan dan belakang
	_aim(pl, Vector3(9.5, 0.1, 2.5), Vector3(2.5, 1.6, 9.5))
	await _shot("game-ks07s-depan.png")
	_aim(pl, Vector3(-8.5, 0.1, 6.5), Vector3(1.0, 1.8, 10.5))
	await _shot("game-ks07s-belakang.png")
	# 2: dekat petak siap panen, prompt panen di HUD
	_aim(pl, Vector3(-4.0, 0.1, -3.4), Vector3(-4.0, 0.9, -6.0))
	await _shot("game-2-panen.png")
	# 3: setelah ekspedisi Millar (log di layar)
	GameState.materials = 8
	main.get_node("Terminal").interact()
	GameState.expedition(2)
	await get_tree().process_frame
	_aim(pl, Vector3(-1.0, 0.1, -1.0), Vector3(0.0, 0.7, -6.0))
	await _shot("game-3-setelah-millar.png")
	get_tree().quit()


func _aim(pl, pos: Vector3, look: Vector3) -> void:
	pl.global_position = pos
	pl.velocity = Vector3.ZERO
	var eye := pos + Vector3(0, 1.65, 0)
	var d := look - eye
	pl.rotation.y = atan2(-d.x, -d.z)
	pl.camera.rotation.x = atan2(d.y, Vector2(d.x, d.z).length())


func _shot(name: String) -> void:
	for k in range(8):
		await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png(out.path_join(name))
	print("foto ", out.path_join(name))
