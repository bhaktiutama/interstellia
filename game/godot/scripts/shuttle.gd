extends Node3D
## KS-07S di landasan: titik berangkat ekspedisi. E memilih tujuan berikutnya, G berangkat.
## VS1: ekspedisi berupa lompatan waktu; penerbangan sungguhan masuk di VS4.

var choice := 0


func _ready() -> void:
	var model := KS07SModel.new()
	add_child(model)
	for b in model.bodies():          # tabrakan mengikuti bentuk badan, sayap, dan kaki
		b.set_meta("plot", self)


func interact() -> String:
	choice = (choice + 1) % GameState.EXPEDITIONS.size()
	return "Tujuan: " + str(GameState.EXPEDITIONS[choice]["name"])


## Tombol G di dekat shuttle = berangkat (nama fungsi sama dengan aksi kedua petak).
func toggle_irrigation() -> String:
	GameState.expedition(choice)
	return ""


func prompt() -> String:
	var e: Dictionary = GameState.EXPEDITIONS[choice]
	var hours: float = float(e["minutes"]) / 60.0 * float(e["factor"])
	var lama := ("%d hari" % int(round(hours / 24.0))) if hours >= 24.0 else ("%d jam" % int(round(hours)))
	return "KS-07S | Tujuan: %s (%d menit = %s di stasiun, +%d bahan) | E: ganti tujuan | G: berangkat" % [
		e["name"], int(e["minutes"]), lama, int(e["materials"])]
