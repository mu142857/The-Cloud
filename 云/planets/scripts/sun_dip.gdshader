shader_type canvas_item;
render_mode unshaded;
// 人在水里的倒影。UV = 离脚往右几像素、水面底下第几行；COLOR = 这一格在图里的左、上，浓淡（负的 = 图翻过来），离地多高
uniform sampler2D water : filter_nearest;     // 一帧一位：是水、又不是亮的水光，才画
uniform vec4 box;                             // 那张图占哪个框
uniform vec4 cell;
uniform vec2 home;
uniform float wave = 1.0;                    // 左右抖得多厉害。人是 1；梯子细，抖小一点才看得出是梯子
uniform float frame;                          // 第几个 100 毫秒，和水的八帧一起走
varying vec2 at;
varying flat vec4 who;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - home;
	who = COLOR;
}

float spot(vec2 i, float seed) { return fract(sin(dot(mod(i, 64.0), vec2(12.9898, 78.233)) + seed) * 43758.5453) * 2.0 - 1.0; }
float blob(vec2 p, vec2 size, float seed) {
	vec2 g = p / size;
	vec2 i = floor(g);
	vec2 f = smoothstep(0.0, 1.0, fract(g));
	return mix(mix(spot(i, seed), spot(i + vec2(1.0, 0.0), seed), f.x), mix(spot(i + vec2(0.0, 1.0), seed), spot(i + vec2(1.0, 1.0), seed), f.x), f.y);
}
vec3 to_lab(vec3 c) {
	c = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
	vec3 l = pow(vec3(dot(c, vec3(0.4122214708, 0.5363325363, 0.0514459929)), dot(c, vec3(0.2119034982, 0.6806995451, 0.1073969566)), dot(c, vec3(0.0883024619, 0.2817188376, 0.6299787005))), vec3(1.0 / 3.0));
	return vec3(dot(l, vec3(0.2104542553, 0.7936177850, -0.0040720468)), dot(l, vec3(1.9779984951, -2.4285922050, 0.4505937099)), dot(l, vec3(0.0259040371, 0.7827717662, -0.8086757660)));
}
vec3 to_rgb(vec3 q) {
	vec3 l = vec3(q.x + 0.3963377774 * q.y + 0.2158037573 * q.z, q.x - 0.1055613458 * q.y - 0.0638541728 * q.z, q.x - 0.0894841775 * q.y - 1.2914855480 * q.z);
	l = l * l * l;
	vec3 c = clamp(vec3(dot(l, vec3(4.0767416621, -3.3077115913, 0.2309699292)), dot(l, vec3(-1.2684380046, 2.6097574011, -0.3413193965)), dot(l, vec3(-0.0041960863, -0.7034186147, 1.7076147010))), 0.0, 1.0);
	return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}

void fragment() {
	COLOR = vec4(0.0);
	vec2 p = floor(at);
	ivec2 w = ivec2(p - box.xy);
	float k = floor(UV.y + 0.01);
	if (k >= 1.0 && w.x >= 0 && w.y >= 0 && w.x < int(box.z) && w.y < int(box.w)) {
		int wet = int(texelFetch(water, w, 0).r * 255.0 + 0.5);
		if (((wet >> int(mod(frame, 8.0))) & 1) == 1) {
			vec2 n = vec2(p.x + 2.0 * mod(frame, 4096.0), floor(sqrt(k * 5.0)) * 7.3);
			float amp = (0.6 + k * 0.075) * wave;
			float x = floor(UV.x) + floor(amp * 2.0 * blob(n, vec2(26.0, 5.0), 1.0) + amp * blob(n, vec2(9.0, 5.0), 2.0) + 0.5);
			vec2 q = floor(vec2(cell.z + (who.z < 0.0 ? -x : x), cell.w - 1.0 + who.w - floor(k * 1.95 - 1.2 * blob(n, vec2(15.0, 5.0), 3.0) + 0.5)) + 0.01);
			if (q.x >= 0.0 && q.y >= 0.0 && q.x < cell.x && q.y < cell.y) {
				vec4 c = texelFetch(TEXTURE, ivec2(who.xy + q), 0);
				if (c.a > 0.5) {
					vec3 lab = to_lab(c.rgb);
					lab.x = 0.165 + max(min(lab.x, 0.80) * 0.92 - 0.17, 0.0) * (0.70 - 0.004 * k);
					lab.yz = lab.yz * 0.72 + vec2(-0.039, 0.008) * 0.28;
					COLOR = vec4(to_rgb(lab), abs(who.z));
				}
			}
		}
	}
}
