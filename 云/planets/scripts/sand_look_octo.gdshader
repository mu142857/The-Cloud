shader_type canvas_item;
// 章鱼身上的光，原图不动。外面：逆着光，朝太阳的边亮；太阳被树干、飞船挡住的那一块暗下去，那儿的亮边也灭掉。棚子里：照到光柱哪儿亮哪儿。
#include "res://planets/scripts/sand_look.gdshaderinc"
uniform bool inside = false;
uniform sampler2D things : filter_nearest;
uniform int scroll = 0;
uniform float dim = 0.0;                      // 身上有几成被挡住，0～1，慢慢变
uniform float flip = 1.0;                     // 图翻过来画的时候是 -1
uniform vec2 at_sun = vec2(0.0);
uniform vec2 feet = vec2(0.0);                // 脚底在屏幕上哪儿
uniform float ground_x = 0.0;                 // 屏幕 x + ground_x = 主层开头那屏的坐标
uniform vec4 sunny;                           // 明暗乘、加、眼睛留几成、彩度
uniform vec2 sunny_tint;
uniform vec4 dull;
uniform vec2 dull_tint;
uniform vec3 edge = vec3(1.0);                // 亮边、亮边下面那一行、挡住时的边
uniform vec3 edge_top = vec3(1.0);            // 头顶那一圈
uniform vec3 edge_under = vec3(1.0);
uniform vec3 edge_dull = vec3(0.3);
uniform vec4 beam;
uniform vec2 shed;
uniform vec2 slits[4];
varying vec2 at;

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

vec3 tone(vec3 lab, vec4 k, vec2 tint) {
	return vec3(lab.x > 0.8 ? lab.x * k.z : clamp(lab.x * k.x + k.y, 0.0, 0.93), lab.yz * k.w + tint);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 lab = to_lab(c.rgb);
	vec2 px = TEXTURE_PIXEL_SIZE;
	vec2 p = floor(at);
	bool top = texture(TEXTURE, UV - vec2(0.0, px.y)).a < 0.5;
	vec3 lit = tone(lab, sunny, sunny_tint);
	vec3 shade = tone(lab, dull, dull_tint);
	if (inside) {
		vec2 g = vec2(p.x + ground_x, p.y);
		float q = g.x - (g.y - beam.z) * beam.w;
		float e = 0.0;
		for (int k = 0; k < 4; k++) if (abs(g.x - (g.y - 40.0) * beam.w - slits[k].x) < slits[k].y) e = 0.5;
		if (q > beam.x - 2.0 && q < beam.y + 6.0) e = 1.0;
		if (g.x < shed.x - 3.0 + (g.y - 224.0) * 0.12 || g.x > shed.y + 14.0 + (g.y - 224.0) * 0.12) e = 1.0;
		c.rgb = e > 0.9 && top ? (feet.y - p.y > 34.0 ? edge_top : edge) : to_rgb(mix(shade, lit, e));
	} else {
		float to = at_sun.x - feet.x;                        // 太阳在右边是正。就在头顶时两边都亮
		bool right = to > -14.0 && texture(TEXTURE, UV + vec2(px.x * flip, 0.0)).a < 0.5;
		bool left = to < 14.0 && texture(TEXTURE, UV - vec2(px.x * flip, 0.0)).a < 0.5;
		float up = feet.y - p.y;                             // 离脚底多高
		bool rim = top || ((right || left) && up > 8.0);
		bool under = !rim && up > 20.0 && texture(TEXTURE, UV - vec2(0.0, px.y * 2.0)).a < 0.5;
		// 从这一点朝太阳看过去，前几步就撞上东西的，晒不着
		vec2 toward = clamp((at_sun - p) * 0.05, vec2(-7.0, -5.0), vec2(7.0, 0.0));
		bool hid = blocked(things, p + toward + vec2(float(scroll), -2.0));
		float k = hid ? 1.0 : floor(dim * 5.0 + 0.5) / 5.0 * 0.45;
		c.rgb = to_rgb(mix(lit, shade, k));
		if (rim) c.rgb = hid ? edge_dull : top && up > 34.0 && (p.x - feet.x) * sign(to) > -10.0 ? edge_top : edge;
		else if (under && !hid) c.rgb = edge_under;
	}
	COLOR = c;
}
