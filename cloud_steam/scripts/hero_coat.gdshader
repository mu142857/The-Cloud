shader_type canvas_item;
render_mode unshaded;
// 主角的帽子、脸、大衣。原图是 art/hero/hero.png 的一格，整行整列地挪，像素不缩放、不旋转。铺满 184×150 的画布，反着推：画布上这一格是原图哪一格。
//   sway push  下摆往旁边甩、哪边有触手伸出去就被顶开     puff  往下掉时下摆被风兜开
//   lean       上坡往前压、下坡往后坐                      sit   坐低几格：大衣叠掉几行
//   hat        帽子慢半拍，比头高（低）几格、偏几格
// 帽子的像素透明度是 254 / 255，靠这个认。
uniform sampler2D sheet : filter_nearest;
uniform vec3 place;             // 这一格的左上角落在画布哪里；朝左是 1
uniform vec2 cell = vec2(0.0);  // 第几列、第几行
uniform float sway = 0.0;
uniform vec2 push = vec2(0.0);
uniform float puff = 0.0;
uniform float lean = 0.0;
uniform float sit = 0.0;
uniform vec2 hat = vec2(0.0);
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
bool brim(vec4 c) { return c.a > 0.5 && c.a < 0.998; }

void fragment() {
	vec2 p = floor(UV * vec2(184.0, 150.0));
	p.y -= floor(texelFetch(data, ivec2(int(clamp(p.x, 0.0, 183.0)), 1), 0).z * bend + 0.5);
	p -= place.xy;
	if (place.z > 0.5) p.x = SIZE.x - 1.0 - p.x;
	p.y -= UP;
	vec4 c = body(p - hat);
	if (!brim(c)) {
		c = body(p);
		if (brim(c)) {                                             // 帽子挪开露出来的地方：下面是脸的用脸补上
			c = vec4(0.0);
			if (p.y >= 13.0 + max(sit, 0.0)) {
				for (int k = 1; k < 7; k++) {
					vec4 e = body(p + vec2(0.0, float(k)));
					if (!brim(e)) { c = e; break; }
				}
			}
		}
	}
	COLOR = c.a > 0.5 ? vec4(c.rgb, 1.0) : vec4(0.0);
}
