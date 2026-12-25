shader_type canvas_item;
// 主角走路时的大衣下摆（scripts/hero.gd）。都是整格整格地挪，还是真像素。
//   sway  腰带以下一行一行往旁边错开，越靠底错得越多：下摆被步子甩、被拖在后面
//   push  哪边有触手伸出去，哪边的下摆角就被顶宽、掀高一点：触手是从大衣里面伸出来的，布搭在它上面
uniform float sway = 0.0;      // 最底下一行错开几个像素（贴图里的方向）
uniform vec2 push = vec2(0.0); // 贴图左边、右边各被顶起多少（0..1）
uniform float belt = 41.0;     // 腰带在第几行
uniform float hem = 54.0;      // 下摆在第几行
uniform float mid = 39.0;      // 大衣正中是第几列（一格里）
uniform float frame = 80.0;    // 一格多宽

void fragment() {
	vec2 px = floor(UV / TEXTURE_PIXEL_SIZE);
	float t = clamp((px.y - belt) / (hem - belt), 0.0, 1.0);
	float side = clamp((mod(px.x, frame) - mid) / 12.0, -1.0, 1.0);
	float a = abs(side) * (side < 0.0 ? push.x : push.y);
	float dx = floor(sway * t * t + 0.5) + sign(side) * floor(a * 2.4 * t * t + 0.5);
	float up = floor(a * 2.3 * t + 0.5);
	COLOR = texture(TEXTURE, (px + vec2(0.5 - dx, 0.5 + up)) * TEXTURE_PIXEL_SIZE);
}
