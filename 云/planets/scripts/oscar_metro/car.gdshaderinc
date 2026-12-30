// 车厢里一格的颜色。图是数据，不是颜色：材料、第几档、朝哪边，由 tools/oscar_car/bake.py 装箱，灯在这里现打，最后查色阶取整，所以全是硬边。
// 和 tools/oscar_car/shot.py 的 warm()、outer()，kit.py 的 arr() 是同一套算法，tools/oscar_car/check.py 拿两边的图逐格比。改一处要改两处。
uniform sampler2D ramps : filter_nearest;
uniform vec3 lamps[8];            // 车外的灯，前四盏跟着走，后四盏是快起来以后停在窗前的：x 世界位置，y 多亮，z 染成 ramps 的第几行
uniform float power = 1.0;        // 棚顶灯的电压，过道岔时往下掉
uniform float gain = 1.0;         // 车外的光收多少，近景收得少
uniform bool ground = false;      // 有没有地板：窗影一格格落在地上
const int LAMP = 14;
const int TUNNEL = 17;
const vec2 HOLES[7] = { vec2(43.0, 125.0), vec2(211.0, 315.0), vec2(339.0, 441.0), vec2(465.0, 513.0), vec2(595.0, 679.0), vec2(148.0, 188.0), vec2(532.0, 572.0) };

vec3 to_lab(vec3 c) {
	c = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
	vec3 m = vec3(dot(c, vec3(0.4122214708, 0.5363325363, 0.0514459929)), dot(c, vec3(0.2119034982, 0.6806995451, 0.1073969566)), dot(c, vec3(0.0883024619, 0.2817188376, 0.6299787005)));
	m = pow(m, vec3(1.0 / 3.0));
	return vec3(dot(m, vec3(0.2104542553, 0.7936177850, -0.0040720468)), dot(m, vec3(1.9779984951, -2.4285922050, 0.4505937099)), dot(m, vec3(0.0259040371, 0.7827717662, -0.8086757660)));
}

vec3 to_rgb(vec3 o) {
	vec3 m = vec3(o.x + 0.3963377774 * o.y + 0.2158037573 * o.z, o.x - 0.1055613458 * o.y - 0.0638541728 * o.z, o.x - 0.0894841775 * o.y - 1.2914855480 * o.z);
	m = m * m * m;
	vec3 c = clamp(vec3(dot(m, vec3(4.0767416621, -3.3077115913, 0.2309699292)), dot(m, vec3(-1.2684380046, 2.6097574011, -0.3413193965)), dot(m, vec3(-0.0041960863, -0.7034186147, 1.7076147010))), 0.0, 1.0);
	return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}

// 这一列前面是不是窗
float open_at(float x) {
	for (int i = 0; i < 7; i++) {
		if (x >= HOLES[i].x && x < HOLES[i].y) {
			return 1.0;
		}
	}
	return 0.0;
}

// a、b：上半、下半那一格；at：世界里哪一格。mirrored：映在玻璃里的，只要棚顶的灯，兜帽里那团黑补成布
vec3 car_color(vec4 a, vec4 b, vec2 at, bool mirrored) {
	int kind = int(a.r * 17.0 + 0.5);
	float level = a.g * 255.0 / 14.0 - 6.0 + (a.b * 255.0 / 19.0 - 4.0) * pow(power, 0.75);
	float low = texelFetch(ramps, ivec2(12, kind), 0).r * 5.1;
	if (low > 0.01 && level < low + 1.3) {                            // 背光的地方慢慢收，不掉到近黑
		level = max(low + 1.3 - (low + 1.3 - level) * 0.42, low - 0.25);
	}
	if (kind == LAMP) {
		level -= (1.0 - power) * 7.0;
	}
	float cold = 0.0;
	int tint = TUNNEL;
	if (mirrored) {
		if (b.a < 0.5) {
			level = 5.0 - fract(at.x / 7.0);
		}
	} else {
		vec2 n = b.rg * 2.0 - 1.0;
		bool flat_floor = ground && at.y >= 231.0;
		float best = 0.0;
		for (int i = 0; i < 8; i++) {
			if (lamps[i].y <= 0.0) {
				continue;
			}
			float dx = lamps[i].x - at.x - 0.5;
			float e = clamp(1.0 - abs(dx) / 118.0, 0.0, 1.0) * lamps[i].y * gain;
			float f;
			if (flat_floor) {
				float slant = 0.22 + (at.y - 228.0) * 0.011;
				f = open_at(floor((at.x + slant * lamps[i].x) / (1.0 + slant))) * clamp(1.15 - (at.y - 228.0) / 60.0, 0.0, 1.0);
			} else {
				f = clamp(n.x * sign(dx) * clamp(abs(dx) / 30.0, 0.0, 1.0) - min(n.y, 0.0) * 0.8, 0.0, 1.0) + (int(lamps[i].z + 0.5) == TUNNEL ? 0.10 : 0.0);
			}
			if (e * f > best) {
				best = e * f;
				tint = int(lamps[i].z + 0.5);
			}
		}
		best = b.a > 0.9 ? floor(min(best, 1.3) * 5.0 + 0.5) / 5.0 : 0.0;
		level += best * 2.5;
		cold = min(best * 0.62, 0.72);
	}
	int step_ = int(clamp(floor(level + 0.5), 0.0, 11.0));
	vec3 c = to_lab(texelFetch(ramps, ivec2(step_, kind), 0).rgb);
	c = mix(c, to_lab(texelFetch(ramps, ivec2(step_, tint), 0).rgb), floor(cold * 6.0 + 0.5) / 6.0);
	c = mix(c, to_lab(texelFetch(ramps, ivec2(step_, LAMP), 0).rgb), min(floor(b.b * power * 6.0 + 0.5) / 6.0, 0.85));
	return to_rgb(c);
}
