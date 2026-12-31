extends Node
## Hitung ulang data/peralihan.bin sesudah aturan di scripts/peralihan.gd atau peta.bin berubah:
##   godot --headless --path game/godot res://tests/peralihan_panggang.tscn
func _ready() -> void:
	Setelan.uji = true
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Peralihan.BERKAS))
	var p := Peta.new()
	add_child(p)
	p.muat()
	FileAccess.open(Peralihan.BERKAS, FileAccess.WRITE).store_buffer(var_to_bytes(Peralihan.hasil))
	var q := p.hitung_petak()
	FileAccess.open(Peta.PETAK_TANAH, FileAccess.WRITE).store_buffer(q)
	print("PETAK ", q.count(0), " lengkap, ", q.count(1), " kawasan, ", q.count(2), " kota")
	print("PANGGANG ", Peralihan.catatan)
	get_tree().quit()
