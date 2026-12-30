shader_type canvas_item;
// 门里那位旅客散掉剩下的半截。cell 是帧图里一格多大。
render_mode unshaded;
#include "res://planets/scripts/oscar_terminal/going.gdshaderinc"
uniform vec2 cell = vec2(45.0, 74.0);

void fragment() {
	COLOR = going(texture(TEXTURE, UV), mod(floor(UV / TEXTURE_PIXEL_SIZE), cell));
}
