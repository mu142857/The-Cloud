shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// 天黑下来，窗子一扇一扇亮：玻璃换成暖的，墙上和窗下的地上多一圈光。盖在前墙前面，前墙淡掉它跟着淡（wall_a）。
#include "res://planets/scripts/door_part.gdshaderinc"
uniform sampler2D house : filter_nearest;     // tools/sun_bake.py 烘的：R 玻璃（数越小越早亮），G 外面那一圈；玻璃上的 G 是大窗离灯多远
uniform sampler2D wall : filter_nearest;      // 前墙那张图：玻璃上原来画的深浅留着
uniform vec2 pad;                             // 烘的图四边多留多少
uniform float evening;                        // 天黑了几成
uniform float wall_a = 1.0;
uniform vec4 hole = vec4(0.0);                // 前墙从哪个门洞开始让开（door.gd），前墙图里的坐标：左 上 右 下
uniform vec2 part = vec2(0.0);                // 走到哪了：窗光跟着它那块墙一起淡
uniform vec3 glass; uniform vec3 glow;
uniform float clock;
// 每扇窗：屋子自己图里的窗心 x、y，天黑到几成开始亮，1 = morning.gd 在这扇上另挂了画好的亮窗（玻璃不再画，不然会把画盖平）
uniform int panes = 0;
uniform vec4 pane[6];
varying vec2 at;

void vertex() { at = VERTEX; }

float lit(float r) { return clamp((evening - 0.25 - r * 0.6) * 9.0, 0.0, 1.0); }

float opened(float from) { return clamp((evening - from) * 9.0, 0.0, 1.0); }
// 墙上和地上这一格的光听离它近的那扇窗的
float spill(vec2 q) {
	if (panes == 0) return clamp((evening - 0.45) * 2.5, 0.0, 1.0);
	float all = 0.0;
	float on = 0.0;
	for (int i = 0; i < panes; i++) {
		vec2 d = (q - pane[i].xy) / 24.0;
		float w = 1.0 / (dot(d, d) * dot(d, d) + 0.001);
		all += w;
		on += w * opened(pane[i].z);
	}
	return on / all;
}

void fragment() {
	vec2 p = floor(at);
	vec3 h = texelFetch(house, ivec2(p), 0).rgb;
	vec4 c = vec4(0.0);
	if (h.r > 0.0) {
		vec3 w = texelFetch(wall, ivec2(p - pad), 0).rgb;
		float k = lit(h.r);
		float near = 1e9;
		for (int i = 0; i < panes; i++) {
			vec2 d = p - pad - pane[i].xy;
			if (dot(d, d) >= near) continue;
			near = dot(d, d);
			k = pane[i].w > 0.5 ? 0.0 : opened(pane[i].z);
		}
		k = floor(k * 4.0 + 0.5) / 4.0;
		c = vec4(glass * clamp(0.84 + dot(w, vec3(0.3333)) * 0.6, 0.0, 1.12) * mix(vec3(1.0), vec3(0.74, 0.55, 0.42), h.g), 1.0) * k;          // 玻璃那格的 G = 离屋里的灯多远，只有大窗有
	} else if (h.g > 0.0) c.rgb = glow * h.g * floor(spill(p - pad) * 10.0 + 0.5) / 10.0 * (0.98 + 0.03 * sin(floor(clock * 4.0) * 2.3));
	vec2 q = p - pad;
	COLOR = c * wall_a * (1.0 - parted(q, hole, part));
}
