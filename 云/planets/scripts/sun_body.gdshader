shader_type canvas_item;
render_mode unshaded;
// 人身上的光，原图不动，章鱼、居民、警察、路人共用。逆着光，朝太阳的边亮；太阳被挡住的那一块暗下去，边也灭掉；进了光柱亮起来。
// 只认 Sprite2D（centered 关着）。图翻没翻、脚在哪儿都是自己看出来的，不用每个人每帧推数。
#include "res://planets/scripts/sun.gdshaderinc"
#include "res://planets/scripts/sun_house.gdshaderinc"
uniform float indoor = 0.0;                   // 在屋里几成。屋里不看太阳，看灯和窗
uniform vec3 lamp_mul; uniform vec3 lamp_edge;
uniform vec3 mul_far = vec3(1.0);             // 没灯的地方墙乘多少
uniform float follow = 0.0;                   // 人跟着墙暗几成
uniform vec3 lamp_new = vec3(1.0);            // 傍晚刚点上的灯底下乘什么
uniform float half_lit = 0.0;                 // 朝灯、朝窗那半边身子多亮，另半边少多亮
uniform float shaft_tone = 1.0; uniform vec3 shaft_mul = vec3(1.0);      // 站在光柱里
uniform vec4 cell;                            // 一格宽、高，脚底在格子里的 x、y
uniform float mid_y = 38.0;                   // 身子中间在第几行
uniform float head = 34.0;                    // 离脚多高以上算头
uniform vec4 sunny; uniform vec2 sunny_tint;
uniform vec4 dull; uniform vec2 dull_tint;
uniform vec4 beam; uniform vec2 beam_tint;
uniform vec3 edge_top; uniform vec3 edge; uniform vec3 edge_under; uniform vec3 edge_dull;
uniform vec3 mul_lit = vec3(1.0);
uniform vec3 mul_dull = vec3(1.0);
uniform vec4 haze = vec4(0.0);                // 路人往街上的土色里混一点
uniform vec4 plain_haze = vec4(0.0);          // 同上，走到没填光的块里混多少
uniform bool has_painted = false;             // 每人两张图的：身上这张是「_素」，painted 是画好逆光的那张，走到没填光的块里换成它
uniform sampler2D painted : filter_nearest;
varying vec2 at;
varying vec4 tint;
varying flat vec2 origin;
varying flat float soft;
varying flat float shed;                      // 头上有棚几成：亮边跟着暗，最暗剩三成
varying flat vec4 near_oil;                   // 离这个人最近的那盏油灯
varying flat float covered;                   // 这个人归太阳光管几成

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

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 raw = has_painted ? texture(painted, UV).rgb : c.rgb;
	vec2 px = TEXTURE_PIXEL_SIZE;
	float flip = dFdx(UV.x) < 0.0 ? -1.0 : 1.0;
	vec2 p = floor(at);
	vec2 feet = origin + vec2(flip < 0.0 ? cell.x - 1.0 - cell.z : cell.z, cell.w);
	vec3 lab = to_lab(mix(c.rgb, haze.rgb, haze.a));
	bool top = texture(TEXTURE, UV - vec2(0.0, px.y)).a < 0.5;
	float up = feet.y - p.y;
	// 从这一点朝太阳看过去，前几步就撞上东西的，晒不着
	vec3 m = light_at(p + clamp((sun - p) * 0.05, vec2(-7.0, -5.0), vec2(7.0, 0.0)));
	bool hid = m.r > 0.55;
	bool street = !hid && m.r > 0.3;
	bool deep = m.r > 0.8;
	if (light_at(p).g > 0.25) {
		c.rgb = top ? (up > head ? edge_top : edge) : to_rgb(tone(lab, beam, beam_tint)) * mul_lit;
	} else {
		float k = deep ? soft : hid ? 1.0 : street ? 0.5 : 0.45 * floor(soft * 5.0 + 0.5) / 5.0;
		c.rgb = to_rgb(mix(tone(lab, sunny, sunny_tint), tone(lab, dull, dull_tint), k)) * mix(mul_lit, deep ? vec3(1.0) : mul_dull, k);
		float to = sun.x - feet.x;                           // 太阳在右边是正。就在头顶时两边都亮
		bool right = to > -14.0 && texture(TEXTURE, UV + vec2(px.x * flip, 0.0)).a < 0.5;
		bool left = to < 14.0 && texture(TEXTURE, UV - vec2(px.x * flip, 0.0)).a < 0.5;
		bool rim = !deep && (top || ((right || left) && up > 8.0));
		bool under = !rim && !hid && !street && up > head * 0.6 && texture(TEXTURE, UV - vec2(0.0, px.y * 2.0)).a < 0.5;
		vec3 body = c.rgb;
		if (rim) c.rgb = hid ? edge_dull : street ? mix(edge_dull, edge, 0.6) : top && up > head && (p.x - feet.x) * sign(to) > -10.0 ? edge_top : edge;
		else if (under) c.rgb = edge_under;
		c.rgb = mix(c.rgb, body, 0.7 * shed);
	}
	if (indoor > 0.0 && room_box.z > 0.0) {
		float b = bright(p);
		vec3 r = room_at(p);
		float warm = max(r.x, r.y * dusk);
		float fresh = max(r.y * dusk - r.x, 0.0);
		float lean = clamp((bright(feet + vec2(22.0, -30.0)) - bright(feet - vec2(22.0, 30.0))) * 2.5, -1.0, 1.0);
		float v = clamp(b + half_lit * lean * clamp((p.x - feet.x) / 12.0, -1.0, 1.0) * min(b * 2.5, 1.0), 0.0, 1.0);
		vec3 d = to_rgb(mix(tone(lab, dull * vec4(0.86, 1.0, 1.0, 1.0), dull_tint), tone(lab, sunny, sunny_tint), floor(v * 6.0 + 0.5) / 6.0)) * (vec3(1.0) + (mul_far - 1.0) * follow * (1.0 - warm)) * mix(vec3(1.0), lamp_mul, warm - fresh) * mix(vec3(1.0), lamp_new, fresh);
		float side = bright(p + vec2(9.0, 0.0)) - bright(p - vec2(9.0, 0.0));        // 哪边亮，哪边勾边
		bool e = side > 0.01 && texture(TEXTURE, UV + vec2(px.x * flip, 0.0)).a < 0.5 || side < -0.01 && texture(TEXTURE, UV - vec2(px.x * flip, 0.0)).a < 0.5 || top && up > head;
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
	float oil_side = near_oil.x > feet.x ? 1.0 : -1.0;
	c.rgb = by_lamp(c.rgb, p, clamp((p.x - feet.x) * oil_side / 10.0, -1.0, 1.0), texture(TEXTURE, UV + vec2(px.x * flip * oil_side, 0.0)).a < 0.5, near_oil);
	float warm_side = fire.x > feet.x ? 1.0 : -1.0;
	c.rgb = by_fire(c.rgb, p, clamp((p.x - feet.x) * warm_side / 10.0, -1.0, 1.0), texture(TEXTURE, UV + vec2(px.x * flip * warm_side, 0.0)).a < 0.5);
	COLOR = c * tint;
}
