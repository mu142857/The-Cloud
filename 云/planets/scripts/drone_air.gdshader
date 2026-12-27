shader_type canvas_item;
render_mode unshaded;
// 飞碟来了，颜色从它那一头开始抽走，暖黄褪成灰褐；只有它的灯底下还有颜色。盖一屏，读的是已经画好的画面。算法和 tools/drone_look.py 的 drain 一样。
#include "res://planets/scripts/drone.gdshaderinc"
uniform float eyed = 1.0;                      // 0 = 栽下来了（drone.gd 的 DOWN）：眼睛没了，那一小圈不再留着亮
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float much = 0.0;     // 有多近，0～1
uniform float blink = 0.0;    // 铃响那一下整屏暗几成，像灯泡闪了一下。灯底下和她身上也一起暗
uniform float spread = 1.75;
uniform float reach = 560.0;
uniform float hard = 1.35;    // 灰的那一份明暗拉开多少
uniform vec3 ash;
uniform float drained = 0.94;
uniform float near_dark = 0.34;
uniform float corners = 0.4;
uniform float kept = 0.95;
uniform float bright_kept = 0.4;           // 最亮的边留几成暖
uniform vec2 ebb_by = vec2(0.6, 0.5);
uniform float ebb = 0.0;      // 0 它在来，1 它在走。走的时候从远处、从天上先流回来，最后才是她脚边
uniform vec2 her;             // 她脚底，世界坐标
uniform float her_kept = 0.8; // 她身上的颜色留几成：一眼认得出哪个是她
uniform vec2 corner;          // 镜头左上角，世界坐标
uniform float way = -1.0;     // 往哪边飞
uniform float dark = 1.0;     // 大影子有几成。灯关着飞回去的时候没有
uniform vec3 shade_by;        // 大影子：每样颜色剩几成
uniform vec4 shade_size = vec4(390.0, 150.0, 105.0, 46.0);          // 前头伸多远、后头伸多远、往地里多深、往地上爬多高
uniform float shade_soft = 120.0;
uniform float shade_full = 0.07;
uniform float shade_dim = 0.35;            // 颜色抽走的地方，影子只留几成，不然太黑
uniform float line_y[121];       // 从 corner.x 起每 4 像素一个：地在哪一行
uniform float line_top[121];      // 顶在哪一行，0 = 没有
varying vec2 at;

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

// 先压过来的大影子：一大块软的暗，前沿毛毛的，贴着地面高低走，爬上地上的货包、罐子，不盖天。比机身早一秒半
float shade(vec2 p, float lum, float here) {
	float q = clamp((p.x - corner.x) / 4.0, 0.0, 119.9);
	int i = int(q);
	float f = mix(line_y[i], line_y[i + 1], fract(q));
	float top = line_top[i];
	float u = (p.x - aim) * way;
	float n = murk(vec2(p.x / 34.0 + clock * 0.2, p.y / 13.0)) * 0.7 + murk(vec2(p.x / 9.0, p.y / 5.0 + clock * 0.3)) * 0.3;
	float e = 1.0 - smoothstep(-shade_soft, 0.0, abs(u) - (u > 0.0 ? shade_size.x : shade_size.y) + (n - 0.5) * 60.0);
	float on = p.y >= f ? 1.0 - smoothstep(0.25, 1.0, (p.y - f) / shade_size.z) : smoothstep(-shade_size.w, -shade_size.w * 0.4, p.y - f) * (1.0 - smoothstep(0.6, 0.76, lum));
	if (top > 0.0 && p.y > top - 1.0 && p.y < top + 7.0) on = 1.0;
	return steps_of(e * on * smoothstep(0.0, shade_full, much), 10.0) * (1.0 - (1.0 - shade_dim) * here);
}

void fragment() {
	vec2 p = floor(at) + 0.5;
	vec3 c = texture(screen_tex, SCREEN_UV).rgb;
	float d = length((p - lens) * vec2(1.0, 0.8));
	float flow = much * spread - d / reach;
	float here = smoothstep(0.0, 1.0, (flow - 0.5) * (1.0 + ebb_by.x * ebb) + 0.5 - ebb_by.y * ebb * smoothstep(0.0, 170.0, her.y - p.y));
	float lum = clamp(dot(c, vec3(0.3, 0.59, 0.11)), 0.0, 1.0);
	vec3 pale = pow(lum, hard) * ash;
	pale = mix(pale, c, bright_kept * smoothstep(0.78, 0.95, lum));
	vec3 o = mix(c, pale, here * drained) * (1.0 - (1.0 - shade_by) * shade(p, lum, here) * dark);
	o *= 1.0 - near_dark * much * (1.0 - smoothstep(40.0, 320.0, d));
	o *= 1.0 - corners * much * smoothstep(0.55, 1.3, length((p - corner - vec2(240.0, 135.0)) / vec2(240.0, 135.0)));
	vec3 b = beam(p);
	float keep = max(clamp(max(b.x * 1.5, b.y), 0.0, 1.0) * kept * power, eyed * step(length((p - lens - vec2(0.0, 2.0)) * vec2(1.0, 1.2)), 11.0) * smoothstep(0.35, 0.55, max(c.r, max(c.g, c.b))));      // 眼睛自己是亮的；前景的布挡在前头时，布照样抽掉颜色
	keep = max(keep, her_kept * (1.0 - smoothstep(0.85, 1.25, length((p - her + vec2(0.0, 10.0)) / vec2(10.0, 12.0)))));
	COLOR = vec4(mix(o, c, keep) * (1.0 - blink), 1.0);
}
