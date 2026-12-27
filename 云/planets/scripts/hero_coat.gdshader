shader_type canvas_item;
render_mode unshaded;
// 主角的帽子、脸、大衣。原图是 art/hero/hero.png 的一格，整行整列地挪，像素不缩放、不旋转。铺满 184×150 的画布，反着推：画布上这一格是原图哪一格。
//   sway push  下摆往旁边甩、哪边有触手伸出去就被顶开     puff  往下掉时下摆被风兜开
//   lean       上坡往前压、下坡往后坐                      sit   坐低几格：大衣叠掉几行
//   collar     远处那片领子被风掀开几格（负的是压回去），越靠领尖越多
//   tag        帽檐上那块小牌子往旁边荡几格。帽子动它总跟着
//   hat        帽子慢半拍，比头高（低）几格、偏几格
// 帽子的像素透明度是 254 / 255，小牌子是 253 / 255，靠这个认。
uniform sampler2D sheet : filter_nearest;
uniform vec3 place;             // 这一格的左上角落在画布哪里；朝左是 1
uniform vec2 cell = vec2(0.0);  // 第几列、第几行
uniform float sway = 0.0;
uniform vec2 push = vec2(0.0);
uniform float puff = 0.0;
uniform float lean = 0.0;
uniform float sit = 0.0;
uniform vec2 hat = vec2(0.0);
uniform float collar = 0.0;
uniform float tag = 0.0;
uniform float fold[7];          // 叠掉哪几行，从小到大，没有的写 999
uniform sampler2D data : filter_nearest;      // 和 hero_legs 同一张，第 1 行的第三个数 = 这一列跟着坡挪几格
uniform float bend = 1.0;       // 跟着坡挪几成
const vec2 SIZE = vec2(80.0, 76.0);
const float UP = 4.0;           // 格子上面多留的几行

float away(float v) { return v < 0.0 ? -floor(0.5 - v) : floor(v + 0.5); }

// q：坐低、往前倾以后的那张图上的一点（行从原图的第 0 行算）
vec4 body(vec2 q) {
	float r = q.y - sit;
	if (sit > 0.0) {
		if (r < 0.0) return vec4(0.0);
		for (int i = 0; i < 7; i++) if (r >= fold[i]) r += 1.0;
	} else r = q.y;
	if (r < -UP || r >= SIZE.y - UP) return vec4(0.0);
	float x = q.x;
	if (r < 50.0) x -= away(lean * clamp((50.0 - r) / 28.0, 0.0, 1.0));
	if (r >= 24.0 && r <= 32.0 && x >= 47.0) {                     // 领子：领尖往外伸，空出来的用领根那一列补，不会有洞
		float w = away(collar * clamp((32.0 - r) / 4.0, 0.0, 1.0));
		x = max(x - w, 47.0);
	}
	if (puff > 0.5) {
		if (r == 53.0) return vec4(0.0);
		if (r >= 48.0 && r < 53.0) {
			float w = min(puff, floor((r - 46.0) / 2.0));
			x = x < 39.0 - w ? x + w : x < 39.0 ? 38.0 : x < 39.0 + w ? 39.0 : x - w;
		}
	}
	float t = clamp((r - 41.0) / 13.0, 0.0, 1.0);
	float side = clamp((x - 39.0) / 12.0, -1.0, 1.0);
	x -= floor(sway * t * t + 0.5) + sign(side) * floor(abs(side) * (side < 0.0 ? push.x : push.y) * 2.4 * t * t + 0.5);
	if (x < 0.0 || x >= SIZE.x) return vec4(0.0);
	return texelFetch(sheet, ivec2(cell * SIZE + vec2(x, r + UP)), 0);
}
bool brim(vec4 c) { return c.a > 0.994 && c.a < 0.998; }
bool is_tag(vec4 c) { return c.a > 0.5 && c.a < 0.994; }

void fragment() {
	vec2 p = floor(UV * vec2(184.0, 150.0));
	p.y -= floor(texelFetch(data, ivec2(int(clamp(p.x, 0.0, 183.0)), 1), 0).z * bend + 0.5);
	p -= place.xy;
	if (place.z > 0.5) p.x = SIZE.x - 1.0 - p.x;
	p.y -= UP;
	vec4 c = body(p - hat - vec2(tag, 0.0));
	if (!is_tag(c)) {
		c = body(p - hat);
		if (is_tag(c)) c = vec4(0.0);
		if (!brim(c)) {
			c = body(p);
			if (brim(c)) {                                         // 帽子挪开露出来的地方：下面是脸的用脸补上
				c = vec4(0.0);
				if (p.y >= 13.0 + max(sit, 0.0)) {
					for (int k = 1; k < 7; k++) {
						vec4 e = body(p + vec2(0.0, float(k)));
						if (!brim(e) && !is_tag(e)) { c = e; break; }
					}
				}
			} else if (is_tag(c)) {                                // 牌子挪开露出来的地方：两边都是身子才补，悬空的就空着
				vec4 a = vec4(0.0);
				vec4 e = vec4(0.0);
				for (int k = 1; k < 4; k++) {
					if (a.a < 0.5) a = body(p - vec2(float(k), 0.0));
					if (is_tag(a)) a = vec4(0.0);
					if (e.a < 0.5) e = body(p + vec2(float(k), 0.0));
					if (is_tag(e)) e = vec4(0.0);
				}
				c = a.a > 0.998 && e.a > 0.998 ? a : vec4(0.0);
			}
			if (c.a < 0.5 && abs(tag) > 1.5) {                     // 荡到两格：绳头多出一格，还连着
				vec2 s = p - hat - vec2(sign(tag), 0.0);
				if (is_tag(body(s + vec2(0.0, 1.0)))) {
					vec4 e = body(s);
					if (brim(e)) c = e;
				}
			}
		}
	}
	COLOR = c.a > 0.5 ? vec4(c.rgb, 1.0) : vec4(0.0);
}
