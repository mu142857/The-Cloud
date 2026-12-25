// 屋里哪儿有多亮。room_box = 那栋屋烘出来的图占哪个框（槐树下坐标）
uniform vec4 room_box = vec4(0.0);
uniform sampler2D room : filter_nearest;
uniform float dusk = 0.0;                     // 傍晚才点的灯，点上几成
uniform float window_light = 1.0;             // 从窗和门进来的天光还剩几成
uniform float lamp_fall = 1.0;                // 傍晚才点的灯，离远了暗得多快。墙和人一起
// x 一直亮着的灯，y 傍晚才点的灯，z 窗和门进来的天光
vec3 room_at(vec2 p) {
	vec2 q = clamp(floor(p - room_box.xy), vec2(0.0), room_box.zw - 1.0);
	vec4 low = texelFetch(room, ivec2(q + vec2(0.0, room_box.w)), 0);
	return vec3(texelFetch(room, ivec2(q), 0).b, pow(min(low.g * 1.1, 1.0), lamp_fall), low.r);
}
float bright(vec2 p) {
	vec3 r = room_at(p);
	return clamp(max(max(r.x, r.y * dusk), r.z * window_light), 0.0, 1.0);
}
// 光柱从画里拿掉了的几间（taowa.json「束」）：天的早晚着色器照着画，起落点跟着走，人走进去身上也亮
uniform int beams = 0;
uniform vec4 beam_line[3];                    // 起 x、起 y、落 x、落 y，屋子自己图里的坐标
uniform vec4 beam_look[3];                    // 起宽（负 = 从侧墙的窗横着进来）、落宽、多亮（负 = 从楼板缝漏下来，断成三条）、落地光斑半宽
uniform vec3 daylight = vec3(1.0);            // 太阳光这会儿的颜色
// 人站的这一点在不在光柱里、多亮。和 云/tools/sand_town/街影/屋里的人.py 的 束里() 一样
float shaft_at(vec2 p) {
	vec2 q = p - room_box.xy - vec2(30.0);
	float o = 0.0;
	for (int i = 0; i < beams; i++) {
		vec4 l = beam_line[i];
		vec4 k = beam_look[i];
		vec2 way = l.zw - l.xy;
		float far = length(way);
		if (far <= 1.0) continue;                 // 起落在一处的只有地上的光斑
		vec2 u = way / far;
		bool side = k.x < 0.0;
		float t = side ? dot(q - l.xy, u) / far : (q.y - l.y) / max(way.y, 1.0);
		float d = side ? (q.y - l.y) * u.x - (q.x - l.x) * u.y : q.x - (l.x + way.x * t);
		if (t >= 0.0 && t <= (side ? 1.02 : 1.27) && abs(d) < mix(abs(k.x), k.y, clamp(t, 0.0, 1.0)) * 0.5) o = max(o, abs(k.z));
	}
	return floor(o * 6.0 + 0.5) / 6.0;
}
