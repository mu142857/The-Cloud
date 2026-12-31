"""伸进包里抓你的那只手，三位店主各一只。160×480 一格，六格：0 张着、1 5 拍一拍、2 攥住、3 往左探、4 往右探；手腕都在 (80, 396)。
和 art/steal/reach.png 同一个格局，steal_game.gd 直接用。鼹老板是刨土的宽爪子，企鹅师傅是整条翅膀，长颈鹿先生是大衣袖子里的蹄子。"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_shops.faces import Cv, shape, cord, dense, ring, WINE, CREAM, GREY, INK, SKIN, WOOD, GOLD, RIM, R
SPREAD = ((0, 1, 0), (0, .62, 0), (0, .0, 0), (-15, .96, -9), (15, .96, 9), (0, .8, 3))                       # 往哪歪几度、手指伸几成、手指再偏几度
def sleeve(c, col, seed, end=376, w=27, tone=0.0):
    """袖子：从上头一直垂到手腕。几道斜褶是胳膊弯着压出来的，长短不一样"""
    q = [(83, -40, w), (79, 40, w - 1), (83, 120, w + .6), (79, 200, w - 1), (82, 280, w + .8), (80, 340, w - .6), (80, end, w - 6)]; m, z = c.tube(dense(q)); z = z + c.noise(9, 11, seed) * .8
    F = [([(56, y + 8), (68, y - 3), (84, y - 6), (99, y - 15)], 2.8, 4.4) for y in (302, 190, 82)] + [([(106, y - 4), (95, y + 5), (80, y + 9), (70, y + 7)], 2.6, 4) for y in (250, 140, 30)] + [([(80 + o * 17, end - 2), (80 + o * 23, end - 34 + 6 * np.sin(o * 9)), (80 + o * 22, end - 66 + 14 * np.cos(o * 7))], 2.4, 3.6) for o in (-.7, -.2, .34, .8)]
    for f, a, b in F: z = z + c.groove(f, a, b, n=48)
    c.paint(m, z, col, tone=tone - np.clip((end - c.V) / 160, 0, 1) * 1.5 + c.noise(14, 12, seed + 1) * .5, rim=RIM, edge=1, shade=None)
def cuff(c, col, y=385, w=24, tone=.4): cord(c, [(80 - w, y - 5, 5), (80 - w * .5, y, 6), (80, y + 1.6, 6.2), (80 + w * .5, y, 6), (80 + w, y - 5, 5)], col, tone)
def paw(c, i, col, tip, n=4, wide=30, ln=38, w=8.6, palm=(17, 21), seed=4):
    """手掌加手指。攥住的时候手指折回来，指节朝下，一根压着一根"""
    a, k, lean = SPREAD[i]; t = np.radians(a); D = np.array([np.sin(t), np.cos(t)]); X = np.array([D[1], -D[0]]); o = np.array([80 + a * .1, 392.0]); at = lambda x, y: tuple(o + X * x + D * y)
    base = lambda j: (j - (n - 1) / 2) * wide / (n - 1)
    def finger(j):
        x = base(j); f = 1 - abs(j - (n - 1) / 2) * .1; b = np.array(at(x, 26 - abs(x) * .12)); g = np.radians(a + lean + x * .75); d = np.array([np.sin(g), np.cos(g)]); p = np.array([d[1], -d[0]]); L = ln * f
        if k < .1:                                                                                             # 攥着：指节鼓出来，指尖收进掌心
            e = b + D * 13; cord(c, [(*b, w), (*(b + (e - b) * .55), w * 1.06), (*e, w * .92)], col, -.1 - .2 * (j % 2)); c.add(c.mask(ring(*(b + (e - b) * .72), w * .62, w * .5)), 1); return
        e = b + d * L * k; h = b + (e - b) * .55 + p * x * .1; tip(c, e, d, w, k); cord(c, [(*b, w), (*h, w * .95), (*e, w * .74)], col, -.1 + (k < .7) * -.4); c.line([tuple(h - p * w * .7), tuple(h + d * 1.5), tuple(h + p * w * .7)], -1)
    J = sorted(range(n), key=lambda j: -abs(j - (n - 1) / 2)); [finger(j) for j in J if k >= .1]
    m = c.mask([at(-palm[0] * .62, -6), at(palm[0] * .62, -6), at(palm[0], 10), at(palm[0] * 1.02, 24), at(palm[0] * .5, palm[1] + 12), at(-palm[0] * .5, palm[1] + 12), at(-palm[0] * 1.02, 24), at(-palm[0], 10)]); z = c.puff(m, .8, 2.2) + c.noise(4, 4, seed) * .6
    for j in range(n): z = z + 1.5 * np.exp(-(c.far([at(base(j) * .4, 4), at(base(j) * .9, 24)], n=30) / 2.4) ** 2)          # 手背上的筋，通到每根手指
    c.paint(m, z, col, tone=.1 + c.noise(7, 6, seed + 2) * .5, rim=RIM, edge=1)
    if k < .1: [finger(j) for j in J]
def claw(c, e, d, w, k): cord(c, [(*(e + d * 1), w * .56), (*(e + d * 9), w * .42), (*(e + d * 17 * max(k, .7)), 1.2)], CREAM, .3)
def hoof(c, e, d, w, k): p = np.array([d[1], -d[0]]); shape(c, [tuple(e - p * w * .7 - d * 3), tuple(e + p * w * .7 - d * 3), tuple(e + p * w * .9 + d * 8), tuple(e + d * 11), tuple(e - p * w * .9 + d * 8)], R("wood", .4, 5.4), .8, .3)
def mole(c, i): sleeve(c, WINE, 11); paw(c, i, GREY, claw, 4, 33, 23, 8.4, (20, 19)); cuff(c, CREAM, 385, 25)
def giraffe(c, i): sleeve(c, WOOD, 21, tone=-.6); paw(c, i, SKIN, hoof, 3, 24, 31, 8.8, (15.5, 20), 8); cuff(c, WINE, 385, 23)
def penguin(c, i):
    """翅膀：没有袖子，一整条，越往下越扁。尖上三片硬羽当手指头使；腕子上还缠着那条软尺"""
    a, k, lean = SPREAD[i]; m, z = c.tube(dense([(84, -40, 25), (79, 40, 25), (83, 130, 26), (79, 220, 25), (82, 300, 24), (80, 360, 21), (80 + a * .06, 398, 19)], 9)); sc, tt = c.scales(13, 1.7, 5, .9, 1.7); c.paint(m, z + sc * .7, INK, tone=1.1 + tt * .5 - np.clip((370 - c.V) / 170, 0, 1) * 1.3, rim=RIM, edge=1, shade=None)
    t = np.radians(a); D = np.array([np.sin(t), np.cos(t)]); X = np.array([D[1], -D[0]]); o = np.array([80 + a * .1, 392.0])
    for j in (-1, 1, 0):
        g = np.radians(a + lean + j * (19 if k > .1 else 5)); d = np.array([np.sin(g), np.cos(g)]); p = np.array([d[1], -d[0]]); b = o + X * j * 10; L = (60 - abs(j) * 9) * (.42 + .58 * k); w = 10.5 - abs(j) * 1.4; h = -j * (1 - k) * 9
        f = shape(c, [tuple(b - p * w - d * 6), tuple(b + p * w - d * 6), tuple(b + p * (w * 1.02 + h * .3) + d * L * .55), tuple(b + p * (w * .55 + h) + d * L * .92), tuple(b + p * h + d * L), tuple(b + p * (h - w * .55) + d * L * .92), tuple(b - p * (w * 1.02 - h * .3) + d * L * .55)], INK, .66, 1.3 + (j == 0) * .5); c.line([tuple(b + d * 4), tuple(b + d * L * .5 + p * h * .3), tuple(b + p * h + d * L * .9)], 1, f)
    for y in (366, 377): cord(c, [(58, y - 6, 4), (70, y, 4.6), (84, y + 1, 4.8), (101, y - 5, 4)], GOLD, .1); [c.line([(x, y - 4 + (1 - abs(x - 80) / 24) * 4), (x + .6, y + (1 if n % 3 else 4))], GOLD[1]) for n, x in enumerate(range(63, 99, 7))]
WHO = {"antique": mole, "hats": penguin, "club": giraffe}
def sheet(k):
    from PIL import Image; o = Image.new("RGBA", (960, 480))
    for i in range(6): c = Cv(160, 480); WHO[k](c, i); o.paste(c.out(), (i * 160, 0))
    return o
if __name__ == "__main__":
    from PIL import Image; import os
    o = Image.new("RGB", (960, 3 * 200), (58, 40, 48)); [o.paste(q := sheet(k).crop((0, 280, 960, 480)), (0, i * 200), q) for i, k in enumerate(WHO)]; o.resize((1920, 1200), 0).save(os.environ["S"] + "/gr.png")
