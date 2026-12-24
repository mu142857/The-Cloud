shader_type canvas_item;
render_mode unshaded;
// 天和云：每段一张换过颜色的图（tools/air_bake.py 从 sky.png 换的），换段的时候从这张慢慢变到那张
uniform sampler2D from_tex : filter_nearest, repeat_enable;
uniform sampler2D to_tex : filter_nearest, repeat_enable;
uniform float turn;
uniform float drift;          // 云自己飘了多少像素

varying float fade;           // 整套背景淡出淡进（backdrop.gd）

void vertex() {
	fade = COLOR.a;
}

void fragment() {
	vec2 uv = UV - vec2(floor(drift) / float(textureSize(from_tex, 0).x), 0.0);
	vec4 a = texture(from_tex, uv);
	COLOR = vec4(mix(a.rgb, texture(to_tex, uv).rgb, turn), a.a * fade);
}
