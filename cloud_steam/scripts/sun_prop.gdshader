shader_type canvas_item;
render_mode unshaded;
// 能推、能搬的小东西：图画的时候已经是逆光的，所以不重新打光，只在挪进影子、挪进光柱的时候变。什么画法都行（Sprite2D、_draw、图集）。
#include "res://scripts/sun.gdshaderinc"
uniform float born = 0.0;                     // 原来摆的地方有几成暗（图已经照那儿的光画了）
uniform vec4 dull; uniform vec2 dull_tint;
uniform vec4 beam; uniform vec2 beam_tint;
uniform vec3 mul_lit = vec3(1.0);
uniform vec3 mul_dull = vec3(1.0);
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
	c.rgb *= m.r > 0.8 ? vec3(1.0) : mix(mul_lit, mul_dull, hid);
	float k = cover(p);
	if (k < 1.0) c.rgb = mix(texture(TEXTURE, UV).rgb * plain_at(p), c.rgb, k);
	COLOR = c * tint;
}
