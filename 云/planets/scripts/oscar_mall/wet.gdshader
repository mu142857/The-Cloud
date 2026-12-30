shader_type canvas_item;
// 商业城的湿石板：把亮的东西原色倒过来，压暗几档，不和石头混色（混了会发绿发灰）；一段一段左右错开，石缝和镶的金线照样看得见。
// 和 tools/oscar_look/stage.py 的 wet() 是同一套，改一处要改两处。铺满一屏，不在湿地上的像素不画。
render_mode unshaded;

uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform vec4 strips[8];            // 每条湿地：左、右、脚底 y（世界坐标）、往下几行；用不到的填 0
uniform vec2 cam = vec2(0.0);      // 镜头左上角
uniform float clock = 0.0;

const vec2 RES = vec2(480.0, 270.0);
const vec3 LUM = vec3(0.30, 0.59, 0.11);
const vec3 TINT = vec3(1.08, 0.90, 0.84);   // 沉下去的金色往铜红走，不发绿
const float STONE = 60.0;          // 石板自己的亮度（最靠里那条亮边是 94）：离它远的是站在前面的东西，不盖

vec3 seen(vec2 p) { return texture(screen_tex, (clamp(p, vec2(0.0), RES - 1.0) + 0.5) / RES).rgb * 255.0; }

void fragment() {
	vec2 px = floor(SCREEN_UV * RES);
	vec2 at = px + cam;
	vec4 s = vec4(0.0);
	// q.g > q.r * 0.52：只映灯、金和亮石头，楼缝里漏下来的一丝红天不映，不然地上落几粒孤零零的红点
	for (int i = 0; i < 8; i++) {
		if (at.x >= strips[i].x && at.x < strips[i].y && at.y >= strips[i].z + 2.0 && at.y < strips[i].z + strips[i].w) s = strips[i];
	}
	COLOR = vec4(0.0);
	float ground = s.z - cam.y;
	if (s.w > 0.0 && ground >= 4.0 && ground <= 268.0) {
		float d = at.y - s.z;
		float squash = min(s.w > 30.0 ? 1.7 : 2.2, (ground - 2.0) / s.w);
		float row = floor(ground - 1.0 - (d - 1.0) * squash);
		float off = floor(sin(floor(d / 3.0) * 1.7 + clock * 1.3) * (0.5 + d * 0.05) + 0.5);
		float f = 0.74 - d / s.w * 0.26;
		float base = dot(seen(px), LUM);
		float need = max(base + 5.0, 43.0 + (mod(d, 7.0) > 5.5 ? 38.0 : 0.0));
		if (row >= 1.0 && abs(base - (d < 3.0 ? 94.0 : STONE)) < 26.0) {
			vec3 q = vec3(0.0);
			int run = 0;                       // 左右连着多少格也够亮：太碎的不照
			bool open_l = true;
			bool open_r = true;
			for (int k = 0; k < 4; k++) {
				vec3 r = max(seen(vec2(px.x + off + float(k), row)), seen(vec2(px.x + off + float(k), row - 1.0)));
				open_r = open_r && dot(r, LUM) * f > need;
				if (open_r) run++;
				if (k == 0) { q = r; continue; }
				vec3 l = max(seen(vec2(px.x + off - float(k), row)), seen(vec2(px.x + off - float(k), row - 1.0)));
				open_l = open_l && dot(l, LUM) * f > need;
				if (open_l && run > 0) run++;
			}
			if (run >= 4 && q.g > q.r * 0.52 && dot(q, LUM) * f > need) COLOR = vec4(clamp(floor(q * f * TINT / 9.0 + 0.5) * 9.0, 0.0, 255.0) / 255.0, 1.0);
		}
	}
}
