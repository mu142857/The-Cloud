shader_type canvas_item;
render_mode unshaded, blend_mul;
// 进屋以后屋外压暗（indoor.gd）。一张盖满一屏的片，只乘颜色：白 = 不动，dark = 全压下去。
// 屋里那块照「室内」那张图的样子空出来。外沿十二像素分四档暗下去，只算在这栋房子自己的墙和屋檐上（屋身那张图）、和屋里地面底下那条路上：
// 天很亮，要是也留一圈，看着就是给屋子描了个白框。
#include "res://planets/scripts/door_part.gdshaderinc"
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
uniform sampler2D me : filter_nearest;         // 她这一帧的图：她站在屋外的那一小会儿（出门、上屋顶），她自己只暗一点点
uniform vec4 me_box = vec4(0.0);               // 画在世界里哪个框
uniform vec2 me_from = vec2(0.0);              // 从图的哪儿开始取
uniform float me_lit = 1.0;                    // 她自己留几成亮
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

// 墙本来就浅的，外沿少亮一点：不然瓦匠家、通铺那种白墙会留一圈白框
float pale(vec2 p, bool first) {
	vec3 c = first ? texelFetch(body_a, ivec2(floor(p - box_a.xy)), 0).rgb : texelFetch(body_b, ivec2(floor(p - box_b.xy)), 0).rgb;
	return min(1.0, 0.26 / max(dot(c, vec3(0.3, 0.59, 0.11)), 0.01));
}

float grey(vec2 p, bool first) {
	vec4 c = first ? texelFetch(body_a, ivec2(floor(p - box_a.xy)), 0) : texelFetch(body_b, ivec2(floor(p - box_b.xy)), 0);
	return dot(c.rgb, vec3(0.3, 0.59, 0.11)) * step(0.5, c.a);
}

// 压暗了的墙：一乘就糊成一整块平的。比四周亮的多留一点，暗的少留一点，砖、裂口、檩子头还认得出
float grain(vec2 p, bool first) {
	float here = grey(p, first);
	float sum = 0.0;
	float n = 0.0;
	for (int i = 0; i < 8; i++) {
		vec2 o = i == 0 ? vec2(3.0, 0.0) : i == 1 ? vec2(-3.0, 0.0) : i == 2 ? vec2(0.0, 3.0) : i == 3 ? vec2(0.0, -3.0) : i == 4 ? vec2(8.0, 4.0) : i == 5 ? vec2(-8.0, 4.0) : i == 6 ? vec2(8.0, -4.0) : vec2(-8.0, -4.0);
		if ((first ? wall_a(p + o) : wall_b(p + o)) < 0.5) continue;
		sum += grey(p + o, first);
		n += 1.0;
	}
	if (n < 6.0) return 0.0;
	return clamp(0.07 + (here - sum / n) * 1.3, 0.0, 0.17);
}

// 陡边：往旁边挪两格，就到了屋子里头高出好几行的地方（大缸那种斜肚子）。平的、缓的屋顶不算
bool steep(vec2 p, bool first) {
	vec2 l = p + vec2(-2.0, -2.0);
	vec2 r = p + vec2(2.0, -2.0);
	return (first ? max(in_a(l), in_a(r)) : max(in_b(l), in_b(r))) > 0.5;
}

// 门前那段路，亮到房子两头不能一刀切齐：往外再淡六档，一档四像素上下，隔两行错开一点，边就不直。
// 只认屋里地面底下的：那一列往上十二像素里有屋子、自己这一行又不在屋里。所以墙两边的天不会亮
float spill(vec2 p, bool first) {
	float row = floor(p.y * 0.5);
	float shift = floor(fract(sin(row * 12.9898) * 43758.5453) * 5.0) - 2.0;
	float best = 0.0;
	for (int r = 5; r < 9; r++) {      // 头顶上左右都还是屋子：在斜着的窑底下，不是房子两头，坡底下不再亮一条
		vec2 up = p - vec2(0.0, RING * float(r));
		if ((first ? in_a(up) * in_a(up + vec2(16.0, 0.0)) * in_a(up - vec2(16.0, 0.0)) : in_b(up) * in_b(up + vec2(16.0, 0.0)) * in_b(up - vec2(16.0, 0.0))) > 0.5) return 0.0;
	}
	for (int k = 1; k < 7; k++) {
		for (int side = 0; side < 2; side++) {
			vec2 c = p + vec2((float(k) * 4.0 + shift) * (side == 0 ? 1.0 : -1.0), 0.0);
			if ((first ? in_a(c) : in_b(c)) > 0.5) continue;
			vec2 inward = c + vec2(side == 0 ? 24.0 : -24.0, 0.0);      // 同一行再往屋里还是屋子：没到地面底下，只是墙边凹了一格
			if ((first ? in_a(inward) : in_b(inward)) > 0.5) continue;
			for (int r = 1; r < 5; r++) {
				vec2 up = c - vec2(0.0, RING * float(r));
				if ((first ? in_a(up) : in_b(up)) < 0.5) continue;
				if ((first ? max(in_a(up - vec2(0.0, 20.0)), in_a(up - vec2(0.0, 14.0))) : max(in_b(up - vec2(0.0, 20.0)), in_b(up - vec2(0.0, 14.0)))) < 0.5) continue;      // 上头得真有一屋子高：墙边凹一格、屋檐探出来的那几行不算，不然半空亮一排短齿
				if ((first ? wall_a(up) : wall_b(up)) > 0.5) break;      // 自己带着门槛那条边的（凉沟），底下不照
				best = max(best, (0.78 - 0.19 * float(r)) * (1.0 - float(k) / 7.0));
				break;
			}
		}
	}
	return best;      // 六档都看完，挑最亮的。头一个有数就收，斜边的屋子两头会亮一格暗一格，像砖缝
}

// 底下还有屋子：是墙根凹进去的一格，或者从屋子前头斜穿过去的木头，不是门前的路。窑里的地是斜的，那底下没有屋子
bool under(vec2 p, bool first) {
	for (int k = 1; k < 7; k++) {
		vec2 l = p + vec2(-4.0, 6.0 * float(k));
		vec2 r = p + vec2(4.0, 6.0 * float(k));
		if ((first ? max(in_a(l), in_a(r)) : max(in_b(l), in_b(r))) > 0.5) return true;
	}
	return false;
}

// 屋里 1，外沿一档档下去，再外面 0
float hole(vec2 p, bool first) {
	if ((first ? in_a(p) : in_b(p)) > 0.5) {
		// 最顶上那一行跟屋顶一起暗：搁在屋顶上的罐子，底边正压在这一行
		// 陡边不算：每级台阶都有个「最顶上」，一格一格压黑就是一串点
		return (first ? in_a(p - vec2(0.0, 1.0)) : in_b(p - vec2(0.0, 1.0))) > 0.5 || steep(p, first) ? 1.0 : 0.0;
	}
	bool wall = (first ? wall_a(p) : wall_b(p)) > 0.5;
	// 屋顶最上头那两行太阳照的亮边，跟着天一起暗：屋里顶到屋顶的，不然黑里浮着一条亮线
	if (wall && (first ? wall_a(p - vec2(0.0, 2.0)) : wall_b(p - vec2(0.0, 2.0))) < 0.5 && !steep(p, first)) return 0.0;
	if (wall && (first ? in_a(p + vec2(0.0, 2.0)) : in_b(p + vec2(0.0, 2.0))) > 0.5 && !steep(p, first)) return 0.0;      // 紧贴屋顶那两行：罐子底下不留一条亮线
	for (int r = 1; r < 5; r++) {
		float d = RING * float(r);
		float s = floor(d * 0.7 + 0.5);
		vec2 up = p - vec2(0.0, d);
		float hit = first ? in_a(up) : in_b(up);
		if (!wall && hit > 0.5 && under(p, first)) return 0.0;
		if (!wall && hit > 0.5 && (first ? wall_a(up) : wall_b(up)) > 0.5) return 0.0;      // 自己带着门槛那条边的（凉沟），底下不照
		if (wall) {
			for (int i = 0; i < 4; i++) {      // 只往两边和底下亮；屋顶上的矮墙、罐子不亮，不然底下一截白，像浮着
				vec2 o = i == 0 ? vec2(d, 0.0) : i == 1 ? vec2(-d, 0.0) : i == 2 ? vec2(s, -s) : vec2(-s, -s);
				hit = max(hit, first ? in_a(p + o) : in_b(p + o));
			}
		}
		if (hit > 0.5) return wall ? max((0.78 - 0.19 * float(r)) * pale(p, first), grain(p, first)) : 0.78 - 0.19 * float(r);
	}
	return wall ? grain(p, first) : spill(p, first);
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
	light = max(light, hers(p) * me_lit);
	COLOR = vec4(mix(vec3(1.0), dark, much * (1.0 - light)), 1.0);
}
