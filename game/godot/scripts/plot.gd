extends Node3D
## Satu petak tani (bedeng 3 x 1,2 m) dengan 6 batang jagung.
## Tahap tumbuh, air, layu, dan busuk dihitung dalam jam stasiun, jadi lompatan waktu ekspedisi ikut berlaku.

enum State { EMPTY, GROWING, RIPE, DEAD }

## Jam stasiun (dengan air) untuk mencapai tahap 2, 3, 4. Tanam = tahap 1. Total 6 hari.
const STAGE_HOURS := [0.0, 0.0, 24.0, 72.0, 144.0]
const WATER_HOURS := 36.0      # air penuh habis dalam 36 jam
const DRY_DEATH_HOURS := 48.0  # kering lebih lama dari ini = mati
const ROT_HOURS := 96.0        # siap panen tidak dipetik lebih lama dari ini = busuk
const WATER_USE := 8.0         # air tangki per siraman / per isi ulang otomatis
const PLANT_SPOTS := [Vector3(-1.0, 0.3, -0.27), Vector3(0.0, 0.3, -0.27), Vector3(1.0, 0.3, -0.27),
		Vector3(-1.0, 0.3, 0.27), Vector3(0.0, 0.3, 0.27), Vector3(1.0, 0.3, 0.27)]

var state := State.EMPTY
var growth_h := 0.0
var water := 0.0               # 0..1
var dry_h := 0.0
var ripe_h := 0.0
var auto_irrigation := false
var death_reason := ""
var _robot_harvests := 0

var _stage_scenes: Array = []
var _plants: Array = []
var _shown_stage := -1
var _dead_mat: StandardMaterial3D


func _ready() -> void:
	var base: PackedScene = load("res://assets/tani/SM_FarmPlot.glb")
	add_child(base.instantiate())
	for i in range(1, 5):
		_stage_scenes.append(load("res://assets/tani/SM_Corn_S%d.glb" % i))
	# badan tabrakan dan sasaran interaksi
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(3.0, 0.7, 1.2)
	shape.shape = box
	shape.position = Vector3(0, 0.35, 0)
	body.add_child(shape)
	body.set_meta("plot", self)
	add_child(body)
	_dead_mat = StandardMaterial3D.new()
	_dead_mat.albedo_color = Color(0.36, 0.27, 0.16)
	_dead_mat.roughness = 0.9
	GameState.time_jumped.connect(_on_time_jumped)


func _process(delta: float) -> void:
	var dh := delta * GameState.speed * 24.0 / GameState.DAY_REAL_S
	simulate(dh)
	_refresh_visual()


func _on_time_jumped(hours: float, _place: String) -> void:
	simulate(hours)


## Maju dh jam stasiun, dipecah per 1 jam supaya hasil sama untuk lompatan besar.
func simulate(dh: float) -> void:
	if state == State.DEAD:
		return
	if state == State.EMPTY and not (GameState.has_robot and GameState.seeds > 0):
		return
	var left := dh
	while left > 0.0 and state != State.DEAD:
		var step: float = min(left, 1.0)
		left -= step
		if state == State.EMPTY:
			if GameState.has_robot and GameState.seeds > 0:
				_plant()
			else:
				return
		if auto_irrigation and water < 0.25 and GameState.water_tank >= WATER_USE:
			GameState.water_tank -= WATER_USE
			water = 1.0
		if state == State.GROWING:
			if water > 0.0:
				growth_h += step
				dry_h = 0.0
			else:
				dry_h += step
				if dry_h > DRY_DEATH_HOURS:
					_die("kering")
					return
			water = max(0.0, water - step / WATER_HOURS)
			if growth_h >= STAGE_HOURS[4]:
				state = State.RIPE
				ripe_h = 0.0
		elif state == State.RIPE:
			if GameState.has_robot:
				var got := GameState.store(_yield())
				if got > 0:
					GameState.seeds += 2
					_robot_harvests += 1
					state = State.EMPTY
					if GameState.seeds > 0:          # robot menanam ulang
						_plant()
					continue
			ripe_h += step
			water = max(0.0, water - step / WATER_HOURS)
			if ripe_h > ROT_HOURS:
				_die("busuk")
				return


func stage() -> int:
	match state:
		State.EMPTY:
			return 0
		State.RIPE:
			return 4
		State.DEAD:
			return 3
	var s := 1
	for i in range(2, 5):
		if growth_h >= STAGE_HOURS[i]:
			s = i
	return s


func _die(reason: String) -> void:
	state = State.DEAD
	death_reason = reason
	GameState.message.emit("Jagung di petak %s mati: %s." % [name, reason])


## Aksi utama (tombol E), dipanggil pemain. Mengembalikan teks hasil.
func interact() -> String:
	match state:
		State.EMPTY:
			if GameState.seeds <= 0:
				return "Benih habis."
			_plant()
			return "Ditanam. Siram supaya tumbuh."
		State.GROWING:
			if GameState.water_tank < WATER_USE:
				return "Tangki air kosong."
			GameState.water_tank -= WATER_USE
			water = 1.0
			return "Disiram."
		State.RIPE:
			var got := GameState.store(_yield())
			if got == 0:
				return "Gudang penuh. Tambah gudang di terminal."
			GameState.seeds += 2
			state = State.EMPTY
			return "Dipanen: %d tongkol ke gudang, dapat 2 paket benih." % got
		State.DEAD:
			state = State.EMPTY
			return "Petak dibersihkan."
	return ""


func _plant() -> void:
	GameState.seeds -= 1
	state = State.GROWING
	growth_h = 0.0
	water = 0.6
	dry_h = 0.0


func _yield() -> int:
	return PLANT_SPOTS.size() * 2


## Laporan singkat setelah lompatan waktu, lalu hitungan diulang.
func take_report() -> String:
	var r := ""
	if _robot_harvests > 0:
		r = "petak %s: robot memanen %d kali" % [name, _robot_harvests]
	_robot_harvests = 0
	return r


## Aksi kedua (tombol G): pasang / lepas irigasi otomatis.
func toggle_irrigation() -> String:
	auto_irrigation = not auto_irrigation
	return "Irigasi otomatis " + ("menyala." if auto_irrigation else "mati.")


func prompt() -> String:
	var irr := " | G: irigasi " + ("ON" if auto_irrigation else "OFF")
	match state:
		State.EMPTY:
			return "E: tanam jagung" + irr
		State.GROWING:
			return "Tahap %d/4, air %d%% | E: siram%s" % [stage(), int(water * 100.0), irr]
		State.RIPE:
			return "Siap panen (busuk dalam %d jam) | E: panen%s" % [int(ROT_HOURS - ripe_h), irr]
		State.DEAD:
			return "Mati (%s) | E: bersihkan" % death_reason
	return ""


func _refresh_visual() -> void:
	var s := stage()
	var key := s * 10 + (1 if state == State.DEAD else 0)
	if key == _shown_stage:
		return
	_shown_stage = key
	for p in _plants:
		p.queue_free()
	_plants.clear()
	if s == 0:
		return
	var scene: PackedScene = _stage_scenes[s - 1]
	for i in range(PLANT_SPOTS.size()):
		var inst: Node3D = scene.instantiate()
		inst.position = PLANT_SPOTS[i]
		inst.rotation.y = float(i) * 1.9
		add_child(inst)
		_plants.append(inst)
		if state == State.DEAD:
			_override(inst, _dead_mat)


func _override(n: Node, m: Material) -> void:
	if n is MeshInstance3D:
		(n as MeshInstance3D).material_override = m
	for c in n.get_children():
		_override(c, m)


func to_dict() -> Dictionary:
	return {"state": state, "growth_h": growth_h, "water": water, "dry_h": dry_h, "ripe_h": ripe_h,
		"auto_irrigation": auto_irrigation, "death_reason": death_reason}


func from_dict(d: Dictionary) -> void:
	state = int(d.get("state", 0))
	growth_h = float(d.get("growth_h", 0.0))
	water = float(d.get("water", 0.0))
	dry_h = float(d.get("dry_h", 0.0))
	ripe_h = float(d.get("ripe_h", 0.0))
	auto_irrigation = bool(d.get("auto_irrigation", false))
	death_reason = str(d.get("death_reason", ""))
	_shown_stage = -1
