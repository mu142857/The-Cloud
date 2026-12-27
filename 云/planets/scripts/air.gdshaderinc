// 光和空气两份着色器共用的部分。算法和 tools/air_look.py 一样，改一边就要改另一边。参数全由 air.gd 给，来自 data/air.json。
// 全部按整像素算：贴图用 texelFetch 直接取格子，明暗只有几档，没有平滑渐变。
uniform sampler2D cloud_tex : filter_nearest;
uniform sampler2D skyline_tex : filter_nearest;
uniform vec2 home;            // 数据里的 (0, 0) 在世界哪里
uniform float lap;            // 绕了几圈，换成像素。绕回来那一下云影不跳
uniform float slope;          // 太阳：影子每往下 1 像素往右几像素
uniform float cloud_grow;     // 云影往外长几像素，负的往里缩
uniform float cloud_run;      // 云影已经走了多远
uniform float cloud_rim;
uniform vec3 cloud_reach;     // 从哪到哪有云影，两头多宽里慢慢没有
uniform float low;            // 太阳低的时候，照不到的地方多暗
uniform vec2 low_line;        // 照到哪一行为止，起伏多大
uniform float beat;
uniform vec3 dark;            // 影子里乘什么颜色

vec4 cell(sampler2D t, vec2 p) {
	vec2 s = vec2(textureSize(t, 0));
	return texelFetch(t, ivec2(mod(floor(p), s)), 0);
}

float cloud_at(vec2 p, float lean, float flatter, float run) {
	float near = clamp(max(cloud_reach.x + cloud_reach.z - p.x, p.x - cloud_reach.y + cloud_reach.z) / cloud_reach.z, 0.0, 1.0);
	float th = 128.0 - cloud_grow + near * 140.0;
	float h = cell(cloud_tex, vec2(p.x + lap - floor(p.y * lean) - floor(run), p.y * flatter)).r * 255.0 + 0.01;
	return (step(th, h) + step(th + cloud_rim, h)) * 0.5;
}

float low_sun(vec2 p) {
	float line = low_line.x - floor(cell(skyline_tex, vec2(p.x + lap, 0.0)).r * low_line.y + 0.001);
	return low * (step(line, p.y) + step(line + 4.0, p.y)) * 0.5;
}
