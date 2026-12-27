shader_type canvas_item;
render_mode unshaded;
// 街上和地底下：太阳照不进来，脚底下只有薄薄一条。UV = 离正中几像素；COLOR = 半宽、半厚、浓淡、换成暖棕几成（主角站在大太阳底下）
uniform vec4 ink;
uniform vec3 warm;
varying flat vec4 who;

void vertex() { who = COLOR; }

void fragment() {
	vec2 q = floor(UV) + 0.5;
	float r = dot(q / who.xy, q / who.xy);
	COLOR = vec4(mix(ink.rgb, warm, who.w), r < 1.0 ? ink.a * who.z * (r > 0.62 ? 0.72 : 1.0) : 0.0);
}
