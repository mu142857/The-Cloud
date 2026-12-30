shader_type canvas_item;
// 玻璃里映出来的窗框、灯、主角：普通的图，和 mirror.gdshader 一样叠法。
render_mode unshaded, blend_premul_alpha;
uniform float strength = 0.15;
uniform float power = 1.0;

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	float g = t.a * strength;
	COLOR = vec4(t.rgb * power * g, g * 0.55);
}
