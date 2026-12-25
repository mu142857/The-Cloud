shader_type canvas_item;
render_mode unshaded;
// 前墙让开时，洞口那一圈木框边（door.gd）。只画在墙上：墙透明的地方（窗、屋檐外面）没有边。
uniform sampler2D wall : filter_nearest;      // 前墙那张图
uniform vec2 corner;                          // 这一片的左上角在前墙图里的哪儿
uniform vec4 hole;                            // 洞，前墙图里的坐标：左 上 右 下
uniform vec3 dark = vec3(0.31, 0.176, 0.141);
uniform vec3 light = vec3(0.47, 0.314, 0.235);
uniform vec3 tint = vec3(1.0);                // 早晚的颜色
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 p = floor(at) + corner;
	ivec2 s = textureSize(wall, 0);
	bool on = p.x >= 0.0 && p.y >= 0.0 && p.x < float(s.x) && p.y < float(s.y) && texelFetch(wall, ivec2(p), 0).a > 0.5;
	bool inside = p.x >= hole.x && p.x < hole.z && p.y >= hole.y && p.y < hole.w;
	bool round_off = min(p.x - hole.x, hole.z - 1.0 - p.x) + (p.y - hole.y) < 3.0;      // 上头两个角收圆三像素
	bool under = p.y >= hole.y - 2.0 && p.y < hole.y && p.x >= hole.x && p.x < hole.z;   // 上沿朝下那两行沾着屋里的光
	COLOR = vec4((under ? light : dark) * tint, on && (!inside || round_off) ? 1.0 : 0.0);
}
