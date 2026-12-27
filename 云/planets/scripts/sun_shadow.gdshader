shader_type canvas_item;
render_mode unshaded;
// 长影子：身子的形状压扁了，往镜头这边、往离开太阳的那一侧斜着铺。每人一个四边形，画法见 sun.gd 的 _shadows()。
// UV = 离脚往右、往下几像素；COLOR = 这一格在图里的左、上，浓淡（负的 = 图翻过来），离地多高
#include "res://planets/scripts/sun.gdshaderinc"
uniform vec4 cell;
uniform vec2 lean = vec2(1.3, 38.0);          // 每往下 1 最多往旁边斜多少、离太阳多远算斜了一半
uniform float squash = 2.1;
uniform float blur = 1.3;                    // 边抹多开。瘦的人小一点，不然抹没了
uniform vec4 ink_thin; uniform vec4 ink;      // 淡处、浓处的颜色；a = 最浓盖住几成
uniform vec4 stone_thin; uniform vec4 stone;  // 石头地上的，少一点红
varying vec2 at;
varying flat vec4 who;
varying flat float rocky;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - home;
	who = COLOR;
	rocky = floor(who.w / 256.0) / 4.0;          // sun.gd 把「石头几成」捎在高度里
	who.w -= rocky * 1024.0;
}

float dot2(ivec2 p) { return fract(sin(float(p.x) * 12.9898 + float(p.y) * 78.233) * 43758.5453); }
float wobble(vec2 p) {
	vec2 g = p / vec2(13.0, 3.4);
	ivec2 i = ivec2(floor(g));
	vec2 f = smoothstep(0.0, 1.0, fract(g));
	return mix(mix(dot2(i), dot2(i + ivec2(1, 0)), f.x), mix(dot2(i + ivec2(0, 1)), dot2(i + ivec2(1, 1)), f.x), f.y) - 0.5;
}
void fragment() {
	vec2 p = floor(at);
	float e = max(floor(UV.y + 0.01), 0.0);
	float rel = p.x - floor(sun.x + 0.5);
	// 这一点的影子是哪一列投下来的：x + 斜(x) × e = 这里，反过来解出 x
	float away = abs(rel);
	float b = lean.y + lean.x * e - away;
	float from = sign(rel) * 0.5 * (-b + sqrt(b * b + 4.0 * away * lean.y)) - rel + floor(UV.x);
	vec2 o = vec2(cell.z + (who.z < 0.0 ? -from : from), cell.w - 3.0 + who.w - e * squash);
	float close = clamp((e - 0.5) / 5.0, 0.0, 1.0);
	float v = 0.0;
	for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) {
		vec2 q = floor(o + 0.5 + vec2(float(i), float(j)) * (1.0 + blur * close));
		if (q.x >= 0.0 && q.y >= 0.0 && q.x < cell.x && q.y < cell.y) v += step(0.5, texelFetch(TEXTURE, ivec2(who.xy + q), 0).a);
	}
	float f = clamp(e * squash / (cell.w - 3.0), 0.0, 1.0);
	float noise = wobble(p) * (0.22 + f * 0.30) * min(blur, 1.0);
	float a = clamp((v / 25.0 - 0.10 * exp(-e / 1.2) - (blur > 1.0 ? 0.42 : 0.30) + noise) / (0.10 + f * 0.45) + 0.5, 0.0, 1.0) * (1.0 - 0.62 * clamp((f - 0.25) / 0.75, 0.0, 1.0));
	a *= abs(who.z) * (1.0 - clamp(who.w / 130.0, 0.0, 0.5)) * flat_at(p) * cover(p);
	a = floor(a * 6.0 + 0.5) / 6.0;
	COLOR = vec4(mix(mix(ink_thin.rgb, stone_thin.rgb, rocky), mix(ink.rgb, stone.rgb, rocky), a * a), pow(a, 0.7) * ink.a);          // 淡的地方是暖的褐色，不发灰
}
