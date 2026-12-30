shader_type canvas_item;
// 磨光楼面：人和墙只留很淡的一整片影子，一档一档，往下越来越淡，每五行错开一格。灯拉下来的长光已经画在墙图里了。
// 和 tools/oscar_terminal/shot1.py 的 reflect() 一个算法，只是隔几行取一次。
render_mode unshaded;
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float top = 241.0;
const vec2 RES = vec2(480.0, 270.0);

void fragment() {
	vec2 px = floor(SCREEN_UV * RES);
	vec3 base = texture(screen_tex, (px + 0.5) / RES).rgb * 255.0;
	float d = px.y - top;
	float band = mod(floor(d / 5.0), 4.0);
	float off = d > 5.0 ? (band == 1.0 ? 1.0 : band == 3.0 ? -1.0 : 0.0) : 0.0;
	vec3 sum = vec3(0.0);
	for (int i = -2; i <= 2; i++) {
		float w = float(3 - abs(i)) / 9.0;
		for (int j = 0; j < 7; j++) {
			vec2 at = vec2(clamp(px.x - off + float(i), 0.0, RES.x - 1.0), top - 33.0 + float(j) * 4.0);
			sum += texture(screen_tex, (at + 0.5) / RES).rgb * w / 7.0;
		}
	}
	sum *= 255.0;
	float fade = pow(max(0.0, 1.0 - d / 37.0), 1.3);
	vec3 r = floor(sum * 0.2 * fade / 6.0 + 0.5) * 6.0 * step(34.0, dot(sum, vec3(0.3, 0.59, 0.11)));
	COLOR = vec4(min(base + r * 0.7, 255.0) / 255.0, 1.0);
}
