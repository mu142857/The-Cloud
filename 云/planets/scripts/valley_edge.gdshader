shader_type canvas_item;
render_mode blend_mix;

// 两张图的西沿同在河谷坐标 1802。按原图像素过渡，镜头来回走时边界不动。
uniform float blend_width;

void fragment() {
	COLOR.a *= smoothstep(0.0, blend_width, UV.x / TEXTURE_PIXEL_SIZE.x);
}
