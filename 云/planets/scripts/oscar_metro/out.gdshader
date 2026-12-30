shader_type canvas_item;
// 窗外的楼、路边的墙、对面的轨道。图里只有「第几档」（红）和「第几扇窗」（绿），颜色按高度从两站的颜色表里取，按 mixing 往终点那张挪。
// 颜色表左半边（layer 0..5）给鸽子笼那套图，右半边（6..11）给商业城那套图。蓝通道：这扇窗亮得暗一点。
// 亮窗：窗号小于 lit 的才亮，所以天色变的时候窗是一扇扇亮起来、灭下去的。
// reach：这一层拖影多少格。横着取平均，再归到这一行原有的 16 个颜色里。算法和 planets/tools/oscar_metro_fast.py 的 indexed() 一样。
render_mode unshaded;
#include "res://planets/scripts/oscar_metro/smear.gdshaderinc"
uniform sampler2D lut_a : filter_nearest;
uniform sampler2D lut_b : filter_nearest;
uniform sampler2D eight : filter_nearest;      // 每 8 列先平均好的那张，只有 steps 的层有
uniform int layer = 0;
uniform float mixing = 0.0;
uniform float lit = 0.0;
uniform float reach = 0.0;
uniform float origin = 0.0;                    // 屏幕最左一列是这层里的第几列
uniform float grain = 14.0;                    // 糊开以后一条条深浅差多少
uniform int salt = 0;
uniform bool steps = false;                    // 档位是一级级亮上去的，直接平均档位
uniform vec4 hide = vec4(0.0);                 // 屏幕上这两段不画：站台里头没有路边的墙
varying vec2 at;

void vertex() {
	at = VERTEX;
}

vec3 ink(int level, int y) {
	ivec2 p = ivec2(layer * 16 + level, y);
	return mix(texelFetch(lut_a, p, 0).rgb, texelFetch(lut_b, p, 0).rgb, mixing);
}

int wrap(int a, int b) {
	return ((a % b) + b) % b;
}

bool gone(float x) {
	return (x >= hide.x && x < hide.y) || (x >= hide.z && x < hide.w);
}

void fragment() {
	ivec2 p = ivec2(floor(UV / TEXTURE_PIXEL_SIZE));
	int w = textureSize(TEXTURE, 0).x;
	float sx = floor(at.x + 0.001);
	vec4 t = texelFetch(TEXTURE, ivec2(p.x % w, p.y), 0);
	bool here = t.a > 0.5 && !gone(sx);
	vec3 c = vec3(0.0);
	if (reach <= 1.0) {
		if (here) {
			int level = int(floor(t.r * 255.0 / 16.0));
			if (t.g > 0.002 && t.g <= lit) {
				level = t.b > 0.5 ? 0 : 15;
			}
			c = ink(level, p.y);
		}
	} else {
		int n = int(ceil(reach));
		int k = int(floor(reach * 0.5));
		int i = 0;
		vec3 sum = vec3(0.0);
		vec3 hot = vec3(0.0);
		float on = 0.0;
		float win = 0.0;
		float rise = 0.0;
		float rod = 0.0;                                      // 杆子占几格：不算进来，也不占分母
		if (steps) {
			for (int j = 0; j < 14 && i + 8 < n; j++) {
				if (!gone(sx + float(i - k) + 3.5)) {
					vec4 e = texelFetch(eight, ivec2((p.x - k + i + w) % w, p.y), 0);
					rod += (1.0 - e.a) * 255.0 / 128.0 * 8.0;
					rise += e.r * 120.0;                      // 255 / 17 × 8 列
					win += e.g * 8.0;
					on += (e.b - e.g) * 8.0;
				}
				i += 8;
			}
		}
		// 楼糊得长时隔几列取一次，最多 32 次，手机也跑得动
		int hop = steps ? 1 : int(ceil(reach / 32.0));
		float count = reach;
		if (hop > 1) {
			count = floor(reach / float(hop));
			n = int(count) * hop;
			k += wrap(int(origin + sx) - k, hop);      // 按图层自己的格子对齐，不然横条里会冒出一排竖梳齿
		}
		for (int j = 0; j < 32 && i < n; j++) {
			float part = hop == 1 && i == n - 1 ? reach - float(n - 1) : 1.0;
			vec4 q = texelFetch(TEXTURE, ivec2((p.x - k + i + w) % w, p.y), 0);
			if (q.a > 0.5 && !gone(sx + float(i - k))) {
				int level = int(floor(q.r * 255.0 / 16.0));
				if (steps && q.b > 0.03) {
					rod += part;
				} else if (q.g > 0.002 && q.g <= lit) {
					win += part;
					if (!steps) {
						hot += ink(q.b > 0.5 ? 0 : 15, p.y) * part;
					}
				} else {
					on += part;
					if (steps) {
						rise += float(level) * part;
					} else {
						sum += ink(level, p.y) * part;
					}
				}
			}
			i += hop;
		}
		float bar = gate(reach, origin + sx, p.y, salt);
		float least = steps && bar < 0.5 ? 0.5 - (0.5 - bar) * 0.348 : bar;      // 糊到只剩三成就没了。按比例挤上去，不一刀切，不然好多行在同一列一起断，成一条竖边
		here = on + win > least * (count - rod) && on + win > 0.001;
		if (here) {
			bool shine = win > least * (on + win);
			if (steps) {
				c = ink(shine ? 15 : int(clamp(floor(rise / max(on, 0.0001) + (bar - 0.5) * grain + 0.5), 1.0, 14.0)), p.y);
			} else {
				vec3 mean = (shine ? hot / max(win, 0.0001) : sum / max(on, 0.0001)) + (bar - 0.5) * grain / 255.0;
				float best = 9.0;
				for (int v = 0; v < 16; v++) {
					vec3 q = ink(v, p.y);
					float d = dot(q - mean, q - mean);
					if (d < best) {
						best = d;
						c = q;
					}
				}
			}
		}
		// 铁栅、电杆：不糊，越快越细，从两边往中间收到没有，不会断成一摞悬空的短横
		if (steps && t.a > 0.5 && !gone(sx) && int(floor(t.b * 255.0 / 16.0)) > int(floor(reach * 0.29))) {
			here = true;
			c = ink(int(floor(t.r * 255.0 / 16.0)), p.y);
		}
	}
	COLOR = vec4(c, here ? 1.0 : 0.0);
}
