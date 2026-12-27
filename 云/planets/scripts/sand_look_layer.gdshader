shader_type canvas_item;
// 一层图。有迎光图的，离太阳越近越往那张换；朝太阳的边现勾亮；远处的地面上有热气，一行行地左右晃。
#include "res://planets/scripts/sand_look.gdshaderinc"
uniform sampler2D art : filter_nearest;       // A：255 不勾边，254、253… 是第 1、2… 种边，0 空
uniform sampler2D art_left : filter_nearest;  // 太阳在右边老远时的样子（这一列在太阳左边）
uniform sampler2D art_near : filter_nearest;  // 太阳正在头顶时的样子
uniform sampler2D rim : filter_nearest;       // 亮边的颜色，从暗到亮一行
uniform bool has_near = false;
uniform int scroll = 0;
uniform vec2 at_sun = vec2(0.0);
uniform vec2 spread = vec2(150.0, 1.0);
uniform vec3 haze = vec3(0.0);                // 从哪行到哪行、最多晃几像素
uniform float tick = 0.0;                     // 秒，一跳 0.1
uniform vec3 rim_top[6];                      // 每种边：底色是第几档、贴着太阳再加几档、衰减多宽。负数是不勾
uniform vec3 rim_top2[6];
uniform vec3 rim_side[6];
uniform vec3 rim_side2[6];
uniform float rim_low[6];                     // 只勾这一行以上的侧边

bool on(ivec2 p, ivec2 size) { return p.x < 0 || p.y < 0 || p.x >= size.x || p.y >= size.y || texelFetch(art, p, 0).a > 0.5; }

void fragment() {
	ivec2 p = pixel(UV);
	ivec2 size = textureSize(art, 0);
	ivec2 q = p + ivec2(scroll, 0);
	float y = float(p.y);
	if (y >= haze.x && y < haze.y) {
		float k = (y - haze.x) / (haze.y - haze.x);
		float w = sin(y * 0.83 + tick * 5.1) + 0.7 * sin(y * 0.31 - tick * 3.3) + 0.5 * sin(y * 1.9 + tick * 7.7);
		q.x = clamp(q.x + int(floor(w * 0.45 * haze.z * k + 0.5)), 0, size.x - 1);
	}
	vec4 c = texelFetch(art, q, 0);
	vec2 to = vec2(p) - at_sun;
	if (has_near && c.a > 0.5) c.rgb = lit_mix(to.x < 0.0 ? texelFetch(art_left, q, 0).rgb : c.rgb, texelFetch(art_near, q, 0).rgb, nearness(to, spread));
	int kind = 255 - int(c.a * 255.0 + 0.5);
	if (kind > 0 && kind < 6) {
		int s = to.x < 0.0 ? 1 : -1;                         // 太阳在右边还是左边
		vec3 r = vec3(-1.0);
		bool side = !on(q + ivec2(s, 0), size);
		if (rim_top[kind].x >= 0.0 && !on(q - ivec2(0, 1), size)) r = rim_top[kind];
		else if (rim_top2[kind].x >= 0.0 && !on(q - ivec2(0, 2), size)) r = rim_top2[kind];
		else if (rim_side[kind].x >= 0.0 && side && y < rim_low[kind]) r = rim_side[kind];
		else if (rim_side2[kind].x >= 0.0 && !side && !on(q + ivec2(2 * s, 0), size) && y < rim_low[kind]) r = rim_side2[kind];
		if (r.x >= 0.0) {
			int n = textureSize(rim, 0).x;
			c.rgb = texelFetch(rim, ivec2(clamp(int(r.x + r.y * exp(-length(vec2(to.x, to.y * 1.25)) / r.z)), 0, n - 1), 0), 0).rgb;
		}
	}
	COLOR = vec4(c.rgb, step(0.5, c.a));
}
