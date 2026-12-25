shader_type canvas_item;
render_mode unshaded, blend_mul;
// 进屋以后屋外压暗（indoor.gd）。一张盖满一屏的片，只乘颜色：白 = 不动，dark = 全压下去。
// 屋里那块照「室内」那张图的样子空出来。外沿十二像素分四档暗下去，只算在这栋房子自己的墙和屋檐上（屋身那张图）、和屋里地面底下那条路上：
// 天很亮，要是也留一圈，看着就是给屋子描了个白框。
#include "res://scripts/door_part.gdshaderinc"
uniform vec3 dark = vec3(0.26, 0.19, 0.15);    // 全压下去时乘什么
uniform float much = 0.0;                      // 这会儿压下去几成
uniform sampler2D room_a : filter_nearest;     // 开着的屋子。从一栋直接走进另一栋时有两张
uniform sampler2D room_b : filter_nearest;
uniform sampler2D body_a : filter_nearest;     // 同一栋的屋身，和屋里那张一样大。凉沟的没有屋身，用前面那圈框
uniform sampler2D body_b : filter_nearest;
uniform vec4 box_a = vec4(0.0);                // 这几张图占世界里哪个框
uniform vec4 box_b = vec4(0.0);
uniform float lit_a = 0.0;                     // 各留几成亮
uniform float lit_b = 0.0;
uniform vec4 gate_a = vec4(0.0);               // 前墙从哪个门洞开始让开、走到哪了（parted）：墙还在的地方，屋里不亮
uniform vec4 gate_b = vec4(0.0);
uniform vec2 part_a = vec2(9.0, 100000.0);
uniform vec2 part_b = vec2(9.0, 100000.0);
uniform sampler2D me : filter_nearest;         // 她这一帧的图：她站在屋外的那一小会儿（出门、上屋顶），她自己不跟着暗
uniform vec4 me_box = vec4(0.0);               // 画在世界里哪个框
uniform vec2 me_from = vec2(0.0);              // 从图的哪儿开始取
uniform float me_flip = 0.0;                   // 1 = 左右翻
varying vec2 at;

const float RING = 3.0;                        // 一档几像素

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

float in_a(vec2 p) {
	vec2 q = floor(p - box_a.xy);
	if (q.x < 0.0 || q.y < 0.0 || q.x >= box_a.z || q.y >= box_a.w) return 0.0;
	return step(0.5, texelFetch(room_a, ivec2(q), 0).a);
}

float in_b(vec2 p) {
	vec2 q = floor(p - box_b.xy);
	if (q.x < 0.0 || q.y < 0.0 || q.x >= box_b.z || q.y >= box_b.w) return 0.0;
	return step(0.5, texelFetch(room_b, ivec2(q), 0).a);
}

float wall_a(vec2 p) {
	vec2 q = floor(p - box_a.xy);
	if (q.x < 0.0 || q.y < 0.0 || q.x >= box_a.z || q.y >= box_a.w) return 0.0;
	return step(0.5, texelFetch(body_a, ivec2(q), 0).a);
}

float wall_b(vec2 p) {
	vec2 q = floor(p - box_b.xy);
	if (q.x < 0.0 || q.y < 0.0 || q.x >= box_b.z || q.y >= box_b.w) return 0.0;
	return step(0.5, texelFetch(body_b, ivec2(q), 0).a);
}

// 门前那段路，亮到房子两头不能一刀切齐：往外再淡六档，一档四像素上下，隔两行错开一点，边就不直。
// 只认屋里地面底下的：那一列往上十二像素里有屋子、自己这一行又不在屋里。所以墙两边的天不会亮
float spill(vec2 p, bool first) {
	float row = floor(p.y * 0.5);
	float shift = floor(fract(sin(row * 12.9898) * 43758.5453) * 5.0) - 2.0;
	float best = 0.0;
	for (int k = 1; k < 7; k++) {
		for (int side = 0; side < 2; side++) {
			vec2 c = p + vec2((float(k) * 4.0 + shift) * (side == 0 ? 1.0 : -1.0), 0.0);
			if ((first ? in_a(c) : in_b(c)) > 0.5) continue;
			for (int r = 1; r < 5; r++) {
				vec2 up = c - vec2(0.0, RING * float(r));
				if ((first ? in_a(up) : in_b(up)) < 0.5) continue;
				best = max(best, (0.78 - 0.19 * float(r)) * (1.0 - float(k) / 7.0));
				break;
			}
		}
		if (best > 0.0) return best;
	}
	return 0.0;
}

// 屋里 1，外沿一档档下去，再外面 0
float hole(vec2 p, bool first) {
	if ((first ? in_a(p) : in_b(p)) > 0.5) return 1.0;
	bool wall = (first ? wall_a(p) : wall_b(p)) > 0.5;
	// 屋顶最上头那两行太阳照的亮边，跟着天一起暗：屋里顶到屋顶的，不然黑里浮着一条亮线
	if (wall && (first ? wall_a(p - vec2(0.0, 2.0)) : wall_b(p - vec2(0.0, 2.0))) < 0.5) return 0.0;
	for (int r = 1; r < 5; r++) {
		float d = RING * float(r);
		float s = floor(d * 0.7 + 0.5);
		vec2 up = p - vec2(0.0, d);
		float hit = first ? in_a(up) : in_b(up);
		if (wall) {
			for (int i = 0; i < 7; i++) {
				vec2 o = i == 0 ? vec2(d, 0.0) : i == 1 ? vec2(-d, 0.0) : i == 2 ? vec2(0.0, d) : i == 3 ? vec2(s, s) : i == 4 ? vec2(-s, s) : i == 5 ? vec2(s, -s) : vec2(-s, -s);
				hit = max(hit, first ? in_a(p + o) : in_b(p + o));
			}
		}
		if (hit > 0.5) return 0.78 - 0.19 * float(r);
	}
	return wall ? 0.0 : spill(p, first);
}

// 是不是画着她
float hers(vec2 p) {
	vec2 q = floor(p - me_box.xy);
	if (q.x < 0.0 || q.y < 0.0 || q.x >= me_box.z || q.y >= me_box.w) return 0.0;
	if (me_flip > 0.5) q.x = me_box.z - 1.0 - q.x;
	return step(0.5, texelFetch(me, ivec2(q + me_from), 0).a);
}

void fragment() {
	vec2 p = floor(at) + 0.5;
	float light = 0.0;
	if (lit_a > 0.0) light = hole(p, true) * lit_a * parted(p, gate_a, part_a);
	if (lit_b > 0.0) light = max(light, hole(p, false) * lit_b * parted(p, gate_b, part_b));
	light = max(light, hers(p));
	COLOR = vec4(mix(vec3(1.0), dark, much * (1.0 - light)), 1.0);
}
