shader_type canvas_item;
render_mode unshaded;
// 她变成的东西朝天的一圈亮边：飞碟越近天越暗，它越亮。算法和 tools/drone_look.py 的 rim 一样。
uniform float k = 0.0;
uniform vec3 warm = vec3(1.0, 0.745, 0.478);

void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE;
	float me = step(0.5, texture(TEXTURE, UV).a);
	float up = UV.y < px.y ? 0.0 : texture(TEXTURE, UV - vec2(0.0, px.y)).a;
	float left = UV.x < px.x ? 0.0 : texture(TEXTURE, UV - vec2(px.x, 0.0)).a;
	float right = UV.x > 1.0 - px.x ? 0.0 : texture(TEXTURE, UV + vec2(px.x, 0.0)).a;
	COLOR = vec4(warm, me * k * (up < 0.5 ? 0.9 : min(left, right) < 0.5 ? 0.55 : 0.0));
}
