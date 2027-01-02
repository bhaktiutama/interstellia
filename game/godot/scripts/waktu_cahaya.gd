extends Node3D
## Siklus siang dan malam: rumus updateLighting() versi web. Mengisi uniform global st_* dan satu DirectionalLight3D
## yang arahnya selalu dari sumbu ke pemain (pembawa bayangan; warna dan arah sebenarnya dihitung di shader).

var matahari: DirectionalLight3D
var env: Environment
var angkasa := Angkasa.new()
var kabar := ""                                          # pemberitahuan gerhana, diambil main.gd
var jam := 10.0
var malam := 0.0
var luar := false                                        # kamera di luar silinder: tanpa kabut, ambien bintang dan pantulan Saturnus
var _sudut := 0.0
var _lembap: MeshInstance3D
var _pasca: ColorRect
var mutu := 1:
	set(x):
		mutu = x
		if _pasca:
			_pasca.material.shader = load(_shader_pasca())
			_isi_tabel = []
#                                             # 0 Ultra .. 4 Hemat (setelan.gd)
var hujan := 0.0
var hujan_jauh := 0.0                                     # kuat cuaca hujan di seluruh stasiun, untuk tirai hujan di kejauhan
var rona := true
var mode_rona := "auto"                                  # auto, netral, hangat, film, bw, mati (setelan)
var lahan_kecil: Image                                   # rata warna daratan 24 x 16, untuk rona ambien dari sisi seberang (versi web 36e)
var _rata := Vector3.ONE
var _rona_amb := Vector3.ONE
var hutan := 0.0
var _kini_rona: Array = []
var derau: Texture2D


func _ready() -> void:
	process_priority = 1000
	env = Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/langit.gdshader")
	angkasa.pasang(sm)
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_white = 12.0
	env.ssao_enabled = true
	env.ssao_radius = 1.4
	env.ssao_intensity = 2.4
	env.ssao_light_affect = 0.25                       # sudut dan kolong ikut sedikit gelap di bawah cahaya langsung
	env.glow_enabled = true                             # hanya yang lebih terang dari putih layar yang mekar: lampu, neon, garis sumbu, pantulan kilap
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.0
	env.glow_hdr_scale = 1.6
	env.glow_hdr_luminance_cap = 10.0
	for i in range(7):
		env.set_glow_level(i, [0.0, 0.7, 0.8, 0.6, 0.45, 0.30, 0.0][i])
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	matahari = DirectionalLight3D.new()
	matahari.shadow_enabled = true
	matahari.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	matahari.directional_shadow_max_distance = 200.0
	matahari.directional_shadow_blend_splits = true
	matahari.shadow_blur = 1.2
	matahari.shadow_normal_bias = 1.4
	matahari.light_cull_mask = 0xFFFFFFFF & ~(3 << 18)
	add_child(matahari)


var _basis_lalu := Basis.IDENTITY


## Putaran kamera sejak bingkai lalu, untuk goresan bintang di langit.gdshader. Dihitung paling akhir, sesudah semua yang menggerakkan kamera.
func _process(_dt: float) -> void:
	var kam := get_viewport().get_camera_3d()
	var w := Vector3.ZERO
	if kam:
		var b := kam.global_basis.orthonormalized()
		var q := (b * _basis_lalu.inverse()).get_rotation_quaternion()
		_basis_lalu = b
		if not ModeVR.hidup and q.get_angle() < 0.5:               # lebih dari itu = pindah kamera, bukan menoleh
			w = q.get_axis() * minf(q.get_angle(), 0.07) if q.get_angle() > 1e-5 else Vector3.ZERO
	RenderingServer.global_shader_parameter_set("st_gerak", w)


static func _ss(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)


func perbarui(h: float, p: Vector3, dt: float, tutup := 0.0, ov := 0.0) -> void:
	jam = fposmod(h, 24.0)
	var x := jam
	var day := _ss(5.5, 7.5, x) * (1.0 - _ss(17.5, 19.5, x))
	var senja := minf(1.0, exp(-pow((x - 18.2) / 1.1, 2.0)) + 0.6 * exp(-pow((x - 6.6) / 0.9, 2.0)))
	var kuat := (0.04 + 0.99 * day) * (1.0 - 0.5 * ov)          # mendung meredupkan garis matahari, cahaya jadi rata
	var warna := Vector3(1.0, 0.97 - 0.14 * senja, 0.92 - 0.32 * senja)
	var amb := Vector3(0.066, 0.084, 0.128).lerp(Vector3(0.150, 0.176, 0.176), day).lerp(Vector3(0.2, 0.14, 0.09), senja * 0.6 * (1.0 - 0.6 * ov))
	amb = amb.lerp(Vector3(0.16, 0.17, 0.19) * (0.15 + day), 0.6 * ov)
	var cap := 0.05 + 0.25 * day + 1.1 * senja * (1.0 - 0.35 * ov)
	malam = 1.0 - _ss(5.8, 7.2, x) * (1.0 - _ss(17.8, 19.4, x))
	var kb := Vector3(0.05, 0.06, 0.09).lerp(Vector3(0.68, 0.76, 0.86), day).lerp(Vector3(0.86, 0.66, 0.46), minf(1.0, senja * 0.75) * (1.0 - 0.5 * ov))
	kb = kb.lerp(Vector3(0.08 + 0.5 * day, 0.085 + 0.52 * day, 0.1 + 0.53 * day), 0.7 * ov)
	var kabut := Color(kb.x, kb.y, kb.z).srgb_to_linear()
	var pagi := _ss(4.8, 6.0, x) * (1.0 - _ss(7.2, 9.5, x)) * (1.0 - ov)
	_lampu_dekat(p)
	_udara(pagi, day, senja, ov, dt)
	var g := warna * kuat
	var seberang := (g * (1.0 - 0.35 * tutup) + amb + Vector3(1.0, 0.7, 0.36) * cap * 0.35) * Vector3(0.310, 0.350, 0.139)
	var rs := RenderingServer
	# Hutan Lebat: udara lebih pekat dan kehijauan (versi web copper7.md)
	var kh := Stasiun.koord(p)
	var di_hutan := 1.0 if kh.x > 2424.6 and kh.x < 2891.9 and kh.y > 4260.0 and kh.y < 4940.0 and kh.z < 60.0 and not luar else 0.0
	hutan = move_toward(hutan, di_hutan, dt * 0.8) if dt > 0.0 else di_hutan
	amb += (Vector3(0.050, 0.078, 0.026) * day + Vector3(0.050, 0.072, 0.086) * malam) * hutan      # cahaya yang memantul di antara daun
	amb *= _seberang(kh, dt) if not luar else Vector3.ONE
	rs.global_shader_parameter_set("st_garis", g)
	rs.global_shader_parameter_set("st_ambien", amb)
	kabut = kabut.lerp(Color(0.30, 0.40, 0.30).srgb_to_linear() * (0.2 + 0.8 * day), 0.22 * hutan)
	rs.global_shader_parameter_set("st_kabut", Vector3(kabut.r, kabut.g, kabut.b))
	rs.global_shader_parameter_set("st_kabut_k", 0.00020 * (1.0 + 0.25 * tutup + 0.9 * ov + 4.0 * pagi) * (0.12 if luar else 1.0 + 1.4 * hutan))
	rs.global_shader_parameter_set("st_cap", cap)
	rs.global_shader_parameter_set("st_malam", malam)
	rs.global_shader_parameter_set("st_seberang", seberang)
	var kb_ := angkasa.perbarui(dt)
	if kb_ != "":
		kabar = kb_
	_sudut = fposmod(_sudut + Stasiun.OMEGA * dt, TAU)
	rs.global_shader_parameter_set("st_putar", _sudut)
	var c := cos(_sudut)
	var s := sin(_sudut)
	rs.global_shader_parameter_set("st_surya", Vector3(0.4226 * s, 0.4226 * c, 0.9063) * maxf(angkasa.k, 0.001))
	# benda berbahan standar (KS-07S, petak) memakai cahaya dan ambien biasa dengan nilai yang sama
	matahari.light_color = Color(warna.x, warna.y, warna.z).linear_to_srgb()
	matahari.light_energy = kuat * 1.0
	env.ambient_light_color = Color(amb.x, amb.y, amb.z).linear_to_srgb()
	env.ambient_light_energy = 1.0
	env.glow_intensity = lerpf(0.85, 0.40, day)               # siang mata sudah terbiasa terang: hanya garis sumbu dan kilap kuat yang silau
	env.glow_hdr_threshold = lerpf(1.0, 1.45, day)
	env.tonemap_exposure = (0.85 if luar else lerpf(1.65, 0.89, day) * (1.0 + 0.45 * hutan)) * _adaptasi(kh, day, dt)
	var up := Stasiun.atas(p)
	if up.length_squared() > 0.5:                          # tepat di sumbu stasiun tidak ada arah atas
		matahari.global_basis = Basis.looking_at(-up, Vector3(0, 0, 1))


## Rona ambien dari daratan tepat di seberang (sekitar 500 m, luminans tetap 1): di bawah ladang jagung sedikit hijau, di bawah kota abu-abu hangat.
func _seberang(k: Vector3, dt: float) -> Vector3:
	if lahan_kecil == null:
		return Vector3.ONE
	if _rata == Vector3.ONE:
		_rata = Vector3.ZERO
		for y in range(16):
			for x in range(24):
				var c := lahan_kecil.get_pixel(x, y).srgb_to_linear()
				_rata += Vector3(c.r, c.g, c.b) / 384.0
	var u := fposmod(k.x / (TAU * Stasiun.R) + 0.5, 1.0) * 24.0 - 0.5
	var v := clampf(1.0 - k.y / 8000.0, 0.0, 1.0) * 16.0 - 0.5
	var q := Vector3.ZERO
	for i in range(4):
		var xi := floori(u) + (i & 1)
		var yi := floori(v) + (i >> 1)
		var b := absf(1.0 - float(i & 1) - (u - floorf(u))) * absf(1.0 - float(i >> 1) - (v - floorf(v)))
		var c := lahan_kecil.get_pixel(posmod(xi, 24), clampi(yi, 0, 15)).srgb_to_linear()
		q += Vector3(c.r, c.g, c.b) * b
	q /= _rata.max(Vector3(0.02, 0.02, 0.02))
	q /= maxf(q.dot(Vector3(0.2126, 0.7152, 0.0722)), 0.05)
	q = q.clamp(Vector3(0.7, 0.7, 0.7), Vector3(1.4, 1.4, 1.4))
	_rona_amb = _rona_amb.lerp(q, 1.0 - exp(-dt / 1.5)) if dt > 0.0 else q
	return _rona_amb


## Kabut tanah, berkas cahaya, dan pendar lampu (udara.gdshader), lalu rona layar (pasca.gdshader).
func _udara(pagi: float, day: float, senja: float, ov: float, dt: float) -> void:
	if derau == null:
		return
	if _lembap == null:
		_lembap = MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = Vector2.ONE
		_lembap.mesh = qm
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/udara.gdshader")
		sm.set_shader_parameter("derau", derau)
		sm.render_priority = 100
		_lembap.material_override = sm
		_lembap.extra_cull_margin = 16384.0
		_lembap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_lembap)
		var cl := CanvasLayer.new()
		cl.layer = -5
		add_child(cl)
		_pasca = ColorRect.new()
		_pasca.set_anchors_preset(Control.PRESET_FULL_RECT)
		_pasca.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_pasca.material = ShaderMaterial.new()
		_pasca.material.shader = load(_shader_pasca())
		cl.add_child(_pasca)
	var m: ShaderMaterial = _lembap.material_override
	var br := (0.0 if mutu > 2 else 1.0) * (0.7 + 0.9 * senja) * (1.0 - 0.6 * ov) * (1.0 if day > 0.02 or senja > 0.05 else 0.0)
	var lp := (0.10 * hujan + 0.05 * pagi + 0.02 * ov + 0.045) if mutu < 4 and malam > 0.05 else 0.0
	var ht := hutan * minf(day + 0.6 * senja, 1.0) * (1.0 - ov) if mutu < 4 else 0.0
	_lembap.visible = not luar and (pagi > 0.02 or br > 0.0 or (lp > 0.0 and _banyak_lampu > 0) or ht > 0.01 or hujan_jauh > 0.02)
	m.set_shader_parameter("hujan", hujan_jauh)
	m.set_shader_parameter("hutan", ht)
	m.set_shader_parameter("langkah", 24 if mutu < 2 else 12)
	m.set_shader_parameter("pagi", pagi)
	m.set_shader_parameter("berkas", br)
	m.set_shader_parameter("halus", 1.0 if ModeVR.siap() else 0.0)
	m.set_shader_parameter("lampu", lp)
	m.set_shader_parameter("sinar", Vector3(1.0, 0.96, 0.9) * angkasa.k)
	# rona: [angkat, kuat, jenuh, kontras, bayang, terang]
	const R := {"siang": [Vector3.ZERO, Vector3(1.06, 1.05, 1.03), 1.03, 1.10, Vector3(-0.006, -0.002, 0.010), Vector3(0.010, 0.004, -0.008)], "pagi": [Vector3(0.012, 0.009, 0.004), Vector3(1.03, 1.0, 0.96), 0.9, 0.96, Vector3.ZERO, Vector3.ZERO],
			"senja": [Vector3.ZERO, Vector3.ONE, 1.06, 1.04, Vector3(-0.006, 0, 0.016), Vector3(0.035, 0.014, -0.012)], "malam": [Vector3.ZERO, Vector3.ONE, 0.9, 1.05, Vector3(-0.004, 0.005, 0.018), Vector3(0.012, 0.005, -0.006)],
			"hujan": [Vector3.ZERO, Vector3(0.98, 0.99, 1.02), 0.8, 0.94, Vector3.ZERO, Vector3.ZERO], "gerhana": [Vector3.ZERO, Vector3.ONE, 0.86, 1.0, Vector3(0, 0.004, 0.016), Vector3(-0.006, 0, 0.01)],
			"hangat": [Vector3(0.008, 0.004, 0.0), Vector3(1.05, 1.01, 0.93), 1.02, 1.0, Vector3.ZERO, Vector3.ZERO], "film": [Vector3(0.03, 0.03, 0.035), Vector3(0.98, 0.97, 0.94), 0.88, 1.08, Vector3(-0.01, 0.006, 0.02), Vector3(0.025, 0.012, -0.01)],
			"bw": [Vector3.ZERO, Vector3.ONE, 0.0, 1.1, Vector3.ZERO, Vector3.ZERO]}
	var o: Array = R["malam"].duplicate()
	for q in [["siang", day], ["senja", minf(senja, 1.0) * 0.8 * (1.0 - ov)], ["pagi", pagi * 0.8], ["hujan", maxf(ov, hujan) * 0.8], ["gerhana", (1.0 - angkasa.k) * 0.5 * day]]:
		for i in range(6):
			o[i] = lerp(o[i], R[q[0]][i], q[1])
	if R.has(mode_rona):
		o = R[mode_rona].duplicate()
	elif luar or not rona or mode_rona in ["netral", "mati"]:
		o = [Vector3.ZERO, Vector3.ONE, 1.0, 1.0, Vector3.ZERO, Vector3.ZERO]
	if _kini_rona.is_empty() or dt <= 0.0:
		_kini_rona = o
	var f := 1.0 - exp(-dt / 1.2)
	for i in range(6):
		_kini_rona[i] = lerp(_kini_rona[i], o[i], f)
		_pasca.material.set_shader_parameter(["angkat", "kuat", "jenuh", "kontras", "bayang", "terang"][i], _kini_rona[i])
	_pasca.visible = not ModeVR.hidup
	_tabel_rona()


## Kepala lampu jalan dari peta, dipilah per petak 80 m, untuk pendar di udara (udara.gdshader).
const PETAK_LAMPU := 80.0
const JAUH_LAMPU := 170.0
var _petak_lampu := {}
var _acu_lampu := Vector3(1e9, 0, 0)
var _banyak_lampu := 0


func pasang_lampu(data: PackedFloat32Array, pusat: Vector3) -> void:
	for i in range(0, data.size(), 16):
		var q := Transform3D(Basis(Vector3(data[i], data[i + 4], data[i + 8]), Vector3(data[i + 1], data[i + 5], data[i + 9]), Vector3(data[i + 2], data[i + 6], data[i + 10])), Vector3(data[i + 3], data[i + 7], data[i + 11])) * pusat
		var k := Vector3i((q / PETAK_LAMPU).floor())
		if not _petak_lampu.has(k):
			_petak_lampu[k] = PackedVector3Array()
		_petak_lampu[k].append(q)


## Enam belas lampu terdekat, dipilih lagi tiap pemain bergerak 4 m; kuatnya memudar di tepi jangkauan supaya tidak muncul tiba-tiba.
func _lampu_dekat(p: Vector3) -> void:
	if _lembap == null or malam < 0.05 or _petak_lampu.is_empty() or p.distance_to(_acu_lampu) < 4.0:
		return
	_acu_lampu = p
	var l := []
	var c := Vector3i((p / PETAK_LAMPU).floor())
	for x in range(-2, 3):
		for y in range(-2, 3):
			for z in range(-2, 3):
				for q: Vector3 in _petak_lampu.get(c + Vector3i(x, y, z), PackedVector3Array()):
					var d := q.distance_to(p)
					if d < JAUH_LAMPU:
						l.append([d, q])
	l.sort_custom(func(a, b): return a[0] < b[0])
	_banyak_lampu = mini(l.size(), 16)
	var tepi: float = minf(JAUH_LAMPU, l[16][0]) if l.size() > 16 else JAUH_LAMPU
	var u := PackedVector4Array()
	u.resize(16)
	for i in range(_banyak_lampu):
		var q: Vector3 = l[i][1]
		u[i] = Vector4(q.x, q.y, q.z, 1.0 - _ss(0.6 * tepi, tepi, l[i][0]))
	_lembap.material_override.set_shader_parameter("letak_lampu", u)
	_lembap.material_override.set_shader_parameter("banyak_lampu", _banyak_lampu)


## Ultra menggambar rona bersama noda lensa di atas salinan layar; mutu lain dan headset memakai tabel warna.
func _shader_pasca() -> String:
	return "res://shaders/pasca_ultra.gdshader" if mutu == 0 else "res://shaders/pasca_ringan.gdshader"


const SISI_TABEL := 33                                     # Godot membaca tabel tanpa geseran setengah titik; 33 membuat yang terpotong hanya 1,5% di kedua ujung
var _isi_tabel: Array = []
var _tugas_tabel := -1
var _hasil_tabel: Array[Image] = []


## Tabel warna 33 x 33 x 33 dari nilai rona sekarang, dihitung di utas kerja saat nilainya berubah, lalu dipasang sekaligus.
func _tabel_rona() -> void:
	if mutu == 0 and not ModeVR.hidup:
		env.adjustment_enabled = false
		return
	if _tugas_tabel >= 0:
		if not WorkerThreadPool.is_task_completed(_tugas_tabel):
			return
		WorkerThreadPool.wait_for_task_completion(_tugas_tabel)
		_tugas_tabel = -1
		var t := ImageTexture3D.new()
		t.create(Image.FORMAT_RGBA8, SISI_TABEL, SISI_TABEL, SISI_TABEL, false, _hasil_tabel)
		env.adjustment_color_correction = t
		env.adjustment_enabled = true
	var beda := 1.0 if _isi_tabel.is_empty() else 0.0
	for i in range(_isi_tabel.size()):
		beda = maxf(beda, (_isi_tabel[i] - _kini_rona[i]).abs().length() if _kini_rona[i] is Vector3 else absf(_isi_tabel[i] - _kini_rona[i]))
	if beda < 0.003:
		return
	_isi_tabel = _kini_rona.duplicate()
	if env.adjustment_enabled and env.adjustment_color_correction:
		_tugas_tabel = WorkerThreadPool.add_task(_hitung_tabel.bind(_isi_tabel))
	else:                                                  # pertama kali: langsung, supaya bingkai pertama sudah berona
		_hitung_tabel(_isi_tabel)
		var t := ImageTexture3D.new()
		t.create(Image.FORMAT_RGBA8, SISI_TABEL, SISI_TABEL, SISI_TABEL, false, _hasil_tabel)
		env.adjustment_color_correction = t
		env.adjustment_enabled = true


func _hitung_tabel(o: Array) -> void:
	var angkat: Vector3 = o[0]
	var kuat: Vector3 = o[1]
	var jenuh: float = o[2]
	var kontras: float = o[3]
	var bayang: Vector3 = o[4]
	var terang: Vector3 = o[5]
	var luma := Vector3(0.2126, 0.7152, 0.0722)
	var r: Array[Image] = []
	for b in range(SISI_TABEL):
		var p := PackedByteArray()
		p.resize(SISI_TABEL * SISI_TABEL * 4)
		var j := 0
		for g in range(SISI_TABEL):
			for m in range(SISI_TABEL):
				var c := Vector3(m + 0.5, g + 0.5, b + 0.5) / SISI_TABEL
				var v := (c * kuat + angkat * (Vector3.ONE - c)).max(Vector3.ZERO)
				var l := v.dot(luma)
				var ll := Vector3(l, l, l)
				v = ((ll + (v - ll) * jenuh) - Vector3(0.45, 0.45, 0.45)) * kontras + Vector3(0.45, 0.45, 0.45) + bayang * ((1.0 - l) * (1.0 - l)) + terang * (l * l)
				p[j] = int(clampf(v.x, 0.0, 1.0) * 255.0 + 0.5)
				p[j + 1] = int(clampf(v.y, 0.0, 1.0) * 255.0 + 0.5)
				p[j + 2] = int(clampf(v.z, 0.0, 1.0) * 255.0 + 0.5)
				p[j + 3] = 255
				j += 4
		r.append(Image.create_from_data(SISI_TABEL, SISI_TABEL, false, Image.FORMAT_RGBA8, p))
	_hasil_tabel = r


func _exit_tree() -> void:
	if _tugas_tabel >= 0:
		WorkerThreadPool.wait_for_task_completion(_tugas_tabel)


## Mata menyesuaikan (versi web: ke terang 1,8 per detik, ke gelap 0,4 per detik, pangkat 0,6, batas 0,45 sampai 2,2): keluar dari aula atau rumah sejenak silau,
## masuk dari siang yang terang sejenak gelap. Pajanan tetapnya sudah diatur di atas, jadi di sini hanya peralihannya.
var di_rumah := false
var _mata := 0.0                                          # log2 terang yang sudah terbiasa


func _adaptasi(k: Vector3, day: float, dt: float) -> float:
	var l := lerpf(0.10, 1.0, day) * (1.0 - 0.55 * hutan)
	if not luar and (di_rumah or TerminalDalam.dalam(k) or DekSkyway.dalam(k)):
		l = 0.22
	var t := log(l) / log(2.0)
	if dt <= 0.0 or dt > 0.5 or luar:
		_mata = t
		return 1.0
	_mata += (t - _mata) * (1.0 - exp(-dt * (1.8 if t > _mata else 0.4)))
	return clampf(pow(2.0, (t - _mata) * 0.6), 0.45, 2.2)
