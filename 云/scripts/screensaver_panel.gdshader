shader_type canvas_item;
// 漫画分镜屏保的一格（scripts/screensaver.gd）：从一个场景的画面里裁一块，硬边像素放大，四角切圆。

uniform sampler2D tex : filter_nearest, repeat_disable;
uniform vec4 crop = vec4(0.0, 0.0, 1.0, 1.0);   // 裁哪一块（UV：x, y, 宽, 高）
uniform vec2 size_px = vec2(100.0);             // 这一格在屏幕上多大（像素）
uniform float radius = 12.0;                    // 圆角半径（像素）
uniform float fade = 1.0;                       // 0 = 看不见，1 = 全出来

void fragment() {
	vec2 p = UV * size_px;
	vec2 q = abs(p - size_px * 0.5) - (size_px * 0.5 - radius);
	float d = length(max(q, 0.0)) - radius;
	float a = clamp(0.5 - d, 0.0, 1.0);
	vec3 c = texture(tex, crop.xy + UV * crop.zw).rgb;
	COLOR = vec4(c, a * fade);
}
