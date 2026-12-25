// 太阳光各着色器共用。坐标都是「槐树下」那套：世界坐标减 home。
uniform vec2 home;                            // 槐树下的左上角在世界里哪儿
uniform vec2 sun;                             // 太阳落在角色这一层的哪儿（跟着镜头走，每帧推一次）
uniform vec4 box; uniform vec4 box2; uniform vec4 box3;      // 开着的三块遮罩图各管哪儿：左、上、宽、高
uniform vec4 bare[4];                         // 附近还没填光的块。走近它 60 像素里，太阳光慢慢退掉，换回平常的画法
uniform vec3 plain_lit = vec3(1.0); uniform vec3 plain_below = vec3(1.0); uniform vec3 plain_room = vec3(1.0);      // 平常的画法只乘一个颜色：地上、地底下、屋里（air.gd 给，和 air.gdshader 一样）
uniform float plain_in = 0.0;                 // 在没填光的屋里几成，只有主角用
uniform vec2 plain_ground[12]; uniform float plain_grounds = 0.0;      // 地底下从哪一行开始，一串折点
uniform sampler2D mask : filter_nearest; uniform sampler2D mask2 : filter_nearest; uniform sampler2D mask3 : filter_nearest;

const mat3 M1 = mat3(vec3(0.4122214708, 0.2119034982, 0.0883024619), vec3(0.5363325363, 0.6806995451, 0.2817188376), vec3(0.0514459929, 0.1073969566, 0.6299787005));
const mat3 M2 = mat3(vec3(0.2104542553, 1.9779984951, 0.0259040371), vec3(0.7936177850, -2.4285922050, 0.7827717662), vec3(-0.0040720468, 0.4505937099, -0.8086757660));
const mat3 N2 = mat3(vec3(1.0), vec3(0.3963377774, -0.1055613458, -0.0894841775), vec3(0.2158037573, -0.0638541728, -1.2914855480));
const mat3 N1 = mat3(vec3(4.0767416621, -1.2684380046, -0.0041960863), vec3(-3.3077115913, 2.6097574011, -0.7034186147), vec3(0.2309699292, -0.3413193965, 1.7076147010));
vec3 to_lab(vec3 c) {
	vec3 l = mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThanEqual(c, vec3(0.04045)));
	return M2 * pow(max(M1 * l, vec3(0.0)), vec3(1.0 / 3.0));
}
vec3 to_rgb(vec3 lab) {
	vec3 q = N2 * lab;
	vec3 c = clamp(N1 * (q * q * q), 0.0, 1.0);
	return mix(1.055 * pow(max(c, vec3(1e-9)), vec3(1.0 / 2.4)) - 0.055, 12.92 * c, lessThanEqual(c, vec3(0.0031308)));
}
// 明暗乘、加、眼睛留几成、彩度；偏红、偏黄
vec3 tone(vec3 lab, vec4 k, vec2 tint) {
	return vec3(lab.x > 0.8 ? lab.x * k.z : clamp(lab.x * k.x + k.y, 0.0, 0.93), lab.yz * k.w + tint);
}

bool inside(vec2 p, vec4 b, float grow) {
	return b.z > 0.0 && p.x >= b.x - grow && p.y >= b.y - grow && p.x < b.x + b.z + grow && p.y < b.y + b.w + grow;
}
vec3 fetch(sampler2D t, vec2 p, vec4 b, float down) {
	if (down > 0.5 && textureSize(t, 0).y < int(b.w * 1.5)) return vec3(0.0);          // 没有平地的块，图没有下半张
	vec2 q = clamp(floor(p - b.xy), vec2(0.0), b.zw - 1.0);
	return texelFetch(t, ivec2(q + vec2(0.0, down * b.w)), 0).rgb;
}
// R 挡住没有（0 晒得到 / .43 背阴，天光照得到 / .67 东西挡出来的影子 / 1 地底），G 光柱（0 / .5 / 1 正中），B 附近有几成是暗的，灯和口子上漏进来的天光都算进去了。哪块都不管的地方算晒得到。块的边上往外 9 像素照边上的算
vec3 light_at(vec2 p) {
	for (int i = 0; i < 2; i++) {
		float g = i == 0 ? 0.0 : 9.0;
		if (inside(p, box, g)) return fetch(mask, p, box, 0.0);
		if (inside(p, box2, g)) return fetch(mask2, p, box2, 0.0);
		if (inside(p, box3, g)) return fetch(mask3, p, box3, 0.0);
	}
	return vec3(0.0);
}
// 这里归太阳光管几成：填好的块 1，没填的 0
float cover(vec2 p) {
	float d = 60.0;
	for (int i = 0; i < 4; i++) {
		if (bare[i].z > 0.0) d = min(d, length(max(max(bare[i].xy - p, p - bare[i].xy - bare[i].zw), vec2(0.0))));
	}
	return smoothstep(0.0, 60.0, d);
}
vec3 plain_at(vec2 p) {
	float line = plain_ground[0].y;
	for (int i = 0; i < int(plain_grounds) - 1; i++) {          // 条件不能拿 float(…) 开头，Godot 会当成在声明变量
		if (p.x >= plain_ground[i].x) line = mix(plain_ground[i].y, plain_ground[i + 1].y, clamp((p.x - plain_ground[i].x) / (plain_ground[i + 1].x - plain_ground[i].x), 0.0, 1.0));
	}
	float deep = plain_grounds > 0.0 ? clamp(floor((p.y - line) / 7.0) / 3.0, 0.0, 1.0) : 0.0;
	return mix(mix(plain_lit, plain_below, deep), plain_room, plain_in);
}
// 头上有棚、身后有房子几成（taowa.json 的「棚」）。看在哪一列，脚在棚顶上头的不算；边上烘的时候抹开了，走进走出慢慢变。遮罩下半张的 B：第一行是棚顶比框底高几格，别的行是几成
float shed_in(sampler2D t, vec2 p, vec4 b) {
	if (p.x < b.x || p.x >= b.x + b.z || p.y < b.y - 72.0 || p.y >= b.y + b.w + 4.0) return 0.0;
	if (textureSize(t, 0).y < int(b.w * 1.5)) return 0.0;                              // 没有平地的块，图没有下半张
	int x = int(p.x - b.x);
	float roof = b.y + b.w - texelFetch(t, ivec2(x, int(b.w)), 0).b * 255.0;
	return texelFetch(t, ivec2(x, int(b.w * 2.0) - 1), 0).b * smoothstep(roof, roof + 12.0, p.y);
}
float shed_at(vec2 p) {
	return max(shed_in(mask, p, box), max(shed_in(mask2, p, box2), shed_in(mask3, p, box3)));
}
// 这里的地能不能铺长影：是平地，而且还没有画死的影子
float flat_at(vec2 p) {
	vec3 f = vec3(0.0);
	if (inside(p, box, 0.0)) f = fetch(mask, p, box, 1.0);
	else if (inside(p, box2, 0.0)) f = fetch(mask2, p, box2, 1.0);
	else if (inside(p, box3, 0.0)) f = fetch(mask3, p, box3, 1.0);
	return f.r * (1.0 - f.g);
}

uniform vec4 fire = vec4(0.0);                 // 近处烧着的火：火心（槐树下坐标）、照多远、多亮。只有飞船边的火盆用，见 fire_cast.gd
// c 身上原来的颜色；face 这一点朝着火几成（-1～1）；rim 是不是朝着火的边
vec3 by_lamp(vec3 c, vec2 p, float face, bool rim, vec4 f) {
	if (f.w <= 0.0) return c;
	float k = floor(clamp(1.0 - length((f.xy - p) * vec2(1.0, 0.8)) / (f.z * 1.5), 0.0, 1.0) * 5.0 + 0.5) / 5.0 * f.w;
	if (k <= 0.0) return c;
	if (rim) return mix(c, vec3(1.0, 0.63, 0.30), min(k * 1.7, 0.85));
	return c + (c * vec3(0.34, 0.34, 0.06) + vec3(0.05, 0.026, 0.004)) * k * clamp(0.55 + 0.45 * face, 0.1, 1.0);
}
vec3 by_fire(vec3 c, vec2 p, float face, bool rim) { return by_lamp(c, p, face, rim, fire); }

// 地底下墙上的油灯（taowa.json「油灯」）：灯火、照多远、多亮。每个人只认离自己最近的那盏，在顶点里挑
uniform vec4 oil[8];
uniform int oils = 0;
vec4 oil_near(vec2 m) {
	vec4 o = vec4(0.0);
	float best = 1.6;
	for (int i = 0; i < oils; i++) {
		float d = length((oil[i].xy - m) * vec2(1.0, 0.8)) / max(oil[i].z, 1.0);
		if (d < best) { best = d; o = oil[i]; }
	}
	return o;
}
// 没填光的窖里，井口下来的光（taowa.json「井光」）：上头正中、底下正中；上头宽、底下宽、多亮。墙上的光柱是画好的，这里只管照人
uniform vec4 well[4];
uniform vec3 well_look[4];
uniform int wells = 0;
float well_at(vec2 p) {
	float o = 0.0;
	for (int i = 0; i < wells; i++) {
		float t = (p.y - well[i].y) / max(well[i].w - well[i].y, 1.0);
		if (t >= 0.0 && t <= 1.05 && abs(p.x - mix(well[i].x, well[i].z, t)) < mix(well_look[i].x, well_look[i].y, min(t, 1.0)) * 0.5) o = max(o, well_look[i].z);
	}
	return floor(o * 6.0 + 0.5) / 6.0;
}
