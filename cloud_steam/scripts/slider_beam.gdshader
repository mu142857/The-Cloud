shader_type canvas_item;
render_mode unshaded;
// 滑子的灯在空中那一束：淡淡一层，两边虚着没有边，越往下越淡。算法和 滑子.py 的 空中 一样。
uniform vec2 lens;                  // 灯口，从这一片的左上角算
uniform vec2 span;                  // 落在桥面上的左头、右头
uniform float strong = 0.13;        // 最浓的地方盖几成
uniform float tail = 0.6;           // 落到底淡掉几成
uniform float deck[84];             // 桥面在哪一行，每 4 像素一个
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 p = floor(at) + 0.5;
	float floor_y = deck[clamp(int(p.x / 4.0), 0, 83)];
	float k = clamp((p.y - lens.y) / max(floor_y - lens.y, 1.0), 0.0, 1.0);
	float l = mix(lens.x, span.x, k);
	float r = mix(lens.x, span.y, k);
	float u = abs(p.x - (l + r) / 2.0) / max((r - l) / 2.0, 1.0);
	float b = p.y > lens.y && p.y < floor_y ? clamp(1.0 - u * u, 0.0, 1.0) * (1.0 - tail * k) : 0.0;
	COLOR = vec4(vec3(255.0, 226.0, 150.0) / 255.0, strong * floor(b * 6.0 + 0.5) / 6.0);
}
