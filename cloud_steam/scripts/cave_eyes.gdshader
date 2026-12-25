shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// 黑道两头的明暗（lianggou.gd 的 _draw_eyes）。坐标就是沟坐标。a = 压暗几成，rgb = 添上去的光。
// 画的时候顶点颜色的红：1 = 洞外，0 = 洞里，两边顺着石头的轮廓分开，不是一条竖线。
// 西口：人往里走，身后的崖跟着暗下去；洞口的光贴着地往里照一百多像素，一档一档暗。
// 东口：眼睛习惯了黑，洞外先亮得发白，再收回正常；这时候洞里反过来变得很黑。
uniform float inside = 0.0;      // 西口那块崖淡掉几成
uniform float deep = 0.0;        // 从西口走进去几成
uniform float dazed = 0.0;       // 洞外亮得发白几成
uniform float shut = 0.0;        // 从外头看，洞里黑几成
uniform float day = 1.0;         // 傍晚外头没那么亮
varying vec2 at;

void vertex() { at = VERTEX; }

// 每三行一条，左右错开一点，不是一条直直的渐变
float wob(float y) { return fract(sin(floor(y / 3.0) * 12.9898) * 43758.5453) * 4.0 - 2.0; }
float steps(float v) { return floor(clamp(v, 0.0, 1.0) * 14.0 + 0.5) / 14.0; }

void fragment() {
	vec2 p = floor(at) + 0.5;
	float x = p.x + wob(p.y);
	bool outdoors = COLOR.r > 0.5;
	float dark = 0.0;
	vec3 light = vec3(0.0);
	if (p.x < 700.0) {
		if (outdoors) dark = steps(0.72 * deep);
		else {
			dark = steps(0.4 * inside * smoothstep(20.0, 150.0, x) * (1.0 - smoothstep(460.0, 640.0, x)));
			float fall = (1.0 - smoothstep(10.0, 150.0, x)) * smoothstep(-4.0, 16.0, x);
			float low = mix(0.12, 1.0, smoothstep(1730.0, 1880.0, p.y)) * (1.0 - smoothstep(1914.0, 1928.0, p.y));
			light = vec3(0.25, 0.145, 0.05) * steps(fall * low * inside) * mix(0.45, 1.0, day);
		}
	} else if (outdoors) {
		dark = steps(0.86 * dazed) * mix(0.4, 1.0, day);
		light = vec3(1.0, 0.965, 0.82) * dark;
	} else {
		float spill = smoothstep(850.0, 985.0, x) * smoothstep(1800.0, 1890.0, p.y) * (1.0 - smoothstep(1904.0, 1914.0, p.y));
		dark = steps(0.7 * shut * (1.0 - 0.6 * spill) * smoothstep(700.0, 860.0, x));      // 往洞里慢慢没有，不然退回洞里那一秒，x 700 上是一刀直的
		light = vec3(0.30, 0.31, 0.16) * steps(spill * dazed) * mix(0.4, 1.0, day);
	}
	COLOR = vec4(light, dark);
}
