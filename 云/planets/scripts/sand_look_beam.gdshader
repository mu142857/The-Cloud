shader_type canvas_item;
render_mode blend_add;
// 棚子里的光柱，叠亮。里面的尘顺着光柱慢慢飘，两批快慢不一样；尘只待在光里。
#include "res://planets/scripts/sand_look.gdshaderinc"
uniform sampler2D art : filter_nearest;
uniform sampler2D motes : filter_nearest;
uniform int scroll = 0;
uniform vec4 beam;                            // 左、右、顶、每往下 1 往右多少（主层开头那屏的坐标）
uniform vec3 grain_tint = vec3(0.376, 0.322, 0.227);
uniform float clock = 0.0;

void fragment() {
	ivec2 p = pixel(UV);
	vec4 c = texelFetch(art, p + ivec2(scroll, 0), 0);
	float x = float(p.x + scroll) - 480.0;
	float q = floor(x - (float(p.y) - beam.z) * beam.w - beam.x);
	if (c.a > 0.5 && q >= 1.0 && q < beam.y - beam.x - 4.0) {
		for (int k = 0; k < 2; k++) {
			float t = clock * (k == 0 ? 3.0 : 5.5);
			float sway = floor(2.5 * sin(clock * (k == 0 ? 0.31 : 0.47) + float(p.y) * 0.05));
			c.rgb += grain_tint * texelFetch(motes, ivec2(wrap(int(q + sway), 32) + 32 * k, wrap(p.y - int(floor(t)), 128)), 0).r;
		}
	}
	COLOR = vec4(c.rgb, step(0.5, c.a));
}
