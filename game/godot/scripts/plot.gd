extends Node3D
## Satu petak tani di ladang jagung stasiun: tiga baris, 12 tanaman, tanah olahan 3,0 x 1,9 m.
## Tahap tumbuh, air, layu, dan busuk dihitung dalam jam stasiun, jadi lompatan waktu ekspedisi ikut berlaku.

enum State { EMPTY, GROWING, RIPE, DEAD }

## Tumbuh dihitung per pagi: tanah yang masih basah pada pukul 07.00 menaikkan satu tahap. Tiga pagi basah = siap panen, sama saja tidur sebentar atau semalaman.
## Di antara dua pagi tanaman membesar pelan menurut jam, paling jauh sampai tepat sebelum tahap berikutnya.
const STAGE_HOURS := [0.0, 0.0, 24.0, 48.0, 72.0]
const WATER_HOURS := 36.0      # air penuh habis dalam 36 jam
const DRY_DEATH_HOURS := 72.0  # kering lebih lama dari ini = mati
const ROT_HOURS := 96.0        # siap panen tidak dipetik lebih lama dari ini = busuk
const WATER_USE := 8.0         # air tangki per siraman / per isi ulang otomatis
const TANAMAN := "res://assets/ladang/"
## Jarak LOD tanaman (m): rinci, sedang, jauh.
const JARAK := [0.0, 5.0, 12.0, 60.0]
## Tiga baris berjarak 0,76 m, 4 tanaman per baris: 12 tanaman, satu tongkol tiap tanaman.
const BARIS := [-0.76, 0.0, 0.76]
const PER_BARIS := 4
const SELA := 0.30

var state := State.EMPTY
var growth_h := 0.0
var water := 0.0               # 0..1
var dry_h := 0.0
var ripe_h := 0.0
var auto_irrigation := false
var death_reason := ""
var _robot_harvests := 0
var pagi := 0                  # nomor pagi terakhir yang sudah dihitung

var peta: Peta
var _plants: Array = []                # simpul per tanaman, berisi tiga tingkat detail
var _rupa: Array = []                  # MeshInstance3D semua tanaman, untuk nilai tumbuh dan layu
var _tanah: Array = []
var _shown_stage := -1
var _angka := Vector4(-1, -1, -1, -1)
var _siram := 0.0                      # genangan sesaat setelah disiram
var _kotak: BoxShape3D
var _letak_kotak: CollisionShape3D
var model: Node3D                       # Jagung.glb dan bahannya, dipakai bersama; dipasang oleh ladang_tani.gd
var bahan: ShaderMaterial


func _ready() -> void:
	var o: Node3D = load(TANAMAN + "Olahan.glb").instantiate()
	add_child(o)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/olahan.gdshader")
	m.set_shader_parameter("warna", load(TANAMAN + "T_Olahan_Warna.webp"))
	m.set_shader_parameter("rinci", load(TANAMAN + "T_Olahan_Rinci.webp"))
	m.set_shader_parameter("derau", peta.derau)
	for g: MeshInstance3D in o.find_children("*", "MeshInstance3D", true, false):
		var jauh := String(g.name).ends_with("1")
		g.material_override = m
		g.lod_bias = 100.0
		g.visibility_range_begin = 14.0 if jauh else 0.0
		g.visibility_range_end = 220.0 if jauh else 14.0
		_tanah.append(g)
	# sasaran pandangan saja (lapis 5): pemain tetap bisa berjalan di sela baris
	var body := StaticBody3D.new()
	body.collision_layer = 16
	body.collision_mask = 0
	_letak_kotak = CollisionShape3D.new()
	_kotak = BoxShape3D.new()
	_letak_kotak.shape = _kotak
	body.add_child(_letak_kotak)
	body.set_meta("plot", self)
	add_child(body)
	_atur_kotak(0.25)
	GameState.time_jumped.connect(_on_time_jumped)
	pagi = GameState.nomor_pagi(GameState.station_hours)


func _atur_kotak(t: float) -> void:
	_kotak.size = Vector3(2.5, t, 1.7)
	_letak_kotak.position = Vector3(0, t * 0.5, 0)


func _process(delta: float) -> void:
	var dh := delta * GameState.speed * 24.0 / GameState.DAY_REAL_S
	simulate(dh, GameState.station_hours - dh)
	_siram = maxf(0.0, _siram - delta / 14.0)
	_refresh_visual()


func _on_time_jumped(hours: float, _place: String) -> void:
	simulate(hours, GameState.station_hours)


## Maju dh jam stasiun mulai dari jam t, dipecah per 1 jam supaya hasil sama untuk lompatan besar.
func simulate(dh: float, t: float) -> void:
	var left := dh
	while left > 0.0:
		var step: float = minf(left, 1.0)
		left -= step
		t += step
		if state == State.EMPTY and GameState.has_robot and GameState.seeds > 0:
			_plant()
		if state == State.GROWING or state == State.RIPE:
			_satu_jam(step)
		while GameState.nomor_pagi(t) > pagi:
			pagi += 1
			GameState.isi_tangki(GameState.ISI_PAGI)
			if state == State.GROWING and water > 0.0:
				growth_h = (floorf(growth_h / 24.0 + 0.001) + 1.0) * 24.0
				if growth_h >= STAGE_HOURS[4]:
					state = State.RIPE
					ripe_h = 0.0


func _satu_jam(step: float) -> void:
	if auto_irrigation and water < 0.25 and GameState.water_tank >= WATER_USE:
		GameState.water_tank -= WATER_USE
		water = 1.0
	if state == State.GROWING:
		if water > 0.0:
			var batas := (floorf(growth_h / 24.0 + 0.001) + 1.0) * 24.0 - 1.0
			growth_h = maxf(growth_h, minf(growth_h + step, batas))
			dry_h = 0.0
		else:
			dry_h += step
			if dry_h > DRY_DEATH_HOURS:
				_die("kering")
				return
		water = maxf(0.0, water - step / WATER_HOURS)
	elif GameState.has_robot and GameState.store_ruang("jagung") >= _yield() and GameState.store(_yield()) > 0:
		_robot_harvests += 1
		state = State.EMPTY                                 # robot menanam ulang di jam berikutnya selama benih ada
	else:
		ripe_h += step
		water = maxf(0.0, water - step / WATER_HOURS)
		if ripe_h > ROT_HOURS:
			_die("busuk")


## Tanahnya masih basah sampai pagi berikutnya?
func cukup_air() -> bool:
	return auto_irrigation or water * WATER_HOURS > GameState.ke_pagi()


## Berapa pagi lagi sampai siap panen, bila disiram terus.
func sisa_pagi() -> int:
	return maxi(0, int(STAGE_HOURS[4] / 24.0) - int(floorf(growth_h / 24.0 + 0.001)))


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
				return "Benih habis. Beli di toko, satu paket untuk satu petak."
			_plant()
			return "Ditanam. Siram supaya tumbuh."
		State.GROWING:
			if GameState.water_tank < WATER_USE:
				return "Tangki air kosong."
			GameState.water_tank -= WATER_USE
			water = 1.0
			_siram = 1.0
			return "Disiram."
		State.RIPE:
			if GameState.store_ruang("jagung") < _yield():
				return "Semua kotak penuh. Antar dulu, atau beli kotak lagi di buku usaha (P)."
			var got := GameState.store(_yield())
			state = State.EMPTY
			return "Dipanen: %d tongkol masuk kotak di samping ladang." % got
		State.DEAD:
			state = State.EMPTY
			return "Petak dibersihkan."
	return ""


func _plant() -> void:
	GameState.seeds -= 1
	state = State.GROWING
	growth_h = 0.0
	water = 0.0
	dry_h = 0.0


func _yield() -> int:
	return BARIS.size() * PER_BARIS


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
			var n := sisa_pagi()
			return "Panen %d pagi lagi, tanah %s | E: siram%s" % [n, "basah sampai pagi" if cukup_air() else ("kering" if water <= 0.0 else "kurang basah"), irr]
		State.RIPE:
			return "Siap panen (busuk dalam %d jam) | E: panen%s" % [int(ROT_HOURS - ripe_h), irr]
		State.DEAD:
			return "Mati (%s) | E: bersihkan" % death_reason
	return ""


func _refresh_visual() -> void:
	var s := stage()
	var rupa := s if state != State.DEAD else (5 if death_reason == "kering" else 4)
	var key := rupa * 10 + (1 if state == State.DEAD else 0)
	if key != _shown_stage:
		_shown_stage = key
		_susun(rupa)
	# ukuran di dalam tahap ini, supaya tanaman membesar terus dan tidak melompat
	var skala := 1.0
	var bunga := 1.0
	if state == State.GROWING:
		var a: float = STAGE_HOURS[s]
		var f := clampf((growth_h - a) / (STAGE_HOURS[s + 1] - a), 0.0, 1.0)
		skala = lerpf([0.30, 0.36, 0.34][s - 1], 1.0, f)
		bunga = f
	var layu := clampf(dry_h / DRY_DEATH_HOURS, 0.0, 1.0) if state == State.GROWING else 0.0
	var busuk := 1.0 if state == State.DEAD and death_reason == "busuk" else 0.0
	var baru := Vector4(skala, bunga, layu, busuk)
	if (baru - _angka).length() > 0.002:
		_angka = baru
		for g: MeshInstance3D in _rupa:
			g.set_instance_shader_parameter("tumbuh", skala)
			g.set_instance_shader_parameter("berbunga", bunga)
			g.set_instance_shader_parameter("layu", layu)
			g.set_instance_shader_parameter("busuk", busuk)
		_atur_kotak(clampf([0.2, 0.25, 0.75, 2.3, 2.3, 1.0][rupa] * skala, 0.25, 2.3))
	for g: MeshInstance3D in _tanah:
		g.set_instance_shader_parameter("air", water)
		g.set_instance_shader_parameter("siram", _siram)


## Ganti model semua tanaman ke tahap k (0 = kosong, 5 = mati kering).
func _susun(k: int) -> void:
	for p in _plants:
		p.queue_free()
	_plants.clear()
	_rupa.clear()
	_angka = Vector4(-1, -1, -1, -1)
	if k == 0:
		_atur_kotak(0.25)
		return
	var ragam := 2 if k == 5 else 3
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(name)
	for b in range(BARIS.size()):
		for j in range(PER_BARIS):
			var p := Node3D.new()
			p.position = Vector3(BARIS[b] + rng.randf_range(-0.02, 0.02), 0.034, (j - (PER_BARIS - 1) * 0.5) * SELA + rng.randf_range(-0.025, 0.025))
			p.rotation.y = rng.randf_range(-0.55, 0.55) + (PI if rng.randf() < 0.5 else 0.0)
			p.scale = Vector3.ONE * rng.randf_range(0.93, 1.05)
			add_child(p)
			var r := rng.randi_range(0, 5) % ragam
			for l in range(3):
				var g := MeshInstance3D.new()
				g.mesh = (model.find_child("SM_Jagung_%d_%d_LOD%d" % [k, r, l], true, false) as MeshInstance3D).mesh
				g.material_override = bahan
				g.lod_bias = 100.0
				g.visibility_range_begin = JARAK[l]
				g.visibility_range_end = JARAK[l + 1]
				g.extra_cull_margin = 0.6
				p.add_child(g)
				_rupa.append(g)
			_plants.append(p)


func to_dict() -> Dictionary:
	return {"state": state, "growth_h": growth_h, "water": water, "dry_h": dry_h, "ripe_h": ripe_h,
		"auto_irrigation": auto_irrigation, "death_reason": death_reason, "pagi": pagi}


func from_dict(d: Dictionary) -> void:
	state = int(d.get("state", 0))
	growth_h = float(d.get("growth_h", 0.0))
	water = float(d.get("water", 0.0))
	dry_h = float(d.get("dry_h", 0.0))
	ripe_h = float(d.get("ripe_h", 0.0))
	auto_irrigation = bool(d.get("auto_irrigation", false))
	death_reason = str(d.get("death_reason", ""))
	pagi = int(d.get("pagi", GameState.nomor_pagi(GameState.station_hours)))
	_shown_stage = -1
