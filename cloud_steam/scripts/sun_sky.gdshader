shader_type canvas_item;
render_mode unshaded;
// 天、太阳、光晕：不用一段一张图，按离太阳多远现算是第几档天色，换段的时候太阳慢慢落、颜色慢慢变。
// 挂在背景的「天」「光晕」两张图上（光晕那份是加法的），只借它们的位置和大小。
uniform sampler2D grain : filter_nearest;     // R 天色错开多少，G 光晕错开多少
uniform vec2 disc = vec2(327.0, 100.0);       // 太阳在哪儿，镜头在原点时的屏幕位置
uniform float big = 43.0;
uniform vec2 at = vec2(0.0, -12.0);           // 这张图的左上角在哪儿。往东接长的那条、往上多画的几行都靠它对齐
uniform bool halo = false;
uniform vec3 bands[17];
uniform vec3 face; uniform vec3 ring;
uniform vec3 near1; uniform vec3 near2;
varying vec4 tint;

void vertex() { tint = COLOR; }

void fragment() {
	vec2 q = floor(UV / TEXTURE_PIXEL_SIZE) + at;
	vec3 n = (texelFetch(grain, ivec2(q + vec2(0.0, 20.0)), 0).rgb * 255.0 - 128.0) / 4.0;
	vec2 to = q - disc;
	if (halo) {
		float d = length(to * vec2(1.0, 1.05)) + n.g;
		COLOR = vec4((d < 118.0 ? near1 : vec3(0.0)) + (d < 82.0 ? near2 : vec3(0.0)), q.y < 214.0 ? tint.a : 0.0);
	} else {
		float v = 1.0 - pow(clamp((length(to * vec2(1.0, 1.15)) + n.r - big) / 330.0, 0.0, 1.0), 0.80);
		float r = length(to);
		COLOR = vec4(r < big ? face : r < big + 4.0 ? ring : bands[int(clamp(v, 0.0, 0.999) * 17.0)], 1.0) * tint;
	}
}
