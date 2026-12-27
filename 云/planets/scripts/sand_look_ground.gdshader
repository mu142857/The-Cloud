shader_type canvas_item;
// 地面：太阳正下方最亮。东西和章鱼的影子压扁了，往镜头这边、往离开太阳的那一侧斜着铺，跟着人和镜头走；越远越淡越虚，泥块和车辙把边错开。
#include "res://planets/scripts/sand_look.gdshaderinc"
uniform sampler2D art : filter_nearest;
uniform sampler2D art_left : filter_nearest;
uniform sampler2D art_near : filter_nearest;
uniform sampler2D art_shade : filter_nearest;
uniform sampler2D relief : filter_nearest;    // R 泥块高低，G 车辙，B 100 + 2 × 离路面几像素
uniform sampler2D cast_map : filter_nearest;  // 站着的东西的形状，抹掉了细节：R 大块，G 贴着脚用的，B 影子多长 × 4
uniform sampler2D octo : filter_nearest;
uniform vec4 octo_cell;                       // 现在是图里哪一格
uniform vec2 octo_feet;                       // 脚底在屏幕上哪儿
uniform float octo_up = 0.0;                  // 离地多高
uniform bool octo_left = false;
uniform int scroll = 0;
uniform vec2 at_sun = vec2(0.0);
uniform vec2 spread = vec2(210.0, 0.0);
uniform vec2 lean = vec2(1.3, 38.0);          // 影子每往下 1 最多往旁边斜多少、离太阳多远算斜了一半
uniform float squash = 2.1;                   // 影子压扁到几分之一

float dot2(ivec2 p) { return fract(sin(float(p.x) * 12.9898 + float(p.y) * 78.233) * 43758.5453); }
float wobble(vec2 p) {
	vec2 g = p / vec2(13.0, 3.4);
	ivec2 i = ivec2(floor(g));
	vec2 f = smoothstep(0.0, 1.0, fract(g));
	return mix(mix(dot2(i), dot2(i + ivec2(1, 0)), f.x), mix(dot2(i + ivec2(0, 1)), dot2(i + ivec2(1, 1)), f.x), f.y) - 0.5;
}
float octo_at(vec2 p) {
	vec2 o = floor(p - octo_feet) + vec2(octo_left ? 47.0 : 48.0, 60.0);
	if (octo_left) o.x = 95.0 - o.x;
	return o.x >= 0.0 && o.y >= 0.0 && o.x < octo_cell.z && o.y < octo_cell.w ? step(0.5, texelFetch(octo, ivec2(octo_cell.xy + o), 0).a) : 0.0;
}
float density(float v, float f, float edge) {
	float r = f * 0.30;
	return clamp((v - 0.42 + edge) / (0.10 + r * 1.5) + 0.5, 0.0, 1.0) * (1.0 - 0.62 * clamp((f - 0.25) / 0.75, 0.0, 1.0));
}

void fragment() {
	ivec2 p = pixel(UV);
	ivec2 q = p + ivec2(scroll, 0);
	vec4 c = texelFetch(art, q, 0);
	vec3 g = texelFetch(relief, q, 0).rgb;
	float d = (g.b * 255.0 - 100.0) * 0.5;
	float clod = g.r - 0.5;
	float rut = (g.g * 255.0 - 128.0) / 60.0;
	float e = clamp(d + clod * 10.0 * clamp(d / 8.0, 0.0, 1.0) + (rut > 0.0 ? rut * 5.0 : rut * 3.0), 0.0, 80.0);
	float rel = float(p.x) - at_sun.x;
	// 这一点的影子是哪一列的东西投下来的：x + 斜(x) × e = 这里，反过来解出 x
	float away = abs(rel);
	float b = lean.y + lean.x * e - away;
	float from = at_sun.x + sign(rel) * 0.5 * (-b + sqrt(b * b + 4.0 * away * lean.y));
	float road = float(p.y) - d;
	float a = 0.0;
	if (d > -2.0) {
		float noise = wobble(vec2(q));
		float close = clamp((e - 0.5) / 5.0, 0.0, 1.0);
		float foot = 0.10 * exp(-max(d - 1.0, 0.0) / 1.2);
		ivec2 k = ivec2(clamp(int(floor(from + 0.5)) + scroll, 0, textureSize(cast_map, 0).x - 1), max(int(floor(road - 3.0 - e * squash + 0.5)), 0));
		vec3 m = texelFetch(cast_map, k, 0).rgb;
		float f = clamp(e / max(m.b * 255.0 / 4.0, 8.0), 0.0, 1.0);
		a = density(mix(m.g, m.r, close) - foot, f, noise * (0.22 + f * 0.30) + clod * 0.55 * clamp(e / 14.0, 0.0, 1.0));
		// 章鱼：现取形状，抹一抹。跳起来影子就离开脚，往下、往旁边挪，变淡
		vec2 o = vec2(from, road - 3.0 - e * squash) ;
		float v = 0.0;
		for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) v += octo_at(o + vec2(float(i), float(j)) * (1.0 + 1.3 * close));
		f = clamp(e / 28.0, 0.0, 1.0);
		a = max(a, density(v / 25.0 - foot, f, noise * (0.22 + f * 0.30) + clod * 0.55 * clamp(e / 14.0, 0.0, 1.0)) * (1.0 - clamp(octo_up / 130.0, 0.0, 0.5)));
	}
	vec3 lit = lit_mix(rel < 0.0 ? texelFetch(art_left, q, 0).rgb : c.rgb, texelFetch(art_near, q, 0).rgb, nearness(vec2(rel, 0.0), spread));
	COLOR = vec4(lit_mix(lit, texelFetch(art_shade, q, 0).rgb, floor(a * 5.0 + 0.5) / 5.0), step(0.5, c.a));
}
