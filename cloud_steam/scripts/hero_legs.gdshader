shader_type canvas_item;
render_mode unshaded;
// 主角的六条触手，铺满 184×150 的画布，一次画完。每条是一串点（hero_body.gd 的 tube()），这里挑离得最近的一段，按圆筒上色。整像素、硬边。
const int P = 28;
const vec3 SKIN[6] = { vec3(0.2902, 0.1333, 0.2039), vec3(0.4196, 0.1843, 0.2353), vec3(0.5490, 0.2510, 0.2510), vec3(0.6627, 0.3333, 0.2471), vec3(0.7608, 0.4275, 0.2941), vec3(0.8431, 0.5412, 0.3686) };
const vec3 CUP = vec3(0.8745, 0.6471, 0.5098);          // 吸盘
const vec3 SUN_SIDE = vec3(-0.502, -0.622, 0.602);
uniform vec4 pts[168];          // x、y、多粗、离根多长 + 1（绕到梯子后面的是负的）
uniform vec4 leg[6];            // 远排是 1、总长、哪里许画（0 下摆以下，下摆外边再宽一点；1 只有下摆以下；2 根上三分之一在下摆以下；3 都画；4 = 0 加 2）、画不画
uniform vec4 box[6];            // 每条占哪一块：左、上、右、下
uniform vec4 order_a = vec4(0.0, 1.0, 2.0, 3.0);         // 谁先画
uniform vec2 order_b = vec2(4.0, 5.0);
uniform int first = 0;
uniform int last = 6;
uniform float hem = 87.0;       // 下摆在第几行
uniform bool cut = false;       // 陷进地里的切掉
uniform float ground[184];      // 每一列地面在第几行
uniform float warp[184];        // 缩成一团的时候，一列一列跟着坡挪几格
uniform vec4 ladder = vec4(0.0);          // 梯子正中、立杆离正中多远、有没有
uniform float rungs[12];

vec3 paint(vec2 w, float s, vec4 q, float y, float x) {
	float hi = q.x > 0.5 ? 4.0 : 5.0;
	float u = s / max(q.y, 1.0);
	float z = sqrt(max(0.0, 1.0 - dot(w, w)));
	float lv = clamp(floor((w.x * SUN_SIDE.x + w.y * SUN_SIDE.y + z * SUN_SIDE.z + 0.55) / 1.5 * hi + 0.5), 0.0, hi);
	if (y < hem + 2.0 && abs(x - 92.0) < 13.0) lv -= 1.0;           // 大衣罩着的那一圈
	if (w.y > 0.62 && u > 0.4) lv -= 1.0;                          // 压着地的那一边没有光
	if (q.x < 0.5 && u > 0.35 && mod(s, 4.0) < 0.8 && w.y > 0.35 && w.y < 0.95) return CUP;
	return SKIN[int(clamp(lv, 0.0, 5.0))];
}

void fragment() {
	vec2 p = floor(UV * vec2(184.0, 150.0));
	int col = int(clamp(p.x, 0.0, 183.0));
	float ground_y = ground[col];
	p.y -= warp[col];
	vec4 c = vec4(0.0);
	for (int n = first; n < last; n++) {
		int i = int((n < 4 ? order_a[n] : order_b[n - 4]) + 0.5);
		vec4 q = leg[i];
		vec4 b = box[i];
		if (q.w < 0.5 || p.x < b.x || p.y < b.y || p.x > b.z || p.y > b.w) continue;
		float near_f = 1.0001;
		float near_b = 1.0001;
		vec3 at_f = vec3(0.0);
		vec3 at_b = vec3(0.0);
		vec4 a = pts[i * P];
		for (int k = 1; k < P; k++) {
			vec4 e = pts[i * P + k];
			vec2 d = e.xy - a.xy;
			float t = clamp(dot(p - a.xy, d) / max(dot(d, d), 0.0001), 0.0, 1.0);
			vec2 w = (p - a.xy - d * t) / mix(a.z, e.z, t);
			float m = length(w);
			bool behind = (t < 0.5 ? a.w : e.w) < 0.0;
			float s = mix(abs(a.w), abs(e.w), t) - 1.0;
			if (behind) { if (m < near_b) { near_b = m; at_b = vec3(w, s); } }
			else if (m < near_f) { near_f = m; at_f = vec3(w, s); }
			a = e;
		}
		if (near_b <= 1.0 && p.y >= hem) {                            // 绕到后面的半圈：暗一档，被木头挡住
			bool wood = false;
			if (ladder.w > 0.5) {
				float off = abs(p.x - ladder.x);
				wood = abs(off - ladder.y) <= 1.5;
				if (i != 4 && off < ladder.y) for (int k = 0; k < 12; k++) wood = wood || abs(p.y - rungs[k] - 0.5) < 1.2;
			}
			if (!wood) c = vec4(paint(at_b.xy, at_b.z, q, p.y, p.x) * 0.74, 1.0);
		}
		if (near_f <= 1.0) {
			bool side = (q.z < 0.5 || q.z > 3.5) && abs(p.x - 92.0) > 12.0 && p.y >= hem - 15.0;
			bool ok = p.y >= hem || side || (q.z > 2.5 && q.z < 3.5) || (q.z > 1.5 && at_f.z > q.y * 0.34);
			if (ok) c = vec4(paint(at_f.xy, at_f.z, q, p.y, p.x), 1.0);
		}
	}
	if (cut && floor(UV.y * 150.0) > ground_y) c.a = 0.0;          // 只咬住地面一格
	COLOR = c;
}
