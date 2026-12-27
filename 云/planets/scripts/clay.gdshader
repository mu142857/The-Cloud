shader_type canvas_item;
render_mode unshaded;
// 转盘上的湿泥：一层一层的圆，手指印是一圈螺旋，转着转着往上走。rows[j] = 从底往上第 j 层（正中偏多少, 半径）。
// 节点原点 = 泥的正中、盘面上头那一格。照 ../云/tools/sand_town/小游戏/拉坯_画.py 的 画泥()。
const vec3 INK[7] = vec3[7](vec3(38.0, 18.0, 20.0), vec3(62.0, 31.0, 29.0), vec3(90.0, 49.0, 40.0), vec3(120.0, 68.0, 53.0), vec3(152.0, 92.0, 69.0), vec3(190.0, 127.0, 92.0), vec3(232.0, 180.0, 134.0));
const vec3 SPOT[5] = vec3[5](vec3(0.18, 0.5, 2.0), vec3(0.4, 2.6, 3.0), vec3(0.62, 4.4, 2.0), vec3(0.8, 1.2, 2.0), vec3(0.3, 5.3, 2.0));      // 糊在上头的泥点：[多高, 在哪一面, 多宽]
uniform vec2 rows[44];
uniform int tall = 0;
uniform float turn = 0.0;
uniform float mouth = 0.0;                    // 口开了几成
uniform float hand = -1.0;                    // 手扶在第几层，那儿的指印深；-1 = 没扶着，都一样
uniform float deep = 1.0;                     // 指印多深
uniform vec3 tone = vec3(1.0);                // 屋里这会儿的颜色
varying vec2 at;

void vertex() { at = VERTEX; }

float edge(float x) { return floor(x + 0.5); }
float sq(float x) { return x * x; }                                                                 // 负数不能喂给 pow

void fragment() {
	vec2 p = floor(at);
	int j = -1 - int(p.y);
	vec3 c = vec3(0.0);
	float shown = 0.0;
	if (j >= 0 && j < tall) {
		vec2 q = rows[j];
		float l = edge(q.x - q.y);
		float r = edge(q.x + q.y);
		if (p.x >= l && p.x < r) {
			float h = float(tall);
			float y = float(j);
			float u = clamp((p.x + 0.5 - q.x) / q.y, -1.0, 1.0);
			float th = asin(u);
			float lean = (rows[min(tall - 1, j + 1)].y - rows[max(0, j - 1)].y) / 2.0;                 // 往外撇的地方朝下，暗；往里收的朝上，亮
			float v = 0.40 + 0.27 * u - 0.16 * lean + 0.08 * cos(th);
			float ring = sin(TAU * (y / 4.6 + th / TAU - turn));
			float fresh = hand < 0.0 ? 1.0 : 0.45 + 0.75 * exp(-(y - hand) * (y - hand) / 49.0);
			v += 0.10 * ring * fresh * deep * (1.0 - 0.5 * abs(u));
			for (int i = 0; i < 5; i++) {
				float b = mod(SPOT[i].y + turn * TAU, TAU) - PI;
				if (abs(b) < 1.45 && abs(y - SPOT[i].x * h) < 1.0 && abs(u - sin(b)) * q.y < SPOT[i].z * cos(b)) v += 0.13;
			}
			if (p.x >= r - 1.0 && j > 1) v = y > h * 0.35 ? 0.93 : 0.8;                                // 光从右边来
			else if (p.x >= r - 2.0 && y > h * 0.5) v += 0.16;
			if (p.x == l) v -= 0.12;
			if (j < 2) v -= 0.16;
			if (abs(u - 0.42) < 0.07 && ring > 0.2) v += 0.17;
			c = INK[int(clamp(v * 7.0, 0.0, 6.0))];
			shown = 1.0;
		}
	}
	float k = p.y + 1.0 + float(tall);                                                                 // 口：一圈沿，里头黑
	if (mouth > 0.3 && k >= -3.0 && k < 3.0) {
		vec2 q = rows[tall - 1];
		float x = p.x + 0.5 - q.x;
		float ry = 1.6 + 0.5 * mouth;
		if (sq(x / q.y) + sq((k + 0.5) / ry) < 1.0) {
			bool hole = sq(x / (q.y - 1.7)) + sq((k + 0.2) / (ry - 0.75)) < 1.0;
			c = hole ? (k < 1.0 ? INK[0] : INK[1]) : p.x > q.x + q.y * 0.25 ? INK[6] : k < 0.0 || p.x > q.x - q.y * 0.5 ? INK[5] : INK[4];
			shown = 1.0;
		}
	}
	COLOR = vec4(c / 255.0 * tone, shown);
}
