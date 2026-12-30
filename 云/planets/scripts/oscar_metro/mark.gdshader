shader_type canvas_item;
// 单独一张图横着糊开：金楼、天平、站牌上的字。和站台同一套：平均完，从糊进来的那几格里挑颜色最近的一格；盖住多少算有，按行定门槛。
// 所以是一条条硬边横条，颜色都是图里原有的，没有半透明。算法和 planets/tools/oscar_metro_fast.py 的 nearest() 一样。
render_mode unshaded;
#include "res://planets/scripts/oscar_metro/smear.gdshaderinc"
uniform sampler2D art : filter_nearest;
uniform float reach = 0.0;
uniform int salt = 0;
uniform int top = 0;                           // 图的第 0 行在屏幕第几行
uniform float grain = 0.0;                     // 一条条深浅差多少。金楼的窗和柱子上下对得很齐，不加这个会成竖纹
varying vec2 at;

void vertex() {
	at = VERTEX;
}

vec4 one(int x, int y) {
	ivec2 size = textureSize(art, 0);
	if (x < 0 || y < 0 || x >= size.x || y >= size.y) {
		return vec4(0.0);
	}
	vec4 c = texelFetch(art, ivec2(x, y), 0);
	return c.a > 0.5 ? vec4(c.rgb, 1.0) : vec4(0.0);
}

void fragment() {
	int x = int(floor(at.x + 0.001));
	int row = int(floor(at.y + 0.001));
	int y = row - top;
	vec4 o = one(x, y);
	if (reach > 1.0) {
		int n = int(ceil(reach));
		int k = int(floor(reach * 0.5));
		vec4 sum = vec4(0.0);
		for (int j = 0; j < 100 && j < n; j++) {
			sum += one(x - k + j, y) * (j == n - 1 ? reach - float(n - 1) : 1.0);
		}
		float bar = gate(reach, float(x), row, salt);
		o = vec4(0.0, 0.0, 0.0, sum.a > bar * reach ? 1.0 : 0.0);
		if (o.a > 0.5) {
			vec3 mean = sum.rgb / max(sum.a, 0.0001) + (bar - 0.5) * grain / 255.0;
			float best = 99.0;
			for (int j = 0; j < 100 && j < n; j++) {
				vec4 q = one(x - k + j, y);
				float d = dot(q.rgb - mean, q.rgb - mean) + (1.0 - q.a) * 8.0;
				if (d < best) {
					best = d;
					o.rgb = q.rgb;
				}
			}
		}
	}
	COLOR = o;
}
