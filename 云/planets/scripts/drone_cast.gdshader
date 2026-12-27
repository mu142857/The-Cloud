shader_type canvas_item;
render_mode unshaded, blend_mul;
// 飞碟的灯照出来的长影子（drone.gd 的 _throw）：拿东西自己的图倒着铺在地上。贴脚最实，越远越窄、越淡、边越碎。往暖褐里乘，不发灰。
// 颜色那四个数不是颜色：r 脚在图的哪一行，g 脚上头有多高，b 这一格从哪一列起（都是占整张图几成），a 多深。
// 试画：../云/tools/sand_town/街影/飞碟的长影.py，改数先在那边看。
const vec3 WARM = vec3(0.61, 0.45, 0.37);
varying flat vec4 info;

void vertex() { info = COLOR; }

float grain(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

float lump(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(grain(i), grain(i + vec2(1.0, 0.0)), f.x), mix(grain(i + vec2(0.0, 1.0)), grain(i + vec2(1.0, 1.0)), f.x), f.y) - 0.5;
}

void fragment() {
	float f = clamp((info.r - UV.y) / max(info.g, 0.0001), 0.0, 1.0);          // 离脚几成
	vec2 p = floor(vec2(UV.x - info.b, info.r - UV.y) / TEXTURE_PIXEL_SIZE);   // 从这一格的脚底算起第几列、第几行
	vec2 thin = vec2(4.0 * f * f * TEXTURE_PIXEL_SIZE.x, 0.0);
	bool on = min(texture(TEXTURE, UV).a, min(texture(TEXTURE, UV - thin).a, texture(TEXTURE, UV + thin).a)) > 0.5;
	on = on && lump(p / vec2(7.0, 2.4)) > -0.60 + 0.62 * smoothstep(0.35, 1.0, f);
	float deep = 1.0 - 0.15 * floor(clamp(f + lump(p / vec2(11.0, 3.0) + 31.0) * 0.3, 0.0, 0.999) * 4.0);
	COLOR = vec4(on ? mix(vec3(1.0), WARM, clamp(info.a * 2.0 * deep, 0.0, 1.0)) : vec3(1.0), 1.0);
}
