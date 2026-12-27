// 试看场景各层共用。每层都是盖满屏幕的一块 480×270，自己按 scroll 去图里取，所以滚动永远是整像素，图够宽就不会露边。
const ivec2 SCREEN = ivec2(480, 270);

ivec2 pixel(vec2 uv) { return ivec2(floor(uv * vec2(SCREEN))); }
int wrap(int a, int n) { return a - n * int(floor(float(a) / float(n))); }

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

// 这一点离太阳多近：1 在正下方，0 在 400 像素外（「太阳远」那张图就是按 400 画的）。spread：衰减多宽、竖着算几成
float nearness(vec2 to, vec2 spread) {
	float dy = to.y * spread.y;
	float far = exp(-(length(vec2(400.0, dy)) - abs(dy)) / spread.x);
	return clamp((exp(-(length(vec2(to.x, dy)) - abs(dy)) / spread.x) - far) / (1.0 - far), 0.0, 1.0);
}
// 太阳远、太阳近两张图之间换，分 16 档
vec3 lit_mix(vec3 far, vec3 near, float k) {
	k = floor(k * 16.0 + 0.5) / 16.0;
	return k <= 0.0 ? far : k >= 1.0 ? near : to_rgb(mix(to_lab(far), to_lab(near), k));
}

// 站着的东西挡不挡得住。5 个点里有 3 个是实的才算，细枝条不算，免得身上闪
bool blocked(sampler2D things, vec2 at) {
	ivec2 q = ivec2(floor(at));
	ivec2 top = textureSize(things, 0) - 1;
	int n = 0;
	for (int i = 0; i < 5; i++) {
		ivec2 k = q + (i == 0 ? ivec2(0) : i == 1 ? ivec2(-2, 0) : i == 2 ? ivec2(2, 0) : i == 3 ? ivec2(0, -2) : ivec2(0, 2));
		if (texelFetch(things, clamp(k, ivec2(0), top), 0).a > 0.5) n++;
	}
	return n >= 3;
}
