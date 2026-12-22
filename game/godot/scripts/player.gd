extends CharacterBody3D
## Pemain orang pertama: WASD, Shift lari, Spasi lompat, mouse melihat, E aksi, G aksi kedua.
## VS1 memakai tanah datar dan gravitasi biasa; gravitasi putaran silinder masuk di VS2.

signal interacted(text: String)

const WALK := 3.0
const RUN := 6.0
const JUMP := 4.2
const MOUSE_SENS := 0.0022
const REACH := 3.2

var gravity := 9.81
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
	camera.position.y = 1.65
	camera.fov = 72.0
	camera.far = 4000.0
	add_child(camera)
	ray = RayCast3D.new()
	ray.target_position = Vector3(0, 0, -REACH)
	ray.add_exception(self)
	camera.add_child(ray)
	camera.make_current()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	var mm := event as InputEventMouseMotion
	if mm and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-mm.relative.x * MOUSE_SENS)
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


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta
	elif Input.is_physical_key_pressed(KEY_SPACE):
		velocity.y = JUMP
	var dir := Vector3.ZERO
	if Input.is_physical_key_pressed(KEY_W):
		dir.z -= 1.0
	if Input.is_physical_key_pressed(KEY_S):
		dir.z += 1.0
	if Input.is_physical_key_pressed(KEY_A):
		dir.x -= 1.0
	if Input.is_physical_key_pressed(KEY_D):
		dir.x += 1.0
	dir = (transform.basis * dir.normalized())
	var spd := RUN if Input.is_physical_key_pressed(KEY_SHIFT) else WALK
	velocity.x = dir.x * spd
	velocity.z = dir.z * spd
	move_and_slide()
