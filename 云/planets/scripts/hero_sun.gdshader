shader_type canvas_item;
render_mode unshaded;
// 主角（大衣章鱼）身上的光。从 sun_body.gdshader 分出来的，暗处、光柱、屋里的灯都照它；不一样的地方：
//   亮边只在真的朝着太阳的那一面（看周围两格哪边空）；朝天的帽顶、肩膀落一点天光；脸不跟着压暗；眼睛一直看得清。
// 样板在 ../云/art/sand_town/主角/_design/stage.py 的 lit()，改这里先在那边出图看。
#include "res://planets/scripts/sun.gdshaderinc"
#include "res://planets/scripts/sun_house.gdshaderinc"
uniform float indoor = 0.0;
uniform vec3 lamp_mul; uniform vec3 lamp_edge;
uniform vec3 mul_far = vec3(1.0);             // 没灯的地方墙乘多少
uniform float follow = 0.0;                   // 人跟着墙暗几成
uniform vec3 lamp_new = vec3(1.0);            // 傍晚刚点上的灯底下乘什么
uniform float half_lit = 0.0;                 // 朝灯、朝窗那半边身子多亮，另半边少多亮
uniform float shaft_tone = 1.0; uniform vec3 shaft_mul = vec3(1.0);      // 站在光柱里
uniform vec4 cell;                            // 画布宽、高，脚底在哪
uniform float mid_y = 38.0;
uniform float head = 34.0;
uniform vec4 sunny; uniform vec2 sunny_tint;
uniform vec4 dull; uniform vec2 dull_tint;
uniform vec4 beam; uniform vec2 beam_tint;
uniform vec3 edge_top; uniform vec3 edge; uniform vec3 edge_under; uniform vec3 edge_dull;
uniform vec3 mul_lit = vec3(1.0);
uniform vec3 mul_dull = vec3(1.0);
uniform vec4 plain_haze = vec4(0.0);
varying vec2 at;
varying vec4 tint;
varying flat vec2 origin;
varying flat float soft;
varying flat vec4 near_oil;                   // 离这个人最近的那盏油灯
varying flat float covered;
varying flat float shed;                      // 头上有棚几成：亮边和帽顶的天光跟着暗，最暗剩三成

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - home;
	origin = floor((MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy - home + 0.5);
	vec2 m = origin + vec2(cell.x * 0.5, mid_y);
	soft = light_at(m + clamp((sun - m) * 0.05, vec2(-7.0, -5.0), vec2(7.0, 0.0))).b;
	covered = cover(origin + vec2(cell.x * 0.5, cell.w));
	shed = shed_at(origin + vec2(cell.x * 0.5, cell.w));
	near_oil = oil_near(origin + vec2(cell.x * 0.5, mid_y));
	tint = COLOR;
}

bool same(vec3 a, vec3 b) { vec3 d = abs(a - b); return max(d.r, max(d.g, d.b)) < 0.012; }

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (c.a < 0.5) discard;                                          // 0.43 的像素不画，只说明那儿还有东西（ride_make.py），所以下面找边用 0.3
	vec3 raw = c.rgb;
	vec2 px = TEXTURE_PIXEL_SIZE;
	vec2 p = floor(at);
	vec2 feet = origin + cell.zw;
	float up = feet.y - p.y;
	vec3 lab = to_lab(raw);
	bool eye = same(raw, vec3(0.8627, 0.5882, 0.1961)) || same(raw, vec3(0.9608, 0.7882, 0.3608));
	bool face = up > 34.0 && up < 51.0 && raw.r > raw.b + 0.157 && raw.g < 0.3725 && raw.r < 0.706;
	vec2 n = vec2(0.0);                                              // 边上这一点朝哪边：周围两格空的在哪边
	bool rim_px = false;
	for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) {
		if (i == 0 && j == 0) continue;
		vec2 d = vec2(float(i), float(j));
		if (texture(TEXTURE, UV + d * px).a < 0.3) {
			n += d / length(d);
			if (abs(i) + abs(j) == 1) rim_px = true;
		}
	}
	bool top = texture(TEXTURE, UV - vec2(0.0, px.y)).a < 0.3;
	n /= max(length(n), 0.000001);
	vec2 way = vec2(sun.x - feet.x, sun.y - feet.y + 28.0);
	way /= max(length(way), 1.0);
	float facing = dot(n, way);
	vec3 m = light_at(p + clamp((sun - p) * 0.05, vec2(-7.0, -5.0), vec2(7.0, 0.0)));
	bool hid = m.r > 0.55;
	bool street = !hid && m.r > 0.3;
	bool deep = m.r > 0.8;
	float k = deep ? soft : hid ? 1.0 : street ? 0.5 : 0.45 * floor(soft * 5.0 + 0.5) / 5.0;
	if (light_at(p).g > 0.25) {
		c.rgb = top && facing > 0.2 ? (up > head ? edge_top : edge) : to_rgb(tone(lab, beam, beam_tint)) * mul_lit;
	} else {
		vec3 a = face ? tone(lab, vec4(0.95, 0.01, 1.0, 1.0), vec2(0.006)) : tone(lab, sunny, sunny_tint);
		vec3 b = face ? tone(lab, vec4(0.86, 0.0, 0.9, 0.95), vec2(0.006, 0.004)) : tone(lab, dull, dull_tint);
		vec3 l = mix(mul_lit, deep ? vec3(1.0) : mul_dull, k);
		c.rgb = to_rgb(mix(a, b, k)) * l;
		bool rim = rim_px && !deep && facing > 0.45 && up > 1.0;
		bool bright_rim = rim && up > head && facing > 0.8;
		if (top && !deep && n.y < -0.72 && up > 14.0) c.rgb = mix(c.rgb, vec3(0.8863, 0.6588, 0.5020) * l, 0.5 - 0.35 * shed);
		if (rim) {
			float g = bright_rim ? 1.0 : 0.8;
			if (hid || street) g = 0.55 * g + 0.2;
			g *= 1.0 - 0.7 * shed;
			c.rgb = mix(c.rgb, hid ? edge_dull : street ? mix(edge_dull, edge, 0.6) : bright_rim ? edge_top : edge, g);
		} else if (rim_px && !hid && !street && facing < -0.6 && up > head * 0.6) c.rgb = mix(c.rgb, edge_under, 0.3);
	}
	if (indoor > 0.0 && room_box.z > 0.0) {
		float b = bright(p);
		vec3 r = room_at(p);
		float warm = max(r.x, r.y * dusk);
		float fresh = max(r.y * dusk - r.x, 0.0);
		float lean = clamp((bright(feet + vec2(22.0, -30.0)) - bright(feet - vec2(22.0, 30.0))) * 2.5, -1.0, 1.0);
		float v = clamp(b + half_lit * lean * clamp((p.x - feet.x) / 12.0, -1.0, 1.0) * min(b * 2.5, 1.0), 0.0, 1.0);
		vec3 d = to_rgb(mix(tone(lab, dull * vec4(face ? 1.0 : 0.86, 1.0, 1.0, 1.0), dull_tint), tone(lab, sunny, sunny_tint) + vec3(0.0, 0.016, 0.026) * warm, floor(v * 6.0 + 0.5) / 6.0)) * (vec3(1.0) + (mul_far - 1.0) * follow * (1.0 - warm)) * mix(vec3(1.0), lamp_mul, warm - fresh) * mix(vec3(1.0), lamp_new, fresh);      // 灯底下和居民一样偏暖，不然帽子发蓝像贴上去的
		float side = bright(p + vec2(9.0, 0.0)) - bright(p - vec2(9.0, 0.0));
		bool e = side > 0.01 && texture(TEXTURE, UV + vec2(px.x, 0.0)).a < 0.3 || side < -0.01 && texture(TEXTURE, UV - vec2(px.x, 0.0)).a < 0.3 || top && up > head;
		if (e && b > 0.25 && up > 8.0) d = mix(d, lamp_edge, 0.75 * min(b * 1.3, 1.0));
		float s = shaft_at(p);
		d = mix(d, to_rgb(tone(lab, beam * vec4(shaft_tone, 1.0, 1.0, 1.0), beam_tint)) * daylight * shaft_mul, s);
		if (top && s > 0.2) d = mix(d, up > head ? edge_top : edge, 0.8 * s);
		c.rgb = mix(c.rgb, d, indoor);
	}
	if (covered < 1.0) c.rgb = mix(mix(raw, plain_haze.rgb, plain_haze.a) * plain_at(p), c.rgb, covered);
	float down = well_at(p);
	if (down > 0.0) {
		c.rgb = mix(c.rgb, to_rgb(tone(lab, beam * vec4(shaft_tone, 1.0, 1.0, 1.0), beam_tint)) * well_mul(daylight * shaft_mul), down);
		if (top) c.rgb = mix(c.rgb, up > head ? edge_top : edge, 0.8 * down);
	}
	vec2 oil_way = near_oil.xy - p;
	c.rgb = by_lamp(c.rgb, p, clamp((p.x - feet.x) * sign(oil_way.x) / 14.0, -1.0, 1.0), rim_px && dot(n, oil_way / max(length(oil_way), 1.0)) > 0.35, near_oil);
	vec2 hot = fire.xy - p;
	c.rgb = by_fire(c.rgb, p, clamp((p.x - feet.x) * sign(hot.x) / 14.0, -1.0, 1.0), rim_px && dot(n, hot / max(length(hot), 1.0)) > 0.35);
	if (eye) c.rgb = raw * (1.0 - 0.15 * k);
	COLOR = c * tint;
}
