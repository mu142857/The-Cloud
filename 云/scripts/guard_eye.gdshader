shader_type canvas_item;
render_mode unshaded;

// 路灯照亮铁甲，面罩里的黄灯在两盏路灯之间也保持原亮度。
void fragment() {
	vec4 lamp = texture(TEXTURE, UV);
	float mask = smoothstep(0.68, 0.89, lamp.r) * smoothstep(0.48, 0.68, lamp.g);
	COLOR = vec4(mix(COLOR.rgb, lamp.rgb, mask), COLOR.a);
}
