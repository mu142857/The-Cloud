shader_type canvas_item;
render_mode unshaded, blend_add;
// 光柱、光落地的那一圈、洞里的灯晕，叠亮。颜色和形状都是 sand-land 画好的那张，这里只管：傍晚太阳的那几道变红变暗，灯轻轻跳，光柱里飘灰。
uniform sampler2D light : filter_nearest;     // A：1 太阳的，.63 灯的
uniform sampler2D motes : filter_nearest, repeat_enable;
uniform vec2 home;
uniform vec4 box;                             // 这张图占哪个框
uniform float slant = 0.52;                   // 光柱每往下 1 往右多少，灰顺着它飘
uniform vec3 daylight = vec3(1.0);
uniform vec3 grain;
uniform float power = 1.0;                    // 有开关的光开了几成
uniform float clock;
uniform vec4 drift = vec4(0.0);                 // 这一框（左上、宽高）里的光慢慢晃：形状不动，亮暗分四档从几条光上走过去。0 = 不晃
varying vec2 at;

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - home; }

void fragment() {
	vec2 p = floor(at);
	vec4 l = texelFetch(light, ivec2(p - box.xy), 0);
	vec3 c = l.rgb;
	if (l.a > 0.9) {
		if (l.r > 0.115) {
			float q = floor(p.x - p.y * slant);
			for (int k = 0; k < 2; k++) {
				float sway = floor(2.5 * sin(clock * (k == 0 ? 0.31 : 0.47) + p.y * 0.05));
				c += grain * texelFetch(motes, ivec2(int(mod(q + sway, 32.0)) + 32 * k, int(mod(p.y - floor(clock * (k == 0 ? 3.0 : 5.5)), 128.0))), 0).r;
			}
		}
		vec2 s = p - drift.xy;
		if (s.x >= 0.0 && s.y >= 0.0 && s.x < drift.z && s.y < drift.w) {
			float ck = floor(clock * 10.0) * 0.1;
			float w = sin(p.x * 0.16 - p.y * 0.035 - ck * 0.9) + 0.6 * sin(p.x * 0.07 + p.y * 0.02 + ck * 0.55);
			c *= 1.0 - 0.36 * min(s.y / drift.w * 3.0, 1.0) * floor(clamp(0.5 - 0.4 * w, 0.0, 1.0) * 3.0 + 0.5) / 3.0;
		}
		c *= daylight;
	} else c *= 0.94 + 0.05 * floor(2.99 * fract(sin(floor(clock * 5.0) * 12.9898 + floor(p.x / 200.0) * 7.0) * 43758.5453));
	COLOR = vec4(c * power, step(0.1, l.a));
}
