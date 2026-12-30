shader_type canvas_item;
// 车厢、椅子、门、拉环、乘客、近景：算法在 car.gdshaderinc。
render_mode unshaded;
#include "res://planets/scripts/oscar_metro/car.gdshaderinc"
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
	COLOR = vec4(car_color(a, texelFetch(TEXTURE, p + ivec2(0, textureSize(TEXTURE, 0).y / 2), 0), floor(at + 0.001), false), 1.0);
}
