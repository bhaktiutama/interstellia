class_name GamepadPeta
extends Node
## Gamepad: tombol dan stik diterjemahkan ke tombol papan ketik yang sama, jadi semua fitur bisa dipakai tanpa kode khusus
## (susunannya dari versi web, copper8.md 2.11). Stik kanan menggerakkan pandangan; gas dan setir kendaraan tetap analog.

var main
var tersambung := false
var _tekan := {}
var _tbl := {}


## Getar pegangan: lemah, kuat (0..1), lama (detik). Tanpa gamepad tidak berbuat apa-apa.
static func getar(lemah: float, kuat: float, lama: float) -> void:
	if ModeVR.satu:
		ModeVR.satu.getar(maxf(lemah, kuat), lama)
	if not Input.get_connected_joypads().is_empty():
		Input.start_joy_vibration(0, lemah, kuat, lama)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Input.joy_connection_changed.connect(func(_d, _a): tersambung = not Input.get_connected_joypads().is_empty())
	tersambung = not Input.get_connected_joypads().is_empty()


func _kunci(k: int, ya: bool) -> void:
	if _tekan.get(k, false) == ya:
		return
	_tekan[k] = ya
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = ya
	Input.parse_input_event(e)


func _sekali(t: int, k: int) -> void:                       # tombol pad t memicu tombol k saat ditekan
	var ya := Input.is_joy_button_pressed(0, t)
	if _tbl.get(t, false) != ya:
		_tbl[t] = ya
		_kunci(k, ya)


static func _kurva(x: float) -> float:
	var a := absf(x)
	return 0.0 if a < 0.14 else signf(x) * pow((a - 0.14) / 0.86, 1.6)


func _process(dt: float) -> void:
	if not tersambung or main == null or not main.siap:
		return
	var lx := Input.get_joy_axis(0, JOY_AXIS_LEFT_X)
	var ly := Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)
	var rx := _kurva(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X))
	var ry := _kurva(Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	var lt := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT)
	var rt := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT)
	var pl = main.player
	var kd: bool = pl.kendaraan is Motor
	var pb: Pelabuhan = main.pelabuhan
	if kd:
		pl.kendaraan.gas_uji = rt - lt if maxf(rt, lt) > 0.05 else 0.0
		pl.kendaraan.belok_uji = _kurva(lx)
	elif pb.mode == "terbang":
		_kunci(KEY_W, rt > 0.3)
		_kunci(KEY_S, lt > 0.3)
		_kunci(KEY_A, lx < -0.4)
		_kunci(KEY_D, lx > 0.4)
		_kunci(KEY_UP, ly < -0.4)
		_kunci(KEY_DOWN, ly > 0.4)
		_kunci(KEY_R, Input.is_joy_button_pressed(0, JOY_BUTTON_RIGHT_SHOULDER))
		_kunci(KEY_F, Input.is_joy_button_pressed(0, JOY_BUTTON_LEFT_SHOULDER))
	else:
		_kunci(KEY_W, ly < -0.35)
		_kunci(KEY_S, ly > 0.35)
		_kunci(KEY_A, lx < -0.35)
		_kunci(KEY_D, lx > 0.35)
		_kunci(KEY_SHIFT, Vector2(lx, ly).length() > 0.35 and Vector2(lx, ly).length() < 0.85)
	if absf(rx) + absf(ry) > 0.0:
		var m := InputEventMouseMotion.new()
		m.relative = Vector2(rx, ry) * (520.0 if kd else 640.0) * dt
		m.button_mask = MOUSE_BUTTON_MASK_LEFT if main.luar.aktif else 0
		Input.parse_input_event(m)
	var foto: bool = main.foto.aktif
	_sekali(JOY_BUTTON_A, KEY_ENTER if foto else KEY_SPACE)
	_sekali(JOY_BUTTON_B, KEY_ESCAPE if main.layar.layar != "" or foto else KEY_E)
	_sekali(JOY_BUTTON_X, KEY_X if pb.mode == "terbang" else KEY_B)
	_sekali(JOY_BUTTON_Y, KEY_M)
	_sekali(JOY_BUTTON_START, KEY_ESCAPE)
	_sekali(JOY_BUTTON_BACK, KEY_V)
	_sekali(JOY_BUTTON_RIGHT_STICK, KEY_C)
	_sekali(JOY_BUTTON_DPAD_UP, KEY_F)
	_sekali(JOY_BUTTON_DPAD_DOWN, KEY_H)
	_sekali(JOY_BUTTON_DPAD_LEFT, KEY_BRACKETLEFT)
	_sekali(JOY_BUTTON_DPAD_RIGHT, KEY_BRACKETRIGHT)
