shader_type canvas_item;
// 车里的乘客。mode 0 = 动物，灰度档两份光（红：光从左，绿：光从右），和站台的人同一套；mode 1 = 作者画好的兜帽律师，颜色原样。
// 窗外的灯扫过来时，朝灯的那一侧亮起来，过去就暗下去，分四档。
render_mode unshaded;
uniform int mode = 0;
uniform vec4 lo : source_color = vec4(0.036, 0.036, 0.042, 1.0);
uniform vec4 hi : source_color = vec4(0.285, 0.282, 0.298, 1.0);
uniform vec4 rim : source_color = vec4(0.44, 0.425, 0.415, 1.0);
uniform vec4 glow : source_color = vec4(0.40, 0.50, 0.54, 1.0);
uniform vec3 lamps[4];
uniform vec3 tint : source_color = vec3(1.0, 0.76, 0.45);
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

vec3 tone(float g) {
	return g > 248.0 ? rim.rgb : (g > 225.0 ? glow.rgb : (g > 190.0 ? mix(hi.rgb, rim.rgb, 0.5)
		: mix(lo.rgb, hi.rgb, floor(clamp((g - 30.0) / 146.0, 0.0, 1.0) * 4.0 + 0.5) / 4.0)));   // 并成五档大块面，和律师的画法一路
}

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	float k = 0.0;
	float side = 0.0;
	for (int i = 0; i < 4; i++) {
		float near = clamp(1.0 - abs(at.x - lamps[i].x) / 120.0, 0.0, 1.0) * lamps[i].y;
		if (near > k) {
			k = near;
			side = lamps[i].x > at.x ? 1.0 : 0.0;
		}
	}
	k = floor(k * 4.0 + 0.5) / 4.0;
	vec3 c;
	float edge;
	if (mode == 0) {
		float g = mix(t.r, t.g, k > 0.0 ? side : 0.0) * 255.0;
		c = tone(g);
		edge = g > 190.0 ? 1.0 : clamp((g - 60.0) / 130.0, 0.0, 1.0) * 0.45;
	} else {
		c = t.rgb;
		float open = step(texture(TEXTURE, UV + vec2(side > 0.5 ? 1.0 : -1.0, 0.0) * TEXTURE_PIXEL_SIZE).a, 0.5);
		edge = max(open, clamp((dot(c, vec3(0.333)) - 0.08) * 2.2, 0.0, 0.45));
	}
	COLOR = vec4(c + tint * edge * k * 0.55, step(0.5, t.a));
}
