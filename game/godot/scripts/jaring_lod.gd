class_name JaringLod
extends RefCounted
## Tingkat rinci otomatis bawaan Godot untuk jaring yang dibuat lewat kode: bentuknya disederhanakan bertahap, dan mesin memilih tingkat yang
## bedanya kurang dari satu piksel di layar. Titiknya tetap sama, hanya daftar segitiganya yang berganti, jadi warna, tekstur, dan shader tidak berubah.
## Jaring hasil impor .glb sudah mendapatkannya saat impor; jaring yang disusun di sini tidak, dan itulah yang menggambar ratusan ribu segitiga lebih kecil dari piksel.

const MIN := 120                                          # di bawah ini tidak ada yang layak dihemat
static var _jadi := {}                                    # RID jaring asal -> hasilnya


static func segitiga(m: ArrayMesh, i: int) -> int:
	return (m.surface_get_array_index_len(i) if m.surface_get_array_index_len(i) > 0 else m.surface_get_array_len(i)) / 3


static func buat(m: ArrayMesh) -> ArrayMesh:
	if m == null or m.get_surface_count() == 0 or m.get_blend_shape_count() > 0:
		return m
	var kunci := m.get_rid()
	if _jadi.has(kunci):
		return _jadi[kunci]
	var n := 0
	for i in range(m.get_surface_count()):
		if m.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES or m.surface_get_array_index_len(i) == 0 or not RenderingServer.mesh_get_surface(kunci, i).get("lods", []).is_empty():
			return m
		n += segitiga(m, i)
	if n < MIN:
		return m
	var im := ImporterMesh.new()
	for i in range(m.get_surface_count()):
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, m.surface_get_arrays(i), [], {}, m.surface_get_material(i), m.surface_get_name(i), m.surface_get_format(i) & ~((1 << Mesh.ARRAY_FORMAT_CUSTOM_BASE) - 1))
	im.generate_lods(60.0, 25.0, [])
	var h := im.get_mesh()
	h.resource_name = m.resource_name
	h.custom_aabb = m.custom_aabb
	_jadi[kunci] = h
	_jadi[h.get_rid()] = h
	return h


## Seluruh adegan yang sudah tersusun: tiap jaring yang belum bertingkat diganti versinya yang bertingkat.
static func pasang(akar: Node) -> int:
	var k := 0
	for n: Node in akar.find_children("*", "GeometryInstance3D", true, false):
		if n is MeshInstance3D and n.mesh is ArrayMesh and n.skin == null:
			var h := buat(n.mesh)
			if h != n.mesh:
				var b := []
				for i in range(n.mesh.get_surface_count()):
					b.append(n.get_surface_override_material(i))
				n.mesh = h
				for i in range(b.size()):
					n.set_surface_override_material(i, b[i])
				k += 1
		elif n is MultiMeshInstance3D and n.multimesh and n.multimesh.mesh is ArrayMesh:
			var h := buat(n.multimesh.mesh)
			if h != n.multimesh.mesh:
				n.multimesh.mesh = h
				k += 1
	return k
