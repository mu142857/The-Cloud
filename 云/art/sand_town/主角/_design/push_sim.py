"""推缸：身子，80×72 的格子，hero.png 第 9 行（cloud_steam/tools/hero_make.py 装进去）。触手是 look_hero.gd 现算的。
push(n)  身子往前压，两只手撑在缸肩上，n = 0 轻轻推着、1 推着走、2 使劲、3 使足了劲（眯着眼）
直接跑出一张对照：python3 -B push_sim.py 图.png"""
import sys
from tug_sim import *
LEAN_F = [.12, .24, .38, .48]
HANDS = [((57, 45), (62, 35)), ((58, 45), (63, 35)), ((60, 47), (64, 37)), ((62, 48), (65, 38))]      # 远处的手，近处的手低十四格、靠前一点，上下错开
PALM = [".LM.M.", "LLMLMD", "LLMLMD", "LLLLMD", "LLLMMD", ".LMMD.", "..MD.."]      # 手掌竖着贴在缸上，手指朝上，手腕在左边：不攥拳、袖口不竖在手底下，就不像握着棍
def push(n):
    sl = LEAN_F[n]; o = blank(); sh = lambda y: max(PIV-y, 0)*sl; h, f, c = parts(); f = strain(f) if n == 3 else f; U_ = lambda z: up(z, -sl, PIV); nod = [0, 2, 3, 2][n]
    t = tilt(np.roll(h, 8, 0), [.05, .10, .10, .04][n], 0, [0, 0, -1, -2][n]); H_ = lambda z, d: np.roll(level(z, -sl, PIV), (nod+d, n), (0, 1))
    b = blank(); skirt(b, .15+.1*n, .5, top=43, L=11); lay(b, torso()); (ex, ey), (hx, hy) = HANDS[n]
    far = blank(); tube(far, bez((46+sh(37), 38), (ex-6, ey+1), (hx-7, hy+7), (hx-2, hy+1)), 2.7, 2.2, M.FAR_); lay(o, far); glove(o, PALM, hx-2, hy-4, 1)
    lay(o, U_(b)); lay(o, H_(f, 0)); lay(o, U_(c)); hat = H_(t, -8); lay(o, hat)
    tube(o, bez((31+sh(38), 38.5), (ex-24, ey+3), (ex-16, ey+12), (hx-6, hy+13)), 2.9, 2.2, M.NEAR); glove(o, PALM, hx-5, hy+9); o = lone(clean(o)); return o, (hat[..., 3] > 127) & (o[..., 3] > 127)
if __name__ == "__main__":
    from PIL import Image
    v = Image.open("../../../../../cloud_steam/art/newlook/big_ear/缸.png").convert("RGBA").crop((0, 0, 34, 40)); o = Image.new("RGB", (100*4, 78), (222, 178, 138))
    for i in range(4): im = Image.fromarray(push(i)[0]); o.paste(v, (i*100+40+14, 72-40), v); o.paste(im, (i*100, 2), im)
    o.resize((o.width*4, o.height*4), 0).save(sys.argv[1])
