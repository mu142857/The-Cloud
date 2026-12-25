shader_type canvas_item;
render_mode unshaded;
// 钻洞换地方：黑从画面边上照着洞口的拱形收进来，那一头再照着那边的洞口张开（mouth.gd）。一屏大，坐标是屏幕上的像素。
uniform vec4 arch;            // 拱：正中 x、脚底 y、半宽、多高
uniform float reach = 400.0;  // 比拱大出多少像素还看得见，负的就是比拱还小
uniform vec3 ink = vec3(0.106, 0.043, 0.035);
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 p = floor(at);
	float yy = p.y - (arch.y - arch.w + arch.z);
	float dx = abs(p.x - arch.x);
	float d = yy < 0.0 ? length(vec2(dx, yy)) - arch.z : max(dx - arch.z, p.y - arch.y);
	float a = d >= reach ? 1.0 : d >= reach - 3.0 ? 0.55 : d >= reach - 7.0 ? 0.25 : 0.0;
	COLOR = vec4(ink, a);
}
