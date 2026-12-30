shader_type canvas_item;
// 商业城的路人。站着的（顶点色绿 = 0）光已经画死，照原样出。
// 来回走的（绿 = 1）一张图上下两份：上半张光从图的左边来，下半张从右边来；顶点色红 = 右边来的光占几成。由 crowd.gd 给。
render_mode unshaded;

varying vec4 how;

void vertex() {
	how = COLOR;
}

void fragment() {
	vec4 a = texture(TEXTURE, UV);
	if (how.g > 0.5) a.rgb = mix(a.rgb, texture(TEXTURE, UV + vec2(0.0, 0.5)).rgb, how.r);
	COLOR = vec4(a.rgb, step(0.5, a.a));
}
