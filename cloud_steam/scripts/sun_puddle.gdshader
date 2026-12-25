shader_type canvas_item;
render_mode unshaded;
// 街上和地底下：太阳照不进来，脚底下只有薄薄一条。UV = 离正中几像素；COLOR = 半宽、半厚、浓淡、离地多高
uniform vec4 ink;
varying flat vec4 who;

void vertex() { who = COLOR; }

void fragment() {
	vec2 q = floor(UV) + 0.5;
	float r = dot(q / who.xy, q / who.xy);
	COLOR = vec4(ink.rgb, r < 1.0 ? ink.a * who.z * (r > 0.62 ? 0.72 : 1.0) : 0.0);
}
