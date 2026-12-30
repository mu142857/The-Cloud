shader_type canvas_item;
// 玻璃里映出来的乘客：同一张图，用后脑勺，淡淡一层。外面越黑越清楚。
render_mode unshaded, blend_premul_alpha;
#include "res://planets/scripts/oscar_metro/car.gdshaderinc"
uniform float strength = 0.15;
uniform vec2 shift = vec2(19.0, -13.0);      // 映像往旁边错开多少，灯还照人站的地方算
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	ivec2 p = ivec2(floor(UV / TEXTURE_PIXEL_SIZE));
	vec4 a = texelFetch(TEXTURE, p, 0);
	if (a.a < 0.5) {
		discard;
	}
	vec3 c = car_color(a, texelFetch(TEXTURE, p + ivec2(0, textureSize(TEXTURE, 0).y / 2), 0), floor(at + 0.001) - shift, true);
	float g = 0.92 * strength;
	COLOR = vec4(min(c * 1.15, vec3(1.0)) * g, g * 0.55);
}
