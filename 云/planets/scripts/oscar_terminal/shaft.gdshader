shader_type canvas_item;
// 井壁：轿厢里漏出去的光照着中间那一段，四周一档一档暗下去。
render_mode unshaded;
varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 q = floor(at);
	float k = 0.72 + 0.5 * exp(-pow((q.x - 120.0) / 70.0, 2.0) - pow((q.y - 150.0) / 70.0, 2.0));
	COLOR.rgb = min(COLOR.rgb * floor(k * 10.0 + 0.5) / 10.0, vec3(1.0));
}
