class_name TangkapMata
extends CompositorEffect
## Alat uji: menyalin gambar tiap mata (sebelum tone map) dari viewport VR, karena gambar headset tidak bisa dibaca langsung.
const SALIN := "#version 450\nlayout(local_size_x=8,local_size_y=8) in;\nlayout(set=0,binding=0) uniform sampler2D a;\nlayout(rgba16f,set=0,binding=1) uniform restrict writeonly image2D b;\nvoid main(){ ivec2 p=ivec2(gl_GlobalInvocationID.xy); imageStore(b,p,texelFetch(a,p,0)); }"
var minta := false
var hasil: Array[Image] = []


func _init() -> void:
	effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT


func _render_callback(_t: int, d: RenderData) -> void:
	if not minta:
		return
	minta = false
	var b: RenderSceneBuffersRD = d.get_render_scene_buffers()
	var rd := RenderingServer.get_rendering_device()
	var u := b.get_internal_size()
	var src := RDShaderSource.new()
	src.source_compute = SALIN
	var sh := rd.shader_create_from_spirv(rd.shader_compile_spirv_from_source(src))
	var pipa := rd.compute_pipeline_create(sh)
	var sm := rd.sampler_create(RDSamplerState.new())
	for v in b.get_view_count():
		var f := RDTextureFormat.new()
		f.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
		f.width = u.x
		f.height = u.y
		f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		var t := rd.texture_create(f, RDTextureView.new())
		var a := RDUniform.new()
		a.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		a.binding = 0
		a.add_id(sm)
		a.add_id(b.get_color_layer(v))
		var c := RDUniform.new()
		c.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
		c.binding = 1
		c.add_id(t)
		var us := rd.uniform_set_create([a, c], sh, 0)
		var l := rd.compute_list_begin()
		rd.compute_list_bind_compute_pipeline(l, pipa)
		rd.compute_list_bind_uniform_set(l, us, 0)
		rd.compute_list_dispatch(l, ceili(u.x / 8.0), ceili(u.y / 8.0), 1)
		rd.compute_list_end()
		var im := Image.create_from_data(u.x, u.y, false, Image.FORMAT_RGBAH, rd.texture_get_data(t, 0))
		hasil.append(im)
