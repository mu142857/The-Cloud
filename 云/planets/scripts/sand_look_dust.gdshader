shader_type canvas_item;
// 贴着地飘的热沙尘，被太阳从后面照透：离太阳越近越亮越浓。分 4 档浓淡，硬边。
#include "res://planets/scripts/sand_look.gdshaderinc"
uniform sampler2D dust : filter_nearest;      // R 大片，G 细丝，B 单颗的沙粒；横竖都能接上
uniform int scroll = 0;
uniform vec2 at_sun = vec2(0.0);
uniform vec2 spread = vec2(150.0, 1.0);
uniform vec2 band = vec2(168.0, 226.0);       // 从哪行到哪行
uniform vec2 wind = vec2(14.0, 23.0);         // 大片、细丝一秒飘几像素
uniform float thick = 1.0;
uniform bool grains = false;
uniform vec3 tint = vec3(0.9, 0.7, 0.5);       // 背着光的尘
uniform vec3 tint_lit = vec3(1.0, 0.9, 0.7);   // 被太阳照透的尘和沙粒
uniform float clock = 0.0;

void fragment() {
	ivec2 p = pixel(UV);
	float k = (float(p.y) - band.x) / (band.y - band.x);
	vec2 to = vec2(p) - at_sun;
	float sun = exp(-length(vec2(to.x, to.y * spread.y * 0.6)) / spread.x);
	vec4 c = vec4(0.0);
	if (k > 0.0 && k < 1.0) {
		int x = p.x + scroll;
		float a = texelFetch(dust, ivec2(wrap(x - int(floor(clock * wind.x)), 512), p.y % 128), 0).r;
		float b = texelFetch(dust, ivec2(wrap(x - int(floor(clock * wind.y)), 512), (p.y + 40) % 128), 0).g;
		float body = smoothstep(0.0, 0.35, k) * (1.0 - smoothstep(0.55, 1.0, k));
		float v = (a * 0.8 + b * 0.35 - 0.50) * 2.4 * body * thick * (0.45 + 0.9 * sun);
		c = vec4(mix(tint, tint_lit, floor(sun * 5.0 + 0.5) / 5.0), floor(clamp(v, 0.0, 1.0) * 4.0) * 0.12);
	}
	if (grains && p.y > 146) {
		for (int i = 0; i < 2; i++) {
			float s = i == 0 ? 1.0 : 1.7;
			int gx = p.x + scroll - int(floor(clock * wind.y * s));
			int gy = p.y + int(floor(3.0 * sin(clock * 0.9 * s + float(wrap(gx, 512) / 32) * 1.3))) + 57 * i;
			float g = texelFetch(dust, ivec2(wrap(gx, 512), wrap(gy, 128)), 0).b;
			if (g > 0.3) c = vec4(tint_lit, max(c.a, floor(g * (0.25 + 1.2 * sun) * 4.0) / 4.0));
		}
	}
	COLOR = c;
}
