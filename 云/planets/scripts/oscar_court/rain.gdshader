shader_type canvas_item;
// 法务街的雨。照 scripts/city_rain.gdshader，只多一件事：x < 0 那一段（法院）没有第四盏路灯，换成公正雕像自己的泛光灯。
// 作者的雨每 960 格重复一次，灯也跟着重复，所以要拿屏幕上的位置算回世界 x，才分得出是哪一段。x >= 0 的地方和原来一模一样。
render_mode blend_mix, unshaded;

uniform vec4 lights[4];
uniform int n_lights = 0;
uniform float light_bottom = 228.0;
uniform vec4 color_lit : source_color = vec4(0.66, 0.72, 0.75, 1.0);
uniform float lit_boost = 2.6;
uniform float y_dim = 183.0;
uniform float dim = 0.45;
uniform float wrap = 960.0;
uniform float bottom = 228.0;
uniform bool only_lit = false;
uniform mat4 to_local;
uniform float cam_left = 0.0;
uniform vec2 flood = vec2(-75.0, 51.0);      // 泛光灯的灯口

varying vec2 lp;

void vertex() {
	lp = (to_local * (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0))).xy;
}

void fragment() {
	vec4 c = COLOR * texture(TEXTURE, UV);
	float wx = SCREEN_UV.x * 480.0 + cam_left;
	float lit = 0.0;
	for (int i = 0; i < n_lights; i++) {
		if (i == 3 && wx < 0.0) continue;
		vec4 l = lights[i];
		float t = (lp.y - l.y) / max(1.0, light_bottom - l.y);
		float half_w = max(1.0, mix(l.z, l.w, clamp(t, 0.0, 1.0)));
		float dx = abs(mod(lp.x - l.x + wrap * 0.5, wrap) - wrap * 0.5);
		float k = step(0.0, t) * step(t, 1.0) * (1.0 - smoothstep(half_w * 0.55, half_w, dx)) * mix(1.0, 0.35, t);
		lit = max(lit, k);
	}
	if (wx < -40.0 && wx > -270.0) {
		vec2 d = vec2(flood.x - wx, lp.y - flood.y);
		float a = degrees(atan(d.y, d.x));
		float k = step(-20.0, a) * step(a, 78.0) * pow(clamp(1.0 - length(d) / 190.0, 0.0, 1.0), 1.2);
		lit = max(lit, k * (wx > -150.0 ? 0.8 : 0.3));
	}
	c.rgb = mix(c.rgb, color_lit.rgb, lit);
	c.a *= (only_lit ? lit : 1.0) * mix(1.0, lit_boost, lit) * mix(1.0, dim, smoothstep(y_dim - 6.0, y_dim + 6.0, lp.y) * (1.0 - lit));
	c.a *= 1.0 - smoothstep(bottom - 1.5, bottom, lp.y);
	COLOR = c;
}
