extends Node
## Perkiraan beban adegan tiap kelompok tanpa menggambar: segitiga benda yang masuk pandangan kamera, dan segitiga yang ikut membuat bayangan.
##   godot --headless --path game/godot res://tests/ukur_beban.tscn -- --titik nyc,forest


func tri(m: Mesh) -> int:
	var n := 0
	if m == null:
		return 0
	for s in range(m.get_surface_count()):
		if m is ArrayMesh:
			n += (m.surface_get_array_index_len(s) if m.surface_get_array_index_len(s) > 0 else m.surface_get_array_len(s)) / 3
		else:
			var a := m.surface_get_arrays(s)
			n += (a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] != null else a[Mesh.ARRAY_VERTEX].size()) / 3
	return n


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--titik")
	Setelan.uji = true
	Setelan.isi["otomatis"] = false                      # mutu dikunci: tanpa ini mesin foto yang lambat menurunkan mutu dan skala gambar sendiri
	Setelan.isi["skala_dinamis"] = false
	Setelan.isi["mutu"] = int(a[a.find("--mutu") + 1]) if a.has("--mutu") else 1
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	GameState.speed = 0.0
	GameState.station_hours = 10.0
	for k in String(a[i + 1] if i >= 0 else "nyc").split(","):
		if k.contains(":"):
			var q := k.split(":")
			main.player.pindah(float(q[1]), float(q[2]), float(q[4]), float(q[5]))
			main.peta.perbarui(main.player.global_position, true)
		else:
			main.ke_tempat(k)
		for x in range(60 if DisplayServer.get_name() == "headless" else 8):
			await get_tree().process_frame
		var cam := get_viewport().get_camera_3d()
		var bid := cam.get_frustum()
		var kel := {}
		for n: GeometryInstance3D in main.find_children("*", "GeometryInstance3D", true, false):
			if not n.is_visible_in_tree():
				continue
			var jml := 1
			var t := 0
			if n is MultiMeshInstance3D:
				if n.multimesh == null:
					continue
				jml = n.multimesh.visible_instance_count if n.multimesh.visible_instance_count >= 0 else n.multimesh.instance_count
				t = tri(n.multimesh.mesh) * jml
			elif n is MeshInstance3D:
				t = tri(n.mesh)
			if t == 0:
				continue
			var kt: AABB = n.global_transform * (n.custom_aabb if n.custom_aabb.size != Vector3.ZERO else n.get_aabb())
			var d := (kt.get_center() - cam.global_position).length()
			var dalam := (n.visibility_range_end <= 0.0 or d < n.visibility_range_end) and d >= n.visibility_range_begin
			if not dalam:
				continue
			var lihat := n.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			for p in bid:
				if p.distance_to(kt.get_support(-p.normal)) > 0.0:
					lihat = false
			var bayang := n.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and (Vector3(clampf(cam.global_position.x, kt.position.x, kt.end.x), clampf(cam.global_position.y, kt.position.y, kt.end.y), clampf(cam.global_position.z, kt.position.z, kt.end.z)) - cam.global_position).length() < 200.0
			var ind: Node = n.get_parent()
			var kunci := "%s/%s" % ["sel" if String(ind.name).begins_with("@") else ind.name, n.get_meta("set") if n.has_meta("set") else String(n.name).rstrip("0123456789").trim_suffix("_") if not String(n.name).begins_with("@") else ""]
			if kunci == "Peta/" or kunci == "sel/":
				kunci += str(main.get_path_to(n)).substr(0, 40).rstrip("0123456789") + (" " + str(n.multimesh.mesh.resource_path) if n is MultiMeshInstance3D else "") + (" " + str((n.material_override as ShaderMaterial).shader.resource_path).get_file() if n.material_override is ShaderMaterial else "")
			var e: Array = kel.get(kunci, [0, 0, 0, 0])
			if lihat:
				e[0] += t
				e[2] += 1
			if bayang:
				e[1] += t
			e[3] += jml
			kel[kunci] = e
		var u := kel.keys()
		u.sort_custom(func(x, y): return kel[x][0] + kel[x][1] > kel[y][0] + kel[y][1])
		var jl := [0, 0, 0]
		for x in u:
			for q in range(3):
				jl[q] += kel[x][q]
		print("== %s: %.2f juta segitiga terlihat, %.2f juta calon bayangan, %d simpul" % [k, jl[0] / 1e6, jl[1] / 1e6, jl[2]])
		for x in u.slice(0, 26):
			print("  %9d terlihat %9d bayangan %4d simpul %6d benda  %s" % [kel[x][0], kel[x][1], kel[x][2], kel[x][3], x])
	get_tree().quit()
