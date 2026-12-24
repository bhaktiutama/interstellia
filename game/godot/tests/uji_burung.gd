extends Node
## Uji burung: kawanan, formasi V, merpati terbang saat didekati dan saat klakson, malam sepi.
var gagal := 0


func cek(n: String, ok: bool, ket := "") -> void:
	print(("LOLOS  " if ok else "GAGAL  ") + n + ("  (" + ket + ")" if ket != "" else ""))
	if not ok:
		gagal += 1


func _ready() -> void:
	Setelan.uji = true
	var main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	for i in range(8):
		await get_tree().physics_frame
	var b: Burung = main.burung
	GameState.station_hours = 10.0
	main.player.pindah(60.0, 620.0, 0.0)
	for i in range(120):
		b.perbarui(0.05, 0.0)
	var n := 0
	for k in b._mm:
		n += b._mm[k].visible_instance_count
	cek("burung terlihat di siang hari", n > 30, "%d ekor" % n)
	var g = b._grup[0]
	var diam := 0
	for m in g["m"]:
		if m["h"] < 0.05:
			diam += 1
	cek("merpati di tanah", diam > 4, "%d dari %d" % [diam, g["m"].size()])
	b.kejutkan(g["s"], g["za"])
	for i in range(30):
		b.perbarui(0.05, 0.0)
	var atas := 0
	for m in g["m"]:
		if m["h"] > 0.5:
			atas += 1
	cek("klakson membuat merpati terbang", atas > 4, "%d terbang" % atas)
	for i in range(700):
		b.perbarui(0.05, 0.0)
	diam = 0
	for m in g["m"]:
		if m["h"] < 0.05:
			diam += 1
	cek("merpati kembali turun", diam > 4, "%d di tanah" % diam)
	GameState.station_hours = 23.0
	for i in range(1500):
		b.perbarui(0.05, 0.0)
	n = 0
	for k in ["SM_kecil", "SM_angsa"]:
		n += b._mm[k].visible_instance_count
	cek("malam hari burung pergi", n == 0, "%d" % n)
	print("SELESAI: %d gagal" % gagal)
	get_tree().quit(1 if gagal else 0)
