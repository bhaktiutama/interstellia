class_name TvYoutube
extends Node
## Saluran 4 TV rumah pemain: YouTube dari link yang ditempel (versi web 39d, 40a, 42d).
## Video digambar oleh pengaya Godot CEF (addons/godot_cef, dipasang dengan game/pasang_tv.bat) ke SubViewport layar TV, jadi
## orang dan perabot di depan TV menutupinya dengan benar. Halaman yang dibuka sama dengan versi web: pembungkus shared/yt.html di
## situs Interstellia, karena YouTube menolak pemutar tanpa alamat asal. Tanpa pengaya, video dibuka di peramban PC.

const SITUS := "https://interstellia.netlify.app/shared/yt.html?v="

var video := ""
var keras := 0.0
var _induk: Control                                       # Control di SubViewport layar TV
var _pemutar: Control                                     # CefTexture
var _siap := false
var _dikirim := -1
var _tunda := 0.0


static func ada_pengaya() -> bool:
	return ClassDB.class_exists("CefTexture") and ClassDB.can_instantiate("CefTexture")


## Nomor video 11 huruf dari link YouTube biasa, pendek, shorts, live, atau embed; kosong bila tidak dikenali.
static func urai(s: String) -> String:
	s = s.strip_edges()
	var r := RegEx.create_from_string("(?:youtu\\.be/|[?&]v=|/embed/|/shorts/|/live/)([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])").search(s)
	if r:
		return r.get_string(1)
	return s if RegEx.create_from_string("^[A-Za-z0-9_-]{11}$").search(s) else ""


func pasang(induk: Control) -> void:
	_induk = induk
	video = String(Setelan.isi.get("youtube", ""))


func nyala() -> bool:
	return _pemutar != null


## Simpan link baru; benar bila dikenali.
func ganti(s: String) -> bool:
	var v := urai(s)
	if v == "":
		return false
	video = v
	Setelan.isi["youtube"] = v
	Setelan.simpan()
	return true


func putar() -> void:
	berhenti()
	if video == "" or not ada_pengaya():
		return
	_pemutar = ClassDB.instantiate("CefTexture")
	_pemutar.set("enable_accelerated_osr", true)
	_pemutar.set("background_color", Color.BLACK)
	_pemutar.set("popup_policy", 0)
	_pemutar.set("permission_policy", 0)
	_pemutar.set("dialog_policy", 2)
	_pemutar.set("url", SITUS + video)
	_pemutar.size = _induk.size
	_pemutar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pemutar.focus_mode = Control.FOCUS_NONE
	if _pemutar.has_signal("load_finished"):
		_pemutar.connect("load_finished", func(_u, _s): _siap = true; _tunda = 1.2)
	_induk.add_child(_pemutar)


func berhenti() -> void:
	if _pemutar:
		_pemutar.queue_free()
	_pemutar = null
	_siap = false
	_dikirim = -1


func buka_di_peramban() -> void:
	if video != "":
		OS.shell_open("https://www.youtube.com/watch?v=" + video)


func _perintah(nama: String, isi := "") -> void:
	_pemutar.call("eval", "postMessage(JSON.stringify({event:'command',func:'%s',args:[%s]}),'*')" % [nama, isi])


## k = 0..1: memudar dengan jarak dari layar, dan turun bila terhalang dinding.
func perbarui(k: float, delta: float) -> void:
	keras = k
	if _pemutar == null or not _siap:
		return
	if _tunda > 0.0:
		_tunda -= delta
		return
	var v := int(round(100.0 * k * float(Setelan.isi["suara"])))
	if absi(v - _dikirim) > 2 or (v == 0 and _dikirim != 0):
		_perintah("setVolume", str(v))
		if v > 0 and _dikirim <= 0:
			_perintah("playVideo")
		_dikirim = v
