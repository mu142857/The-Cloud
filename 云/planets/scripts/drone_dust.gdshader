shader_type canvas_item;
render_mode unshaded;
// 沙粒和灰离了地往上飘，远中近三层：飞碟越近飘得越高越密，它走远了一颗颗落回地上。灯里的发亮，灯外的是暗的。
// 一颗沙一个小方块，全在顶点里算：第几颗 → 哪一层、哪一列、第几颗。脚本每帧只推几个数。算法和 tools/drone_look.py 的 rise_ 一样。
#include "res://planets/scripts/drone.gdshaderinc"
uniform vec4 lay_a[3];        // 每层：隔多宽、一列几颗、飘多高、一颗活几秒
uniform vec3 lay_b[3];        // 每层：多大、多浓、从第几颗起
uniform vec2 near_far = vec2(60.0, 520.0);
uniform vec2 corner;          // 镜头左上角，世界坐标。这个节点就摆在这儿
uniform float home_x;
uniform vec2 her;
uniform vec4 bright : source_color;
uniform vec4 dim : source_color;
uniform float line_y[121];       // 从 corner.x 起每 4 像素一个：地在哪一行
varying flat vec4 ink;

float rnd(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

void vertex() {
	int n = float(INSTANCE_ID) >= lay_b[2].z ? 2 : float(INSTANCE_ID) >= lay_b[1].z ? 1 : 0;
	vec4 a = lay_a[n];
	vec3 b = lay_b[n];
	float id = float(INSTANCE_ID) - b.z;
	float c = floor((corner.x - home_x) / a.x) - 2.0 + floor(id / a.y);
	float s = mod(c, 97.0) * 7.0 + mod(id, a.y) * 131.0 + float(n) * 37.0;          // 数别太大，正弦在显卡上才准
	float u = clock / (a.w * (0.7 + 0.6 * rnd(s))) + rnd(s + 1.0);
	float g = fract(u);
	s += mod(floor(u), 61.0) * 5.3;
	float x = home_x + (c + rnd(s + 2.0)) * a.x;
	float near = 1.0 - smoothstep(near_far.x, near_far.y, abs(x - aim));
	float deep = clamp((near * 1.2 - rnd(s + 3.0)) * 5.0, 0.0, 1.0) * min(min(g * 6.0, (1.0 - g) * 3.0), 1.0) * b.y;
	float q = clamp((x - corner.x) / 4.0, 0.0, 119.9);
	float y = mix(line_y[int(q)], line_y[int(q) + 1], fract(q)) + 5.0 * rnd(s + 5.0) - a.z * (0.35 + 0.65 * rnd(s + 4.0)) * pow(g, 1.5) * pow(near, 0.8);
	x += (aim - x) * 0.22 * near * g * g + sin(g * 5.0 + s) * 2.5;
	if (abs(x - her.x) < 13.0 && y < her.y + 2.0 && y > her.y - 26.0) deep = 0.0;          // 不挡着她，眼睛才看得清
	float big = max(1.0, floor(b.x * (0.6 + 0.6 * rnd(s + 6.0)) + 0.5));
	bool shine = rnd(s + 7.0) < 0.15 || (power > 0.3 && beam(vec2(x, y)).x > 0.12);
	ink = vec4((shine ? bright : dim).rgb, deep);
	VERTEX = deep > 0.05 ? floor(vec2(x, y)) - corner + UV * vec2(big, min(big, 2.0)) : vec2(0.0);
}

void fragment() { COLOR = ink; }
