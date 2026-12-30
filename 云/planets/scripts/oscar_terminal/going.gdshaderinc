// 走进折跃门的人从头往下一列一列散掉：断口参差，边上三格是青白的光。
// px 是这个人自己那张图里的格子，gone 是散到第几行了。画法和 tools/oscar_terminal/shot3.py 门里那位一样。
uniform float gone = -100.0;

vec4 going(vec4 c, vec2 px) {
	float i = floor((px.x + 2.0 * mod(floor(px.x / 7.0), 2.0)) / 3.0);
	float d = px.y - gone - floor(fract(sin(i * 12.9898 + 4.1) * 43758.5453) * 12.0);
	if (d < 0.0) {
		return vec4(0.0);
	}
	if (d < 3.0 && c.a > 0.5) {
		c.rgb = d < 1.0 ? vec3(0.98, 1.0, 0.976) : d < 2.0 ? vec3(0.741, 0.961, 0.886) : vec3(0.525, 0.898, 0.804);
	}
	return c;
}
