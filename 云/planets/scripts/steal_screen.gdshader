shader_type canvas_item;
render_mode unshaded;
// 偷窃小游戏的画布（960×540）放大到窗口：窗口不是整数倍时（比如 1.85 倍），直接取最近的像素会有的粗有的细。
// 这里每个像素里面保持纯色，只在两个像素交界、不到一个屏幕像素宽的地方过渡。整数倍时和硬边一模一样。
// 贴图过滤要开 LINEAR。

void fragment() {
	vec2 px = UV / TEXTURE_PIXEL_SIZE;
	vec2 s = max(vec2(1.0), 1.0 / max(fwidth(px), vec2(1e-5)));   // 一个画布像素占几个屏幕像素
	vec2 f = fract(px);
	vec2 at = floor(px) + clamp(f * s, 0.0, 0.5) + clamp((f - 1.0) * s + 0.5, 0.0, 0.5);
	COLOR = texture(TEXTURE, at * TEXTURE_PIXEL_SIZE);
}
