shader_type canvas_item;
// 主角走路时的大衣下摆（scripts/hero.gd）：腰带以下一行一行往旁边错开，越靠底错得越多，整格整格地挪，还是真像素。
uniform float sway = 0.0;      // 最底下一行错开几个像素（贴图里的方向）
uniform float belt = 41.0;     // 腰带在第几行
uniform float hem = 54.0;      // 下摆在第几行

void fragment() {
	vec2 px = floor(UV / TEXTURE_PIXEL_SIZE);
	float t = clamp((px.y - belt) / (hem - belt), 0.0, 1.0);
	float dx = floor(sway * t * t + 0.5);
	COLOR = texture(TEXTURE, (px + vec2(0.5 - dx, 0.5)) * TEXTURE_PIXEL_SIZE);
}
