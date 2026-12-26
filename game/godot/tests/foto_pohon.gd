extends Node3D
## Foto tiap jenis pohon di panggung kecil berpencahayaan stasiun (tanpa peta, jadi cepat).
##   res://tests/foto_pohon.tscn -- --out <folder> --jenis oak,maple --sudut dekat,main,sedang,jauh --jam 10 [--musim 0.8] [--warna 0] [--jajar]

const Cahaya := preload("res://scripts/waktu_cahaya.gd")


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(k: String, d: String) -> String:
		var i := a.find(k)
		return a[i + 1] if i >= 0 else d
	var out: String = ambil.call("--out", "user://")
	var jam := float(ambil.call("--jam", "10"))
	var daftar := String(ambil.call("--jenis", "oak")).split(",")
	var cahaya := Node3D.new()
	cahaya.set_script(Cahaya)
	add_child(cahaya)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 3000.0
	add_child(cam)
	cam.current = true
	var lantai := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(900, 900)
	lantai.mesh = pl
	var bh := StandardMaterial3D.new()
	bh.albedo_color = Color(0.17, 0.21, 0.09)
	bh.roughness = 1.0
	lantai.material_override = bh
	add_child(lantai)
	lantai.global_transform = Stasiun.di(500.0, 4000.0)
	var langit := MeshInstance3D.new()                       # tirai latar: warna daratan seberang
	var bl := SphereMesh.new()
	bl.radius = 700.0
	bl.height = 1400.0
	bl.flip_faces = true
	langit.mesh = bl
	var bs := StandardMaterial3D.new()
	bs.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bs.albedo_color = Color(0.55, 0.62, 0.60) if jam < 18.0 else Color(0.02, 0.025, 0.03)
	langit.material_override = bs
	add_child(langit)
	langit.global_position = Stasiun.pos(500.0, 4000.0)
	var ph := PohonNyata.new()
	add_child(ph)
	var data := PackedFloat32Array()
	var warna: Array = [0.0, 0.0, 0.0]                      # --warna n = palet musim gugur ke-n jenis itu di versi web (PohonNyata.GUGUR)
	var w := float(ambil.call("--musim", "0"))
	var jarak := float(ambil.call("--spasi", "60"))
	for i in range(daftar.size()):
		var j := daftar[i]
		var ms := {"H": 10.0, "W": 4.0}
		var d := FileAccess.get_file_as_bytes(PohonNyata.F + j + ".bin").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
		var h: Dictionary = JSON.parse_string(d.slice(4, 4 + d.decode_u32(0)).get_string_from_utf8())
		ms["H"] = h["H"]
		ms["W"] = h["W"]
		var s: float = h["skala"]
		if j.ends_with("_b"):
			s = maxf(s, 1.5)
		var t := Stasiun.di(500.0, 4000.0 + (i - daftar.size() / 2) * jarak, -0.3, 1.97)
		var b := t.basis.scaled(Vector3.ONE * s)
		var bunga := j == "bunga"
		var g: Array = PohonNyata.GUGUR.get(j.trim_suffix("_b"), [0.0, 0.0, ["kuning"]])
		var cw: Color = PohonNyata.PALET[g[2][int(ambil.call("--warna", "0")) % g[2].size()]].srgb_to_linear()
		warna = [cw.r, cw.g, cw.b]
		data.append_array([b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z,
			0.89 if bunga else warna[0], 0.52 if bunga else warna[1], 0.64 if bunga else warna[2], 1.0 if bunga else (w if g[0] > 0.0 else 0.0), PohonNyata.JENIS.find(j.trim_suffix("_b")) * 2, ms["H"] / s, ms["W"] / s, 0.0])
	ph.pasang_data(data, Array(daftar))
	var muat := func(nama: String, dari: Vector3, ke: Vector3, atas: Vector3) -> void:
		cam.global_position = dari
		cam.look_at(ke, atas)
		cahaya.perbarui(jam, dari, 0.0)
		cam.current = true
		ph.perbarui(dari)
		for i in range(4):
			await get_tree().process_frame
			ph.perbarui(dari)
		get_viewport().get_texture().get_image().save_png(out.path_join(nama + ".png"))
		print(nama, " segitiga ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " panggilan ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var sd := String(ambil.call("--sudut", "dekat,main")).split(",")
	if sd.has("jajar"):
		var c := Stasiun.di(500.0, 4000.0)
		await muat.call("jajar", c * Vector3(-float(ambil.call("--mundur", "60")), 6.0, 0), c * Vector3(0, 9.0, 0), c.basis.y)
	for i in range(daftar.size()):
		var t := Stasiun.di(500.0, 4000.0 + (i - daftar.size() / 2) * jarak, -0.3, 1.97)
		var up := t.basis.y
		var m: Dictionary = {}
		for x in ph._model:
			if not x.is_empty() and x["nama"] == daftar[i]:
				m = x
		var tp: PackedFloat32Array = m["tempat"]
		# ranting terendah di tepi tajuk
		var pil := 0
		var nil := -1e9
		for q in range(tp.size() / 16):
			var p := Vector3(tp[q * 16 + 3], tp[q * 16 + 7], tp[q * 16 + 11])
			var rr := Vector2(p.x, p.z).length() / float(m["W"])
			var v := rr * 2.0 - absf(p.y - maxf(2.2, m["H"] * 0.30)) * 0.6
			if v > nil:
				nil = v
				pil = q
		var p0 := Vector3(tp[pil * 16 + 3], tp[pil * 16 + 7], tp[pil * 16 + 11])
		var lr := (p0 * Vector3(1, 0, 1)).normalized()
		var j := daftar[i]
		var H: float = m["H"]
		if sd.has("dekat"):
			await muat.call(j + "-dekat", t * (p0 + lr * 1.15 + Vector3(0, 0.15, 0)), t * (p0 + Vector3(0, 0.05, 0)), up)
		if sd.has("bawah"):
			await muat.call(j + "-bawah", t * (Vector3(0.7, 0, -1).normalized() * float(m["W"]) * 0.75 + Vector3(0, 2.0, 0)), t * Vector3(0, H * 0.55, 0), up)
		if sd.has("kulit"):
			await muat.call(j + "-kulit", t * Vector3(0.6, 1.6, -1.9), t * Vector3(0, 1.3, 0), up)
		if sd.has("main"):
			await muat.call(j + "-main", t * (Vector3(0.3, 0, -1).normalized() * (H * 1.15 * float(OS.get_environment("DKT") if OS.has_environment("DKT") else "1") + 3.0) + Vector3(0, 2.0, 0)), t * Vector3(0, H * 0.47, 0), up)
		if sd.has("sedang"):
			await muat.call(j + "-sedang", t * (Vector3(0.3, 0, -1).normalized() * 45.0 + Vector3(0, 2.0, 0)), t * Vector3(0, H * 0.5, 0), up)
		if sd.has("jauh"):
			await muat.call(j + "-jauh", t * (Vector3(0.3, 0, -1).normalized() * 95.0 + Vector3(0, 2.0, 0)), t * Vector3(0, H * 0.5, 0), up)
	get_tree().quit()
