shader_type canvas_item;
// 走进地铁口的行人：上色和 scripts/city_crowd_ramp.gdshader 一样，多一样，顶点色的 alpha 管淡出（那边拿半透明的顶点色当脚下的影子）。
render_mode unshaded;

uniform vec4 lo : source_color = vec4(0.1, 0.1, 0.11, 1.0);
uniform vec4 hi : source_color = vec4(0.2, 0.2, 0.21, 1.0);
uniform vec4 rim : source_color = vec4(0.3, 0.3, 0.31, 1.0);
uniform vec4 glow : source_color = vec4(0.45, 0.55, 0.6, 1.0);

varying vec4 vcol;

void vertex() {
	vcol = COLOR;
}

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	float g = t.r * 255.0;
	vec3 c = g > 248.0 ? rim.rgb : (g > 225.0 ? glow.rgb : (g > 190.0 ? mix(hi.rgb, rim.rgb, 0.5)
		: mix(lo.rgb, hi.rgb, clamp((g - 30.0) / 146.0, 0.0, 1.0))));
	COLOR = vec4(c * vcol.rgb, step(0.5, t.a) * vcol.a);
}
