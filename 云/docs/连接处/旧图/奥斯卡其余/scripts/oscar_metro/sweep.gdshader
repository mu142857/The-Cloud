shader_type canvas_item;
// 车外的灯从窗户照进来，落在地板、椅面、扶杆上。加亮，不改车厢原来的颜色。
// 图的红 = 这一格能接到多少光；第 0 行的绿 = 这一列是不是窗。
// 灯在窗外往后退，光斑穿过窗户落在地上，往反方向走。
render_mode unshaded, blend_add;
uniform vec3 lamps[4];        // x = 屏幕位置，y = 多亮（0..1），z 不用
uniform vec3 tint : source_color = vec3(1.0, 0.76, 0.45);

void fragment() {
	ivec2 p = ivec2(UV / TEXTURE_PIXEL_SIZE);
	float take = p.y == 0 ? 0.0 : texelFetch(TEXTURE, p, 0).r;
	float sum = 0.0;
	for (int i = 0; i < 4; i++) {
		if (lamps[i].y <= 0.0) {
			continue;
		}
		float slant = 0.28 + float(p.y - 227) * 0.012;
		float through = (float(p.x) + slant * lamps[i].x) / (1.0 + slant);
		float open = p.y >= 227 ? texelFetch(TEXTURE, ivec2(int(clamp(through, 0.0, 479.0)), 0), 0).g : 1.0;
		float k = clamp(1.0 - abs(float(p.x) - lamps[i].x) / 150.0, 0.0, 1.0);
		sum += k * open * lamps[i].y;
	}
	sum = floor(clamp(sum, 0.0, 1.0) * 5.0 + 0.5) / 5.0;
	COLOR = vec4(tint * sum * take * 0.62, 1.0);
}
