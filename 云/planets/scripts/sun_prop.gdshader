shader_type canvas_item;
render_mode unshaded;
// 能推、能搬的小东西：图画的时候已经是逆光的，所以不重新打光，只在挪进影子、挪进光柱的时候变。什么画法都行（Sprite2D、_draw、图集）。
#include "res://planets/scripts/sun.gdshaderinc"
uniform float born = 0.0;                     // 原来摆的地方有几成暗（图已经照那儿的光画了）
uniform vec4 dull; uniform vec2 dull_tint;
uniform vec4 beam; uniform vec2 beam_tint;
uniform vec3 mul_lit = vec3(1.0);
uniform vec3 mul_dull = vec3(1.0);
uniform vec3 plain_dull = vec3(1.0);          // 早上：图里暗的格子再乘它，偏李子色。air.gd 从 sun.plain() 推过来，和 air.gdshader 的 dull、rim 同一个数，她变的那张才和真的一个颜色
uniform float plain_rim = 0.0;                // 早上：朝天的沿最上面一格往亮边走几成
varying vec2 at;
varying vec4 tint;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - home;
	tint = COLOR;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 p = floor(at);
	vec3 m = light_at(p + clamp((sun - p) * 0.05, vec2(-7.0, -5.0), vec2(7.0, 0.0)));
	float hid = floor(m.b * 5.0 + 0.5) / 5.0;          // 用抹匀的那一份：硬边的影子落在小东西上，像后面的树干透过来了
	vec3 lab = to_lab(c.rgb);
	if (light_at(p).g > 0.25) c.rgb = to_rgb(tone(lab, beam, beam_tint));
	else if (abs(hid - born) > 0.2) {                  // 差得不多就是没挪地方，一点都不动
		float k = (abs(hid - born) - 0.2) * 1.25;
		c.rgb = to_rgb(mix(lab, hid > born ? tone(lab, dull, dull_tint) : vec3(min(lab.x / dull.x, 0.93), (lab.yz - dull_tint) / dull.w), k));
	}
	float grey = dot(texture(TEXTURE, UV).rgb, vec3(0.3333));
	c.rgb *= m.r > 0.8 ? vec3(1.0) : mix(mul_lit, mul_dull, hid);
	float k = cover(p);
	if (k < 1.0) c.rgb = mix(texture(TEXTURE, UV).rgb * plain_at(p), c.rgb, k);
	if (m.r <= 0.8) {
		c.rgb *= mix(plain_dull, vec3(1.0), smoothstep(0.16, 0.52, grey));
		vec2 px = TEXTURE_PIXEL_SIZE;
		// 照抄 air.gdshader：左右七格都平，还得比底下两格那行亮；另外乘过颜色的不加。图常常贴着边裁，图外头当透明，和她变的那张（四周有空）才一样
		if (plain_rim > 0.0 && min(tint.r, min(tint.g, tint.b)) > 0.995 && texture(TEXTURE, UV - vec2(0.0, px.y)).a * step(px.y, UV.y) < 0.5) {
			float flat_ = step(UV.y + 2.0 * px.y, 1.0) * step(3.0 * px.x, UV.x) * step(UV.x + 3.0 * px.x, 1.0);
			float more = 0.0;
			for (int i = -3; i <= 3; i++) {
				vec2 u = UV + vec2(float(i) * px.x, 0.0);
				vec4 a = texture(TEXTURE, u);
				vec4 b = texture(TEXTURE, u + vec2(0.0, 2.0 * px.y));
				flat_ *= step(0.5, a.a) * step(0.5, b.a) * step(texture(TEXTURE, u - vec2(0.0, 2.0 * px.y)).a * step(2.0 * px.y, UV.y), 0.5);
				more += dot(a.rgb - b.rgb, vec3(0.3333)) / 7.0;
			}
			c.rgb = mix(c.rgb, vec3(1.0, 0.86, 0.66), plain_rim * flat_ * step(0.05, more));
		}
	}
	COLOR = c * tint;
}
