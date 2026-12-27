shader_type canvas_item;
render_mode unshaded, blend_add;
// 火盆的光落在飞船和沙地上（fire_cast.gd）。拿正画着的那张图再叠一遍，只叠火光照到的：天是空的，不会亮。
// 算法和 ../云/tools/sand_town/街影/火盆的光.py 一样，改数先在那边出图看。
uniform vec4 fire = vec4(0.0);                 // 火心（世界）、照多远、多亮
uniform bool ground = false;                   // 沙地：只有面上一层接得到。不然是船：朝着火的边最亮
varying vec2 at;

void vertex() { at = VERTEX; }

float grain(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

float lump(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(grain(i), grain(i + vec2(1.0, 0.0)), f.x), mix(grain(i + vec2(0.0, 1.0)), grain(i + vec2(1.0, 1.0)), f.x), f.y);
}

#define gap(uv) (texture(TEXTURE, uv).a < 0.5)

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (c.a < 0.5) discard;
	vec2 px = TEXTURE_PIXEL_SIZE;
	vec2 p = floor(at);
	vec2 to = floor(fire.xy) - p;
	float far = length(to * vec2(1.0, 1.15));
	vec2 q = floor(UV / px);                    // 起伏跟着图走，火苗高低变了它不挪
	float k = ground ? 1.0 - far / fire.z + (lump(q / vec2(13.0, 3.0)) - 0.5) * 0.5 : 1.0 - far / max(fire.z * 0.8 - 10.0, 1.0) + (lump(q / vec2(9.0, 6.0)) - 0.5) * 0.34;
	bool side = false;
	if (ground) {
		vec2 up = vec2(0.0, -px.y);
		k *= gap(UV + up * 2.0) ? 1.0 : gap(UV + up * 5.0) ? 0.72 : gap(UV + up * 9.0) ? 0.42 : gap(UV + up * 14.0) ? 0.2 : 0.0;
	} else side = gap(UV + floor(to / max(far, 1.0) * 1.4 + 0.5) * px);
	k = ceil(clamp(k, 0.0, 1.0) * 5.0) / 5.0 * fire.w;
	vec3 o = (c.rgb * vec3(1.15, 0.56, 0.20) + vec3(0.13, 0.045, 0.006)) * k * (1.0 - 0.55 * dot(c.rgb, vec3(0.3, 0.59, 0.11))) * (ground ? 0.62 : 0.9);
	if (side) o += vec3(0.34, 0.15, 0.04) * k;
	COLOR = vec4(o, 1.0);
}
