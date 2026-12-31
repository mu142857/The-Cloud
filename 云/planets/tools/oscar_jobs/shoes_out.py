"""擦鞋拆层：python -B -m oscar_jobs.shoes_out（在 planets/tools 里跑，约十秒）。写 art/oscar/mall/jobs/shoes_*.png 和 shoes.json。
鞋面切成几十块不规则的小面，每块四档：灰、露出皮色、亮、照着光。布走过哪块，游戏里就换哪块。"""
import sys
from multiprocessing import Pool
from .pack import *
from . import shoes as S, feet as F

# 每种脚：画脚、照人的那块、腿、腿多大、鞋多大、一块小面多宽
KIND = {"owl": (F.ox, F.ox_toe, F.trousers, 1.36, 1.42, 11), "goat": (F.hoof, F.hoof_toe, F.goat_leg, 1.25, 1.42, 11), "lizard": (F.slick, F.slick_toe, F.lizard_leg, 1.3, 1.42, 12), "centipede": (F.ox, F.ox_toe, None, 0, .8, 9)}
OX, OY = 150, S.REST - 13                     # 画脚时脚跟放这儿
CX, CY = 240, 120                             # 画布、手、头发丝那些小东西的原点
FACES = [(.62, 1, (0, 0), 0, 4), (.86, .7, (0, 0), 0, 2), (1.12, 0, (0, 0), 0, 0), (1, 0, (0, 0), 0, 0), (1, 1, (0, 0), .4, 0), (1, 0, (-.9, .2), 0, 0), (1, 0, (.9, .2), 0, 0), (1.04, .34, (0, .3), 1, 0), (1, 0, (0, -.9), 0, 0)]
#        还是个影子              认出来了             凑过来一下            站定                 眨眼                 往左看                 往右看                 得意                    往上看
SLOPE = [-8, -2, 4, 10, 16, 22, 28, 34]; REACH = list(range(-150, 345, 9))
ROWS = [(92, .56, 6, -16, 86), (136, .64, 6, -52, 92), (S.REST - 7, .80, 4, 6, 112)]       # 蜈蚣三排脚：y、多大、几只、第一只在哪、隔多远


def feet():
    r = rng(9); out = []
    for j, (y, s, n, x0, gap) in enumerate(ROWS): out += [(int(x0 + i * gap + r.integers(-3, 4)), int(y + (r.integers(-4, 5) if j < 2 else 0)), s, j) for i in range(n)]
    return out


def parts(kind):
    """这种脚：灰的、擦亮的、发着光的三张，能擦的形状，照人的形状。"""
    paint, toe, _, _, s, _ = KIND[kind]; out = []
    for lit, up in ((0, 0), (1, 0), (1, 2.3)):
        k = sheet(); a = paint(k, OX, OY, s, lit)
        if up: k.shade(a, up)
        out.append(rgba(k))
    return out, a, toe(k, OX, OY, s)


def bits(kind):
    """切成小面。返回 (每块是第几块, 每块的中心和是不是在鞋头上)。"""
    _, a, (toe, _) = parts(kind); c = KIND[kind][5]; r = np.random.default_rng(7); ys, xs = np.nonzero(a); y0, x0 = ys.min(), xs.min(); seeds = np.array([(x0 + (i + .5 * (j % 2) + r.uniform(.1, .9)) * c * 1.25, y0 + (j + r.uniform(.1, .9)) * c * .85) for j in range(-1, int((ys.max() - y0) / c / .85) + 2) for i in range(-1, int((xs.max() - x0) / c / 1.25) + 2)])
    d = np.stack([((F.xx + .5 - sx) / 1.25) ** 2 + ((F.yy + .5 - sy) / .85) ** 2 for sx, sy in seeds]); who = np.where(a, d.argmin(0), -1); ids = [i for i in range(len(seeds)) if (who == i).sum() >= 14]
    d = d[ids]; who = np.where(a, d.argmin(0), -1)
    return who, [[int(round(F.xx[who == i].mean() - OX)), int(round(F.yy[who == i].mean() - OY)), int((who == i)[toe].sum() * 2 > (who == i).sum())] for i in range(len(ids))]


def body(k):
    q = [(-40, 20), (60, 12), (170, 22), (290, 10), (400, 21), (520, 12)]; p = cur(q, False, 24); c = kit.M["copper"]; k.under(k.limb(q, 25, 25, "copper", 1, 8), 0, 9, -1.5); k.limb(q, 25, 25, "copper", 1, 8)
    for i in range(4, len(p), 7): x, y = p[i]; b = k.path(cur([(x + 6, y - 26), (x - 3, y), (x + 4, y + 26)], False, 6), 2) & (k.m == c); k.shade(b, -2.2); k.shade(np.roll(b, 2, 1) & (k.m == c), 1.3)
    for i in range(7, len(p), 7): x, y = p[i]; k.vol(k.disc(x - 9, y + 11, 3, 3), "gold", 4, 10, 3)


def shin(k, i):
    x, y, s, j = FEET[i]; k.limb([(x + 20 * s + 14, -40), (x + 20 * s + 14, 34), (x + 4 * s + 24, (y - 60 * s + 34) / 2 + 12), (x + 17 * s, y - 52 * s)], 7.4 + 2 * j, 6.4 + 2.6 * j, "copper", 1 + .4 * j, 6 + j * .6, fold=.22, seed=i)
    k.vol(k.blob([(x - 1 * s, y - 52 * s), (x + 2 * s, y - 74 * s), (x + 32 * s, y - 75 * s), (x + 36 * s, y - 54 * s), (x + 17 * s, y - 48 * s)]), ("wine", "gold", "wine")[j], 2, 7.4, 6, i)


FEET = feet()


def one(a):
    kind, *q = a; k = sheet()
    if kind == "bg": k = S.base(); S.tin(k, 40, 240, "wine", True); S.tin(k, 72, 247, "gold"); S.rest(k); return rgba(k)
    if kind == "leg": n = KIND[q[0]]; n[2](k, OX, OY, n[3])
    if kind == "face": n = KIND[q[0]]; al, (x, y, z) = n[1](k, OX, OY, n[4]); m, lid, look, grin, dim = q[1]; F.mirror(k, al, x, y, n[4], q[0], z=z * m, lid=lid, look=look, grin=grin, dim=dim)
    if kind == "small":                       # 蜈蚣后两排的鞋：灰的、亮的、亮着眨眼的
        s = ROWS[q[0]][1]; F.ox(k, OX, OY, s, q[1] > 0)
        if q[1]: al, (x, y, z) = F.ox_toe(k, OX, OY, s); F.mirror(k, al, x, y, s, "centipede", z=z, lid=q[1] - 1)
    if kind == "shin": k.sh = None; shin(k, q[0])
    if kind == "body": body(k)
    if kind == "cloth": F.cloth(k, CX, CY, *q)
    if kind == "arm": k = B(960, 420); k.sh = None; F.arm(k, 480, 120, q[0], q[1])
    if kind == "smear":                       # 一把擦过去留下的几条，中间粗两头尖，每条都是连着的一整块
        for x0, x1, y, h, l in ((-62, 58, 4, 3, 9.4), (-74, 30, 10, 4, 7.4), (-48, 66, 17, 5, 10), (-70, 44, 25, 3, 8)):
            up, lo = [cur([(CX + x0, CY + y + 5), (CX + (x0 * 2 + x1) / 3, CY + y + 1 + d), (CX + (x0 + x1 * 2) / 3, CY + y - 1 + d), (CX + x1, CY + y + 3)], False, 9) for d in (0, h)]; k.put(k.area([*up, *lo[::-1]]), "cloth", l)
    if kind == "head": k = sheet(W, H + 60); F.liz_head(k, *q[:3], q[3] if len(q) > 3 else 0, 60)          # 往上多画一截，探下来不露断口
    if kind == "tag": F.tag(k, CX, CY, q[0])
    if kind == "dust": r, l = ((2.6, 4), (2, 5), (1.5, 6), (1, 7))[q[0]]; k.oval(CX + .5, CY + .5, r, r * .8, "dull", l + 3); k.oval(CX + .5, CY + 1.1, r * .8, r * .5, "dull", l + 1)
    if kind == "star": n = (2, 5, 8, 5, 3, 1)[q[0]]; [k.put(k.disc(CX + .5, CY + .5, rx, ry), "shoe", 11) for rx, ry in ((n, .8), (.8, n), (n * .34 + .4, n * .34 + .4))]
    return rgba(k)


def main():
    jobs = [("bg", ("bg",)), ("body", ("body",)), ("smear", ("smear",))]
    for w in KIND: jobs += [(w + "_leg", ("leg", w))] * (KIND[w][2] is not None) + [(w + "_face", ("face", w, f)) for f in FACES]
    jobs += [(f"small{j}", ("small", j, i)) for j in range(2) for i in range(3)] + [("shin", ("shin", i)) for i in range(len(FEET))] + [("cloth", ("cloth", a, b, c)) for a in SLOPE for b in (-1, 0, 1) for c in (0, 1)] + [(n, ("arm", d, s)) for n, s in (("arm_l", 1), ("arm_r", -1)) for d in REACH]
    jobs += [("head", ("head", m, l, b)) for m in range(3) for l in range(3) for b in range(2)] + [("head", ("head", 1, 1, 0, t)) for t in (1, 2)] + [("tag", ("tag", i)) for i in range(-2, 3)] + [("dust", ("dust", i)) for i in range(4)] + [("star", ("star", i)) for i in range(6)]
    root = {"bg": (0, 0), "body": (0, 0), "shin": (0, 0), "head": (0, 60), "arm_l": (480, 120), "arm_r": (480, 120), **{n: (OX, OY) for w in KIND for n in (w + "_leg", w + "_face")}, "small0": (OX, OY), "small1": (OX, OY)}
    with Pool(8) as p: done = p.map(one, [a for _, a in jobs], 4); whole = dict(zip(KIND, p.map(parts, KIND))); cut = dict(zip(KIND, p.map(bits, KIND)))
    got = {}
    for (n, _), im in zip(jobs, done): got.setdefault(n, []).append(im)
    data = {"_": "tools/oscar_jobs/shoes_out.py 写的，别手改。每帧：图集 x, y, 宽, 高, 往右, 往下", "num": {"slope": [SLOPE[0], 6], "reach": [REACH[0], 9], "span": F.SPAN, "feet": [[x, y, j] for x, y, s, j in FEET]}, "foot": {}}
    for w in KIND:
        (dull, lit, glow), up, (toe, m) = whole[w]; who, mid = cut[w]; mix = lambda t: np.where(dull[..., 3:] > 0, np.round(dull + (lit.astype(float) - dull) * t), 0).astype(np.uint8); frames = []
        for level in (mix(.42), mix(.76), lit, glow):
            for i in range(len(mid)): f = level.copy(); f[who != i] = 0; f[f[..., 3] < 255] = 0; frames.append(f)
        got[w + "_foot"] = [dull, lit]; got[w + "_bit"] = frames; root[w + "_foot"] = root[w + "_bit"] = (OX, OY); ys, xs = np.nonzero(up); top = [int(ys[xs == x].min() - OY) for x in range(xs.min(), xs.max() + 1)]
        data["foot"][w] = {"bits": mid, "box": [int(xs.min() - OX), int(ys.min() - OY), int(xs.max() - OX), int(ys.max() - OY)], "top": top, "toe": [int(m[0] - OX), int(m[1] - OY)]}; print(w, len(mid), "块", sum(q[2] for q in mid), "块在鞋头")
    total = 0
    for n, ims in got.items(): data[n] = pack("shoes_" + n, ims, root.get(n, (CX, CY)), 2048 if n.startswith("arm") else 1024); q = Image.open(OUT_ART / f"shoes_{n}.png").size; total += q[0] * q[1]; print(n, len(ims), q)
    write("shoes", data); print("一共", total * 4 // 1024 // 1024, "MB 显存")


if __name__ == "__main__": main()
