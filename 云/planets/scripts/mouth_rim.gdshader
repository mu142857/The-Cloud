shader_type canvas_item;
render_mode unshaded, blend_mul;
// 钻洞那圈黑的边上两档（mouth.gd）。只乘颜色：亮天、亮沙走到边上变暖褐，不发灰；本来就暗的地方只会更暗，不多出一圈亮边。
uniform vec4 arch;            // 和 mouth.gdshader 一样
uniform float reach = 400.0;
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 p = floor(at);
	float yy = p.y - (arch.y - arch.w + arch.z);
	float dx = abs(p.x - arch.x);
	float d = yy < 0.0 ? length(vec2(dx, yy)) - arch.z : max(dx - arch.z, p.y - arch.y);
	COLOR = vec4(d >= reach - 3.0 ? vec3(0.50, 0.29, 0.18) : d >= reach - 7.0 ? vec3(0.80, 0.62, 0.45) : vec3(1.0), 1.0);
}
