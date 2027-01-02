extends Node
## Ukur kehalusan gerak awan: bingkai berurutan dengan langkah waktu tetap, selisih antarbingkai dicetak. Dulu melonjak tiap detik; sekarang harus rata.
##   godot --path . res://tests/gerak_awan.tscn -- --out folder --langkah 0.05 --jumlah 50
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(n: String, d: String) -> String: return a[a.find(n) + 1] if a.has(n) else d
	var c: Node = preload("res://scripts/waktu_cahaya.gd").new()
	add_child(c)
	var w := Awan.new()
	add_child(w)
	w.mode = "berawan"
	w.tutup = 0.55
	w.hitung(0.0)
	var pos := Stasiun.pos(0.0, 2500.0, 2.0)
	c.perbarui(13.0, pos, 0.0, 0.5, 0.0)
	var k := Camera3D.new()
	add_child(k)
	k.fov = 50.0
	k.far = 9000.0
	var up := Stasiun.atas(pos)
	k.look_at_from_position(pos, pos + up * 0.55 + Vector3(0, 0, 1.0), up)
	k.current = true
	w.atur(2)
	w.set("main_vr", null)
	var dt := float(ambil.call("--langkah", "0.05"))
	for i in range(3):
		w.perbarui(1.01, 0.0)
		await get_tree().process_frame
	var lalu: Image = null
	var s := ""
	for i in range(int(ambil.call("--jumlah", "50"))):
		w.perbarui(dt, 0.0)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var g := get_viewport().get_texture().get_image()
		g.convert(Image.FORMAT_L8)
		if i % 10 == 0:
			g.save_png("%s/awan-%02d.png" % [ambil.call("--out", "/tmp"), i])
		if lalu:
			s += "%.3f " % (float(g.compute_image_metrics(lalu, true)["mean"]))
		lalu = g
	print("SELISIH ", s)
	get_tree().quit()
