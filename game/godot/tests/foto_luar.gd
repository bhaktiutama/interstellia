extends Node3D
## Foto studio bagian luar stasiun tanpa isi silinder: --titik nama:yaw:pitch:jarak:z[:x:y] (kamera luar) atau nama:K:px:py:pz:tx:ty:tz (bebas).
class Tiruan extends Node3D:
	var cahaya
	var player: Node3D
	var hub := {"melayang": false}
	var layar := {"layar": ""}


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ambil := func(k: String, d: String) -> String:
		var i := a.find(k)
		return a[i + 1] if i >= 0 else d
	var out: String = ambil.call("--out", "user://")
	var m := Tiruan.new()
	add_child(m)
	m.cahaya = load("res://scripts/waktu_cahaya.gd").new()
	m.add_child(m.cahaya)
	m.player = Node3D.new()
	m.add_child(m.player)
	var l := Luar.new()
	m.add_child(l)
	l.pasang(m)
	var t0 := Time.get_ticks_msec()
	l.tampilkan(true)
	l.aktif = true
	l.kamera.make_current()
	var pb := Pelabuhan.new()
	m.add_child(pb)
	pb.pasang(m, l)
	pb.pilihan = ambil.call("--wahana", "ks07")
	if not a.has("--tanpa-dok"):
		pb._bangun()
	pb._T = float(ambil.call("--dok", "60"))
	print("bangun ", Time.get_ticks_msec() - t0, " ms, ", l.jumlah, " benda, simpul ", l.get_child_count())
	m.cahaya._sudut = deg_to_rad(float(ambil.call("--putar", "0")))
	m.cahaya.angkasa.t = float(ambil.call("--fase", "0.1")) * m.cahaya.angkasa.T
	for t in String(ambil.call("--titik", "utuh:212:12:6500:-2400")).split(","):
		var q := t.split(":")
		l.aktif = not q[1] in ["K", "M"]
		if l.aktif:
			l.yaw = deg_to_rad(float(q[1]))
			l.pitch = deg_to_rad(float(q[2]))
			l.jarak = float(q[3])
			l.jarak_t = l.jarak
			l.sasaran = Vector3(0, 0, float(q[4]))
			l.sasaran_t = l.sasaran
		for i in range(4):
			m.cahaya.perbarui(10.0, Vector3(0, -1000, 0), 0.0)
			l.perbarui(0.0)
			pb.visible = pb.siap
			if pb.siap:
				var ak: bool = l.aktif
				l.aktif = true
				pb.perbarui(0.0)
				l.aktif = ak
			if q[1] == "M":                              # nama:M:mode:t pandangan dari dalam urutan pelabuhan
				pb.mode = q[2]
				pb._t = float(q[3])
				pb.belakang = q.size() > 4 and q[4] == "b"
				if q[2] == "terbang":
					pb.p = Vector3(float(q[5]), float(q[6]), float(q[7]))
					pb.q = Basis.from_euler(Vector3(deg_to_rad(float(q[8])), deg_to_rad(float(q[9])), 0)).get_rotation_quaternion()
				if q[2] == "kapsul":
					pb.kz = float(q[4])
					pb._bas = Stasiun.basis(60.0)
					pb.kapsul.transform = Transform3D(pb._bas, Vector3(0, 0, pb.kz))
					pb.kapsul.visible = true
				pb.kapal.transform = Transform3D(Basis(pb.q), pb.p)
				l.kamera.near = 0.08
				l.kamera.fov = 70.0
				pb._t_layar = 1.0
				l.kamera.global_transform = pb.kamera_dunia(0.0)
			elif not l.aktif:
				l.kamera.near = 0.3
				var p := Vector3(float(q[2]), float(q[3]), float(q[4]))
				var B := l.inersia()
				l.kamera.global_transform = Transform3D(B, Vector3.ZERO) * Transform3D(Basis.looking_at(Vector3(float(q[5]), float(q[6]), float(q[7])) - p, Vector3(p.x, p.y, 0.001).normalized()), p)
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(out.path_join("u-%s.png" % q[0]))
		var r := RenderingServer
		print(q[0], " gambar ", r.get_rendering_info(r.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " segitiga ", r.get_rendering_info(r.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
