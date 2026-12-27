shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// 飞碟的灯：一道往下张开的光，碰到地、碰到板桥的面、碰到车棚的顶就停，桥底下只从板缝漏几道。光里飘着灰。
#include "res://planets/scripts/drone.gdshaderinc"
uniform vec3 glow;            // 光柱加多少，0～1
uniform vec3 glow_low;        // 照在地上的那一摊加多少
uniform float veil = 0.36;
uniform float fleck = 0.235;  // 一粒亮灰加多少
varying vec2 at;

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

void fragment() {
	vec2 p = floor(at) + 0.5;
	vec3 b = beam(p);
	COLOR = vec4((glow * b.x + glow_low * b.y + vec3(1.0, 0.85, 0.6) * fleck * b.z) * power, b.x * veil * power);          // 盖掉底下几成：亮沙上靠它，光束中间才不断开
}
