shader_type canvas_item;
// 商业城的路人。一格图里存两份光：红 = 光从图的左边来，绿 = 从右边来（tools/oscar_mall/people.py 的 light）。
// 顶点色：红 = 右边来的光占几成（0 / 0.25 / … / 1），绿 = 路人色.png 的第几行（(行 + 0.5) / 64）。两样都由 crowd.gd 给。
// 路人色.png 一行三格：最暗、最亮、受光边。people.py 的 tone 是同一套。
render_mode unshaded;

uniform sampler2D dye : filter_nearest, repeat_disable;
varying vec4 how;

void vertex() {
	how = COLOR;
}

vec3 tone(float g, int row) {
	vec3 lo = texelFetch(dye, ivec2(0, row), 0).rgb;
	vec3 hi = texelFetch(dye, ivec2(1, row), 0).rgb;
	vec3 rim = texelFetch(dye, ivec2(2, row), 0).rgb;
	return g > 248.0 ? rim : (g > 190.0 ? mix(hi, rim, 0.5) : mix(lo, hi, clamp((g - 30.0) / 146.0, 0.0, 1.0)));
}

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	int row = int(floor(how.g * 64.0));
	COLOR = vec4(mix(tone(t.r * 255.0, row), tone(t.g * 255.0, row), how.r), step(0.5, t.a));
}
