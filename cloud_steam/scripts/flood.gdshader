shader_type canvas_item;
render_mode unshaded;
// 渠尾涨上来的那一片水（flood.gd）。108 × 1240，贴在镇坐标 (640, -1176)。公式和次序抄自 ../云/tools/sand_town/大秤/渠尾涨水.py 的 水层()，改一边要改另一边。
// 面上透、越深越暗，淹在底下的路沿和草堆隐隐看得见；渠里原来那道水边在 18 格里化开。
uniform sampler2D specks : filter_nearest;      // 渠_噪.png：R、G 只用第 0 行；B 上半是碎光，下半是细纹
uniform sampler2D weave : filter_nearest;       // 渠_纹.png：上半中午，下半傍晚
uniform float w = -9.0;                         // 浪头过梯脚几秒
uniform float t = 0.0;
uniform float roar = -1.0;                      // 吼了几秒
uniform float dusk : hint_range(0.0, 1.0) = 0.0;
const float FULL = -1133.0;

float road(float x) {
	return x < 1200.0 ? mix(-1118.0, -1122.0, (x - 664.0) / 536.0) : x < 1540.0 ? mix(-1122.0, -1126.0, (x - 1200.0) / 340.0) : mix(-1126.0, -1129.0, min((x - 1540.0) / 300.0, 1.0));
}
float R(float i) { return texelFetch(specks, ivec2(int(mod(i, 512.0)), 0), 0).r; }
float G(float i) { return texelFetch(specks, ivec2(int(mod(i, 512.0)), 0), 0).g; }
float B(float k, float i) { return texelFetch(specks, ivec2(int(mod(i, 512.0)), int(mod(k, 46.0))), 0).b; }
float seg(float d, float a, float b, float p, float q) { return mix(p, q, (d - a) / (b - a)); }
float rise(float d) {
	if (d < 14.0) return seg(d, 0.0, 14.0, 0.0, 0.16);
	if (d < 28.0) return seg(d, 14.0, 28.0, 0.16, 0.40);
	if (d < 36.0) return seg(d, 28.0, 36.0, 0.40, 0.72);
	if (d < 42.0) return seg(d, 36.0, 42.0, 0.72, 1.12);
	if (d < 52.0) return seg(d, 42.0, 52.0, 1.12, 1.34);
	if (d < 70.0) return seg(d, 52.0, 70.0, 1.34, 1.12);
	if (d < 100.0) return seg(d, 70.0, 100.0, 1.12, 1.0);
	return 1.0;
}

void fragment() {
	vec2 at = floor(UV * vec2(1240.0, 108.0));
	float X = at.x + 640.0;
	float Y = at.y - 1176.0;
	float d = w * 420.0 - (1524.0 - X);
	float rd = road(X);
	float edge = smoothstep(0.0, 1.0, clamp((1690.0 - X) / 80.0, 0.0, 1.0));
	float flat_y = FULL + 23.0 * pow(clamp((w - 3.3) / 3.1, 0.0, 1.15), 1.25);
	float s = max(d, 0.0) / 420.0;
	bool front = d >= 0.0 && d < 84.0;
	float y = rd + 1.0 - (rd + 1.0 - flat_y) * rise(d) - 3.6 * exp(-s / 0.75) * sin(TAU * s / 0.95) * clamp((d - 60.0) / 40.0, 0.0, 1.0);
	if (!front) y += 0.8 * sin(X * 0.11 + t * 5.0);
	float brim = rd + 12.0;
	y = floor(brim + 1.0 - (brim + 1.0 - y) * edge + 0.5);
	float bed = floor(rd + 0.5) + 12.0;
	float go = floor(t * 16.0);
	float k = Y - y;
	bool inside = d >= 0.0 && k >= 0.0 && Y < bed + 18.0 && y < bed + 2.0;
	float die = fract(sin(X * 12.9898 + Y * 78.233 + floor(t * 12.0) * 3.7) * 43758.5453);

	vec3 lit = mix(vec3(206.0, 190.0, 148.0), vec3(226.0, 154.0, 100.0), dusk) / 255.0;
	vec3 foam = mix(vec3(222.0, 208.0, 172.0), vec3(238.0, 182.0, 132.0), dusk) / 255.0;
	vec3 mid = mix(vec3(58.0, 80.0, 62.0), vec3(80.0, 74.0, 54.0), dusk) / 255.0;
	vec3 fine = mix(vec3(92.0, 118.0, 92.0), vec3(150.0, 112.0, 76.0), dusk) / 255.0;
	vec3 deep = vec3(18.0, 30.0, 26.0) / 255.0;
	vec4 o = vec4(0.0);
	if (inside) {
		ivec2 q = ivec2(int(mod(X - 640.0 + floor(go / 2.0), 124.0)), int(mod(k, 28.0)));
		o.rgb = mix(texelFetch(weave, q, 0).rgb, texelFetch(weave, q + ivec2(0, 28), 0).rgb, dusk) * (1.10 - 0.26 * clamp(k / 26.0, 0.0, 1.0));
		float thick = clamp((130.0 - d) / 50.0, 0.0, 1.0);
		o.a = clamp(mix(min(0.44 + 0.022 * k, 0.82), 0.95, thick), 0.0, 0.95) * clamp(1.0 - (Y - bed) / 18.0, 0.0, 1.0);
		float west = clamp(1.0 - (X - 640.0) / 130.0, 0.0, 1.0);
		if (!front && k > 0.0 && k < 10.0 + 30.0 * west && B(k, X - 640.0 + go) > 0.86 - 0.34 * pow(west, 1.5)) o = vec4(west > 0.2 ? lit : mid * 1.15, 0.8);
		if (!front && k == 0.0) {
			float r1 = R(X - 640.0 + go);
			o = vec4(r1 > 0.62 && G(X - 640.0 + go) > 0.30 ? lit : r1 > 0.40 ? mid * 1.15 : mid * 0.8, 0.9);
		}
		if (front && Y < bed) {                       // 浪的正面：脚薄，顶上陡，往背上去纹慢慢散掉
			float z = sin(d * 0.42 - k * 0.9 + go * 0.7);
			float thin = clamp((d - 42.0) / 42.0, 0.0, 1.0);
			if (z > 0.70 && G(X + Y * 7.0) > 0.30 + 0.7 * thin) o = vec4(mid * 1.25, 1.0);
			if (z < -0.82 && k > 1.0 && G(X * 2.0 + Y * 5.0) > thin) o = vec4(deep, 1.0);
		}
		if (front && k == 0.0) o = vec4((d > 30.0 && d < 62.0) || (d <= 30.0 && G(X * 2.0 + go) > 0.46) ? foam : mid * 1.3, 1.0);
		if (d > 33.0 && d < 58.0 && k > 0.0 && k < 1.0 + floor(4.6 * G(X * 2.0 + go * 3.0) * (1.0 - abs(d - 46.0) / 14.0) + 0.6)) o = vec4(die < 0.78 ? foam : mid * 1.5, 1.0);
	}
	if (d > 26.0 && d < 56.0 && k < -1.0 && k > -7.0 && edge > 0.5 && die > 0.975) o = vec4(foam, 1.0);      // 甩出来的水珠
	float j = floor(41.0 - d);
	if (j >= 0.0 && j < 7.0 && edge > 0.3) {             // 顶上卷过来的那一口
		float q = floor(rd + 1.0 - (rd + 1.0 - FULL) * 1.18 + 0.5) + 1.0 + floor(j * j / 9.0);
		if (Y == q || Y == q + 1.0) o = vec4(foam, 1.0);
		if (Y == q + 2.0) o = vec4(deep, 1.0);
	}
	if (d < 0.0 && d > -26.0 && edge > 0.3) {            // 脚：薄薄一片先铺过来
		float g = bed - 12.0;
		if (Y >= g && Y < g + 2.0 && G(X - 640.0 + go) > -d / 26.0 * 0.75) o = vec4(mid, 1.0);
		if (Y == g - 1.0 && G(X * 2.0 + go) > 0.6) o = vec4(foam, 1.0);
	}
	j = Y - bed;
	float slant = d - 10.0 - j * 0.9 - 1.3 * sin(j * 0.45 + t * 9.0);
	if (j >= 0.0 && j < 30.0 && slant >= 0.0 && slant < 1.0 + 6.0 * G(j * 5.0 + go) && G(j * 9.0 + go) > 0.5) o = vec4(j < 16.0 ? foam : mid * 1.5, 1.0);      // 渠里那一头也有浪过来
	if (roar > 0.0 && roar < 3.4 && j > 0.0 && j < 36.0 && X > 1880.0 - roar * 1500.0 && o.a < 0.3) {      // 吼起来，渠面从东往西起细纹
		float n = texelFetch(specks, ivec2(int(mod(X + floor(t * 26.0), 512.0)), 46 + int(j)), 0).b;
		if (n > 0.68 && mod(j + mod(floor(t * 10.0), 2.0), 3.0) == 0.0) o = vec4(fine, 1.0);
	}
	COLOR = o;
}
