extends Node
## Foto terbang tiap wahana. --wahana ks07,pr11,gx01 --keadaan sandar,terbang,luar,luarsandar --bingkai 1 --mutu 2 [--diam] [--belok 0.15].
## terbang = dari kokpit, luar = kamera belakang; berakhiran "belok" = sedang menikung ke kanan. Beberapa bingkai berurutan memperlihatkan kedipan.
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(k: String, d: String) -> String:
		var i := a.find(k)
		return a[i + 1] if i >= 0 else d
	var out: String = ambil.call("--out", "user://")
	Setelan.uji = true
	Setelan.isi["mutu"] = int(ambil.call("--mutu", "2"))
	Setelan.isi["otomatis"] = false
	Setelan.isi["skala_dinamis"] = false
	var main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	while not main.siap:
		await get_tree().process_frame
	for i in range(5):
		await get_tree().process_frame
	var pb: Pelabuhan = main.pelabuhan
	GameState.station_hours = float(ambil.call("--jam", "10"))
	pb.ke_dermaga()
	for id in String(ambil.call("--wahana", "ks07")).split(","):
		pb.mode = "pilih"
		pb.pilih_kapal(id)
		pb._duduk()
		for md in String(ambil.call("--keadaan", "sandar,terbang,luar,luarsandar")).split(","):
			pb.belakang = md.begins_with("luar")
			pb._qk_ada = false
			var laju := 45.0
			if md.ends_with("sandar"):
				pb.mode = "sandar"
				pb.p = pb.sandaran(0)[0]
				pb.q = pb.sandaran(0)[1]
			else:
				pb.mode = "terbang"
				pb.p = Vector3(700, 900, -5200)
				pb.q = Basis.looking_at(Vector3(-0.5, -0.45, 0.75)).get_rotation_quaternion()
				pb.w = Vector3.ZERO
				pb._t_terbang = 0.0
				if a.has("--diam"):                                        # tanpa gerak: beda antar bingkai yang tersisa = kedipan
					laju = 0.0
				pb.gas = pow(laju / float(Pelabuhan.SIFAT[id]["laju"]), 1.0 / 1.6)
				pb.v = pb.q * Vector3(0, 0, -laju)
				pb.uji = {"f": 0.0, "kx": 1.0 if md.ends_with("belok") else 0.0}
				pb._lihat = Vector2(1.2, 0.0) if md.contains("toleh") else Vector2.ZERO      # toleh: kepala atau kamera diputar mouse 70 derajat ke kiri
				RenderingServer.render_loop_enabled = false
				for i in range(12):                                         # sikap menikung: langkah pasti, tidak bergantung cepatnya mesin foto
					pb.langkah(0.05)
				RenderingServer.render_loop_enabled = true
			for i in range(3):
				await get_tree().process_frame
			for i in range(int(ambil.call("--bingkai", "1"))):
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(out.path_join("%s-%s-%d.png" % [id, md, i]))
				print(id, " ", md, " ", i, " dt %.3f" % main.get_process_delta_time())
	get_tree().quit()
