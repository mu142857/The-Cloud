shader_type canvas_item;
render_mode unshaded;
// 滑子压弯的那一段绳子。绳子画死在前景那张大图里，所以读已经画好的画面：绳子那几行往下挪，空出来的用绳子上头的补。
// 前面一定要有一个 BackBufferCopy，不然读到的是早先的画面。算法和 滑子.py 的 压 一样。
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float line[65];             // 绳子上沿在哪一行，从这一片的左上角算，每 4 像素一个
uniform float mid = 130.0;          // 轮子压着哪一列
uniform float deep = 5.4;
uniform float thick = 5.0;          // 绳子连上下的边一共几行
uniform vec2 view = vec2(480.0, 270.0);
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 p = floor(at);
	int i = clamp(int(p.x / 4.0), 0, 63);
	float top = floor(mix(line[i], line[i + 1], fract(p.x / 4.0)) + 0.5) - 1.0;
	float k = floor(deep * exp(-pow(max(abs(p.x - mid) - 15.0, 0.0) / 62.0, 1.1)) + 0.5);
	float up = p.y >= top && p.y < top + k ? k + 1.0 : p.y >= top + k && p.y < top + k + thick ? k : 0.0;
	COLOR = vec4(texture(screen_tex, SCREEN_UV - vec2(0.0, up / view.y)).rgb, up > 0.0 ? 1.0 : 0.0);
}
