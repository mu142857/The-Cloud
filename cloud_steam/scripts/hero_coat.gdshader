shader_type canvas_item;
render_mode unshaded;
// 主角的帽子、脸、大衣。原图是 art/hero/hero.png 的一格，整行整列地挪，像素不缩放、不旋转。铺满 184×150 的画布，反着推：画布上这一格是原图哪一格。
//   sway push  下摆往旁边甩、哪边有触手伸出去就被顶开     puff  往下掉时下摆被风兜开
//   lean       上坡往前压、下坡往后坐                      sit   坐低几格：大衣叠掉几行
//   collar     远处那片领子被风掀开几格（负的是压回去），越靠领尖越多
//   tag        帽檐上那块小牌子往旁边荡几格、跟着帽子上下几格、荡得大的时候绳头往哪边弯。全是 0 就照原图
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
uniform float collar = 0.0;
uniform vec3 tag = vec3(0.0);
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
bool same(vec4 c, vec3 k) {
	vec3 d = abs(c.rgb * 255.0 - k);
	return max(d.x, max(d.y, d.z)) < 1.5;
}
// q 在不在牌子那一小块地方（免得把手套、帽子认成牌子）
bool by_tag(vec2 q) {
	q -= vec2(away(lean), max(sit, 0.0));
	return q.x >= 50.0 && q.x <= 54.0 && q.y >= 9.0 && q.y <= 23.0;
}
bool is_tag(vec2 q) {
	if (!by_tag(q)) return false;
	vec4 c = body(q);
	return c.a > 0.998 && (same(c, vec3(221.0, 211.0, 191.0)) || same(c, vec3(138.0, 44.0, 64.0)));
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
	if (dot(tag, tag) > 0.5) {
		vec2 q = p - tag.xy;
		vec2 s = p - hat - vec2(tag.z, 0.0);
		if (is_tag(q)) c = body(q);
		else {
			if (by_tag(p) && !brim(body(p - hat)) && (is_tag(p) || brim(body(p)))) c = vec4(0.0);      // 原来的牌子、绳头擦掉，也别让补脸的那几格把它抄上来
			if (c.a < 0.5 && tag.z != 0.0 && is_tag(s + vec2(0.0, 1.0)) && by_tag(s) && same(body(s), vec3(149.0, 138.0, 144.0))) c = body(s);      // 绳头多出一格，和荡开的牌子还连着
		}
	}
	COLOR = c.a > 0.5 ? vec4(c.rgb, 1.0) : vec4(0.0);
}
