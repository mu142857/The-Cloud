shader_type canvas_item;
render_mode unshaded;
// 屋里的画和屋里摆的东西。画的时候已经带着白天的光和一直亮着的灯，所以晌午一点不动；傍晚没灯的地方沉下去，刚点上的灯把它那一圈照出来。
#include "res://planets/scripts/sun.gdshaderinc"
#include "res://planets/scripts/sun_house.gdshaderinc"
uniform vec3 mul_far = vec3(1.0);             // 没灯的地方乘什么
uniform vec3 mul_lamp = vec3(1.0);            // 一直亮着的灯底下乘什么
uniform vec3 mul_new = vec3(1.0);             // 刚点上的灯底下乘什么
uniform float less_red = 0.0;                 // 红陶罐子在刚点上的灯底下少红几成，不然全是亮朱红
uniform vec3 mul_sky = vec3(1.0);             // 窗外的天、地上晒着的那块：跟外面一个颜色
// 有光柱的那几间（sun_house.gdshaderinc 的 beams）。no_beam = 没有光柱的那张，A：255 墙，250 东西，245 窗洞，240 画着光斑
uniform sampler2D no_beam : filter_nearest;
uniform bool shell = false;                    // 整间屋那张（用 no_beam 的底），不是屋里摆的小东西
uniform float shown = 1.0;                    // 「照着光」那张盖着几成：光柱挪走了就退掉
uniform vec3 slip = vec3(0.0, 1.0, 0.0);      // 地上的光斑：往右挪几格、拉长几倍、从哪儿往外拉。(0, 1, _) = 原来那样
uniform vec3 mul_out = vec3(1.0);             // 窗外、门外、屋顶洞外的天：跟街上这会儿的天一起暗。地上晒着的光斑还是 mul_sky
uniform int outs = 0;
uniform vec4 out_box[6];                      // 窗框、门框的左上右下，屋子自己图里的坐标（taowa.json「外」）
uniform bool stool = false;                    // 居民坐的小凳：平色画的，再亮也不是窗外的天
varying vec2 at;
varying vec4 tint;

// 和 云/tools/sand_town/街影/屋里三段.py 的 束光() 一样算。kind 0 墙、1 东西、2 窗洞
vec3 shafts(vec3 o, vec2 p, int kind) {
	float rough = 3.4 * sin(p.x * 0.11 + p.y * 0.05 + 1.0) + 2.6 * sin(p.y * 0.17 - p.x * 0.07) + 2.2 * sin(p.x * 0.31 + sin(p.y * 0.23) * 1.6);
	float clear = kind == 2 ? 0.0 : 1.0;
	float thing = kind == 1 ? 1.0 : 0.0;
	// 飘的灰：两层，一快一慢往上走，每粒自己亮一会儿、暗一会儿
	float speck = 0.0;
	for (int i = 0; i < 2; i++) {
		float n = float(i);
		vec2 g = mod(p + vec2(-floor(TIME * (0.3 + 0.4 * n) + 1.5 * sin(TIME * 0.35 + n * 2.0)), floor(TIME * (0.7 + 0.8 * n))) + 71.0 * n, 289.0);
		float r = fract(sin(dot(g, vec2(12.9898, 78.233))) * 43758.5453);
		speck += step(0.993, r) * smoothstep(0.1, 0.7, sin(TIME * 0.8 + fract(r * 9173.0) * 6.283));
	}
	for (int i = 0; i < beams; i++) {
		vec4 l = beam_line[i];
		vec4 q = beam_look[i];
		vec2 way = l.zw - l.xy;
		float far = max(length(way), 1.0);
		vec2 u = way / far;
		bool side = q.x < 0.0;
		float t = side ? dot(p - l.xy, u) / far : (p.y - l.y) / max(way.y, 1.0);
		float d = side ? (p.y - l.y) * u.x - (p.x - l.x) * u.y : p.x - (l.x + way.x * t);
		float k = clamp(t, 0.0, 1.0);
		float w = mix(abs(q.x), q.y, k);
		float edge = abs(d) * (side ? 1.0 : sqrt(max(u.y, 0.0)));
		float power = far <= 1.0 ? 0.0 : abs(q.z);                              // 起落在一处：只有落地的光斑
		float off = length(vec2(max(edge - w * 0.5, 0.0), max(max(-t, t - 1.0), 0.0) * far)) + rough * 0.8;
		float g = floor(exp(-max(off, 0.0) / 24.0) * (0.3 + 0.7 * k) * power * 6.0 + 0.5) / 6.0 * clear;
		o += g * mix(1.0, 0.6, thing) * daylight * vec3(0.085, 0.062, 0.050);
		float along = step(0.0, t) * step(t, 1.02);
		float in_ = along * step(abs(d), w * 0.5) * clear;
		if (q.z < 0.0 && q.y < 13.0) {
			if (d >= -1.2 && d < 0.6) in_ = 0.0;                                // 细的：小窗当中一根铁条
		} else if (q.z < 0.0) {
			float ring = edge + rough * 0.35;
			o += (step(ring, 14.0) * 0.6 + step(ring, 24.0) * 0.4) * along * power * daylight * vec3(0.20, 0.135, 0.03);
			if ((d >= -9.0 && d < -7.0) || (d >= -4.0 && d < -1.5) || (d >= 2.0 && d < 5.5)) in_ = 0.0;
		}
		float thin = in_ * clamp((0.92 - dot(o, vec3(0.3333))) / 0.59, 0.0, 1.0) * power;
		float core = step(abs(d + w * 0.12), w * 0.22);
		o += thin * daylight * (vec3(0.19, 0.145, 0.09) + core * vec3(0.10, 0.075, 0.04) + thing * vec3(0.16, 0.13, 0.09) + speck * vec3(0.18, 0.14, 0.09));
		if (q.w > 0.0) {
			vec2 e = (p - l.zw - vec2(0.0, 0.5)) / vec2(q.w, 2.9);
			float r = dot(e, e) + rough * 0.035;
			vec3 lit = daylight * mix(vec3(0.62, 0.50, 0.36), vec3(1.0), abs(q.z));
			if (r < 1.0 && p.y <= l.w + 1.0) o = lit * (r < 0.38 ? vec3(0.97, 0.91, 0.74) : vec3(0.91, 0.73, 0.41));
		}
	}
	return o;
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - home;
	tint = COLOR;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	int kind = shell ? 0 : 1;
	if (shell) {
		vec4 b = texture(no_beam, UV);
		c.rgb = b.rgb;
		kind = b.a < 0.951 ? 0 : b.a < 0.97 ? 2 : b.a < 0.99 ? 1 : 0;
		vec2 px = floor(UV * vec2(textureSize(TEXTURE, 0)));
		ivec2 from = ivec2(int(floor((px.x - slip.z) / slip.y + slip.z - slip.x + 0.5)), int(px.y));
		if (kind == 0 && from.x >= 0 && from.x < textureSize(no_beam, 0).x) {
			float a = texelFetch(no_beam, from, 0).a;
			if (a > 0.9 && a < 0.951) c.rgb = texelFetch(TEXTURE, from, 0).rgb;
		}
	}
	vec3 r = room_at(floor(at));
	vec3 m = mix(mul_far, mul_lamp, floor(r.x * 6.0 + 0.5) / 6.0);
	vec3 lamp = mul_new * vec3(1.0 - less_red * smoothstep(0.34, 0.55, c.r) * smoothstep(0.12, 0.28, c.r - c.g), 1.0, 1.0);
	vec3 hot = mix(lamp, mul_sky, stool ? 0.0 : smoothstep(0.32, 0.56, dot(c.rgb, vec3(0.3333))));      // 本来就亮的（帘子、窗、晒着的床）灯再照也只跟着天变暖，乘两倍会烧成一片白
	m = mix(m, hot, floor(r.y * 6.0 + 0.5) / 6.0 * dusk);
	float sky = floor(smoothstep(0.54, 0.7, c.g) * 4.0 + 0.5) / 4.0 * (1.0 - clamp(r.x * 2.0, 0.0, 1.0));      // 一直亮着的灯照着的不算
	if (!stool) m = mix(m, mul_sky, sky);
	m += mul_out * filled(r.z) * (1.0 - sky);      // 晚灯还没点：多一层窗外的日光色
	float far_ = kind == 2 && c.g > 0.5 ? 1.0 : 0.0;          // 不画光柱的墙也记成 2，亮的才是天
	vec2 spot = floor(at) - room_box.xy - vec2(30.0);
	for (int i = 0; i < outs; i++) if (spot.x >= out_box[i].x && spot.y >= out_box[i].y && spot.x < out_box[i].z && spot.y < out_box[i].w) far_ = floor(smoothstep(0.30, 0.42, c.g) * 4.0 + 0.5) / 4.0;
	m = mix(m, mul_out, far_);
	vec3 o = max(c.rgb * m, min(c.rgb, vec3(0.16, 0.065, 0.055)));               // 压暗也只到深暖褐，原来画得更黑的洞照原样
	if (beams > 0) o = shafts(o, floor(at) - room_box.xy - vec2(30.0), kind);
	COLOR = vec4(clamp(o, 0.0, 1.0), c.a * shown) * tint;
}
