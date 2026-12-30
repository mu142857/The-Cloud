shader_type canvas_item;
// 金楼离远了罩的那层雾：much 几成，由 sky.gd 按离开多远分八档给。楼顶窗里那个人影跟着用同一份。
render_mode unshaded;
#include "res://planets/scripts/oscar_mall/tone.gdshaderinc"
uniform vec3 fog = vec3(0.333, 0.220, 0.259);
uniform float much = 0.0;

void fragment() {
	if (much > 0.0) COLOR.rgb = from_ok(mix(to_ok(COLOR.rgb), to_ok(fog), much));
}
