shader_type canvas_item;
// 站台、隧道、洞口：在同一个平面上，一张铺满屏幕的方块一起画，这样横着糊开时接头处不漏。
// 站台：平均完，从糊进来的那几格里挑颜色最近的一格。隧道：先平均好的 tunnel_soft 每 16 列取一次，再查 tunnel_snap 归到原来的颜色。都不会冒出图里没有的灰。
// 隧道灯另算：灯亮，在眼睛里留得久，glow 比 reach 长得多，最快时正好三盏一轮，连成一条不闪的亮线。算法和 tools/oscar_metro_fast.py 的 near_plane() 一样。
render_mode unshaded;
#include "res://planets/scripts/oscar_metro/smear.gdshaderinc"
uniform sampler2D stop : filter_nearest;
uniform sampler2D tunnel : filter_nearest;
uniform sampler2D tunnel_soft : filter_nearest;
uniform sampler2D tunnel_snap : filter_nearest;
uniform sampler2D mouth : filter_nearest;
uniform float stop_x = 9999.0;                 // 站台左沿在屏幕哪一列
uniform vec2 bore = vec2(99999.0);             // 隧道从哪一列到哪一列，不算两头 72 宽的洞口
uniform float reach = 0.0;
uniform float glow = 0.0;
uniform float origin = 0.0;
varying vec2 at;

void vertex() {
	at = VERTEX;
}

// 灯罩里亮着的格子；中间那盏旧灯只算六成
float bulb(int x, int y, vec3 c) {
	if (y <= 90 || y >= 103 || abs((x + 35) % 160 - 80) >= 7 || dot(c, vec3(0.3, 0.59, 0.11)) * 255.0 <= 110.0) {
		return 0.0;
	}
	return abs(x - 205) < 9 ? 0.62 : 1.0;
}

// 平面上的一格。a：颜色和有没有；lamp：是不是灯
vec4 plane(float x, int y, out float lamp) {
	lamp = 0.0;
	vec4 c = vec4(0.0);
	if (x >= bore.x && x < bore.y) {
		int q = int(x - bore.x) % 480;
		c = texelFetch(tunnel, ivec2(q, y), 0);
		lamp = bulb(q, y, c.rgb);
	} else if (x >= bore.x - 72.0 && x < bore.x) {
		c = texelFetch(mouth, ivec2(int(x - bore.x) + 72, y), 0);
	} else if (x >= bore.y && x < bore.y + 72.0) {
		c = texelFetch(mouth, ivec2(71 - int(x - bore.y), y), 0);
	} else if (x >= stop_x && x < stop_x + 960.0) {
		c = texelFetch(stop, ivec2(int(x - stop_x), y), 0);
	}
	return c.a > 0.5 ? vec4(c.rgb, 1.0) : vec4(0.0);
}

void fragment() {
	float x = floor(at.x + 0.001);
	int y = int(floor(at.y + 0.001));
	float lamp;
	vec4 mid = plane(x, y, lamp);
	bool deep = x >= bore.x - 72.0 && x < bore.y + 72.0;
	float L = deep ? glow : reach;
	vec4 o = mid;
	if (L > 1.0) {
		int n = int(ceil(L));
		int k = int(floor(L * 0.5));
		vec4 sum = vec4(0.0);
		float shine = 0.0;
		float one;
		int i = 0;
		if (deep) {
			for (int j = 0; j < 30 && i + 16 < n; j++) {
				float q = x + float(i - k);
				if (q >= bore.x && q + 16.0 <= bore.y) {
					int c = int(q - bore.x) % 480;
					sum += vec4(texelFetch(tunnel_soft, ivec2(c, y), 0).rgb, 1.0) * 16.0;
					shine += texelFetch(tunnel_soft, ivec2(c, y + 270), 0).r * 16.0;
				} else {                                      // 洞口附近，四格取一次就够
					for (int m = 0; m < 4; m++) {
						sum += plane(q + float(m) * 4.0 + 1.0, y, one) * 4.0;
						shine += one * 4.0;
					}
				}
				i += 16;
			}
		}
		for (int j = 0; j < 100 && i < n; j++) {
			float part = i == n - 1 ? L - float(n - 1) : 1.0;
			sum += plane(x + float(i - k), y, one) * part;
			shine += one * part;
			i++;
		}
		float bar = gate(deep ? glow : reach, origin + x, y, 6);
		o.a = sum.a > bar * L ? 1.0 : 0.0;
		vec3 mean = sum.rgb / max(sum.a, 0.0001);
		if (o.a < 0.5) {
			o.rgb = vec3(0.0);
		} else if (deep) {
			vec3 g = mean + (glow > 60.0 ? (bar - 0.5) * 26.0 / 255.0 : 0.0);
			ivec3 c = ivec3(clamp(floor(g * 255.0 / 16.0), vec3(0.0), vec3(15.0)));
			vec3 far = abs(mean - mid.rgb) * mid.a + (1.0 - mid.a);
			bool same = max(far.r, max(far.g, far.b)) < 1.5 / 255.0;
			if (!same) {
				o.rgb = texelFetch(tunnel_snap, ivec2(c.b * 16 + c.r, c.g), 0).rgb;
				float line = shine / L;
				if (line > 0.0) {
					line = line * min(9.5, 1.0 + max(0.0, glow - 14.0) * 0.055) + (bar - 0.5) * 0.25;
					if (line > 0.72) {
						o.rgb = vec3(255.0, 226.0, 164.0) / 255.0;
					} else if (line > 0.52) {
						o.rgb = vec3(242.0, 190.0, 112.0) / 255.0;
					} else if (line > 0.34) {
						o.rgb = vec3(206.0, 138.0, 70.0) / 255.0;
					} else if (line > 0.16) {
						o.rgb = vec3(150.0, 92.0, 48.0) / 255.0;
					}
				}
			}
		} else {
			float best = 9.0;
			for (int j = 0; j < 100 && j < n; j++) {
				vec4 q = plane(x + float(j - k), y, one);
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
