shader_type canvas_item;
// 商业城的路人。站着的（顶点色绿 = 0）光已经画死，照原样出。
// 站着的人朝天光的那条暖边也画死了；来回走的按顶点色蓝现画：0.5 没有，往 1 是图的右边亮，往 0 是左边亮，离 0.5 多远就是几成。
// 来回走的（绿 = 1）一张图上下两份：上半张光从图的左边来，下半张从右边来；顶点色红 = 右边来的光占几成。由 crowd.gd 给。
render_mode unshaded;
#include "res://planets/scripts/oscar_mall/tone.gdshaderinc"
uniform vec3 warm = vec3(0.941, 0.604, 0.471);

varying vec4 how;

void vertex() {
	how = COLOR;
}

void fragment() {
	vec4 a = texture(TEXTURE, UV);
	if (how.g > 0.5) {
		a.rgb = mix(a.rgb, texture(TEXTURE, UV + vec2(0.0, 0.5)).rgb, how.r);
		float rim = how.b - 0.5;
		if (abs(rim) > 0.04 && texture(TEXTURE, UV + vec2(sign(rim) * TEXTURE_PIXEL_SIZE.x, 0.0)).a < 0.5) a.rgb = warm_edge(a.rgb, warm, abs(rim));
	}
	COLOR = vec4(a.rgb, step(0.5, a.a));
}
