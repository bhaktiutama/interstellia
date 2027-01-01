extends Node3D
## Nora Vale (scripts/nora.gd): bagian, tiga baju, ekspresi, kedipan, tatapan, gerak kepala, dan ukuran berkasnya.
##   godot --headless --path game/godot res://tests/uji_nora.tscn

var gagal := 0


func cek(ok: bool, t: String) -> void:
	print("LOLOS  " if ok else "GAGAL  ", t)
	gagal += 0 if ok else 1


func _ready() -> void:
	seed(7)
	var m0 := Time.get_ticks_msec()
	var n := Nora.new()
	var ms := Time.get_ticks_msec() - m0
	add_child(n)
	n.position = Stasiun.pos(0.0, 700.0)
	n.basis = Basis(Vector3.UP.cross(Vector3.BACK), Vector3.UP, Vector3.BACK)
	print("muat Nora %d ms" % ms)
	cek(ms < 4000, "Nora dimuat dalam %d ms" % ms)
	for b in Nora.BAJU:
		n.pakai(b)
		var ada := []
		for x: String in n._bagian:
			if n._bagian[x].visible and x.contains("_") and not x.begins_with("Mata"):
				ada.append(x)
		var pas := ada.size() == 4 and ada.all(func(q: String) -> bool: return q.ends_with(b.capitalize()))
		cek(pas, "baju %s: kain, perlengkapan, kulit, dan rambutnya terpasang (%d bagian)" % [b, ada.size()])
		var tri := 0
		for x: String in n._bagian:
			if n._bagian[x].visible:
				tri += n._bagian[x].mesh.surface_get_array_index_len(0) / 3
		cek(tri < 260000, "baju %s: %d segitiga" % [b, tri])
	n.pakai("harian")
	var t := n.mata() - n.global_position
	cek(absf(t.y - float(n.info["tinggi_mata"])) < 0.12, "tinggi mata %.2f m" % t.y)
	for e: String in Nora.EKSPRESI:
		var ada := true
		for b in Nora.EKSPRESI[e]:
			ada = ada and n._bentuk.has(b)
		cek(ada, "ekspresi %s punya semua bentuk wajahnya" % e)
	for b in Nora.BICARA:
		for q in b:
			cek(n._bentuk.has(q), "bentuk mulut " + q)
	for k in ["diam", "jalan", "bicara"]:
		cek(n.pemutar.has_animation(k), "gerak " + k)
	# kedipan: dalam 30 detik antara 4 dan 25 kali, selalu membuka lagi
	var kedip := 0
	var tutup := false
	var paling := 0.0
	n.ekspresi = "tenang"
	for i in range(30 * 60):
		n._process(1.0 / 60.0)
		var w: float = n._bentuk["kedip_l"][0][0].get_blend_shape_value(n._bentuk["kedip_l"][0][1])
		paling = maxf(paling, w)
		if w > 0.8 and not tutup:
			kedip += 1
			tutup = true
		if w < 0.3:
			tutup = false
	cek(kedip >= 4 and kedip <= 25 and paling > 0.95 and not tutup, "berkedip %d kali dalam 30 detik, menutup penuh %.2f" % [kedip, paling])
	# tatapan: mata lebih dulu, kepala menyusul, jumlahnya sampai ke titik yang dilihat
	n.tujuan_pandang = n.mata() + n.global_basis * Vector3(1.2, 0.1, 1.6)
	n._process(1.0 / 60.0)
	for i in range(6):
		n._process(1.0 / 60.0)
	cek(absf(n._tatap.x) > absf(n._kepala.x), "mata bergerak lebih dulu daripada kepala")
	for i in range(240):
		n._process(1.0 / 60.0)
	var s := n._sudut()
	cek(absf(n._kepala.x + n._klip.x + n._tatap.x - s.x) < 0.10, "kepala dan mata bersama sampai ke yang dilihat (%.2f dari %.2f)" % [n._kepala.x + n._klip.x + n._tatap.x, s.x])
	var hadap := (n.rangka.get_bone_global_pose(n._i_kepala).basis * n.rangka.get_bone_global_rest(n._i_kepala).basis.inverse()) * Vector3.BACK
	var k_ := n._kepala.x                                  # bandingkan dengan pose klip yang sama tanpa tolehan: klip diam sendiri sudah menggoyang kepala
	n.tujuan_pandang = null
	n._kepala = Vector2.ZERO
	n.pemutar.advance(0.0)
	var dasar := (n.rangka.get_bone_global_pose(n._i_kepala).basis * n.rangka.get_bone_global_rest(n._i_kepala).basis.inverse()) * Vector3.BACK
	cek(hadap.x - dasar.x > 0.6 * k_ and k_ > 0.15, "kepala sungguh menoleh ke arah itu (%.2f dari %.2f, sasaran %.2f)" % [hadap.x, dasar.x, k_])
	n.tujuan_pandang = n.mata() + n.global_basis * Vector3(0.1, 0.0, -2.0)
	for i in range(240):
		n._process(1.0 / 60.0)
	cek(absf(n._kepala.x) < 0.1, "yang di belakang tidak diikuti dengan memutar leher")
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit()
