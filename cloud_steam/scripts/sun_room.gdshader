shader_type canvas_item;
render_mode unshaded;
// 屋里的画和屋里摆的东西。画的时候已经带着白天的光和一直亮着的灯，所以晌午一点不动；傍晚没灯的地方沉下去，刚点上的灯把它那一圈照出来。
#include "res://scripts/sun.gdshaderinc"
#include "res://scripts/sun_house.gdshaderinc"
uniform vec3 mul_far = vec3(1.0);             // 没灯的地方乘什么
uniform vec3 mul_lamp = vec3(1.0);            // 一直亮着的灯底下乘什么
uniform vec3 mul_new = vec3(1.0);             // 刚点上的灯底下乘什么
uniform vec3 mul_sky = vec3(1.0);             // 窗外的天、地上晒着的那块：跟外面一个颜色
varying vec2 at;
varying vec4 tint;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - home;
	tint = COLOR;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 r = room_at(floor(at));
	vec3 m = mix(mul_far, mul_lamp, floor(r.x * 6.0 + 0.5) / 6.0);
	vec3 hot = mix(mul_new, mul_sky, smoothstep(0.32, 0.56, dot(c.rgb, vec3(0.3333))));      // 本来就亮的（帘子、窗、晒着的床）灯再照也只跟着天变暖，乘两倍会烧成一片白
	m = mix(m, hot, floor(r.y * 6.0 + 0.5) / 6.0 * dusk);
	float sky = floor(smoothstep(0.54, 0.7, c.g) * 4.0 + 0.5) / 4.0 * (1.0 - clamp(r.x * 2.0, 0.0, 1.0));      // 一直亮着的灯照着的不算
	m = mix(m, mul_sky, sky);
	COLOR = vec4(min(c.rgb * m, vec3(1.0)), c.a) * tint;
}
