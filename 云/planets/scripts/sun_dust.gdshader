shader_type canvas_item;
render_mode unshaded;
// 贴着地飘的热沙尘，被太阳从后面照透：离太阳越近越亮越浓。分 4 档浓淡，硬边。盖满一屏的一块，跟着镜头。
uniform sampler2D dust : filter_nearest;      // R 大片，G 细丝，B 单颗的沙粒；横竖都能接上
uniform float scroll;
uniform vec2 at_sun;                          // 屏幕上
uniform vec2 band;                            // 从哪行到哪行，从脚底算起
uniform vec2 line[10];                        // 地面的折线，屏幕上，从左到右。不够十个点就重复最后一个
uniform vec2 run;                             // 两层花纹各被风吹出去多少像素，sun.gd 攒的
uniform float thick; uniform float wide;
uniform float grains = 999.0;                 // 沙粒从脚底上面几行开始有。999 = 没有
uniform float much = 1.0;                     // 这一处有几成
uniform vec3 tint; uniform vec3 tint_lit;
uniform float clock;
int wrap(int a, int n) { return a - n * int(floor(float(a) / float(n))); }

float ground_at(float x) {
	float y = line[0].y;
	for (int i = 1; i < 10; i++) {
		float w = line[i].x - line[i - 1].x;
		if (w > 0.0 && x >= line[i - 1].x) y = mix(line[i - 1].y, line[i].y, min((x - line[i - 1].x) / w, 1.0));
	}
	return floor(y + 0.5);
}

void fragment() {
	vec2 s = floor(UV * vec2(480.0, 270.0));
	float ground = ground_at(s.x);
	ivec2 p = ivec2(int(s.x), int(s.y - ground) + 512);           // 花纹跟着地走，镜头上下动也贴着
	float k = (s.y - ground - band.x) / (band.y - band.x);
	vec2 to = s - at_sun;
	float lit = exp(-length(vec2(to.x, to.y * 0.54)) / wide);
	vec4 c = vec4(0.0);
	int x = p.x; // 成片的沙雾只跟风，单颗近景沙粒保留视差
	if (k > 0.0 && k < 1.0) {
		float a = texelFetch(dust, ivec2(wrap(x - int(floor(run.x)), 512), p.y % 128), 0).r;
		float b = texelFetch(dust, ivec2(wrap(x - int(floor(run.y)), 512), (p.y + 40) % 128), 0).g;
		float v = (a * 0.8 + b * 0.35 - 0.50) * 2.4 * smoothstep(0.0, 0.35, k) * (1.0 - smoothstep(0.55, 1.0, k)) * thick * much * (0.45 + 0.9 * lit);
		c = vec4(mix(tint, tint_lit, floor(lit * 5.0 + 0.5) / 5.0), floor(clamp(v, 0.0, 1.0) * 4.0) * 0.12);
	}
	if (s.y - ground > grains) {
		for (int i = 0; i < 2; i++) {
			float f = i == 0 ? 1.0 : 1.7;
			int gx = x + int(scroll) - int(floor(run.y * f));
			int gy = p.y + int(floor(3.0 * sin(clock * 0.9 * f + float(wrap(gx, 512) / 32) * 1.3))) + 57 * i;
			float g = texelFetch(dust, ivec2(wrap(gx, 512), wrap(gy, 128)), 0).b;
			if (g > 0.3) c = vec4(tint_lit, max(c.a, floor(g * much * (0.25 + 1.2 * lit) * 4.0) / 4.0));
		}
	}
	COLOR = c;
}
