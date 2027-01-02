shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Dua peta awan terakhir (awan.gd) digeser searah hanyutnya lalu dibaurkan, jadi awan dan bayangannya mengalir halus walau petanya hanya dihitung sekali sedetik.
uniform sampler2D lama : filter_linear, repeat_enable; uniform sampler2D baru : filter_linear, repeat_enable;
uniform float campur = 1.0; uniform vec2 maju = vec2(0.0);      // bagian waktu antara dua peta; hanyut tiap peta sejak dihitung, bagian panjang stasiun
void fragment() { COLOR = vec4(mix(textureLod(lama, UV + vec2(0.0, maju.x), 0.0).rgb, textureLod(baru, UV + vec2(0.0, maju.y), 0.0).rgb, campur), 1.0); }
