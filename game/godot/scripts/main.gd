extends Node3D
## Stasiun Copper Corn seukuran aslinya. Bertani di tepi ladang jagung sebelah halaman Rumah Cooper (ladang_tani.gd).
## Adegan dibangun lewat kode supaya mudah dibaca dan diubah bersama Claude; aset dari game/blender (.glb).

const PlayerScript := preload("res://scripts/player.gd")
const ShuttleScript := preload("res://scripts/shuttle.gd")

const CahayaScript := preload("res://scripts/waktu_cahaya.gd")
## Tempat KS-07S diparkir (s, za) di halaman Rumah Cooper; sementara, di web pesawat ada di spaceport.
const PARKIR := Vector2(252.0, 7282.0)
## Tempat mulai: di halaman, menghadap ladang.
const MULAI := Vector3(231.3, 7280.2, 270.0)
const TOMBOL := {KEY_1: "cooper", KEY_2: "hill", KEY_3: "corn", KEY_4: "wheat", KEY_5: "skyway", KEY_6: "baseball",
		KEY_7: "nyc", KEY_8: "spaceport", KEY_9: "fountain", KEY_0: "forest"}

var peta: Peta
var tumbuhan: Tumbuhan
var cahaya: Node3D
var ladang: LadangTani
var plots: Array = []
var player  # CharacterBody3D dengan player.gd
var motor: Motor
var mobil: Mobil
var rumah: RumahPemain
var awan: Awan
var hujan: Hujan
var hud: Label
var prompt_label: Label
var log_label: Label
var _log: Array = []
var _log_t := 0.0


func _ready() -> void:
	peta = Peta.new()
	peta.name = "Peta"
	add_child(peta)
	peta.muat()
	cahaya = Node3D.new()
	cahaya.set_script(CahayaScript)
	cahaya.name = "Cahaya"
	add_child(cahaya)
	var cooper := DistrikCooper.new()
	cooper.name = "DistrikCooper"
	add_child(cooper)
	cooper.pasang(peta, cahaya)
	tumbuhan = Tumbuhan.new()
	tumbuhan.name = "Tumbuhan"
	add_child(tumbuhan)
	tumbuhan.kosong = cooper.kosong
	tumbuhan.kosong.append_array(LadangTani.kosong())
	tumbuhan.pasang(peta)
	ladang = LadangTani.new()
	ladang.name = "LadangTani"
	add_child(ladang)
	ladang.pasang(peta, cooper)
	plots = ladang.plots
	var ship := Node3D.new()
	ship.set_script(ShuttleScript)
	ship.name = "KS07S"
	add_child(ship)
	ship.global_transform = Stasiun.di(PARKIR.x, PARKIR.y, peta.tinggi(PARKIR.x, PARKIR.y), PI * 0.15)
	player = CharacterBody3D.new() as CharacterBody3D
	player.set_script(PlayerScript)
	player.peta = peta
	add_child(player)
	player.pindah(MULAI.x, MULAI.y, MULAI.z, -4.0)
	player.interacted.connect(_say)
	motor = Motor.new()
	motor.name = "Motor"
	add_child(motor)
	motor.pasang(peta, player)
	motor.pesan.connect(_say)
	mobil = Mobil.new()
	mobil.name = "Mobil"
	add_child(mobil)
	mobil.pasang(peta, player)
	mobil.pesan.connect(_say)
	player.mobil = mobil
	awan = Awan.new()
	awan.name = "Awan"
	awan.add_to_group("awan")
	add_child(awan)
	hujan = Hujan.new()
	hujan.name = "Hujan"
	add_child(hujan)
	rumah = peta.rumah_pemain
	rumah.name = "RumahPemain"
	add_child(rumah)
	rumah.pasang(peta, player)
	rumah.pesan.connect(_say)
	player.rumah = rumah
	cahaya.perbarui(GameState.station_hours, player.global_position, 0.0)
	peta.perbarui(player.global_position, true)
	_build_hud()
	GameState.message.connect(_say)
	GameState.time_jumped.connect(_on_jump)
	_say("Selamat datang di Copper Corn Station. Petakmu di tepi ladang jagung: tanam (E), siram, lalu panen. C: naik motor. Tombol 0 sampai 9: pindah tempat.")


## Pindah ke lokasi versi web (kunci SPOTS).
func ke_tempat(kunci: String) -> void:
	for q in peta.h["spots"]:
		if q["k"] == kunci:
			if motor.dikendarai:                          # motor ditinggal di tempat, seperti di web
				motor.turun(true)
			if mobil.dikendarai:
				mobil.turun(true)
			rumah._keluar()
			player.pindah(q["s"], q["za"], q["hd"], q["pt"])
			peta._antre.clear()
			peta.perbarui(player.global_position, true)
			_say("Pindah ke %s." % q["name"])
			return


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(16, 12)
	hud.add_theme_font_size_override("font_size", 18)
	hud.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	layer.add_child(hud)
	var cross := Label.new()
	cross.text = "+"
	cross.set_anchors_preset(Control.PRESET_CENTER)
	cross.add_theme_font_size_override("font_size", 22)
	layer.add_child(cross)
	prompt_label = Label.new()
	prompt_label.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	prompt_label.position.y -= 110
	prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt_label.add_theme_font_size_override("font_size", 18)
	prompt_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	layer.add_child(prompt_label)
	log_label = Label.new()
	log_label.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	log_label.position += Vector2(16, -150)
	log_label.add_theme_font_size_override("font_size", 16)
	log_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	layer.add_child(log_label)


func _say(text: String) -> void:
	if text == "":
		return
	_log.append(text)
	while _log.size() > 5:
		_log.pop_front()
	log_label.text = "\n".join(_log)
	_log_t = 12.0


func _on_jump(_hours: float, _place: String) -> void:
	# plot memproses lompatan lebih dulu (tersambung lebih awal); laporan robot dikumpulkan setelahnya
	await get_tree().process_frame
	var parts: Array = []
	for p in plots:
		var r: String = p.take_report()
		if r != "":
			parts.append(r)
	if parts.size() > 0:
		_say("Selama pergi: " + ", ".join(parts) + ".")


func _unhandled_input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	if TOMBOL.has(k.physical_keycode):
		ke_tempat(TOMBOL[k.physical_keycode])
		return
	match k.physical_keycode:
		KEY_C:
			if mobil.dikendarai:
				mobil.turun()
			else:
				motor.ganti()
		KEY_N:
			_say(awan.ganti())
		KEY_T:
			GameState.speed = 60.0 if GameState.speed < 2.0 else 1.0
			_say("Waktu stasiun %dx." % int(GameState.speed))
		KEY_F5:
			GameState.save_game(plots, rumah)
		KEY_F9:
			GameState.load_game(plots, rumah)


func _process(delta: float) -> void:
	awan.perbarui(delta, GameState.speed * 24.0 / GameState.DAY_REAL_S)
	cahaya.perbarui(GameState.station_hours, player.global_position, delta, awan.tutup, awan.pekat)
	hujan.perbarui(delta, awan, player, GameState.station_hours)
	peta.perbarui(player.global_position)
	tumbuhan.perbarui(player.global_position)
	rumah.sudut_putar = cahaya._sudut
	rumah.perbarui(delta)
	var kk := Stasiun.koord(player.global_position)
	hud.text = "%s  (waktu %dx, T)\nBenih: %d paket   Gudang: %d/%d tongkol   Air: %d/%d   Bahan: %d   Ekspedisi: %d%s" % [
		GameState.clock_text(), int(GameState.speed), GameState.seeds, GameState.harvested, GameState.storage_cap,
		int(GameState.water_tank), int(GameState.tank_cap), GameState.materials, GameState.expeditions,
		"   Robot panen: aktif" if GameState.has_robot else ""]
	hud.text += "\n%s   berat %.2f g   cuaca: %s (N)" % [peta.distrik(kk.x, kk.y), player.berat(), awan.teks()]
	if motor.dikendarai:
		hud.text += "\nMotor %d km/jam   gigi %s%s" % [int(absf(motor.v) * 3.6), "N" if motor.gigi == 0 else str(motor.gigi), "   sport" if motor.sport else ""]
	if mobil.dikendarai:
		hud.text += "\nMobil %d km/jam   gigi %s%s" % [int(absf(mobil.v) * 3.6), mobil.huruf_gigi(), "   sport" if mobil.sport else ""]
	var t = player.target()
	var ar := rumah.aksi()
	prompt_label.text = ("" if ar[0] == "" else "E  ") + ar[1] if not ar.is_empty() else t.prompt() if t and t.has_method("prompt") else ""
	if _log_t > 0.0:
		_log_t -= delta
		if _log_t <= 0.0:
			log_label.text = ""
			_log.clear()
