shader_type canvas_item;
// 她的影子映在卖布的举起来的布上。盖在他身上的同一格图：只有腰以上、发灰发白的格子（布）才染，别的不画。
// 影子的形状 = 她这会儿那一格图的轮廓，缩小了贴到布上，脚踩着布的下边。
uniform float face = 1.0;                       // 他脸朝哪
uniform vec2 foot = vec2(36.0, 64.0);           // 他脚底在这一格图里的哪儿
uniform float back = 6.0;                       // 布最靠后到他脚底往前几像素（负的 = 身后）
uniform float hem = -17.0;                      // 布的下边。露着眼睛的时候高一点，别染到眼白
uniform sampler2D her : filter_nearest;
uniform vec4 cell = vec4(0.0);                  // 她那一格在图里：左上角、宽高
uniform float flip = 0.0;
uniform vec2 her_at = vec2(0.0);                // 影子的脚底离他脚底多少，世界方向
uniform vec2 corner = vec2(0.0);                // 那一格的左上角离她脚底多少
uniform float small = 0.52;                     // 影子是她的几成大：整个人要装得进一块布
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 w = floor(at) + 0.5 - foot;
	vec4 c = texture(TEXTURE, UV);
	float lo = min(c.r, min(c.g, c.b));
	float hi = max(c.r, max(c.g, c.b));
	bool cloth = c.a > 0.5 && w.x * face > back && w.y < hem && lo > 0.43 && hi - lo < 0.21;
	vec2 q = (w - her_at) / small - corner;
	bool inside = q.x >= 0.0 && q.y >= 0.0 && q.x < cell.z && q.y < cell.w;
	if (flip > 0.5) q.x = cell.z - q.x;
	float a = inside ? texelFetch(her, ivec2(floor(cell.xy + q)), 0).a : 0.0;
	COLOR = vec4(0.30, 0.18, 0.17, cloth && a > 0.5 ? 0.58 : 0.0);
}
