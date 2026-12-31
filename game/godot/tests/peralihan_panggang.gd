extends Node
## Hitung ulang data/peralihan.bin sesudah aturan di scripts/peralihan.gd atau peta.bin berubah:
##   godot --headless --path game/godot res://tests/peralihan_panggang.tscn
func _ready() -> void:
	Setelan.uji = true
	for f in [Peralihan.BERKAS, Peralihan.DASAR]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
	var p := Peta.new()
	add_child(p)
	p.muat()
	FileAccess.open(Peralihan.BERKAS, FileAccess.WRITE).store_buffer(var_to_bytes(Peralihan.hasil))
	FileAccess.open(Peralihan.DASAR, FileAccess.WRITE).store_buffer(var_to_bytes(Peralihan.hitung_dasar(func(n: String) -> PackedVector3Array: return p._v3(p.blok(n + ".v")), p.h["dasar"].map(func(d): return d["nama"]))))
	var q := p.hitung_petak()
	FileAccess.open(Peta.PETAK_TANAH, FileAccess.WRITE).store_buffer(q)
	print("PETAK ", q.count(0), " lengkap, ", q.count(1), " kawasan, ", q.count(2), " kota")
	print("PANGGANG ", Peralihan.catatan)
	get_tree().quit()
