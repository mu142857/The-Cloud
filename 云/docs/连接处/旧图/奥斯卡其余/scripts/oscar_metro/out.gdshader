shader_type canvas_item;
// 窗外的楼。图里只有「第几档」（红）和「第几扇窗」（绿），颜色按高度从两站的颜色表里取，按 mixing 往终点那张挪。
// 颜色表左半边（layer 0..5）给鸽子笼那套图，右半边（6..11）给商业城那套图。蓝通道：这扇窗亮得暗一点。
// 亮窗：窗号小于 lit 的才亮，所以天色变的时候窗是一扇扇亮起来、灭下去的。算法和 planets/tools/oscar_metro_art.py 的 paint() 一样。
render_mode unshaded;
uniform sampler2D lut_a : filter_nearest;
uniform sampler2D lut_b : filter_nearest;
uniform int layer = 0;
uniform float mixing = 0.0;
uniform float lit = 0.0;

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	int level = int(floor(t.r * 255.0 / 16.0));
	if (t.g > 0.002 && t.g <= lit) {
		level = t.b > 0.5 ? 0 : 15;
	}
	ivec2 at = ivec2(layer * 16 + level, int(UV.y / TEXTURE_PIXEL_SIZE.y));
	vec3 a = texelFetch(lut_a, at, 0).rgb;
	vec3 b = texelFetch(lut_b, at, 0).rgb;
	COLOR = vec4(mix(a, b, mixing), step(0.5, t.a));
}
