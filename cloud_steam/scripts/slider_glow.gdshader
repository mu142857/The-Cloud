shader_type canvas_item;
render_mode unshaded;
// 滑子的灯照亮的桥板、扶手绳：slider.gd 把那几块照原样再画一遍，这里提亮。COLOR.r = 亮几成（0.5 = 不变，1 = 全亮，0 = 压暗到 55%），COLOR.g = 1 是扶手绳，COLOR.b = 1 是盯上了，a = 灯开了几成。
// 公式抄自 给sand-police_滑子怎么接.md（云/tools/sand_town/大秤/滑子.py 的 提亮），改一边要改另一边。
uniform vec3 tint = vec3(1.0);      // 天黑了桥本来乘什么
uniform float dusk = 0.0;           // 天黑几成。傍晚天和亮板都是橙的：板往白里偏，两头压得更暗
varying vec4 how;

void vertex() { how = COLOR; }

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	vec3 c = t.rgb * tint;
	float l = how.r * 2.0 - 1.0;
	vec3 hot = c * 2.7 + vec3(58.0, 32.0, 2.0) / 255.0;
	hot = min(mix(hot, vec3(255.0, 236.0, 164.0) / 255.0, how.b > 0.5 ? 0.42 : 0.24), vec3(255.0, 240.0, 172.0) / 255.0);
	hot = mix(hot, vec3(255.0, 250.0, 226.0) / 255.0, 0.55 * dusk);
	vec3 o = l >= 0.0 ? mix(c, hot, l) : c * (1.0 + (0.45 + 0.2 * dusk) * l);
	if (how.g > 0.5 && l > 0.0) o = min(o, vec3(250.0, 196.0, 92.0) / 255.0);
	COLOR = vec4(o, step(0.5, t.a) * how.a);
}
