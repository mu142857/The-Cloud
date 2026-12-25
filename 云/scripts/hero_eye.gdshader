shader_type canvas_item;
// 主角的一只大眼睛，现画：眼白、横瞳孔、眼皮、泪光。一格一格算，没有半透明，颜色都是 tools/hero_art.py 的色阶。
// 坐标以眼睛中心为原点，单位是立绘的一个像素。

uniform vec2 size = vec2(44.0, 40.0);
uniform vec2 center = vec2(22.0, 20.0);
uniform vec2 ball = vec2(14.0, 11.4);      // 眼球半宽半高
uniform float side = -1.0;                 // -1 近的那只，1 远的那只
uniform float lid = -0.1;                  // 上眼皮盖到哪：-1 全睁，1 全闭
uniform float low = 0.0;                   // 下眼皮往上挤多少 0~1
uniform float slant = 0.3;                 // 眼皮往鼻梁斜
uniform float tilt = 0.0;                  // 头歪的斜率
uniform vec2 look = vec2(1.6, 1.2);        // 眼珠偏到哪
uniform vec2 pup = vec2(6.4, 3.4);         // 横瞳孔半宽半高
uniform float heart = 0.0;                 // 1 = 瞳孔变成心
uniform float tear = 0.0;
uniform float smile = 0.0;                 // 闭着眼时那道弯：1 往上弯（笑），0 往下弯（眨眼）

const vec3 SKIN[4] = {vec3(0.290, 0.133, 0.204), vec3(0.420, 0.184, 0.235), vec3(0.549, 0.251, 0.251), vec3(0.663, 0.333, 0.247)};
const vec3 WHITE[4] = {vec3(0.553, 0.416, 0.361), vec3(0.788, 0.663, 0.533), vec3(0.925, 0.851, 0.698), vec3(0.973, 0.937, 0.831)};
const vec3 IRIS[4] = {vec3(0.416, 0.204, 0.125), vec3(0.659, 0.373, 0.141), vec3(0.863, 0.588, 0.196), vec3(0.961, 0.788, 0.361)};
const vec3 INK = vec3(0.118, 0.078, 0.141);
const vec3 WET[2] = {vec3(0.725, 0.776, 0.784), vec3(0.902, 0.925, 0.875)};

bool ell(vec2 p, vec2 c, vec2 r) {
	vec2 q = (p - c) / r;
	return dot(q, q) <= 1.0;
}

void fragment() {
	vec2 p = floor(UV * size) - center;
	p.y -= p.x * tilt;
	if (!ell(p, vec2(0.0), ball)) {
		discard;
	}
	vec3 c = WHITE[2];
	float cut = lid * ball.y - p.x * side * slant * (1.0 - smoothstep(0.6, 1.0, lid));
	float bot = ball.y * (1.0 - low * 0.75) + p.x * p.x / (ball.x * ball.x) * ball.y * low * 0.5;
	if (!ell(p, vec2(0.0, -2.0), ball)) {
		c = WHITE[1];
	}
	if (p.y < cut + 5.5) {                                   // 眼皮的影子落在眼白上
		c = c == WHITE[1] ? WHITE[0] : WHITE[1];
	}
	const float IR = 9.6;
	if (ell(p, look, vec2(IR))) {
		c = IRIS[1];
	}
	if (ell(p, look + vec2(0.0, 1.0), vec2(IR - 1.5, IR - 1.8))) {
		c = IRIS[2];
	}
	if (ell(p, look + vec2(1.0, 4.0), vec2(IR - 4.0, IR - 5.4))) {
		c = IRIS[3];
	}
	vec2 d = abs(p - look) / pup;
	bool in_pup = pow(d.x, 2.8) + pow(d.y, 2.4) <= 1.0;
	if (heart > 0.5) {
		vec2 h = vec2(abs(p.x - look.x), look.y + 1.0 - p.y) / (pup.x * 0.93);
		float v = h.y * 1.1 - 0.72 * sqrt(h.x);
		in_pup = h.x * h.x + v * v <= 0.85;
	}
	if (in_pup) {
		c = INK;
	}
	float hy = max(look.y - 3.0, cut + 3.6 );
	if (ell(p, vec2(look.x - 4.0, hy), vec2(1.9, 1.6))) {
		c = WHITE[3];
	}
	if (tear > 0.5) {
		if (ell(p, vec2(side * 3.0, ball.y - 1.4), vec2(4.0, 2.0))) {
			c = WET[0];
		}
		if (ell(p, vec2(side * 3.0 - 1.0, ball.y - 1.8), vec2(1.6, 0.9))) {
			c = WET[1];
		}
	}
	// 眼皮：上半截在帽檐影子里，近的那只下半截照得到一点光
	vec3 up = SKIN[1];
	vec3 dn = side < 0.0 ? SKIN[2] : SKIN[1];
	if (p.y > bot) {
		c = p.y < bot + 1.0 ? SKIN[0] : dn;
	}
	if (p.y < cut + 2.0) {
		c = p.y < cut ? up : SKIN[0];
	}
	if (lid > 0.8) {                                         // 闭上了：一整块眼皮，一道弯
		float u = p.x / ball.x;
		float y0 = smile > 0.5 ? -2.0 + u * u * 7.0 : 5.0 - u * u * 6.0;
		c = p.y > y0 + 1.0 ? dn : up;
		if (abs(p.y - y0) < 1.0) {
			c = SKIN[0];
		}
	}
	COLOR = vec4(c, 1.0);
}
