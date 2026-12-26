shader_type canvas_item;
// 3D 转像素的人物（tools/pixel3d/）用的光：颜色图只有固有色，明暗全靠法线图现算，都是整档的硬边，没有渐变。
//   fragment：环境光。法线朝天的那些面是中间档（amb_mid），其余是暗部（amb_dark）。
//   light：场景里的 Light2D。按法线和灯的夹角分两档往上加；灯的贴图本身也是硬边的。
// 眼睛（eye 那个颜色）不吃光，夜里一直亮着。

uniform vec3 amb_dark : source_color = vec3(0.37, 0.41, 0.54);
uniform vec3 amb_mid : source_color = vec3(0.54, 0.58, 0.69);
uniform vec3 sky_dir = vec3(0.25, 0.85, 0.45);     // 法线图的坐标：x 右、y 上、z 朝镜头
uniform float flip = 1.0;                          // 朝左时 -1
uniform vec3 eye : source_color = vec3(0.98, 0.84, 0.47);

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 n = texture(NORMAL_TEXTURE, UV).rgb * 2.0 - 1.0;
	n.x *= flip;
	float d = dot(normalize(n), normalize(sky_dir));
	vec3 de = abs(c.rgb - eye);
	bool is_eye = max(de.r, max(de.g, de.b)) < 0.02;
	COLOR = vec4(is_eye ? c.rgb : c.rgb * (d > 0.42 ? amb_mid : amb_dark), c.a);
}

void light() {
	vec4 c = texture(TEXTURE, UV);
	vec3 de = abs(c.rgb - eye);
	float d = dot(NORMAL, LIGHT_DIRECTION);
	float band = d > 0.55 ? 1.0 : (d > 0.05 ? 0.45 : 0.0);
	if (max(de.r, max(de.g, de.b)) < 0.02) band = 0.0;
	LIGHT = vec4(c.rgb * LIGHT_COLOR.rgb * LIGHT_ENERGY * band, LIGHT_COLOR.a);
}
