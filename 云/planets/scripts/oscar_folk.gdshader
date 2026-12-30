shader_type canvas_item;
// 奥斯卡星两站的人。上明度的算法照 scripts/city_crowd_ramp.gdshader，多一件事：帧图里存了两份光，
// 红通道 = 光从图的左边来，绿通道 = 光从右边来。顶点色的红 = 往右那份占多少（0 / 0.25 / … / 1），由 oscar_folk.gd 按灯的位置给。
render_mode unshaded;

uniform vec4 lo : source_color = vec4(0.1, 0.1, 0.11, 1.0);
uniform vec4 hi : source_color = vec4(0.2, 0.2, 0.21, 1.0);
uniform vec4 rim : source_color = vec4(0.3, 0.3, 0.31, 1.0);
uniform vec4 glow : source_color = vec4(0.45, 0.55, 0.6, 1.0);
// 商业城的人衣服有底色：lo 和 hi 中间再插两档。four = 0 时不用，和原来一样。
uniform vec4 low_mid : source_color = vec4(0.13, 0.13, 0.14, 1.0);
uniform vec4 high_mid : source_color = vec4(0.17, 0.17, 0.18, 1.0);
uniform float four = 0.0;

varying vec4 vcol;

void vertex() {
	vcol = COLOR;
}

vec3 cloth(float k) {
	if (four < 0.5) {
		return mix(lo.rgb, hi.rgb, k);
	}
	k *= 3.0;
	return k < 1.0 ? mix(lo.rgb, low_mid.rgb, k) : (k < 2.0 ? mix(low_mid.rgb, high_mid.rgb, k - 1.0) : mix(high_mid.rgb, hi.rgb, k - 2.0));
}

vec3 tone(float g) {
	return g > 248.0 ? rim.rgb : (g > 225.0 ? glow.rgb : (g > 190.0 ? mix(hi.rgb, rim.rgb, 0.5)
		: cloth(clamp((g - 30.0) / 146.0, 0.0, 1.0))));
}

void fragment() {
	if (vcol.a < 0.99) {          // 脚下的影子，原样画
		COLOR = vcol;
	} else {
		vec4 t = texture(TEXTURE, UV);
		COLOR = vec4(mix(tone(t.r * 255.0), tone(t.g * 255.0), vcol.r), step(0.5, t.a));
	}
}
