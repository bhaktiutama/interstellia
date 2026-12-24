extends Node
## Benda pembuat bayangan yang berada jauh di atas pemain (sisi seberang silinder, sumbu) dan bisa menjatuhkan kotak gelap yang ikut bergerak.
## Setiap bahannya harus memakai bayang_jauh() dari stasiun.gdshaderinc.
##   godot --headless --path game/godot res://tests/uji_bayang.tscn


func _ready() -> void:
	Setelan.uji = true
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	var salah := {}
	for q in [[3724.0, 1861.0], [41.0, 657.0], [300.0, 7281.0], [2095.0, 374.0], [2634.0, 4600.0], [4383.0, 1625.0], [100.0, 1500.0], [5400.0, 900.0]]:
		main.player.pindah(q[0], q[1], 0.0, 0.0)
		main.peta._antre.clear()
		main.peta.perbarui(main.player.global_position, true)
		for i in range(4):
			await get_tree().process_frame
		var p: Vector3 = main.player.global_position
		var up := Stasiun.atas(p)
		var kolom := AABB(p + up * 350.0, Vector3.ZERO).expand(p + up * 2010.0).grow(150.0)
		for n: GeometryInstance3D in main.find_children("*", "GeometryInstance3D", true, false):
			if not n.is_visible_in_tree() or n.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				continue
			var kt: AABB = n.global_transform * (n.custom_aabb if n.custom_aabb.size != Vector3.ZERO else n.get_aabb())
			if not kt.intersects(kolom) or (n.visibility_range_end > 0.0 and kt.get_center().distance_to(p) > n.visibility_range_end + 1.0):
				continue
			var b: Material = n.material_override
			if b == null and n is MeshInstance3D and n.mesh:
				b = n.mesh.surface_get_material(0)
			elif b == null and n is MultiMeshInstance3D and n.multimesh and n.multimesh.mesh:
				b = n.multimesh.mesh.surface_get_material(0)
			var aman: bool = b is ShaderMaterial and "bayang_jauh(" in b.shader.code
			if not aman:
				var kunci := "%s | %s" % [str(n.get_parent().name).rstrip("0123456789@"), b.shader.resource_path.get_file() if b is ShaderMaterial else str(b)]
				if not salah.has(kunci):
					salah[kunci] = str(n.name) + " " + str(kt.size.round())
	for k in salah:
		print("  GAGAL ", k, "  mis. ", salah[k])
	print("SELESAI: %d gagal" % salah.size())
	get_tree().quit(1 if salah.size() else 0)
