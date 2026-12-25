shader_type canvas_item;
// 主角摆好姿势以后身上的伪装（scripts/hero_pose.gd）：像人体彩绘，他后面是什么景，身上就画着什么景。
// 作者 12-25：「直接颜色变成周围的场景的感觉，类似于肢体搞笑」。
// 贴图 = 整只主角（没打光的），盖在打过光的那一张上面：
//   变了色的格子  画屏幕上他背后的那一格，往旁边错开 shift 格（花纹接不上，才看得出是画在身上的），
//                 再按他原来这一格的明暗压暗 / 提亮，所以帽子、大衣、脸、触手还分得清
//   没变色的格子和眼睛  不画，露出底下原来的他
// 变色是一个个小圆点从 heart 往外长（spread 0..1），整格的硬边。

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform float spread = 0.0;
uniform vec2 shift = vec2(7.0, -5.0);
uniform vec2 heart = vec2(92.0, 60.0);
uniform vec3 eye_a : source_color = vec3(-1.0);
uniform vec3 eye_b : source_color = vec3(-1.0);
uniform vec3 eye_c : source_color = vec3(-1.0);

vec2 hash(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5);
}

float near(vec3 a, vec3 b) {
	vec3 d = abs(a - b);
	return step(max(d.r, max(d.g, d.b)), 0.012);
}

#define SOLID(px) step(0.5, texture(TEXTURE, ((px) + 0.5) * TEXTURE_PIXEL_SIZE).a)

void fragment() {
	vec2 px = floor(UV / TEXTURE_PIXEL_SIZE);
	vec4 c = texture(TEXTURE, UV);
	vec2 one = TEXTURE_PIXEL_SIZE / vec2(length(vec2(dFdx(UV.x), dFdy(UV.x))), length(vec2(dFdx(UV.y), dFdy(UV.y)))) * SCREEN_PIXEL_SIZE;   // 画里的一格 = 屏幕 UV 的多少
	vec3 bg = texture(screen, SCREEN_UV + shift * one).rgb;
	// 色素细胞
	float m = 9.0;
	vec2 cell = floor(px / 7.0);
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 q = cell + vec2(float(x), float(y));
			m = min(m, distance(px, q * 7.0 + hash(q) * 6.0) / 6.5);
		}
	}
	float on = step(m * 0.5 + distance(px, heart) / 190.0, spread * 1.6) * step(0.001, spread);
	float l = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	float k = l < 0.13 ? 0.64 : l < 0.21 ? 0.78 : l < 0.32 ? 0.92 : l < 0.5 ? 1.04 : 1.18;
	float dark = 1.0 - dot(bg, vec3(0.3, 0.59, 0.11));          // 夜里全黑的地方，乘出来看不出差别，要多垫一点
	vec3 col = bg * k + max(k - 0.85, 0.0) * 0.22 * dark;
	col = mix(col, c.rgb * (0.35 + 0.65 * (1.0 - dark)), 0.15);   // 颜料没涂匀：透出一点他自己的颜色
	if (SOLID(px + vec2(0.0, -1.0)) < 0.5) {
		col = bg * 1.15 + 0.09 * dark;             // 最上面一格是受光的边
	} else if (SOLID(px + vec2(0.0, 1.0)) < 0.5 || SOLID(px + vec2(1.0, 0.0)) < 0.5) {
		col = bg * 0.5;
	}
	float eye = max(near(c.rgb, eye_a), max(near(c.rgb, eye_b), near(c.rgb, eye_c)));
	COLOR = vec4(clamp(col, 0.0, 1.0), step(0.5, c.a) * on * (1.0 - eye));
}
