shader_type canvas_item;
render_mode unshaded;
// 爬梯子时的大衣：远处的胳膊、身子、抬着的头、衣领、近处的胳膊，一次画完。零件在 art/hero/hero.png 第 1 行，胳膊照 hero_body.gd 的 arm() 现画。
uniform sampler2D sheet : filter_nearest;
uniform vec3 place;             // 同 hero_coat
uniform float sway = 0.0;
uniform int look_up = 0;        // 0 平视 1 抬一半 2 抬足
uniform float nod = 0.0;        // 头上下挪几格
uniform vec2 near_arm[13];
uniform vec2 far_arm[13];
uniform vec3 near_hand;         // 手在哪；抓着是 1
uniform vec3 far_hand;
const vec2 SIZE = vec2(80.0, 76.0);
const vec3 NEAR[4] = { vec3(0.1412, 0.2275, 0.2431), vec3(0.1882, 0.3137, 0.2902), vec3(0.2745, 0.4078, 0.3373), vec3(0.3686, 0.5176, 0.4078) };
const vec3 FAR[4] = { vec3(0.0784, 0.1098, 0.1647), vec3(0.1098, 0.1725, 0.2118), vec3(0.1412, 0.2275, 0.2431), vec3(0.1961, 0.3137, 0.2980) };
const vec3 IVORY[4] = { vec3(0.9412, 0.9059, 0.8431), vec3(0.8667, 0.8275, 0.7490), vec3(0.6902, 0.6431, 0.5961), vec3(0.5020, 0.4392, 0.4392) };
// 手：0 空，1～3 从亮到暗。握住横档的拳头；松开去够下一档的手
const int FIST[30] = { 0, 1, 1, 1, 1, 0,  1, 1, 1, 1, 1, 2,  1, 2, 1, 2, 1, 2,  1, 2, 1, 2, 2, 3,  0, 3, 2, 3, 3, 0 };
const int OPEN[30] = { 1, 0, 1, 0, 1, 0,  1, 0, 1, 1, 1, 2,  1, 1, 1, 1, 1, 2,  0, 1, 1, 1, 2, 3,  0, 0, 2, 2, 3, 0 };

vec4 part(float col, vec2 p) {
	if (p.x < 0.0 || p.y < 0.0 || p.x >= SIZE.x || p.y >= SIZE.y) return vec4(0.0);
	return texelFetch(sheet, ivec2(vec2(col, 1.0) * SIZE + p), 0);
}
vec4 glove(vec2 p, vec3 h, float dim) {
	vec2 q = p - floor(h.xy + 0.5) + vec2(3.0, 2.0);
	if (q.x < 0.0 || q.y < 0.0 || q.x > 5.0 || q.y > 4.0) return vec4(0.0);
	int i = int(q.y) * 6 + int(q.x);
	int v = h.z > 0.5 ? FIST[i] : OPEN[i];
	return v == 0 ? vec4(0.0) : vec4(IVORY[min(v - 1 + int(dim), 3)], 1.0);
}

void fragment() {
	vec2 p = floor(UV * vec2(184.0, 150.0)) - place.xy;
	if (place.z > 0.5) p.x = SIZE.x - 1.0 - p.x;
	vec4 c = vec4(0.0);
	for (int side = 0; side < 2; side++) {                          // 先远后近，身子和头夹在中间
		if (side == 1) {
			float t = clamp((p.y - 45.0) / 13.0, 0.0, 1.0);
			float d = sway * t * t;
			vec4 e = part(0.0, vec2(p.x - (d < 0.0 ? -floor(0.5 - d) : floor(d + 0.5)), p.y));
			if (e.a > 0.5) c = e;
			e = part(1.0 + float(look_up), vec2(p.x, p.y - nod));
			if (e.a > 0.5) c = e;
			e = part(4.0, p);
			if (e.a > 0.5) c = e;
		}
		float best = 99.0;
		float u = 0.0;
		vec2 w = vec2(0.0);
		for (int k = 0; k < 12; k++) {
			vec2 a = side == 0 ? far_arm[k] : near_arm[k];
			vec2 d = (side == 0 ? far_arm[k + 1] : near_arm[k + 1]) - a;
			float t = clamp(dot(p - a, d) / max(dot(d, d), 0.0001), 0.0, 1.0);
			float m = length(p - a - d * t);
			if (m < best) { best = m; u = (float(k) + t) / 12.0; w = p - a - d * t; }
		}
		float r = 2.9 - u * 0.55;
		if (best <= r) {
			float v = (w.x * -0.55 + w.y * -0.8) / r;
			int lv = int(clamp(floor(v * 1.7 + 1.9), 0.0, 3.0));
			c = vec4(side == 0 ? FAR[lv] : NEAR[lv], 1.0);
			if (u >= 0.9) c.rgb = v > 0.0 ? vec3(0.5490, 0.2510, 0.2510) : vec3(0.3686, 0.1412, 0.2039);      // 袖口
		}
		vec4 g = glove(p, side == 0 ? far_hand : near_hand, side == 0 ? 1.0 : 0.0);
		if (g.a > 0.5) c = g;
	}
	COLOR = c.a > 0.5 ? vec4(c.rgb, 1.0) : vec4(0.0);
}
