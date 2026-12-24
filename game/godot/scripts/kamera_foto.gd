class_name KameraFoto
extends CanvasLayer
## Kamera rangefinder (F): lensa, bukaan, rana, ISO, fokus, dan paparan seperti kamera sungguhan (versi web, copper8.md 2.13).
## Kabur latar dihitung mesin dari bukaan dan jarak fokus; rana lambat merata-ratakan beberapa bingkai supaya gerak jadi kabur.

signal pesan(teks: String)

const LENSA := [28, 35, 50, 75, 90, 135]
const BUKAAN := [1.4, 2.0, 2.8, 4.0, 5.6, 8.0, 11.0, 16.0]
const RANA := [0.25, 0.125, 1.0 / 15.0, 1.0 / 30.0, 1.0 / 60.0, 1.0 / 125.0, 1.0 / 250.0, 1.0 / 500.0, 1.0 / 1000.0, 1.0 / 2000.0]
const ISO := [100, 200, 400, 800, 1600, 3200]
const FILM := ["Warna", "Hitam putih", "Hangat pudar"]

var main
var aktif := false
var lensa := 2
var bukaan := 2
var rana := 5
var iso := 1
var komp := 0.0                                            # kompensasi paparan (EV)
var manual := false
var fokus := 3.0
var garis := true
var film := 0
var hitungan := 0
var _atr: CameraAttributesPhysical
var _w: Control
var _l := {}
var _tutup: ColorRect
var _kabur: SubViewport
var _rek: TextureRect
var _sibuk := false
var _f0 := 70.0
var _film_r: ColorRect


func pasang(m) -> void:
	main = m
	layer = 8
	visible = false
	_atr = CameraAttributesPhysical.new()
	_film_r = ColorRect.new()
	_film_r.set_anchors_preset(Control.PRESET_FULL_RECT)
	_film_r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sm := ShaderMaterial.new()
	sm.shader = Shader.new()
	sm.shader.code = """shader_type canvas_item;
uniform sampler2D layar : hint_screen_texture, filter_nearest;
uniform int film = 0;
uniform float butir = 0.0;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec3 c = texture(layar, SCREEN_UV).rgb; float l = dot(c, vec3(0.27, 0.63, 0.10));
	if (film == 1) c = vec3(smoothstep(0.0, 1.0, pow(l, 0.92))); else if (film == 2) c = mix(vec3(l), c, 0.78) * vec3(1.04, 0.99, 0.90) + vec3(0.020, 0.016, 0.026) * (1.0 - l);
	vec2 q = SCREEN_UV - 0.5; c *= 1.0 - 0.30 * dot(q, q) * 2.0; c += (h(floor(FRAGCOORD.xy / 1.4) + fract(TIME) * 91.0) - 0.5) * butir * (1.0 - 0.6 * l); COLOR = vec4(c, 1.0);
}"""
	_film_r.material = sm
	add_child(_film_r)
	_w = Control.new()
	_w.set_anchors_preset(Control.PRESET_FULL_RECT)
	_w.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_w.draw.connect(_lukis)
	add_child(_w)
	_tutup = ColorRect.new()
	_tutup.color = Color.BLACK
	_tutup.visible = false
	_tutup.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_tutup)
	_kabur = SubViewport.new()
	_kabur.use_hdr_2d = true
	_kabur.disable_3d = true
	_kabur.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
	_kabur.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_kabur)
	_rek = TextureRect.new()
	_rek.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_kabur.add_child(_rek)


func ganti() -> void:
	if _sibuk:
		return
	aktif = not aktif
	visible = aktif
	var kam: Camera3D = main.player.camera
	if aktif:
		_f0 = kam.fov
		kam.attributes = _atr
		main.layar.hud.visible = false
		main.layar.sembunyi = true
		fokus_tengah()
		pesan.emit("Kamera: klik memotret, roda fokus, 1 sampai 6 lensa, panah bukaan dan rana, Tab fokus tengah, F menutup.")
	else:
		kam.attributes = null
		kam.fov = _f0
		PohonNyata.lensa = 1.0
		main.layar.sembunyi = false
		main.layar.hud.visible = Setelan.isi["hud"]


func fov() -> float:
	return rad_to_deg(2.0 * atan(12.0 / LENSA[lensa]))


## Paparan adegan: 13 di siang hari, 5 di malam hari.
func ev_adegan() -> float:
	return lerpf(13.0, 5.0, main.cahaya.malam) + (0.0 if not main.luar.visible else 1.0)


func t_rana() -> float:
	if manual:
		return RANA[rana]
	return clampf(BUKAAN[bukaan] * BUKAAN[bukaan] / pow(2.0, ev_adegan() - komp + log(ISO[iso] / 100.0) / log(2.0)), 1.0 / 4000.0, 4.0)


## Selisih paparan yang jadi gelap atau terang di gambar (EV).
func selisih() -> float:
	var t := t_rana()
	return ev_adegan() - (log(BUKAAN[bukaan] * BUKAAN[bukaan] / t) / log(2.0) - log(ISO[iso] / 100.0) / log(2.0))


func fokus_tengah() -> void:
	var kam: Camera3D = main.player.camera
	var a := kam.global_position
	var q := PhysicsRayQueryParameters3D.create(a, a - kam.global_basis.z * 400.0)
	q.exclude = [main.player.get_rid()]
	var h := kam.get_world_3d().direct_space_state.intersect_ray(q)
	if h:
		fokus = maxf(0.7, a.distance_to(h["position"]))
		return
	var d := 0.7                                             # tanah tanpa badan tabrakan: maju selangkah demi selangkah
	while d < 900.0:
		var k := Stasiun.koord(a - kam.global_basis.z * d)
		if k.y > 0.0 and k.y < Stasiun.L and k.z < main.peta.tinggi(k.x, k.y):
			break
		d *= 1.03
	fokus = d


func perbarui(_dt: float) -> void:
	if not aktif:
		return
	var kam: Camera3D = main.player.camera
	kam.fov = fov()
	PohonNyata.lensa = clampf(tan(deg_to_rad(32.0)) / tan(deg_to_rad(kam.fov * 0.5)), 1.0, 1.6)
	_atr.frustum_focal_length = LENSA[lensa]
	_atr.frustum_focus_distance = fokus
	_atr.frustum_near = 0.1
	_atr.frustum_far = 9500.0
	_atr.exposure_aperture = BUKAAN[bukaan]
	var env: Environment = main.cahaya.env
	env.tonemap_exposure *= pow(2.0, clampf(selisih(), -5.0, 5.0))
	(_film_r.material as ShaderMaterial).set_shader_parameter("film", film)
	(_film_r.material as ShaderMaterial).set_shader_parameter("butir", 0.012 * sqrt(ISO[iso] / 100.0))
	_w.queue_redraw()


func roda(naik: bool) -> void:
	fokus = clampf(fokus * (1.12 if naik else 0.893), 0.7, 900.0)


func tombol(k: int) -> bool:
	match k:
		KEY_F, KEY_ESCAPE:
			ganti()
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6:
			lensa = k - KEY_1
		KEY_LEFT:
			bukaan = maxi(bukaan - 1, 0)
		KEY_RIGHT:
			bukaan = mini(bukaan + 1, BUKAAN.size() - 1)
		KEY_UP:
			if manual:
				rana = mini(rana + 1, RANA.size() - 1)
			else:
				komp = minf(komp + 0.333, 3.0)
		KEY_DOWN:
			if manual:
				rana = maxi(rana - 1, 0)
			else:
				komp = maxf(komp - 0.333, -3.0)
		KEY_I:
			iso = (iso + 1) % ISO.size()
		KEY_M:
			manual = not manual
		KEY_G:
			garis = not garis
		KEY_L:
			film = (film + 1) % FILM.size()
		KEY_TAB:
			fokus_tengah()
		KEY_ENTER, KEY_SPACE:
			potret()
		_:
			return k in [KEY_C, KEY_V, KEY_B, KEY_H, KEY_N, KEY_R, KEY_T, KEY_O, KEY_E, KEY_Y]
	return true


## Ambil gambar. Rana lebih lambat dari 1/30 detik merata-ratakan bingkai yang berjalan selama rana terbuka.
func potret() -> String:
	if _sibuk:
		return ""
	_sibuk = true
	_w.visible = false
	if main.suara:
		main.suara._kaki.stream = main.suara.ambil("rana")
		main.suara._kaki.volume_db = -8.0
		main.suara._kaki.pitch_scale = 1.0
		if not main.suara.mati:
			main.suara._kaki.play()
	await RenderingServer.frame_post_draw
	var vp := get_viewport()
	var gb: Image
	var t := t_rana()
	var n := clampi(int(ceil(t * 60.0)), 1, 48)
	if n <= 2:
		await RenderingServer.frame_post_draw
		gb = vp.get_texture().get_image()
	else:
		var u := Vector2i(vp.get_texture().get_size())
		_kabur.size = u
		_rek.size = u
		for i in range(n):
			await RenderingServer.frame_post_draw
			_rek.texture = ImageTexture.create_from_image(vp.get_texture().get_image())
			_rek.modulate = Color(1, 1, 1, 1.0 / (i + 1))
			_kabur.render_target_update_mode = SubViewport.UPDATE_ONCE
			await RenderingServer.frame_post_draw
		gb = _kabur.get_texture().get_image()
		gb.convert(Image.FORMAT_RGB8)
	# bingkai 3:2 di tengah layar
	var uk := gb.get_size()
	var lb := mini(uk.x, int(uk.y * 1.5))
	gb = gb.get_region(Rect2i((uk.x - lb) / 2, 0, lb, uk.y))
	var dr := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES)
	dr = (dr if dr != "" else OS.get_user_data_dir()).path_join("Interstellia")
	DirAccess.make_dir_recursive_absolute(dr)
	hitungan += 1
	var f := dr.path_join("interstellia-%s-%02d.jpg" % [Time.get_datetime_string_from_system().replace(":", "").replace("T", "-"), hitungan % 100])
	var ok := gb.save_jpg(f, 0.94)
	_tutup.visible = true
	await get_tree().create_timer(0.06).timeout
	_tutup.visible = false
	_w.visible = true
	_sibuk = false
	pesan.emit("Foto tersimpan di %s" % f if ok == OK else "Foto tidak bisa disimpan di %s" % f)
	return f if ok == OK else ""


static func teks_rana(t: float) -> String:
	return "1/%d" % int(round(1.0 / t)) if t < 0.4 else ("%.1f\"" % t)


func _lukis() -> void:
	var u := _w.size
	var tb := 74.0
	var h := u.y
	var lb := minf(u.x, h * 1.5)
	var x0 := (u.x - lb) * 0.5
	var f: Font = main.layar._h_med
	var pt := Color(0.93, 0.95, 0.97)
	for q in [Rect2(0, 0, x0, h), Rect2(x0 + lb, 0, x0, h)]:
		_w.draw_rect(q, Color(0, 0, 0, 0.72))
	_w.draw_rect(Rect2(x0 + 14, 14, lb - 28, h - 28), Color(1, 1, 1, 0.55), false, 1.5)
	if garis:
		for i in [1, 2]:
			_w.draw_line(Vector2(x0 + lb * i / 3.0, 14), Vector2(x0 + lb * i / 3.0, h - 14), Color(1, 1, 1, 0.16), 1.0)
			_w.draw_line(Vector2(x0 + 14, h * i / 3.0), Vector2(x0 + lb - 14, h * i / 3.0), Color(1, 1, 1, 0.16), 1.0)
	var c := Vector2(u.x * 0.5, h * 0.5)
	_w.draw_rect(Rect2(c - Vector2(17, 12), Vector2(34, 24)), Color(1.0, 0.82, 0.36, 0.8), false, 1.5)
	# bilah keterangan
	_w.draw_rect(Rect2(x0, h - tb, lb, tb), Color(0.02, 0.025, 0.03, 0.62))
	var s := selisih()
	var isi := [["%d mm" % LENSA[lensa], "lensa"], ["f/%s" % str(BUKAAN[bukaan]).trim_suffix(".0"), "bukaan"], [teks_rana(t_rana()), "rana"], [str(ISO[iso]), "ISO"], ["%.1f m" % fokus if fokus < 100.0 else "%d m" % int(fokus) if fokus < 800.0 else "∞", "fokus"], ["%+.1f" % (s if manual else komp), "paparan"], ["Manual" if manual else "Bukaan", "mode (M)"], [FILM[film], "film (L)"]]
	var w := lb / isi.size()
	for i in range(isi.size()):
		_w.draw_string(f, Vector2(x0 + w * i, h - 38), isi[i][0], HORIZONTAL_ALIGNMENT_CENTER, w, 20, pt)
		_w.draw_string(f, Vector2(x0 + w * i, h - 16), isi[i][1], HORIZONTAL_ALIGNMENT_CENTER, w, 12, Color(0.62, 0.69, 0.75))
