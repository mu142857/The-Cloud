// 照人的火盆、地底下的油灯、井口光。人身上（sun.gdshaderinc）和她变成的东西身上（air.gdshader）用同一份，变身那一下才不会突然变色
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
uniform int well_n = 0;
float well_at(vec2 p) {
	float o = 0.0;
	for (int i = 0; i < well_n; i++) {
		float t = (p.y - well[i].y) / max(well[i].w - well[i].y, 1.0);
		float in_ = mix(well_look[i].x, well_look[i].y, min(t, 1.0)) * 0.5 - abs(p.x - mix(well[i].x, well[i].z, t));      // 离光柱的边还有几格，边上软着过去
		if (t >= 0.0 && t <= 1.05) o = max(o, well_look[i].z * clamp(in_ / 14.0 + 0.4, 0.0, 1.0));
	}
	return floor(o * 6.0 + 0.5) / 6.0;
}
// 井口光照在人身上的颜色：亮度照太阳这会儿的，颜色只取一小半，傍晚绿大衣还是绿的
uniform float well_tint = 0.35;
vec3 well_mul(vec3 c) { return mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, well_tint); }
