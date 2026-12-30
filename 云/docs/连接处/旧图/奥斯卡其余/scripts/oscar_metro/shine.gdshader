shader_type canvas_item;
// 磨亮的地板：把上面的东西倒着映出来，越远越淡，一段段错开一格；灯底下拉成几条长光，湿的地方映得更清。
// 和 tools/oscar_car/shot.py 的 shine() 是同一套，改一处要改两处。铺在 y 231 到 270，近景之前画。
render_mode unshaded;
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float cam = 0.0;
uniform float power = 1.0;
uniform vec2 bulbs[4];           // 棚顶的灯：x、多亮
uniform vec3 pools[3];           // 湿的地方：x、半宽、往下第几行
const vec2 RES = vec2(480.0, 270.0);
const float TOP = 231.0;

vec3 seen(vec2 p) {
	return texture(screen_tex, (vec2(clamp(p.x, 0.0, 479.0), p.y) + 0.5) / RES).rgb * 255.0;
}

void fragment() {
	vec2 px = floor(SCREEN_UV * RES);
	float d = px.y - TOP;
	int band = int(d / 5.0);
	float off = d <= 4.0 || band % 2 == 0 ? 0.0 : (band % 4 == 1 ? 1.0 : -1.0);
	vec3 row = vec3(0.0);
	for (int i = -2; i <= 2; i++) {
		row += seen(vec2(px.x - off + float(i), 226.0 - d)) * (3.0 - abs(float(i)));
	}
	row /= 9.0;
	float x = px.x + cam + 0.5;
	float m = 0.30 * (1.0 - d / 58.0);
	for (int i = 0; i < 3; i++) {
		if (pools[i].y > 0.0) {
			vec2 e = vec2((x - pools[i].x) / pools[i].y, (d - pools[i].z) / (pools[i].y * 0.2));
			m = max(m, dot(e, e) < 1.0 ? 0.42 : 0.0);
		}
	}
	vec3 c = seen(px) * (1.0 - m * 0.9) + floor(row * m / 5.0 + 0.5) * 5.0;
	for (int i = 0; i < 4; i++) {
		int jag = (band + i) % 4;
		float wide = jag == 0 ? 0.5 : (jag == 2 ? 0.7 : 0.0);
		for (int j = 0; j < 3; j++) {
			vec4 s = j == 0 ? vec4(0.0, 7.0, 0.50, 38.0) : (j == 1 ? vec4(-13.0, 2.5, 0.30, 24.0) : vec4(15.0, 3.0, 0.34, 29.0));
			if (bulbs[i].y <= 0.0 || d >= s.w) {
				continue;
			}
			float u = d / s.w;
			float half_ = s.y * (1.0 - 0.25 * u) + wide;
			float e = abs(x - bulbs[i].x - s.x - off);
			float v = (e < half_ * 0.45 ? s.z : (e < half_ ? s.z * 0.5 : 0.0)) * pow(1.0 - u, 0.8) * bulbs[i].y * power;
			c += floor(v * 8.0 + 0.5) / 8.0 * vec3(112.0, 74.0, 34.0);
		}
	}
	COLOR = vec4(clamp(c, 0.0, 255.0) / 255.0, 1.0);
}
