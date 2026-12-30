shader_type canvas_item;
render_mode unshaded;
// 跟着世界走的东西（地、房子、小物件、人）身上的光：云影、树荫和光斑、光束、早晚照不到太阳的地方、灯。用法看 docs/光和空气.md。
// 只在原来的颜色上乘和加，不读也不改贴图；自己那张图透明的地方照样透明。所以人走进树荫、云影里，光斑会从身上滑过去。
#include "res://planets/scripts/air.gdshaderinc"
#include "res://planets/scripts/sun_oil.gdshaderinc"

uniform sampler2D light_tex : filter_nearest;     // 这一块不动的明暗，四段叠成一张，tools/air_bake.py 烘的
uniform sampler2D spots_tex : filter_nearest;
uniform vec4 box;             // 上面那张管世界哪一片：x y 宽 高。宽 0 = 这一块没有
uniform sampler2D light_tex2 : filter_nearest;    // 隔壁那一块的。一屏最多同时看见两块
uniform vec4 box2;
uniform vec2 frame;           // 从哪一段变到哪一段
uniform float turn;           // 变到第几成
uniform vec3 lit;             // 太阳底下乘什么颜色
uniform vec3 leaf;            // 树荫、棚子底下乘什么颜色
uniform vec3 below;           // 地底下
uniform float rim = 0.0;         // 早上：横着的房沿、棚沿、石板顶上最上面一格往亮边走几成。别的时段是 0
uniform float core = 0.0;        // 凉沟早上：太阳圆心（255,254,246）不乘色几成
uniform vec3 dull = vec3(1.0);   // 早上背光的地方：图里暗的那些格再乘它，偏李子色。亮的不乘。别的时段是 1
uniform vec3 room;            // 屋里
uniform float cloud_deep;
uniform float spots;
uniform vec3 beam_add;
uniform float lamps;
uniform vec3 lamp;
uniform vec3 window;
uniform bool by_us = false;       // 她变成的东西：地底下的油灯、井口光、火盆照得到，和她自己身上一样（sun.gd 的 share）
uniform vec3 daylight = vec3(1.0); // 井口下来的光这会儿什么颜色
uniform vec2 middle;              // 东西的中间在图里哪一点
uniform vec2 ground[12];      // 地底下从哪一行开始，一串折点
uniform int grounds;
uniform float soft = 1.0;     // 影子打几折：人身上淡一点，看得清
uniform bool own = true;      // 自己发光的窗和火只算在墙上，不算在路过的人身上
uniform float inside = 0.0;   // 在屋里几成
uniform bool front = false;   // 最前面那层：只跟着时段变色，亮边单独算
uniform vec3 front_mul;
uniform vec4 haze = vec4(0.0);     // 街上的路人：先往这个颜色里混几成，她和警察才跳得出来（原来写在 crowd.gd 里）
uniform bool pale = false;         // 地上画死的长影子：漫天沙的时候 stream.gd 把它变透明，深紫压在亮沙上会发灰，所以越淡，深色越往暖褐走。全浓时一格不变
uniform bool cloth_shade = false;        // 集市街上布的影子跟着风挪（云/tools/sand_town/街影 出的图：透明度 250 = 布的影子，4 = 边外多画的三格，255 = 不动的）
uniform float gust[16];            // 风，从 gust_x 起每 40 格一个数
uniform float gust_x = 0.0;
uniform vec4 wells[8];             // 暗渠那一间整个按地底下算颜色，可是井筒里和地面上晒得到太阳：这几框里亮的地方傍晚跟着变橙，中午不变
uniform int well_count = 0;        // 0 = 不在那一间
uniform vec3 well_lit = vec3(1.0);
uniform vec4 pools[6];             // 镇上那一间的地底下：井口漏进来的一摊光。中间、横竖半径，边上是软的，也乘 well_lit
uniform int pool_count = 0;
uniform vec4 opens[3];             // 露天的沟底和坑底，落在地底那条线下面，其实晒得到：乘 lit
uniform int open_count = 0;
uniform vec2 crust = vec2(-99999.0);      // 这一列往西、这一行往上是地面，亮的地方乘 lit。再往东是凉沟，它自己有一套
uniform vec4 holes[8];             // 最前面那层挡着谁，就在谁身上透开一小块：世界坐标 x y 宽 高。stream.gd 的 _open_up() 给，算法和它的 veil_at() 一样
uniform float hole_deep[8];        // 最多透掉几成
uniform int hole_count = 0;
varying vec2 at;
varying flat vec4 near_oil;       // 离它最近的那盏油灯
varying flat float mid_x;
varying flat float shown;          // 露几成
varying flat float plain;          // 1 = 没另外乘过颜色。集市后排乘过，不给窄亮

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
	vec2 mid = floor((MODEL_MATRIX * vec4(middle, 0.0, 1.0)).xy + 0.5) - home;
	mid_x = mid.x;
	near_oil = by_us ? oil_near(mid) : vec4(0.0);
	shown = COLOR.a;
	plain = step(0.995, min(COLOR.r, min(COLOR.g, COLOR.b)));
}

float under(vec2 p) {
	float line = ground[0].y;
	for (int i = 0; i < grounds - 1; i++) {
		if (p.x >= ground[i].x) line = mix(ground[i].y, ground[i + 1].y, clamp((p.x - ground[i].x) / (ground[i + 1].x - ground[i].x), 0.0, 1.0));
	}
	return clamp(floor((p.y - line) / 7.0) / 3.0, 0.0, 1.0);
}

vec3 baked(vec2 p, float f, bool second) {
	if (second) return texelFetch(light_tex2, ivec2(p - box2.xy + vec2(0.0, box2.w * f)), 0).rgb;
	return texelFetch(light_tex, ivec2(p - box.xy + vec2(0.0, box.w * f)), 0).rgb;
}

bool within(vec2 p, vec4 b) {
	vec2 q = p - b.xy;
	return q.x >= 0.0 && q.y >= 0.0 && q.x < b.z && q.y < b.w;
}

float veil(vec2 p) {
	float left = 1.0;
	for (int i = 0; i < hole_count; i++) {
		vec2 half_ = holes[i].zw * 0.5;
		float r = min(half_.x, half_.y);
		vec2 d = abs(p + 0.5 - holes[i].xy - half_) - half_ + r;
		float gap = length(max(d, vec2(0.0))) + min(max(d.x, d.y), 0.0) - r;
		left = min(left, 1.0 - hole_deep[i] * (1.0 - floor(smoothstep(-6.0, 8.0, gap) * 7.0 + 0.5) / 7.0));      // 边上分七档淡出去，像一团，不像开了扇窗
	}
	return left;
}

void fragment() {
	if (cloth_shade) {
		float mine = texture(TEXTURE, UV).a;
		if (mine > 0.0 && mine < 0.99) {
			float g = clamp((at.x - gust_x) / 40.0, 0.0, 14.99);
			float u = UV.x - floor(mix(gust[int(g)], gust[int(g) + 1], fract(g)) * 2.6 + 0.5) * TEXTURE_PIXEL_SIZE.x;
			float there = u < 0.0 || u > 1.0 ? mine : texture(TEXTURE, vec2(u, UV.y)).a;
			COLOR.a *= step(0.9, there) / mine;
		}
	}
	vec3 c = mix(COLOR.rgb, haze.rgb, haze.a);
	if (pale) c = mix(c, vec3(0.620, 0.275, 0.133), (1.0 - smoothstep(0.35, 1.0, shown)) * (1.0 - smoothstep(0.22, 0.42, dot(c, vec3(0.3333)))));      // tools/town_map.py 的 warm() 照它
	if (front) {
		// 朝着太阳的那条亮边（前景的图里只有它的红过 0.66，别的都在 0.62 以下）吃得到落日：乘太阳底下的颜色，不跟着整件一起黑下去。地底下没有太阳，照旧
		COLOR.rgb = c * mix(front_mul, lit, step(0.66, c.r) * (1.0 - under(floor(at) - home)));
		COLOR.a *= veil(floor(at));
	} else {
		vec2 p = floor(at) - home;
		float deep = under(p);
		float cloud = cloud_at(p, slope, 1.0, cloud_run);
		float base = low_sun(p);
		float k = 0.0;
		float glow = 0.0;
		float beam = 0.0;
		bool self_lit = false;
		bool one = within(p, box);
		if (one || within(p, box2)) {
			vec3 a = baked(p, frame.x, !one);
			vec3 b = baked(p, frame.y, !one);
			k = mix(a.r, b.r, turn) * 255.0 / 127.0 - 128.0 / 127.0;
			glow = b.g * 255.0;
			beam = floor(mix(a.b, b.b, turn) * 2.55 + 0.5);
			self_lit = glow > 250.0;
		}
		float sway = floor(1.6 * sin(beat * 0.088) + 0.5);
		vec2 s = cell(spots_tex, p + vec2(sway, 0.0)).rg;
		float open = s.r - (0.34 + 0.20 * sin(beat * 0.128 + s.g * 6.2832));
		float spot = (step(0.0, open) + step(0.16, open)) * 0.5 * spots * step(0.55, k) * (1.0 - cloud);
		k = clamp(k, 0.0, 1.0) * (1.0 - 0.82 * spot);
		float other = max(base, cloud * cloud_deep);
		float shade = max(k, other) * (1.0 - deep) * soft;
		vec3 m = mix(mix(lit, k > other ? leaf : dark, shade), below, deep);
		if (deep > 0.0 && well_count + pool_count > 0) {                                     // tools/town_map.py 的 world() 照它
			vec3 open_lit = p.x < crust.x && p.y < crust.y ? lit : m;
			float from = 0.30;                                    // 多亮才算晒得到。井壁本来就暗一点
			for (int i = 0; i < well_count; i++) if (within(p, wells[i])) { open_lit = well_lit; from = 0.14; }
			for (int o = 0; o < open_count; o++) if (within(p, opens[o])) open_lit = lit;
			for (int q = 0; q < pool_count; q++) {
				float near = 1.0 - smoothstep(0.55, 1.0, length((p - pools[q].xy) / pools[q].zw));
				if (near > 0.0) { open_lit = mix(m, well_lit, near); from = 0.18; }
			}
			m = mix(m, open_lit, smoothstep(from, from + 0.22, dot(c, vec3(0.3333))) * deep);
		}
		float g = (self_lit ? (own ? 0.0 : 0.8) : glow / 200.0) * lamps;
		m = mix(m, lamp, g);
		m *= mix(mix(dull, vec3(1.0), smoothstep(0.16, 0.52, dot(c, vec3(0.3333)))), vec3(1.0), max(g, deep));      // tools/town_map.py 的 world() 照它
		if (core > 0.0) m = mix(m, vec3(1.0), core * step(0.99, c.g) * step(0.955, c.b));
		vec3 o = c * m;
		if (rim > 0.0 && plain > 0.5 && deep < 0.01 && texture(TEXTURE, UV - vec2(0.0, TEXTURE_PIXEL_SIZE.y)).a < 0.5) {      // tools/town_map.py 的 world() 照它
			float flat_ = 1.0;
			float more = 0.0;
			for (int i = -3; i <= 3; i++) {      // 左右七格都平，还得本来就画得比底下两格那行亮，才算朝天的沿。墙上盖着的图边、裂缝不算
				vec4 a = texture(TEXTURE, UV + vec2(float(i) * TEXTURE_PIXEL_SIZE.x, 0.0));
				vec4 b = texture(TEXTURE, UV + vec2(float(i), 2.0) * TEXTURE_PIXEL_SIZE);
				flat_ *= step(0.5, a.a) * step(0.5, b.a) * step(texture(TEXTURE, UV + vec2(float(i), -2.0) * TEXTURE_PIXEL_SIZE).a, 0.5);
				more += dot(a.rgb - b.rgb, vec3(0.3333)) / 7.0;
			}
			flat_ *= step(0.05, more);
			o = mix(o, vec3(1.0, 0.86, 0.66), rim * flat_ * (1.0 - g));
		}
		o += beam_add * beam * (1.0 - cloud) * (1.0 - 0.25 * step(0.6, fract(beam * 0.37 + beat * 0.0168)));
		if (own && self_lit) {
			bool flame = c.r - c.b > 0.549;
			o = flame ? c : mix(c * m, window * clamp(0.88 + 0.25 * dot(c, vec3(0.3333)), 0.0, 1.04), lamps * 0.94);
		}
		o = mix(o, c * room, inside);
		if (by_us) {
			float down = well_at(p);
			if (down > 0.0) o = mix(o, c * 1.1 * well_mul(daylight), down);
			float oil_side = near_oil.x > mid_x ? 1.0 : -1.0;
			o = by_lamp(o, p, clamp((p.x - mid_x) * oil_side / 14.0, -1.0, 1.0), texture(TEXTURE, UV + vec2(TEXTURE_PIXEL_SIZE.x * oil_side, 0.0)).a < 0.5, near_oil);
			float fire_side = fire.x > mid_x ? 1.0 : -1.0;
			o = by_fire(o, p, clamp((p.x - mid_x) * fire_side / 14.0, -1.0, 1.0), texture(TEXTURE, UV + vec2(TEXTURE_PIXEL_SIZE.x * fire_side, 0.0)).a < 0.5);
		}
		COLOR.rgb = o;
	}
}
