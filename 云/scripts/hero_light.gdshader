shader_type canvas_item;
// 主角（scripts/hero.gd）身上的场景光。参数全由 hero.gd 的 set_light / _update_light 给，每个场景一套，写在 data/hero_light.json，别在这里调。
// 作者 12-25：「给游戏内角色加上一个符合对应颜色和气氛的光影 mask」。
// 画在整只主角（大衣 + 触手先合成一张 184×150 的图）上，所以受光边顺着整个人的外轮廓走，大衣和触手是同一道光。
// 只换颜色、不改形状；全是整格的硬边色阶，没有渐变：
//   1. 环境色 amb：整个人乘上场景的暗部颜色（夜里偏蓝变暗、水下偏青），amb_amt = 压多少。
//   2. 主光 key（月亮、水面上的天光）：朝 key_dir 那一侧，贴着外轮廓 1 格是受光边，往里 band 格是半档的亮面；
//      背着光的那一侧贴着轮廓 2 格再暗一档（shade）。
//   3. 近处的灯 lamp（灯笼、光柱）：hero.gd 挑最近的一盏，lamp_dir 指向它、lamp_amt 是离得多近（0..1）。
//      朝灯那一侧同样一道受光边 + 亮面，整个人的环境色也往灯的颜色回一点（lamp_fill）。走过一盏灯，亮边会从身前换到身后。
//   4. 眼睛（eye_a / eye_b 两个颜色，原样比对）不吃环境色：夜里别的都暗下去，只有那双眼睛还亮着。
// 细的地方（触手、手腕）两边都挨着轮廓，只给 1 格受光边，不给亮面，免得整条都变成亮的。
// 方向都是屏幕方向（x 右、y 下，指向光源），归到八个方向之一再一格一格地量。
// on = false 时原样输出（没有光照的场景和以前一模一样）。

uniform bool on = false;
uniform vec3 amb : source_color = vec3(1.0);
uniform float amb_amt = 0.0;
uniform vec3 key_col : source_color = vec3(1.0);
uniform float key_amt = 0.0;        // 受光边比原色亮多少（0 = 没有主光）
uniform vec2 key_dir = vec2(0.7, -0.7);
uniform int band = 2;               // 亮面往里几格（含受光边那 1 格）
uniform float shade = 0.0;          // 背光侧再压暗多少
uniform vec3 lamp_col : source_color = vec3(1.0);
uniform vec2 lamp_dir = vec2(0.0, -1.0);
uniform float lamp_amt = 0.0;
uniform float lamp_gain = 0.2;      // 灯的受光边比原色亮多少
uniform float lamp_fill = 0.35;     // 站在灯下，环境色往灯色回多少
uniform vec3 eye_a : source_color = vec3(-1.0);
uniform vec3 eye_b : source_color = vec3(-1.0);

#define CLEAR(o) step(texture(TEXTURE, UV + (o) * TEXTURE_PIXEL_SIZE).a, 0.5)

vec2 eight(vec2 d) {
	float m = max(abs(d.x), abs(d.y));
	return m < 0.001 ? vec2(0.0, -1.0) : floor(d / m + 0.5);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (!on || c.a < 0.5) {
		COLOR = c;
	} else {
		vec3 base = c.rgb;
		vec3 mul = mix(vec3(1.0), amb, amb_amt);
		mul = mix(mul, lamp_col, lamp_amt * lamp_fill);
		vec3 de = min(abs(base - eye_a), abs(base - eye_b));
		if (max(de.r, max(de.g, de.b)) < 0.01) {
			mul = vec3(1.0);
		}
		vec3 col = base * mul;
		// 主光
		vec2 kd = eight(key_dir);
		float k1 = CLEAR(kd);
		float k2 = max(CLEAR(kd * 2.0), CLEAR(kd * 3.0) * float(band > 2));
		float ks = max(CLEAR(-kd), CLEAR(-kd * 2.0));
		float kl = key_amt > 0.0 ? max(k1, 0.5 * k2 * float(band > 1) * (1.0 - ks)) : 0.0;
		// 灯
		vec2 ld = eight(lamp_dir);
		float l1 = CLEAR(ld);
		float l2 = max(CLEAR(ld * 2.0), CLEAR(ld * 3.0));
		float ls = max(CLEAR(-ld), CLEAR(-ld * 2.0));
		float ll = max(l1, 0.5 * l2 * (1.0 - ls)) * lamp_amt;
		col *= 1.0 - shade * ks * (1.0 - kl) * (1.0 - step(0.01, ll));
		col = mix(col, base * key_col * (1.0 + key_amt) + key_col * 0.05, kl);
		col = mix(col, base * lamp_col * (1.0 + lamp_gain) + lamp_col * 0.05, ll);
		COLOR = vec4(clamp(col, 0.0, 1.0), c.a);
	}
}
