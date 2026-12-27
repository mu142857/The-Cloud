shader_type canvas_item;
render_mode unshaded;
// 走得慢的层（远处的地、山、坡）：越远越被空气吃掉，贴着地有流动的沙尘，云影也从上面过；晌午远处的热气一行一行左右错 1 像素。
#include "res://planets/scripts/air.gdshaderinc"

uniform sampler2D dust_tex : filter_nearest;
uniform vec2 scroll;          // 这一层自己走到哪了：屏幕上的点 + 它 = 这一层自己的坐标。竖着的 0 是镜头在街上（y = 199）时世界的 0
uniform vec2 cam;
uniform vec3 far_mul;
uniform vec3 air_color;
uniform vec2 air;             // 上头、下头蒙多少
uniform vec2 span;            // 从哪一行到哪一行
uniform float low_from;       // 太阳低的时候，从哪一行往下越来越暗
uniform float shimmer_at;     // 热气在哪一行上下
uniform float dust;
uniform float dust_run;
uniform float shadow;
uniform float shimmer = 0.0;
varying vec2 at;
varying vec4 tone;

// 远处看不出是谁的影子，只是越往下越照不到：一档一档暗下去
float far_low(float y) {
	return low * clamp(floor((y - low_from) / 14.0) / 5.0, 0.0, 1.0) * 0.5;
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
	tone = COLOR;
}

void fragment() {
	vec2 w = floor(at);
	vec2 p = w - cam + scroll;
	vec4 c = COLOR;
	if (shimmer > 0.0) {
		float near = clamp(1.0 - abs(p.y - shimmer_at) / 26.0, 0.0, 1.0);
		float off = floor(sin(p.y * 0.9 + beat * 0.44) * near * 1.4 * shimmer + 0.5);
		if (off != 0.0) c = texture(TEXTURE, UV + vec2(off * TEXTURE_PIXEL_SIZE.x, 0.0)) * tone;
	}
	vec3 o = c.rgb * far_mul;
	float k = max(cloud_at(vec2(p.x * 1.6, p.y), 2.2, 4.0, cloud_run * 0.6), far_low(p.y));
	o *= mix(vec3(1.0), dark + (1.0 - dark) * 0.25, k * shadow);
	float v = clamp(floor((p.y - span.x) / (span.y - span.x) * 6.0) / 6.0, 0.0, 1.0);
	float n = cell(dust_tex, vec2(p.x - floor(dust_run), p.y)).r;
	float d = (step(0.60, n) + step(0.78, n) + step(0.9, n)) / 3.0 * dust * clamp(floor(v * 4.0 + 0.5) / 4.0, 0.25, 1.0);
	COLOR = vec4(mix(o, air_color, clamp(mix(air.x, air.y, v) + d, 0.0, 0.85)), c.a);
}
