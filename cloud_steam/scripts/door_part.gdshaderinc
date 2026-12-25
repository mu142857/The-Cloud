// 前墙让开：离门洞近的先淡、远处后淡。door.gd 的 gone() 是同一个算法，数也一样，改要一起改。
const float PART_BAND = 0.62;

// p 这一格的前墙没了几成。gate = 门洞 左 上 右 下（和 p 同一套坐标）；part = (走到哪了, 最远那个角多远)，走到哪 0 = 整面墙
float parted(vec2 p, vec4 gate, vec2 part) {
	if (part.x <= 0.0) return 0.0;
	vec2 d = max(max(gate.xy - p, p - gate.zw), vec2(0.0));
	if (d == vec2(0.0)) return 1.0;
	return smoothstep(0.0, 1.0, (part.x - length(d * vec2(1.0, 1.15)) / max(part.y, 1.0)) / PART_BAND);
}
