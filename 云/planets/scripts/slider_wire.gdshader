shader_type canvas_item;
render_mode unshaded;
// 鼓楼那根斜绳被灯照亮的那一段。绳子怎么弯归 slider.gd，这里只提亮：读已经画好的画面再改，前面一定要有一个 BackBufferCopy。
// 底下是空的，光落在绳子和布上（布归 slider.gd 的 _draw_shawl），亮的那一段就是会被看见的那一段。算法和 滑子.py 的 斜图 一样，改一边要改另一边。
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float line[340];            // 每一列绳子上沿在哪一行（从这一片的上边算）
uniform float left;                 // 这一片最左边是镇上哪一列：碎开的那几段跟着绳子走，不跟着滑子走
uniform vec2 span;                  // 灯从哪一列照到哪一列
uniform float power = 0.0;
varying vec2 at;

void vertex() { at = VERTEX; }

float hash(float n) { return fract(sin(n * 12.9898 + 4.1) * 43758.5453); }

void fragment() {
	vec2 p = floor(at);
	vec3 was = texture(screen_tex, SCREEN_UV).rgb;
	vec3 c = was;
	float changed = 0.0;
	float deep_in = p.y - line[clamp(int(p.x), 0, 339)];
	// 9 像素一段，一段要么全亮要么半亮
	float seg = floor((p.x + left) / 9.0);
	float m = seg * 9.0 + 4.5 - left;
	float d = min(m - span.x, span.y - m);
	float lit = power <= 0.0 ? 0.0 : d > 11.0 ? 1.0 : d > 0.0 ? (hash(seg) > 0.45 ? 1.0 : 0.5) : d > -13.0 ? -1.0 : 0.0;
	if (lit > 0.0) {
		lit *= power;
		vec2 grain = floor((p + vec2(left, 0.0)) / 4.0);
		float far = abs(deep_in - 0.5) * 0.84 + 1.6 * (hash(grain.x * 7.0 + grain.y * 31.0) * 2.0 - 1.0);
		float ring = (far < 9.0 ? 0.12 : 0.0) + (far < 6.0 ? 0.16 : 0.0) + (far < 3.6 ? 0.22 : 0.0);
		c = mix(c, vec3(255.0, 214.0, 122.0) / 255.0, ring * lit);
		changed = max(changed, step(0.01, ring));
		vec3 ink = deep_in == -1.0 ? vec3(255.0, 226.0, 130.0) : deep_in == 0.0 ? vec3(255.0, 244.0, 186.0) : deep_in == 1.0 ? vec3(240.0, 184.0, 84.0) : vec3(104.0, 52.0, 32.0);
		if (deep_in >= -1.0 && deep_in <= 3.0) { c = mix(was, ink / 255.0, lit); changed = 1.0; }
	} else if (lit < 0.0 && (deep_in == 0.0 || deep_in == 1.0)) {
		c *= 1.0 - 0.4 * power;
		changed = 1.0;
	}
	COLOR = vec4(c, changed);
}
