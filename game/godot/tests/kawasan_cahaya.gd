extends Node
## Alat, bukan uji: menulis titik cahaya papan kawasan ke berkas supaya game/ekspor/kawasan_neon.py memanggang T_Neon.webp.
## godot --headless --path . res://tests/kawasan_cahaya.tscn -- keluaran.json

func _ready() -> void:
	var p := Peta.new()
	add_child(p)
	p.muat()
	var n := {}
	for nm in Kawasan.BENDA_CY.keys() + Kawasan.BENDA_MD.keys():
		if p._set.has(nm):
			n[nm] = p._set[nm]["data"].size() / 16
	var kw := [0, 0, 0]
	for x in p.kota.gedung:
		kw[x.kw] += 1
	print("benda ", n, " bangunan ", kw, " cahaya ", p.kawasan.cahaya.size())
	FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE).store_string(JSON.stringify(p.kawasan.cahaya))
	get_tree().quit()
