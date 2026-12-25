// 屋里哪儿有多亮。room_box = 那栋屋烘出来的图占哪个框（槐树下坐标）
uniform vec4 room_box = vec4(0.0);
uniform sampler2D room : filter_nearest;
uniform float dusk = 0.0;                     // 傍晚才点的灯，点上几成
uniform float window_light = 1.0;             // 从窗和门进来的天光还剩几成
// x 一直亮着的灯，y 傍晚才点的灯，z 窗和门进来的天光
vec3 room_at(vec2 p) {
	vec2 q = clamp(floor(p - room_box.xy), vec2(0.0), room_box.zw - 1.0);
	vec4 low = texelFetch(room, ivec2(q + vec2(0.0, room_box.w)), 0);
	return vec3(texelFetch(room, ivec2(q), 0).b, low.g, low.r);
}
float bright(vec2 p) {
	vec3 r = room_at(p);
	return clamp(max(max(r.x, r.y * dusk), r.z * window_light), 0.0, 1.0);
}
