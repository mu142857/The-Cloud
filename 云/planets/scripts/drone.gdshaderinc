// 飞碟的灯照在哪。drone_beam.gdshader（叠亮）和 drone_air.gdshader（光里的颜色不抽走）共用。算法和 tools/drone_look.py 的 beam_mask 一样。
uniform vec2 lens;            // 灯口，世界坐标，跟着机身
uniform float aim;            // 灯照在地上哪儿的 x。机身停住的时候和灯口不在一条竖线上，光柱是斜的
uniform float ground_y;       // aim 那里的地
uniform float half_top = 14.0;
uniform float half_low = 60.0;
uniform vec2 core = vec2(0.55, 0.08);     // 从正中起几成宽是实的：灯口、地上。越往下越散
uniform float grit = 0.75;    // 边上化成一粒粒的，多碎
uniform float faint = 0.45;   // 到地上还剩几成亮
uniform float murk_k = 0.55;  // 光里的灰翻得多明显
uniform float plank = 13.0;   // 板缝隔多宽
uniform float slit = 0.6;
uniform float pool_deep = 15.0;
uniform float power = 1.0;    // 灯开了几成
uniform float clock;
uniform float land[121];      // aim 左右各 120 像素，每 2 像素一个：地在哪一行
uniform float roof[121];      // 头上有没有板：板面在哪一行，0 = 没有

int slot(float x) { return clamp(int((x - aim + 120.0) / 2.0), 0, 120); }
float speck(vec2 i) { return fract(sin(i.x * 12.9898 + i.y * 78.233) * 43758.5453); }
float murk(vec2 p) {
	vec2 i = floor(p);
	vec2 u = fract(p);
	u = u * u * (3.0 - 2.0 * u);
	return mix(mix(speck(i), speck(i + vec2(1.0, 0.0)), u.x), mix(speck(i + vec2(0.0, 1.0)), speck(i + vec2(1.0, 1.0)), u.x), u.y);
}
float steps_of(float v, float n) { return floor(clamp(v, 0.0, 1.0) * n + 0.5) / n; }

// x：光柱里几成亮；y：照在地上、棚顶上的那一摊几成亮；z：这一点是不是一粒亮灰
vec3 beam(vec2 p) {
	if (abs(p.x - aim) > 120.0) return vec3(0.0);
	int i = slot(p.x);
	float f = land[i];
	float r = roof[i];
	float tall = max(ground_y - lens.y, 1.0);
	float raw = (p.y - lens.y) / tall;
	float drop = clamp(raw, 0.0, 2.0);
	float low = min(drop, 1.0);
	float wide = max(half_top + (half_low - half_top) * drop, 1.0);
	float dx = p.x - mix(lens.x, aim, clamp(raw, 0.0, 1.2));
	float u = abs(dx) / wide;
	float n = murk(vec2(dx / 15.0 + clock * 0.25, (p.y - lens.y) / 9.0 - clock * 0.9)) * 0.65 + murk(vec2(dx / 6.0 - clock * 0.4, (p.y - lens.y) / 5.0 - clock * 1.5)) * 0.35;
	float grain = speck(mod(floor(vec2(p.x, p.y + floor(clock * 9.0))), 289.0));
	float cone = 0.0;
	float open = 0.0;                                         // 边上的东西挡掉几成：顶和墙的边外头虚着暗下去，不是一刀切
	if (p.y > lens.y && p.y <= f + 2.0) {
		for (int k = -3; k <= 3; k++) {
			int j = slot(p.x + float(k) * 4.0);
			open += p.y > (roof[j] > 0.0 ? roof[j] : land[j]) + 8.0 ? 0.0 : 1.0 / 7.0;
		}
		open = clamp(open + (grain - 0.5) * 2.0 * open * (1.0 - open), 0.0, 1.0);
	}
	if (p.y > lens.y && p.y <= (r > 0.0 ? r : f) + 2.0) {
		float e = 1.0 - smoothstep(mix(core.x, core.y, low), 1.0, u + (n - 0.5) * 0.3);
		e = clamp(e + (grain - 0.5) * grit * 4.0 * e * (1.0 - e) * (0.35 + 0.65 * low), 0.0, 1.0);
		cone = e * (1.0 + (faint - 1.0) * pow(low, 0.7)) * (1.0 - murk_k / 2.0 + murk_k * n) * open * (1.0 - 0.5 * smoothstep(-32.0, -18.0, p.y - (r > 0.0 ? r : f)));          // 脚边减半：她变的东西颜色不能糊掉
	} else if (r > 0.0 && p.y > r + 7.0 && p.y <= f + 2.0 && u < 0.92) {
		float k = (r - lens.y) / tall;
		if (mod(mix(lens.x, aim, k) + dx / wide * (half_top + (half_low - half_top) * k), plank) < 1.6) cone = slit * (1.0 - u * 0.6);       // 这一点的光是从板上哪儿漏下来的
	}
	float pool = 0.0;
	float q = abs(p.x - aim) / max(half_low, 1.0);
	float v = (p.y - f - 1.0) / max(pool_deep * sqrt(max(1.0 - q * q, 0.0)), 0.01);
	if (q < 1.0 && v > 0.0 && v < 1.0) {
		float clear = 0.0;                                    // 顶的边上虚着暗下去，不是一刀切
		for (int k = -2; k <= 2; k++) clear += roof[slot(p.x + float(k) * 6.0)] > 0.0 ? 0.0 : 0.2;
		pool = (1.0 - v * 0.75) * (1.0 - smoothstep(0.4, 1.0, q)) * clear;
	}
	if (r > 0.0 && p.y > r - 1.0 && p.y < r + 4.0 && u < 1.0) pool = (1.0 - smoothstep(0.4, 1.0, u)) * (1.0 - (p.y - r) * 0.2);
	return vec3(steps_of(cone, 14.0), steps_of(pool, 7.0), grain > 0.985 && cone > 0.08 ? 1.0 : 0.0);
}
