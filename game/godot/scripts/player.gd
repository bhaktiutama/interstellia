extends CharacterBody3D
## Pemain orang pertama: WASD, Shift lari, Spasi lompat, mouse melihat, E aksi, G aksi kedua.
## Berjalan di dinding dalam silinder: berat berasal dari putaran, dan lompatan melenceng karena Coriolis (stasiun.gd).

signal interacted(text: String)

const WALK := 1.4               # Shift (sama dengan versi web: lari bawaan)
const RUN := 5.0
const TURBO := 50.0             # X, untuk menjelajah peta
const JUMP := 3.0
const MOUSE_SENS := 0.0022
const REACH := 3.2

var peta: Peta
var arah := 0.0                 # 0 = +za, 90 derajat = +s
var berpijak := false
var gerak_uji := Vector2.ZERO   # dipakai uji otomatis
var lompat_uji := false
var _tadi_pijak := false
var camera: Camera3D
var ray: RayCast3D
var _pitch := 0.0


func _ready() -> void:
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.75
	col.shape = cap
	col.position.y = 0.875
	add_child(col)
	camera = Camera3D.new()
	camera.position.y = 1.7
	camera.fov = 70.0
	camera.near = 0.1
	camera.far = 9500.0
	add_child(camera)
	ray = RayCast3D.new()
	ray.target_position = Vector3(0, 0, -REACH)
	ray.add_exception(self)
	ray.collision_mask = 1 | 16                             # 16 = sasaran petak, tidak menahan langkah
	camera.add_child(ray)
	camera.make_current()
	floor_snap_length = 0.0
	floor_max_angle = deg_to_rad(50.0)
	process_priority = -1
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	var mm := event as InputEventMouseMotion
	if mm and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		arah -= mm.relative.x * MOUSE_SENS
		_tegakkan()
		_pitch = clamp(_pitch - mm.relative.y * MOUSE_SENS, -1.45, 1.45)
		camera.rotation.x = _pitch
		return
	var mb := event as InputEventMouseButton
	if mb and mb.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	match k.physical_keycode:
		KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		KEY_E:
			var t = target()
			if t and t.has_method("interact"):
				interacted.emit(t.interact())
		KEY_G:
			var t2 = target()
			if t2 and t2.has_method("toggle_irrigation"):
				interacted.emit(t2.toggle_irrigation())


## Objek yang sedang dilihat (petak, terminal, atau shuttle), lewat meta "plot" pada badan tabrakannya.
func target() -> Node:
	if not ray.is_colliding():
		return null
	var c = ray.get_collider()
	if c and c.has_meta("plot"):
		return c.get_meta("plot")
	return null


## Letakkan pemain di (s, za) menghadap arah derajat versi web (0 = +za, 90 = +s).
func pindah(s: float, za: float, arah_derajat := 0.0, angguk_derajat := 0.0) -> void:
	arah = deg_to_rad(arah_derajat)
	_pitch = deg_to_rad(angguk_derajat)
	camera.rotation.x = _pitch
	global_position = Stasiun.pos(s, za, (peta.tinggi(s, za) if peta else 0.0) + 0.02)
	velocity = Vector3.ZERO
	_tegakkan()


## Kaki selalu ke arah lantai silinder; arah pandang disimpan relatif sumbu stasiun.
func _tegakkan() -> void:
	var up := Stasiun.atas(global_position)
	var t := Vector3(up.y, -up.x, 0.0)                     # +s
	var maju := Vector3(0, 0, 1) * cos(arah) + t * sin(arah)
	global_basis = Basis(maju.cross(up), up, -maju)
	up_direction = up


func _physics_process(delta: float) -> void:
	_tegakkan()
	var up := Stasiun.atas(global_position)
	var v_atas := velocity.dot(up)
	if berpijak:
		var dir := Vector3.ZERO
		if Input.is_physical_key_pressed(KEY_W):
			dir.z -= 1.0
		if Input.is_physical_key_pressed(KEY_S):
			dir.z += 1.0
		if Input.is_physical_key_pressed(KEY_A):
			dir.x -= 1.0
		if Input.is_physical_key_pressed(KEY_D):
			dir.x += 1.0
		dir += Vector3(gerak_uji.x, 0, gerak_uji.y)
		var kec := WALK if Input.is_physical_key_pressed(KEY_SHIFT) else RUN
		if Input.is_physical_key_pressed(KEY_X):
			kec = TURBO
		var tuju := global_basis * dir.normalized() * kec
		var datar := (velocity - up * v_atas).move_toward(tuju, 40.0 * delta)
		velocity = datar + up * minf(v_atas, 0.0)
		if Input.is_physical_key_pressed(KEY_SPACE) or lompat_uji:
			lompat_uji = false
			velocity += up * JUMP
			berpijak = false
	velocity += Stasiun.percepatan(global_position, velocity if not berpijak else Vector3.ZERO) * delta
	move_and_slide()
	# tanah: peta tinggi yang sama dengan versi web
	up = Stasiun.atas(global_position)
	v_atas = velocity.dot(up)
	berpijak = is_on_floor()
	if peta:
		var k := Stasiun.koord(global_position)
		var g: float = peta.tinggi(k.x, k.y)
		if k.z <= g + (0.25 if _tadi_pijak and v_atas <= 0.5 and not is_on_floor() else 0.0) and v_atas <= 0.5:
			global_position = Stasiun.pos(k.x, clampf(k.y, 1.0, 7999.0), g)
			velocity -= up * v_atas
			berpijak = true
		elif k.y < 1.0 or k.y > 7999.0:
			global_position = Stasiun.pos(k.x, clampf(k.y, 1.0, 7999.0), k.z)
	_tadi_pijak = berpijak
	_tegakkan()


## Berat terasa dalam g: berlari searah putaran lebih berat, melawan putaran lebih ringan.
func berat() -> float:
	var up := Stasiun.atas(global_position)
	return Stasiun.berat(global_position, velocity.dot(Vector3(up.y, -up.x, 0.0))) if berpijak else 0.0
