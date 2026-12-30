shader_type canvas_item;
// 主角站在露天的地方，背后天光把朝光那一侧的边照出一条暖。much 正 = 光在右边，负 = 在左边，绝对值是几成；由 mall.gd 给。
render_mode unshaded;
#include "res://planets/scripts/oscar_mall/tone.gdshaderinc"
uniform vec3 warm = vec3(0.941, 0.604, 0.471);
uniform float much = 0.0;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float way = sign(much) * sign(dFdx(UV.x));          // 图翻过来画的时候，左右也跟着翻
	if (much != 0.0 && c.a > 0.5 && texture(TEXTURE, UV + vec2(way * TEXTURE_PIXEL_SIZE.x, 0.0)).a < 0.5) c.rgb = warm_edge(c.rgb, warm, abs(much));
	COLOR = c * tint;
}
