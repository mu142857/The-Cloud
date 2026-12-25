shader_type canvas_item;
// 她的影子映在卖布的举起来的布上。盖在他身上的同一格图：只有手前面、腰以上、发灰发白的格子（布）才染，别的不画。
uniform float face = 1.0;         // 他脸朝哪
uniform vec2 foot = vec2(36.0, 64.0);   // 他脚底在这一格图里的哪儿
uniform vec2 head = vec2(24.0, -31.0);  // 影子的头：离他脚底往前多少、往上多少
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 p = (floor(at) + 0.5 - foot) * vec2(face, 1.0);
	vec4 c = texture(TEXTURE, UV);
	float lo = min(c.r, min(c.g, c.b));
	float hi = max(c.r, max(c.g, c.b));
	bool cloth = c.a > 0.5 && p.x > 6.0 && p.y < -17.0 && lo > 0.43 && hi - lo < 0.17;
	vec2 d = p - head;
	bool in_head = dot(d, d) < 56.0;
	bool in_body = d.y > 0.0 && abs(d.x) < 7.0 + 0.35 * d.y;
	COLOR = vec4(0.30, 0.18, 0.17, cloth && (in_head || in_body) ? 0.58 : 0.0);
}
