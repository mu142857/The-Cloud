shader_type canvas_item;
// 商业城的湿地：街面往下 23 行。积水是一汪一汪扁的，里头照得清楚，轻轻错开；汪和汪之间是湿石板，只有淡淡一层，竖着拖长。
// 和 tools/oscar_mall/comp.py 的 wet() 是同一套，改一处要改两处。铺满一屏，不在湿地上的像素不画。
render_mode unshaded;

uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform vec3 strips[5];            // 每条湿地：左、右、脚底 y（世界坐标）
uniform vec2 cam = vec2(0.0);      // 镜头左上角
uniform float clock = 0.0;

const vec2 RES = vec2(480.0, 270.0);
const float DEEP = 23.0;

vec3 seen(vec2 p) { return texture(screen_tex, (clamp(p, vec2(0.0), RES - 1.0) + 0.5) / RES).rgb * 255.0; }

float pond(float wx, float d, float level) {
	float e = abs(d - 11.5) / 11.5;
	return step(0.0001, sin(wx * 0.023 + level * 0.7) + 0.8 * sin(wx * 0.0141 + level * 1.3) - e * e * 1.3 + 0.45 + 0.12 * sin(wx * 0.31 + d));
}

void fragment() {
	vec2 px = floor(SCREEN_UV * RES);
	vec2 at = px + cam;
	float level = -1.0;
	for (int i = 0; i < 5; i++) {
		if (at.x >= strips[i].x && at.x < strips[i].y && at.y > strips[i].z && at.y <= strips[i].z + DEEP) level = strips[i].z;
	}
	float ground = level - cam.y;
	if (level < 0.0 || ground < 2.0) {
		COLOR = vec4(0.0);
	} else {
		float d = at.y - level;
		float inside = pond(at.x, d, level);
		float edge = inside * (1.0 - pond(at.x - 1.0, d, level) * pond(at.x + 1.0, d, level));
		float band = floor(d / 3.0);
		float off = floor(sin(band * 2.1 + clock * 1.4) * (0.5 + d * 0.07) + 0.5);
		float sy = max(0.0, floor(ground + 1.0 - d * (1.5 + d * 0.10) + 0.5));
		vec3 q;
		if (inside > 0.5) {
			q = seen(vec2(px.x + off, sy));
		} else {
			float x3 = floor(at.x / 3.0) * 3.0 + 1.0 - cam.x;      // 竖条跟着地面，不跟着屏幕
			q = (seen(vec2(x3, sy)) + seen(vec2(x3, max(0.0, sy - 9.0)))) * 0.5;
		}
		float lit = dot(q, vec3(0.30, 0.59, 0.11));
		float k = mix(0.34 - d * 0.008, 0.92 - d * 0.014, inside) * (lit > 60.0 ? 1.12 : 1.0);
		vec3 base = seen(px) * mix(0.80, 0.30, inside);
		COLOR = vec4(clamp(floor((base + q * k + edge * 6.0) / 5.0 + 0.5) * 5.0, 0.0, 255.0) / 255.0, 1.0);
	}
}
