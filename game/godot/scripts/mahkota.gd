class_name Mahkota
extends Node3D
## Mahkota lima menara (assets/kota/Mahkota.glb menggantikan kotak polos di tempat dan ukuran yang sama) dan lampu merah di puncak menara tinggi.

## [nama, sudut keliling (rad), z dunia, tinggi alas (m), tinggi mahkota (m), lebar s, lebar za]
const ISI := [["penyekat_0", -0.08579, -3590.97, 117.2, 5.15, 19.20, 18.91], ["penyekat_1", -0.20304, -3409.06, 108.4, 5.24, 14.59, 22.40],
	["rangka_0", -0.27418, -3541.17, 105.9, 8.07, 12.80, 15.49], ["rangka_1", -0.09277, -3464.44, 120.6, 13.43, 18.56, 17.23], ["rangka_2", -0.09110, -3405.22, 115.2, 13.12, 19.95, 19.85]]
const TINGGI_SUAR := 70.0
var _sorot: Array[OmniLight3D] = []
static var puncak: Array = []                             # [s, za, tinggi puncak, lebar, dalam] menara tanpa apa pun di atasnya


## Kotak tipis mahkota asli dikosongkan; puncak menara dicatat untuk lampu merah.
static func saring(data: PackedFloat32Array) -> PackedFloat32Array:
	puncak = []
	var tinggi := []
	for i in range(0, data.size(), 20):
		var o := Vector3(data[i + 3], data[i + 7], data[i + 11])
		var k := Stasiun.koord(o)
		var w := Vector3(data[i], data[i + 4], data[i + 8]).length()
		var t := Vector3(data[i + 1], data[i + 5], data[i + 9]).length()
		var d := Vector3(data[i + 2], data[i + 6], data[i + 10]).length()
		var g := int(data[i + 16] + 0.5)
		if w <= 0.0:
			continue
		if g == 14 and k.z > 100.0 and minf(w, d) < 0.72:
			for j in range(12):
				if j % 4 != 3:
					data[i + j] = 0.0
		elif g != 14 and k.z + t > TINGGI_SUAR:
			tinggi.append([k.x, k.y, k.z, k.z + t, w, d])
	for x in tinggi:
		var bebas := true
		for y in tinggi:
			if x != y and absf(y[2] - x[3]) < 1.5 and absf(Stasiun.bungkus(y[0] - x[0])) < (x[4] + y[4]) * 0.5 and absf(y[1] - x[1]) < (x[5] + y[5]) * 0.5:
				bebas = false
				break
		if bebas:
			puncak.append([x[0], x[1], x[3], x[4], x[5]])
	return data


func pasang(p: Peta) -> void:
	var g: Node = load("res://assets/kota/Mahkota.glb").instantiate()
	var bahan := PerabotKota.bahan(p.derau)
	var suar := PerabotKota.bahan(p.derau)
	suar.set_shader_parameter("titik", 0.034)
	suar.set_shader_parameter("nyala_tetap", true)          # merah tetap merah: terang yang berlebihan memutih
	suar.set_shader_parameter("nyala_siang", 1.5)
	suar.set_shader_parameter("titik_pusat", Vector3(0, 1.36, 0))
	var letak: Array[Transform3D] = []
	for x in ISI:
		var s: float = x[1] * Stasiun.R
		var za: float = x[2] + 4000.0
		for l in range(2):
			var n := MeshInstance3D.new()
			n.name = "%s_%d" % [x[0], l]
			n.mesh = PerabotKota.mesh_custom((g.find_child("SM_%s_LOD%d" % [x[0], l], true, false) as MeshInstance3D).mesh)
			n.material_override = bahan
			n.visibility_range_begin = 160.0 if l else 0.0
			n.visibility_range_end = 1500.0 if l else 160.0
			add_child(n)
			n.global_transform = Stasiun.di(s, za, x[3])
		if String(x[0]).begins_with("rangka"):                # lampu sorot dari dalam rangka
			var lm := OmniLight3D.new()
			lm.light_color = Color(1.0, 0.86, 0.66)
			lm.omni_range = 26.0
			lm.omni_attenuation = 1.0
			lm.shadow_enabled = false
			lm.distance_fade_enabled = true
			lm.distance_fade_begin = 700.0
			lm.distance_fade_length = 200.0
			add_child(lm)
			lm.global_transform = Stasiun.di(s, za, x[3] + 2.5)
			_sorot.append(lm)
		for q in [-1.0, 1.0]:                                 # di sudut atas mahkota
			letak.append(Stasiun.di(s, za, x[3]) * Transform3D(Basis(), Vector3(q * (x[5] * 0.5 - 0.35), x[4], q * (x[6] * 0.5 - 0.35))))
	for x in puncak:
		if ISI.any(func(m): return absf(Stasiun.bungkus(m[1] * Stasiun.R - x[0])) < 12.0 and absf(m[2] + 4000.0 - x[1]) < 12.0):
			continue
		for q in [-1.0, 1.0]:
			letak.append(Stasiun.di(x[0], x[1], x[2]) * Transform3D(Basis(), Vector3(q * (x[3] * 0.5 - 0.55), 0.0, q * (0.55 - x[4] * 0.5))))
	for l in range(2):
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = PerabotKota.mesh_custom((g.find_child("SM_suar_LOD%d" % l, true, false) as MeshInstance3D).mesh)
		mm.instance_count = letak.size()
		for i in range(letak.size()):
			mm.set_instance_transform(i, letak[i])
			mm.set_instance_color(i, Color.WHITE)
		var n := MultiMeshInstance3D.new()
		n.name = "Suar%d" % l
		n.multimesh = mm
		var b := suar.duplicate() as ShaderMaterial
		b.set_shader_parameter("rentang", Vector2(60.0, 1e6) if l else Vector2(0.0, 60.0))
		n.material_override = b
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
	g.free()
	print("mahkota: %d lampu puncak" % letak.size())


func perbarui(malam: float) -> void:
	for l in _sorot:
		l.visible = malam > 0.05
		l.light_energy = 5.0 * malam
