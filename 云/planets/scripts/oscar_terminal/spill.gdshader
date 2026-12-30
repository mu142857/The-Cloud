shader_type canvas_item;
// 外头那层的光照进轿厢：露出来的是哪一截，那一截附近就亮，往上往下一档一档收掉。
render_mode unshaded;
uniform vec2 lit = vec2(68.0, 230.0);
uniform float power = 1.0;
varying float row;

void vertex() {
	row = VERTEX.y;
}

void fragment() {
	float away = max(max(lit.x - floor(row), floor(row) - lit.y), 0.0);
	float k = power * clamp(1.0 - away / 80.0, 0.0, 1.0);
	COLOR.a *= floor(k * 8.0 + 0.5) / 8.0;
}
