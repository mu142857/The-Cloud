"""食堂拆层：python -B -m oscar_jobs.canteen_out（在 planets/tools 里跑，约半分钟）。写 art/oscar/mall/jobs/canteen*.png 和 canteen.json。
勺子、触手、肉都是按角度一帧帧画好的，游戏里只挑帧、挪整格，不旋转。"""
import sys
from multiprocessing import Pool
from .pack import *
from . import canteen as C, diners as D, ladle as L

TILT = list(range(-36, 27, 2)); SLOSH = [i * 4.25 for i in range(-4, 5)]; REACH = list(range(-155, 86, 5)); TURN = 36; MOODS = [i * .4 for i in range(11)]; LOOKS = (-.3, .3, .85)
CX, CY = 226, 160                                  # 画勺子时勺口正中放这儿，上下都够高
yy, xx = np.mgrid[:H, :W]


def one(a):
    kind, *q = a; k = sheet()
    if kind == "bg": return rgba(C.room())
    if kind == "counter": C.counter(k); k.m[:206] = 0; k.sh[196:206] = True
    if kind == "body": D.WHO[q[0]][0](k)
    if kind == "head": D.WHO[q[0]][1](k, q[1], q[2])
    if kind == "arms": D.WHO[q[0]][2](k)
    if kind == "bowl": bowl(k, *q)
    if kind == "boss_body": D.boss_body(k)
    if kind == "boss_head": D.boss_head(k, *q)
    if kind == "boss_book": D.boss_book(k)
    if kind == "boss_arm": D.boss_arm(k, q[0])
    if kind == "pot_back": k.sh = np.zeros((H, W), bool); C.pot(k, q[0])
    if kind == "pot_front": C.pot(k, 0, False)
    if kind == "ring":
        t = (q[0] + .5) / 8; x, y = 240, 135; k.put(k.disc(x, y, 10 + 30 * t, 2 + 6 * t) & ~k.disc(x, y, 7 + 29 * t, 1 + 5 * t), "soup", 10.4 - 3 * t)
    if kind == "dot": rx, ry, l = [(1.6, 2.4, 8.6), (2.4, 2.6, 9), (1.9, 2.1, 7.6), (1.4, 1.5, 9), (1.1, 1.1, 8)][q[0]]; k.oval(240.5, 135.5, rx, ry, "soup", l)
    if kind == "drip": g = q[0] / 4; k.limb([(240, 133), (240, 136 + 3 * g)], 1.6, 1.4 + 1.1 * g, "soup", 5, 10)
    if kind == "gleam": a_ = np.zeros((H, W, 4), np.uint8); a_[k.disc(240, 135, 58, 7)] = (20, 8, 14, 92); return a_
    if kind == "stream": i = q[0]; k.limb([(240 + math.sin(i * 1.57) * 1.2, 100), (239 + math.sin(i * 1.57 + 1) * 1.6, 118), (240 + math.sin(i * 1.57 + 2) * 1.2, 136)], 3.4, 2.2, "soup", 5, 10)
    if kind == "lump": m = L.Meat(0, 0, L.SIZE[q[0]], q[0]); m.a = 2 * math.pi * q[1] / TURN; C.lump(k, m, 240, 135)
    if kind in ("ladle_back", "ladle_soup", "ladle_front"): C.part(k, kind[6:], CX, CY, *q)
    if kind == "grip": C.grip(k, CX, CY, q[0])
    if kind == "arm": k = B(640, 420); k.sh = None; C.arm(k, 300, 100, q[0])
    return rgba(k)


def bowl(k, n):
    """0 空碗 1 只有汤 2 一块 3 两块 4 三四块 5 冒尖。"""
    k.vol(k.area([(48, 176), (112, 176), (104, 192), (56, 192)]), "cloth", 5, 10.4, 9, 5); k.oval(80, 176, 33, 4.6, "cloth", 10.6); k.oval(80, 176.6, 29, 3.4, "cloth", 5); k.rect(57, 184, 104, 185, "wine", 5)
    if not n: return
    s = k.disc(80, 177, 27, 2.8); k.put(s, "soup", 6); k.put(k.disc(72, 176.6, 9, .8) & s, "soup", 9.4)
    rim = k.disc(80, 176.4, 29, 3.6) | (yy < 176)
    for x, y, i, a in {2: [(80, 173, 1, .2)], 3: [(69, 172, 0, .3), (92, 173, 1, 2.0)], 4: [(80, 162, 2, 1.0), (65, 172, 0, .3), (94, 172, 1, 2.2)], 5: [(80, 146, 3, .4), (67, 158, 2, 1.0), (94, 158, 0, 2.6), (58, 171, 0, .3), (80, 171, 1, 1.4), (102, 171, 3, 2.2)]}.get(n, []): m = L.Meat(0, 0, 12.4, i); m.a = a; C.lump(k, m, x, y, rim)


LAYERS = {
    "bg": ([("bg",)], (0, 0)), "counter": ([("counter",)], (0, 0)), "boss_body": ([("boss_body",)], (0, 0)), "boss_book": ([("boss_book",)], (0, 0)), "pot_front": ([("pot_front",)], (0, 0)),
    "boss_head": ([("boss_head", p, m, c) for p in range(9) for m in range(3) for c in range(2)], (0, 0)), "boss_arm": ([("boss_arm", i / 6) for i in range(7)], (0, 0)),
    "pot_back": ([("pot_back", 1.9 + 1.75 * math.sin(2 * math.pi * i / 16)) for i in range(16)], (0, 0)), "bowl": ([("bowl", i) for i in range(6)], (0, 0)),
    "ring": ([("ring", i) for i in range(8)], (240, 135)), "dot": ([("dot", i) for i in range(5)], (240, 135)), "drip": ([("drip", i) for i in range(5)], (240, 133)), "gleam": ([("gleam",)], (240, 135)), "stream": ([("stream", i) for i in range(4)], (240, 100)),
    "lump": ([("lump", k, i) for k in range(4) for i in range(TURN)], (240, 135)),
    "ladle_back": ([("ladle_back", t) for t in TILT], (CX, CY)), "ladle_soup": ([("ladle_soup", t, s) for t in TILT for s in SLOSH], (CX, CY)), "ladle_front": ([("ladle_front", t) for t in TILT], (CX, CY)),
    "grip": ([("grip", t) for t in TILT], (CX, CY)), "arm": ([("arm", d) for d in REACH], (300, 100)),
}
for w in D.WHO: LAYERS[w + "_body"] = ([("body", w)], (0, 0)); LAYERS[w + "_head"] = ([("head", w, m, l) for m in MOODS for l in LOOKS], (0, 0)); LAYERS[w + "_arms"] = ([("arms", w)], (0, 0))


def main(only=()):
    jobs = [(n, a) for n, (fr, _) in LAYERS.items() for a in fr]
    with Pool(8) as p: done = p.map(one, [a for _, a in jobs], 6)
    got = {}
    for (n, _), im in zip(jobs, done): got.setdefault(n, []).append(im)
    data = {"_": "tools/oscar_jobs/canteen_out.py 写的，别手改。每帧：图集 x, y, 宽, 高, 往右, 往下",
            "num": {"mouth": [C.LX, C.LY], "pot": list(C.POT), "tilt": [TILT[0], 2], "slosh": [SLOSH[0], 4.25], "reach": [REACH[0], 5], "turn": TURN, "rx": L.RX, "deep": L.DEEP, "grav": L.GRAV, "lip": L.LIP, "wet": L.WET, "size": L.SIZE}}
    total = 0
    for n, ims in got.items(): data[n] = pack("canteen_" + n, ims, LAYERS[n][1]); q = Image.open(OUT_ART / f"canteen_{n}.png").size; total += q[0] * q[1]; print(n, len(ims), q)
    write("canteen", data); from .play_canteen import piles; piles(); print("一共", total * 4 // 1024 // 1024, "MB 显存")


if __name__ == "__main__": main()
