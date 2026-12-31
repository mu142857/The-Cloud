shader_type canvas_item;
// 门里那间：只在门洞的形状里露出来，旁边的玻璃后头看不见。门里走得比墙慢，所以 shift 每帧跟着变。
uniform sampler2D hole : filter_nearest;
uniform vec2 shift;                    // 门里那张图的左上角，在门洞那张图的哪一格

void fragment() {
	ivec2 at = ivec2(floor(UV / TEXTURE_PIXEL_SIZE) + shift);
	ivec2 size = textureSize(hole, 0);
	if (at.x < 0 || at.y < 0 || at.x >= size.x || at.y >= size.y || texelFetch(hole, at, 0).a < 0.5) {
		COLOR.a = 0.0;
	}
}
