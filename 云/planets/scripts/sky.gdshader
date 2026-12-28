shader_type canvas_item;
render_mode unshaded;
// 天的几层（scripts/sky.gd 挂）：TEXTURE 是白天那张，dusk 是傍晚那张，换段的时候一格一格从这张变到那张。两张的外形一样。
uniform sampler2D dusk : filter_nearest;
uniform float night = 0.0;                    // 几成傍晚
uniform float sun_shift_px = 0.0; // 吊篮附近，底图左侧沿边缘镜像延伸
uniform float cloud_x = -1.0;  // 云图在屏幕左边缘的采样位置，镜像衔接两端
// 沙墙：沙后头高台的影子（减）、太阳埋在沙里的光（加），都只画在沙自己身上。_at = 那张图的左上角在沙墙的第几格
uniform sampler2D shade : filter_nearest; uniform vec2 shade_at; uniform float shade_k = 0.0;
uniform sampler2D glow1 : filter_nearest; uniform vec2 glow1_at; uniform float glow1_k = 0.0;
uniform sampler2D glow2 : filter_nearest; uniform vec2 glow2_at; uniform float glow2_k = 0.0;
uniform sampler2D glow3 : filter_nearest; uniform vec2 glow3_at; uniform float glow3_k = 0.0;
uniform vec3 glow_dusk = vec3(1.0);           // 傍晚沙里的光乘多少
varying vec4 tint;

vec3 pick(sampler2D t, vec2 p, float k) {
	if (k <= 0.0 || any(lessThan(p, vec2(0.0))) || any(greaterThanEqual(p, vec2(textureSize(t, 0))))) return vec3(0.0);
	vec4 c = texelFetch(t, ivec2(p), 0);
	return c.a > 0.5 ? c.rgb * k : vec3(0.0);
}

void vertex() { tint = COLOR; }

void fragment() {
	vec2 uv = vec2(abs(UV.x - sun_shift_px * TEXTURE_PIXEL_SIZE.x), UV.y);
	if (cloud_x >= 0.0) uv.x = 1.0 - abs(mod(uv.x + cloud_x, 2.0) - 1.0);
	vec4 c = texture(TEXTURE, uv);
	float core = step(0.93, c.b);
	c.rgb = mix(c.rgb, texture(dusk, uv).rgb, night);
	vec2 p = floor(UV / TEXTURE_PIXEL_SIZE);
	c.rgb = max(c.rgb - pick(shade, p - shade_at, shade_k), vec3(0.0));
	c.rgb += (pick(glow1, p - glow1_at, glow1_k) + pick(glow2, p - glow2_at, glow2_k) + pick(glow3, p - glow3_at, glow3_k)) * mix(vec3(1.0), glow_dusk, night);
	COLOR = vec4(min(c.rgb, vec3(1.0)) * mix(tint.rgb, vec3(1.0), core), c.a * tint.a);
}
