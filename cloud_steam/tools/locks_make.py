#!/usr/bin/env python3
"""堵着的九处路：堵着的样子、按下去怎么动、打通以后留下什么。数和图都从这里出，scripts/opens.gd 照着放。
  python3 -B tools/locks_make.py          出 data/maps/sand_locks.json（堵哪几条路、站在哪按）、data/locks/<名字>.json（零件每一拍摆在哪）、art/newlook/locks/<名字>.png（零件）
  python3 -B tools/locks_make.py 名字…     只重出这几处（sand_locks.json 照样整份写）
零件全是现成的：瓦坯垛、茶桌、麻袋、窖里的土、坑边的支柱、凉沟会动的梯子和桥。两架梯子（绳梯、短井的下半截）原来画死在底图里，newlook_art.py 拷图时叫 lift() 把它们剪掉，换成这里画。
换了底图、凉沟的 件.json 重出过，就重跑一次。坐标都是镇坐标（data/maps/sand.json 里 at 的那套）。一拍 33 毫秒。
"""
import json, math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
NEW, OUT, BOOK = ROOT / "art/newlook/areas", ROOT / "art/newlook/locks", ROOT / "data/locks"
SRC = ROOT / "../云/art/sand_town/逆光/陶瓦镇"
GOU = (5440, -3445)                                  # 凉沟的 (0, 0) 在镇坐标哪里
MS = 33
DT = MS / 1000.0
pic = lambda p: Image.open(p).convert("RGBA")
prop = lambda b, n: pic(NEW / b / f"props/{n}.png")
ease = lambda t: (t := min(max(t, 0.0), 1.0)) * t * (3 - 2 * t)
rnd = lambda v: int(math.floor(v + 0.5))

# ---------------------------------------------------------------- 画死在底图里的梯子
# 块、层 → 剪掉哪一块（块坐标 左 上 右 下）。这几层里框住的只有梯子，后面没有别的像素，剪掉就是透明的
LIFT = {("sand_zhenxi", "upper"): [(1800, 190, 1825, 556)], ("sand_qu_x1", "lower"): [(890, 173, 910, 275)]}


# 暗渠那两口直井的井壁画死在 cliff 里，从上到下一样白，像根发光的柱子。块、层 → [井壁左、右, 井口在哪一行, [这一块里有哪几截 从、到, 到底要不要亮回来]]（块坐标）
WELL = {("sand_qu_s1", "cliff"): (886, 914, 404, [(404, 560, False)]), ("sand_qu_x1", "cliff"): (886, 914, -156, [(0, 16, True)]),
        ("sand_qu_s2", "cliff"): (1086, 1114, 388, [(388, 560, False)]), ("sand_qu_x2", "cliff"): (1086, 1114, -172, [(0, 6, True), (80, 156, False)])}
TOUCH = {*LIFT, *WELL}


def deep(a, x0, top, end=None, rows=0, k=None):
    """井壁上每一点该多亮。太阳斜着照进来一小截，断口是斜的；往下一层层暗，断口咬着砖缝，不是一刀齐。end = 底下通到有光的地方，最后一截慢慢亮回来"""
    H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W]; Y = Y + rows - top; tooth = np.array([0, 3, 1, 4, 2, 5, 1, 3])[((X + x0) // 3 + Y // 15 * 3) % 8]
    if k is None:
        k = np.full((H, W), .27)
        for d, v in ((150, .32), (116, .39), (88, .48), (66, .6), (48, .78)): k[Y + tooth + X * .7 < d + 8] = v
        k[Y + tooth * .5 + X * .9 < 44] = 1
        if end is not None:
            for d, v in ((26, .36), (15, .46), (6, .58)): k[(end - (Y + top) + tooth < d + 4)] = np.maximum(k[(end - (Y + top) + tooth < d + 4)], v)
    out = a.copy(); m = np.clip((1 - k) * 1.05, 0, .82)[..., None]; out[..., :3] = np.round(a[..., :3] * k[..., None] ** np.array([.8, 1, 1.15]) * (1 - m) + np.array([104, 50, 36]) * (.42 + a[..., :3].sum(2, keepdims=True) / 1250) * m).clip(0, 255); return out


def lift(block, layer, im):
    a = np.array(im.convert("RGBA"))
    for x0, y0, x1, y1 in LIFT.get((block, layer), []): a[y0:y1, x0:x1] = 0
    if (block, layer) in WELL:
        x0, x1, top, runs = WELL[(block, layer)]; ends = {"sand_qu_s1": 576, "sand_qu_x1": 16, "sand_qu_s2": 566, "sand_qu_x2": 6}
        for y0, y1, _ in runs: q = a[y0:y1, x0:x1]; a[y0:y1, x0:x1] = np.where(q[..., 3:] > 0, deep(q, x0, top, ends[block] if y0 < 80 or block[-2] == "s" else 156, y0), q)
    return Image.fromarray(a)


def lifted(block, layer, src=None):
    """剪下来的那一架，和它左上角的块坐标。从 云/ 里的原图剪，底图已经剪过了也不怕"""
    x0, y0, x1, y1 = LIFT[(block, layer)][0]
    return pic(src).crop((x0, y0, x1, y1)), (x0, y0)


# ---------------------------------------------------------------- 一卷：零件 + 每一拍摆在哪
class Reel:
    def __init__(s, flag, **more): s.flag, s.more, s.cells, s.key, s.frames, s.seen, s.cue, s.cues, s.side, s.spots = flag, more, [], {}, [], {}, [], {}, {}, []

    def cell(s, im):
        im = im if isinstance(im, Image.Image) else Image.fromarray(im)
        k = (im.size, im.tobytes())
        if k not in s.key: s.key[k] = len(s.cells); s.cells.append(im)
        return s.key[k]

    def frame(s, items):
        """items：[(层, 零件, x, y)]，先写的先画。一样的一拍只存一次"""
        f = {}
        for z, c, x, y in items: f.setdefault(z, []).extend((c, rnd(x), rnd(y)))
        k = json.dumps(f)
        if k not in s.seen: s.seen[k] = len(s.frames); s.frames.append(f)
        return s.seen[k]

    def aside(s, name, layer, start=None, **seqs):
        """旁边自己动的一件（塌土边上那几根木头、对的那根跟前簌簌掉的土）：每段是一拍拍的 [(零件, x, y)]。start = 主卷打通时它还在的话，第几秒跟着倒"""
        e = dict(layer=layer, frames=[], **({"start": start} if start is not None else {}))
        for k, fs in seqs.items():
            e[k] = []
            for f in fs:
                q = [v for c, x, y in f for v in (c, rnd(x), rnd(y))]
                if q not in e["frames"]: e["frames"].append(q)
                e[k].append(e["frames"].index(q))
        s.side[name] = e

    def save(s, seqs):
        trim = [c.getbbox() or (0, 0, 1, 1) for c in s.cells]; s.cells = [c.crop(b) for c, b in zip(s.cells, trim)]      # 四边空的裁掉，摆的位置跟着挪
        for q in [q for f in s.frames for q in f.values()] + [q for e in s.side.values() for q in e["frames"]]:
            for i in range(0, len(q), 3): q[i + 1] += trim[q[i]][0]; q[i + 2] += trim[q[i]][1]
        x = y = h = 0; at = [None] * len(s.cells); W = max(256, max(c.width for c in s.cells))
        for i in sorted(range(len(s.cells)), key=lambda i: (-s.cells[i].height, -s.cells[i].width)):
            c = s.cells[i]
            if x + c.width > W: x, y, h = 0, y + h, 0
            at[i] = [x, y, c.width, c.height]; x += c.width; h = max(h, c.height)
        sheet = Image.new("RGBA", (W, y + h))
        for c, q in zip(s.cells, at): sheet.paste(c, q[:2])
        OUT.mkdir(parents=True, exist_ok=True); BOOK.mkdir(parents=True, exist_ok=True)
        p = OUT / f"{s.flag}.png"
        if not p.exists() or pic(p).tobytes() != sheet.tobytes() or pic(p).size != sheet.size: sheet.save(p, optimize=True)
        ends = [(q[i + 1], q[i + 2], q[i + 1] + s.cells[q[i]].width, q[i + 2] + s.cells[q[i]].height) for f in s.frames for q in f.values() for i in range(0, len(q), 3)]
        s.more["box"] = [min(e[0] for e in ends), min(e[1] for e in ends), max(e[2] for e in ends), max(e[3] for e in ends)]      # 走到离它多近开始读图
        for k in ("go", "no"): assert seqs[k]                          # 两头接得上：放完就是打通以后的样子
        zs = [z for z in ("upper", "lower", "main", "gou", "top") if any(z in f for f in s.frames)]
        book = dict(pic=f"res://art/newlook/locks/{s.flag}.png", ms=MS, cells=at, cue=s.cue, **({"cues": s.cues} if s.cues else {}), **({"side": s.side} if s.side else {}), **seqs, layers=zs, frames=[[f.get(z, []) for z in zs] for f in s.frames])
        (BOOK / f"{s.flag}.json").write_text(json.dumps(book, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"{s.flag}：零件 {len(s.cells)} 个（{W}×{y + h}），{len(s.frames)} 拍，放 {len(seqs['go']) * DT:.1f} 秒，json {(BOOK / f'{s.flag}.json').stat().st_size // 1024} KB")


def turn(im, deg):
    """转一下，不糊"""
    q = im.rotate(deg, Image.NEAREST, expand=True); b = q.getbbox(); return q.crop(b) if b else q


class Dust:
    """扬起来的灰：一团团往上翻，越来越小。颜色从地上取"""
    def __init__(s, reel, z, colors, seed):
        s.r, s.z, s.rng, s.q = reel, z, random.Random(seed), []; s.c = []
        for c in colors:
            row = []
            for n in (7, 6, 5, 4, 3, 2, 1):
                a = np.zeros((max(n - 1, 1), n + 1 if n > 1 else 1, 4), np.uint8); H, W = a.shape[:2]
                Y, X = np.mgrid[0:H, 0:W]; m = ((X - (W - 1) / 2) / (W / 2)) ** 2 + ((Y - (H - 1) / 2) / (H / 2)) ** 2 <= 1.05
                a[m] = (*[int(v * .86) for v in c], 255); up = m & (Y < H * .55); a[up] = (*c, 255); row.append(reel.cell(a))
            s.c.append(row)

    def puff(s, t, x, y, n, wide=8.0, side=0.0, up=26.0, big=0):
        for i in range(n):
            u = s.rng.uniform
            s.q.append([t + u(0, .08), x + u(-wide, wide), y + u(-3, 0), side + u(-26, 26), -u(.25, 1) * up, u(.45, .95), s.rng.randrange(len(s.c)), s.rng.randint(big, big + 2)])

    def at(s, t):
        out = []
        for t0, x, y, vx, vy, life, c, k in s.q:
            a = t - t0
            if a < 0 or a >= life: continue
            d = (1 - math.exp(-3.0 * a)) / 3.0; f = a / life
            out.append((s.z, s.c[c][min(k + int(f * (7 - k)), 6)], x + vx * d - 3, y + vy * d - 6 * a * a - 2))
        return out


class Bits:
    """掉下来的碎渣：一两个像素，落到地上就没了"""
    def __init__(s, reel, z, colors, seed): s.r, s.z, s.rng, s.q = reel, z, random.Random(seed), []; s.c = [reel.cell(np.full((h, w, 4), (*c, 255), np.uint8)) for c in colors for w, h in ((1, 1), (2, 1), (2, 2))]
    def drop(s, t, x, y, n, floor, wide=6.0, side=0.0):
        for i in range(n): u = s.rng.uniform; s.q.append((t + u(0, .12), x + u(-wide, wide), y, side + u(-14, 14), u(-20, 10), floor + u(-1, 1), s.rng.randrange(len(s.c))))
    def at(s, t):
        out = []
        for t0, x, y, vx, vy, f, c in s.q:
            a = t - t0; Y = y + vy * a + 230 * a * a
            if a >= 0 and Y < f: out.append((s.z, s.c[c], x + vx * a, Y))
        return out


SAND, SHADE = [(206, 160, 122), (176, 126, 96)], [(164, 112, 88), (134, 86, 70)]              # 晒得到的灰、背阴的灰
SOIL = [(150, 92, 74), (112, 62, 52)]
WOOD = [(110, 74, 47), (66, 38, 29)]
span = lambda sec: range(int(round(sec / DT)))


# ---------------------------------------------------------------- 卷着的梯子：1 解开，2 落到底，3 弹两下、晃停
def unroll(r, z, slices, top, foot, tail, dust, bits, fall=560.0, back=()):
    """slices：[(整节的零件, 只剩横档的零件, x, y)]，从上到下；tail：垂着的细绳头（零件, 长）。返回 shut、go、open、no"""
    n = len(slices); X = slices[0][2]; rope, long = tail; keep = 3                       # 上头三节本来就挂着
    pack = lambda i, i0, y0: (slices[i][2] + (3 if (i - i0) % 2 else -3) + (1 if (i - i0) % 4 > 1 else 0), y0 + (i - i0) * 1.35)
    def look(front, sway, dy=lambda i: 0.0, loose=0.0, band=True):
        """front：放到哪一行了。sway(y)：那一行往旁边偏多少"""
        it = list(back); i0 = next((i for i, q in enumerate(slices) if q[3] + 4 > front), n)
        roll = [(z, slices[i][1], *(lambda p: (p[0] + sway(p[1]), p[1]))(pack(i, i0, front))) for i in range(i0, n)]
        low = front + (n - i0) * 1.35
        if i0 < n:
            for k in range(0, long, 6):
                y = low + k
                if y + 6 < foot: it.append((z, rope, X + 9 + sway(y) * (1 + loose * k / long), y))
        it += [(z, q[0], q[2] + sway(q[3]), q[3] + dy(i)) for i, q in enumerate(slices[:i0])]
        it += roll[::-1]
        if i0 < n and band: it += [(z, tie, X + 1 + sway(front), front + 6), (z, tie, X + 1 + sway(front), front + (n - i0) * 1.35 - 5)]
        return it
    tie = r.cell(np.array([[(214, 180, 122, 255) if (x // 2) % 2 else (150, 112, 66, 255) for x in range(slices[0][1] and r.cells[slices[0][1]].width + 3)], [(96, 66, 38, 255)] * (r.cells[slices[0][1]].width + 3)], np.uint8))
    hold = slices[keep][3]
    shut = [r.frame(look(hold, lambda y, k=k: 1.6 * math.sin(math.tau * k / 78) * min(max(y - top, 0) / 90, 1), loose=1.5)) for k in range(78)]
    no = [r.frame(look(hold, lambda y, t=t: 5.0 * math.exp(-2.6 * t) * math.sin(math.tau * 1.5 * t) * min(max(y - top, 0) / 60, 1), loose=1.2) + bits.at(t)) for k in span(1.1) for t in [k * DT]]
    go, t, front, v = [], 0.0, hold, 0.0
    for k in span(.28): t += DT; go.append(look(hold + 2.5 * math.sin(math.pi * k * DT / .28), lambda y: -3.0 * math.sin(math.pi * k * DT / .28) * min((y - top) / 60, 1), band=t < .2))       # 推一把，绳扣松了
    hit = None
    while hit is None:
        t += DT; v += fall * DT; front += v * DT
        wob = lambda y, t=t, f=front: 2.4 * math.sin(y / 23.0 - t * 15) * min(max(y - top, 0) / 120, 1)
        if front >= slices[-1][3]: hit = t; r.cue.append([len(go), "wood_knock"]); dust.puff(t, X + 8, foot, 12, 12); bits.drop(t, X + 8, foot - 24, 8, foot, 12)
        else: go.append(look(front, wob, band=False) + dust.at(t))
    while t - hit < 2.2:                                 # 拉直了弹两下（下头动得多），左右晃着停下来
        a = t - hit; t += DT; b = abs(math.sin(math.tau * 1.9 * a)) * 6.0 * math.exp(-4.2 * a); s = 5.5 * math.exp(-1.7 * a)
        go.append(look(1e9, lambda y: s * math.sin(math.tau * 1.05 * a + 1.2 - (y - top) / 170) * min(max(y - top, 0) / (foot - top), 1), lambda i: -b * i / n) + dust.at(t) + bits.at(t))
    rest = list(back) + [(z, q[0], q[2], q[3]) for q in slices]
    go = [r.frame(f) for f in go] + [r.frame(rest)]
    r.cue.insert(0, [0, "rope_throw"])
    return dict(shut=shut, go=go, open=[go[-1]], no=no)


def rope_ladder():
    """2 绳梯：镇口高台上卷着，桥上看得见一卷，沟里看得见垂下来的绳头"""
    r = Reel("rope_ladder"); im, (x0, y0) = lifted("sand_zhenxi", "upper", SRC / "sand_zhenxi/upper.png"); X, Y = x0 - 1960, y0
    a = np.array(im); solid = (a[..., 3] > 0).sum(1); ys = [0]
    for y in range(1, im.height):                       # 横档那几行最宽：在每根横档下面切一刀
        if solid[y] < 9 <= solid[y - 1] and y - ys[-1] >= 5: ys.append(y)
    ys = [y for i, y in enumerate(ys) if i == 0 or im.height - y > 4] + [im.height]
    slices = []
    for y, q in zip(ys, ys[1:]): rung = max(range(y, q), key=lambda k: solid[k]); slices.append((r.cell(im.crop((0, y, im.width, q))), r.cell(im.crop((2, max(rung - 1, 0), 23, rung + 1))), X, Y + y))
    slices = [(f, g, x, y) for f, g, x, y in slices]
    r.more = dict(look=[-148, 420])
    return r, unroll(r, "upper", slices, 190, 554, (thread(r), 250), Dust(r, "main", SAND, 2), Bits(r, "main", WOOD, 2))


def thread(r): return r.cell(np.array([[(206, 170, 112, 255), (0, 0, 0, 0)], [(206, 170, 112, 255), (0, 0, 0, 0)], [(134, 98, 60, 255), (0, 0, 0, 0)], [(0, 0, 0, 0), (206, 170, 112, 255)], [(0, 0, 0, 0), (206, 170, 112, 255)], [(0, 0, 0, 0), (134, 98, 60, 255)]], np.uint8))


def gou_things():
    d = {t["name"]: t for t in json.loads((ROOT / "art/newlook/lianggou/踩上去会动/件.json").read_text())["things"]}
    T = pic(ROOT / "art/newlook/lianggou/踩上去会动/图.png"); return d, lambda c: T.crop((c[0], c[1], c[0] + c[2], c[1] + c[3]))


def gully_ladder():
    """15 沟底梯：用 hang.gd 的那架绳梯，放到底交还给它接着晃"""
    r = Reel("gully_ladder", hang="梯2000_2010"); d, cut = gou_things(); g = d["梯2000_2010"]; side = cut(g["side"]); sx, sy = g["side_at"][0], g["side_at"][1]
    rungs = g["rungs"]; edge = [sy] + [int(round((a["y"] + b["y"]) / 2)) for a, b in zip(rungs, rungs[1:])] + [sy + side.height]
    slices = []
    for q, y0, y1 in zip(rungs, edge, edge[1:]):
        f = Image.new("RGBA", (side.width, y1 - y0)); f.paste(side.crop((0, y0 - sy, side.width, y1 - sy)), (0, 0)); c = cut(q["cell"]); t = Image.new("RGBA", f.size); t.paste(c, (q["at"][0] - sx, q["at"][1] - y0)); f.alpha_composite(t)
        slices.append((r.cell(f), r.cell(c.crop((0, 0, c.width, 5))), sx + GOU[0], y0 + GOU[1]))
    r.more["look"] = [7440, -1290]
    out = unroll(r, "gou", slices, -1435, -1192, (thread(r), 130), Dust(r, "top", [(196, 176, 128), (150, 130, 88)], 15), Bits(r, "top", [(112, 94, 60), (70, 84, 44)], 15), 480.0)
    out["open"] = [r.frame([])]; return r, out


def short_well():
    """5 短井：下半截拉上去绑在上半截后头，绳扣一松哗啦落到底"""
    r = Reel("short_well"); im, (x0, y0) = lifted("sand_qu_x1", "lower", SRC.parent / "暗渠/sand_qu_x1/lower.png"); X, Y = x0 + 640, y0 - 1400; low = r.cell(im); up = 92
    foot = Y + im.height; dust, bits = Dust(r, "main", [(120, 92, 74), (92, 66, 56)], 5), Bits(r, "main", SOIL, 5); th = thread(r)
    knot = r.cell(np.array([[(214, 180, 122, 255) if (x // 2) % 2 else (150, 112, 66, 255) for x in range(20)], [(96, 66, 38, 255)] * 20], np.uint8))
    look = lambda dx, y, tied=True, tail=0: [("upper", low, X + dx, y)] + ([("lower", knot, X + 1, Y - up + 20), ("lower", knot, X + 1, Y - up + 24), ("lower", th, X + 20, Y - up + 26), ("lower", th, X + 20, Y - up + 32)] if tied else [("lower", th, X + 20 + (k % 2), Y - up + 24 + k * 6) for k in range(tail)])
    shut = [r.frame(look(3, Y - up))]
    no = []
    for k in span(.9): t = k * DT; bits.drop(0, X + 10, Y - 10, 5 if k == 0 else 0, foot, 7); no.append(r.frame(look(3 + rnd(1.6 * math.exp(-3 * t) * math.sin(math.tau * 4 * t)), Y - up - (2 if t < .1 else 0)) + bits.at(t)))
    bits.q.clear(); go = [r.frame(look(3 + (1 if k % 2 else 0), Y - up - 1)) for k in span(.2)]; t = .2; y, v = Y - up, 0.0; hits = 0
    r.cue += [[0, "small_click"], [6, "tools_clink"]]
    while True:
        t += DT; v += 620 * DT; y += v * DT
        if y >= Y:
            y = Y; hits += 1; r.cue.append([len(go), "wood_knock"]); dust.puff(t, X + 10, foot, 14 if hits == 1 else 4, 14); bits.drop(t, X + 10, Y + 10, 10 if hits == 1 else 2, foot, 9); v *= -.24
            if hits > 2: break
        go.append(r.frame(look(3 - 3 * min((t - .2) / .3, 1) + (((len(go) // 2) % 2) if hits < 2 else 0), y, False, 5) + dust.at(t) + bits.at(t)))
    for k in span(.7): t += DT; go.append(r.frame(look(0 + (1 if k in (0, 1, 4, 5) else 0), Y, False, 5) + dust.at(t) + bits.at(t)))
    go.append(r.frame([("lower", low, X, Y)] + look(0, Y, False, 5)[1:])); r.more = dict(look=[1540, -1200], wait="roar", early="early")
    # 没赶上吼声就放：哗啦落到底，小耳朵一叫，底下的人一惊，梯子又弹回去绑着
    dust.q.clear(); bits.q.clear(); early = [r.frame(look(3 + (1 if k % 2 else 0), Y - up - 1)) for k in span(.2)]; t = .2; y, v = Y - up, 0.0
    while y < Y: t += DT; v += 620 * DT; y = min(y + v * DT, Y); early.append(r.frame(look(3 - 3 * min((t - .2) / .3, 1), y, False, 5)))
    hit = len(early); dust.puff(t, X + 10, foot, 10, 14); bits.drop(t, X + 10, Y + 10, 8, foot, 9)
    for k in span(.55): t += DT; early.append(r.frame(look(rnd(1.4 * math.exp(-5 * k * DT) * math.sin(k * 1.9)), Y - rnd(3 * math.exp(-7 * k * DT) * abs(math.sin(k * .6))), False, 5) + dust.at(t) + bits.at(t)))
    back = len(early)
    for k in span(.8):
        t += DT; f = min(k * DT / .34, 1); over = 6 * math.exp(-7 * max(k * DT - .34, 0)) * math.sin(math.tau * 2.4 * max(k * DT - .34, 0)) if f >= 1 else 0
        early.append(r.frame(look(3 * ease(f), Y - up * ease(f) - over, f >= 1, 5 if f < 1 else 0) + dust.at(t) + bits.at(t)))
    early.append(shut[0]); r.cues["early"] = [[0, "small_click"], [hit, "tools_clink"], [hit + 1, "wood_knock"], [hit + 6, "nav_alert"], [back, "wire_scrape"], [back + 11, "wood_knock"]]
    return r, dict(shut=shut, go=go, open=[go[-1]], no=no, early=early)


# ---------------------------------------------------------------- 1 大台阶上的坯
def goods_stairs():
    r = Reel("goods_stairs"); A, B = prop("sand_huaishu", "竹架上的瓦坯"), prop("sand_huaishu", "软瓦坯"); rng = random.Random(1); z = "upper"
    stair = lambda x: np.interp(x, [444, 581, 680], [400, 272, 180]); ground = 400
    kinds = [A, B, A.transpose(Image.FLIP_LEFT_RIGHT), B.transpose(Image.FLIP_LEFT_RIGHT), A.crop((0, 0, 19, 20)), B.crop((9, 0, 28, 24))]
    cells = [r.cell(k) for k in kinds]; size = [k.size for k in kinds]
    # 堵着的：一垛垛挨着台阶码上去，后一排高、前一排低。[第几种, x, 离台阶面多高]
    pile = []
    for i, x in enumerate(range(656, 580, -15)): pile.append([(i * 2 + 1) % 4, x - 2, size[(i * 2 + 1) % 4][1] - 5])
    for i, x in enumerate(range(650, 580, -17)): pile.append([(i * 3) % 6, x, 0])
    # 滑下去以后在台阶脚码成一堆：[x, 离地多高]
    # 缸婆在 491～545 数坯，别压着她：七垛堆在她左边（驼叔身后），四垛半道翻下台阶，落在她右边、树后头
    slot = [(434, 0), (461, 0), (546, 0), (447, 20), (462, 21), (566, 0), (436, 1), (555, 20), (450, 41), (581, 0), (438, 40)]; off = {2: 566, 5: 580, 7: 572, 9: 590}
    board = Image.new("RGBA", (7, 34)); px = board.load()
    for y in range(34):
        for x, c in enumerate([(58, 32, 25), (92, 58, 40), (120, 80, 54), (104, 68, 46), (70, 42, 32)]): px[x + 1, y] = (*c, 255)
        if y in (8, 9, 24, 25): [px.__setitem__((x, y), (206, 170, 112, 255) if (x + y) % 2 else (134, 98, 60, 255)) for x in range(7)]
    wedge = Image.new("RGBA", (13, 8)); px = wedge.load()
    for x in range(13):
        for y in range(8 - int(2 + x * .5), 8): px[x, y] = (*((206, 164, 120) if y == 8 - int(2 + x * .5) else (134, 88, 58) if y < 6 else (88, 54, 40)), 255)
    wedges = [r.cell(turn(wedge, a)) for a in range(0, 360, 30)]; post = [r.cell(turn(board, a)) for a in (0, 18, 40, 66, 92, 112, 126, 137, 90)]
    brick = [r.cell(turn(B.crop((1, 13, 11, 20)), a)) for a in range(0, 180, 30)]
    # 顺着台阶铺的两条滑板
    rail = Image.new("RGBA", (232, 214)); a = np.zeros((214, 232, 4), np.uint8)
    for x in range(444, 672):
        y = int(round(stair(x))) - 188 - 2
        for k, c in enumerate([(214, 172, 128), (128, 84, 58), (92, 56, 42), (56, 30, 26)]):
            if (x - 444) % 57 != 0: a[y + k, x - 444] = (*c, 255)
    rail = r.cell(a)
    base = [(z, rail, 444, 188)]
    def stack(dx=lambda i: 0, skip=()): return [(z, cells[k], x + dx(i), stair(x) + 3 - h - size[k][1]) for i, (k, x, h) in enumerate(pile) if i not in skip]
    # 楔子上拴着绳，绷在坯垛前头，一直拉到台阶顶上的木桩：人在上头也够得着最底下那块
    yarn = [r.cell(np.array([[(*c, 255)] * 2, [(*d, 255)] * 2], np.uint8)) for c, d in (((222, 188, 130), (134, 98, 60)), ((186, 146, 94), (104, 72, 46)))]
    peg = np.zeros((13, 5, 4), np.uint8); peg[:, 1:4] = [(128, 84, 58, 255), (96, 58, 42, 255), (62, 36, 28, 255)]; peg[0, 1:4] = (206, 160, 112, 255); peg[4:6] = [[(214, 180, 122, 255)] * 5, [(134, 98, 60, 255)] * 5]; peg = r.cell(peg); PX, PY = 700, 180
    def rope(x, y, sag=2.0, wave_=0.0, t=0.0):
        """从桩子到 (x, y)。按弯弯的线一小截一小截摆"""
        n = max(int(math.hypot(PX - x, PY - 7 - y) / 2), 1); it = []
        for i in range(n + 1):
            f = i / n; it.append((z, yarn[i // 2 % 2], PX + (x - PX) * f, PY - 7 + (y - PY + 7) * f + sag * math.sin(math.pi * f) + wave_ * math.sin(math.tau * (f * 1.5 - t * 3)) * math.sin(math.pi * f)))
        return it + [(z, peg, PX - 2, PY - 12)]
    chock = [(z, post[0], 579, 272 - 33), (z, wedges[0], 571, 272 - 7)]; tied = rope(582, 267)
    shut = [r.frame(base + stack() + chock + tied)]
    bits, dust = Bits(r, "upper", [(184, 124, 92), (142, 88, 66)], 1), Dust(r, "upper", SHADE, 1)
    no = []; bits.drop(.05, 600, 262, 7, 300, 12)
    for k in span(1.0): t = k * DT; no.append(r.frame(base + stack(lambda i: rnd(2.2 * math.exp(-2.4 * t) * math.sin(math.tau * 1.6 * t + i * .25) * (1 if t > .03 else 0))) + chock + tied + bits.at(t)))
    # 从上头搬一块：最上头那垛提起来，底下的跟着往下一挪，楔子吱一声、绳子绷一下，那垛又滑回去补上。看得出是谁顶着
    bits.q.clear(); lift_ = []; up = max((i for i in range(len(pile)) if pile[i][2] == 0), key=lambda i: pile[i][1]); bits.drop(.62, 578, 262, 6, 300, 6); bits.drop(1.32, 640, 196, 8, 236, 12)
    for k in span(1.9):
        t = k * DT; h = 26 * ease(t / .4) if t < 1.05 else 26 * max(1 - ((t - 1.05) / .24) ** 2, 0); push = 3.0 * ease((t - .4) / .2) * (1 - ease((t - 1.25) / .35)); jolt = math.sin(t * 60) * (.45 < t < .8)
        it = [("main" if i == up and h > 0 else q[0], q[1], q[2] + (h * .35 if i == up else -push), q[3] - (h if i == up else 0) + (1 if i != up and .45 < t < .6 else 0)) for i, q in enumerate(stack())]
        lift_.append(r.frame(base + it + [(z, post[0], 579 - (1 if push > 1.5 else 0), 239), (z, wedges[0], 571 - (1 if push > 1.5 else 0) + rnd(jolt * .6), 265)] + rope(582, 267, 2 - push * .8, 1.6 * (.45 < t < 1.0), t) + bits.at(t)))
    r.cues["lift"] = [[3, "pat"], [14, "wood_knock"], [38, "pat"]]
    bits.q.clear()
    # 拉绳：楔子崩出去，整堆先斜一下，再一垛接一垛滑
    order = sorted(range(len(pile)), key=lambda i: (pile[i][1], pile[i][2])); start = {i: .42 + n * .075 + rng.uniform(0, .03) for n, i in enumerate(order)}
    L = math.hypot(137, 128); state = {}
    for n, i in enumerate(order): state[i] = dict(x=float(pile[i][1]), h=float(pile[i][2]), v=20.0, slot=n, mode=0, a=0.0)
    chips = [(rng.uniform(.6, 1.7), rng.uniform(470, 580), rng.uniform(-70, 30), rng.uniform(-150, -70), rng.randrange(6), rng.choice([-1, 1])) for i in range(16)]
    go, t, last = [], 0.0, 0.0
    while t < 3.6:
        front, behind = [], []
        lean = 3.0 * ease((t - .18) / .24)
        for i in range(len(pile)):
            q = state[i]; k = pile[i][0]
            if t < start[i]: behind.append((z, cells[k], q["x"] - lean, stair(q["x"]) + 3 - q["h"] - size[k][1] + (1 if .2 < t and int(t * 20 + i) % 3 == 0 else 0))); continue
            if q["mode"] == 0:
                q["v"] = min(q["v"] + 420 * DT, 330); q["x"] -= q["v"] * DT * .73; q["h"] = max(q["h"] - 60 * DT, 0)
                hop = abs(math.sin(q["x"] / 5.0)) * 2
                if int(t / DT) % 2 == 0: dust.puff(t, q["x"] + 14, stair(q["x"]) + 1, 1, 9, -30, 22, 1)
                if q["x"] <= off.get(q["slot"], 452 + (q["slot"] % 3) * 9):
                    q["mode"], q["t"], q["from"] = 1, t, (q["x"], stair(max(q["x"], 446)) - q["h"]); q["dur"] = .2 + .02 * (slot[q["slot"]][1] // 20) if q["slot"] not in off else math.sqrt((ground - slot[q["slot"]][1] - q["from"][1]) / 300)
                behind.append((z, cells[k], q["x"], stair(q["x"]) + 3 - q["h"] - size[k][1] - hop))
            if q["mode"] >= 1:
                sx, sh = slot[q["slot"]]; f = min((t - q["t"]) / q["dur"], 1.0)
                x = q["from"][0] + (sx - q["from"][0]) * f; y = q["from"][1] + (ground - sh - q["from"][1]) * (f if q["slot"] not in off else f * f) - (16 if q["slot"] not in off else 5) * math.sin(math.pi * f)
                if f >= 1 and q["mode"] == 1: q["mode"] = 2; q["land"] = t; dust.puff(t, sx + 14, ground, 5, 15, 0, 30); bits.drop(t, sx + 14, ground - sh - 12, 4, ground, 13); r.cue.append([len(go), "wood_knock" if q["slot"] % 3 == 0 else "pat"])
                squash = 1 if q["mode"] == 2 and t - q["land"] < .07 else 0
                front.append((q["slot"], (z, cells[k], x, y - size[k][1] + squash)))
        it = base + behind
        if t < .16: it += [(z, post[0], 579, 239), (z, wedges[0], 571 + 5 * t / .16, 265)] + rope(582 + 5 * t / .16, 266, 0)
        else:                                                 # 楔子拽出来，挡板往外倒，跟着滑到底
            a = t - .16
            f = ease(a / .5); x, y = 571 + (PX + 1 - 571) * f, 262 + (PY + 16 - 262) * f - 26 * math.sin(math.pi * f) + (3 * math.exp(-4 * (a - .5)) * math.sin((a - .5) * 14) if a > .5 else 0)      # 跟着绳子飞上来，挂在桩子上晃两下
            it += rope(x + 6, y + 1, 9 * math.sin(math.pi * f), 2 * (1 - f), t)[:-1] + [(z, wedges[int(a * 14) % 12 if a < .5 else 9], x, y), (z, peg, PX - 2, PY - 12)]
            p = min(int(a / .5 * 7), 7); xx = 579 - 6 * p - max(a - .5, 0) * 230; xx = max(xx, 446); im = r.cells[post[p]]
            flat = xx <= 456; im = r.cells[post[8]] if flat else im; it.append((z, post[8] if flat else post[p], xx - im.width / 2 + 3, ground - im.height if flat else min(stair(xx) + 2 - (im.height / 2 - 4 if p == 7 else 0), ground - 2) - im.height * (1 if p < 7 else .5) + (4 if p == 7 else 0)))
        for t0, x, vx, vy, c, w in chips:
            a = t - t0
            if a < 0: continue
            X = x + vx * min(a, .8); Y = stair(min(max(X, 444), 680)) - 8 + vy * a + 300 * a * a
            fl = ground - 5 if X < 545 else ground - 5
            it.append((z, brick[int(a * 12 * w) % 6 if Y < fl else 0], X, min(Y, fl)))
        it += [q for _, q in sorted(front, key=lambda q: q[0])]
        go.append((it, t)); t += DT
        if t > 3.0 and not dust.at(t): break
    go = [r.frame(it + dust.at(t) + bits.at(t)) for it, t in go]
    still = r.frame(go_last := [q for q in _last_items(r, go[-1])]); go.append(still)
    r.cue[:0] = [[0, "small_click"], [5, "wood_knock"]]; r.more = dict(look=[560, 330], dx=18)
    r.spots = [dict(kind="搬一块坯", dx=-14, **{"try": "lift"}, look=[590, 270])]
    return r, dict(shut=shut, go=go, open=[go[-1]], no=no, lift=lift_)


def _last_items(r, k):
    """第 k 拍里的东西，再写成一拍一拍的那种写法"""
    for z, f in r.frames[k].items():
        for i in range(0, len(f), 3): yield (z, *f[i:i + 3])


# ---------------------------------------------------------------- 3 旧土洞塌下来的土
def old_tunnel():
    r = Reel("old_tunnel"); rng = random.Random(33)
    soil = np.array(pic(SRC / "sand_tukeng/main.png"))[440:500, 170:320, :3].astype(float); lum = soil.mean(2, keepdims=True); soil = np.array([128, 78, 62.0]) * np.clip(1 + (lum / lum.mean() - 1) * .35, .8, 1.25); FLOOR = lambda x: np.interp(x, [3100, 3276, 3302, 3356, 3414, 3470, 3600], [630.7, 632, 628, 632, 740, 742, 742])
    def clod(rad, seed, tone):
        q = random.Random(seed); n = rad * 2 + 3; Y, X = np.mgrid[0:n, 0:n]; c = (n - 1) / 2; ang = np.arctan2(Y - c, X - c); w = [q.uniform(-.22, .22) for _ in range(3)]
        R = rad * (1 + w[0] * np.cos(2 * ang + seed) + w[1] * np.cos(3 * ang + 2 * seed) + w[2] * np.cos(5 * ang)); d = np.hypot(X - c, (Y - c) * 1.2); m = d <= R
        ox, oy = q.randrange(150 - n), q.randrange(60 - n); a = np.zeros((n, n, 4), np.uint8); k = tone * (1.28 - .55 * (Y + X * .4) / (n * 1.4))
        a[..., :3] = np.clip(soil[oy:oy + n, ox:ox + n] * k[..., None], 0, 255); a[..., 3] = m * 255
        rim = m & ~np.roll(m, 1, 0); a[rim, :3] = np.clip(a[rim, :3] * 1.22 + [12, 9, 6], 0, 255); a[m & ~np.roll(m, -1, 0), :3] = a[m & ~np.roll(m, -1, 0), :3] * .62
        ys, xs = np.nonzero(m); return Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    lumps = [(rad, r.cell(clod(rad, 7 * rad + i, tone))) for rad in (2, 3, 4, 5, 6, 8) for i, tone in enumerate((.72, .86, 1.0, 1.14))]
    # 坡面：从左脚斜着堆到台阶底下
    top = lambda x: np.interp(x, [3206, 3216, 3228, 3240, 3252, 3262, 3280, 3300], [631, 616, 598, 578, 562, 566, 594, 624])
    clods = []
    for row in range(14):
        for col in range(26):
            x = 3208 + col * 3.7 + (row % 2) * 1.9 + rng.uniform(-1, 1); y = 630 - row * 5.2 + rng.uniform(-1, 1)
            if y < top(x) + 3 or x > 3300: continue
            deep = y - top(x); big = 8 if deep > 26 else 6 if deep > 14 else rng.choice((3, 4, 5, 5))
            q = [l for l in lumps if l[0] == big]; clods.append([x, y, *q[rng.randrange(4)], deep])
    clods = [(*c, "lower") for c in clods]
    for row in range(8):                               # 从台阶前头鼓出来的一小片，压在木头头上，看得出是它顶着
        y = 627 - row * 4.6; edge = 3287 + (y - 597) * .75 - 4
        for col in range(9):
            x = edge - col * 4.2 + rng.uniform(-1, 1)
            if x > 3272 + row * 1.6: big = rng.choice((3, 4, 5)); q = [l for l in lumps if l[0] == big]; clods.append((x, y + rng.uniform(-1, 1), *q[rng.randrange(4)], 2, "main"))
    clods.sort(key=lambda c: -c[4])                    # 深处的先画，面上的小块压在外头
    pit = pic(SRC / "sand_tukeng/cliff.png"); a = np.array(pit)[265 + 90:330 + 78, 130:148]; col = a[..., :3].astype(int).sum(2).mean(0); dark = int(np.argmin(col)); s = max(min(dark - 3, 11), 0)
    log = Image.fromarray(a[:46, s:s + 7]); logs_im = [log.crop((0, 0, 7, n)) for n in (40, 34, 38)]
    spin = {(i, d): r.cell(turn(im, d)) for i, im in enumerate(logs_im) for d in range(-90, 91, 6)}
    def stick(i, x, y, d):                              # x y = 木头正中
        im = r.cells[spin[(i, max(min(int(round(d / 6.0)) * 6, 90), -90))]]; return ("top", spin[(i, max(min(int(round(d / 6.0)) * 6, 90), -90))], x - im.width / 2, y - im.height / 2)
    # 三根断木头，只有最里头那根头上压着土；另外两根是靠在后壁上的，抽出来什么也不塌。每根隔二十格，站到哪根跟前抽哪根
    prop0 = [(0, 3299, 613, 36)]
    def rest(i, x, d, t):                                 # 不吃劲的一根：往外一拽，头顺着墙溜下来，平躺在地上，颠一下
        f = min(t / .42, 1); a = d + (90 - d) * f * f; L = r.cells[spin[(i, 0)]].height; hop = 3 * abs(math.sin((t - .42) * 16)) * math.exp(-9 * (t - .42)) if t > .42 else 0
        return stick(i, x + 5 * ease(f), 630 - max(L / 2 * math.cos(math.radians(a)), 2.5) - (2 if i == 2 else 0) - hop, a)[1:]
    for name, i, x, d in (("log_b", 1, 3323, 28), ("log_c", 2, 3347, 10)):
        r.aside(name, "top", .95, **{"in": [[rest(i, x, d, 0)]], "out": [[rest(i, x, d, k * DT)] for k in span(.75)], "gone": [[rest(i, x, d, 9)]]}); r.side[name]["cue"] = [[0, "small_click"], [12, "wood_knock"]]
    z = "lower"; draw = lambda c, x, y: (c[5], c[3], x - c[2], y - c[2] * .8)
    shut = [r.frame([draw(c, c[0], c[1]) for c in clods] + [stick(*q) for q in prop0])]
    bits, dust = Bits(r, "top", SOIL + [(178, 116, 90)], 3), Dust(r, "top", SHADE, 3)
    for q in ((3216, 612), (3230, 596), (3246, 572)): bits.drop(.05, *q, 6, 630, 5, -12)
    no = [r.frame([draw(c, c[0] - (1 if .05 < t < .12 and c[4] < 8 else 0), c[1]) for c in clods] + [stick(*q) for q in prop0] + bits.at(t)) for k in span(.9) for t in [k * DT]]
    # 走到对的那根跟前，还没碰，土先簌簌往下掉一点
    bits.q.clear(); q = random.Random(9)
    for k in range(14): bits.drop(k * .16, q.uniform(3276, 3296), q.uniform(592, 606), 2, 629, 4, 4)
    drip = [[b[1:] for tt in (k * DT, k * DT + 2.2) for b in bits.at(tt)] for k in span(2.2)]; r.aside("drip", "top", near=drip)
    bits.q.clear()
    # 抽掉吃着土的那根：木头拽出来 0.45 秒；土先簌簌掉 0.55 秒；再从底下开始整个往坑里滑
    for k in range(7): bits.drop(.35 + k * .1, rng.uniform(3262, 3296), rng.uniform(588, 616), 5 + k, 629, 5, 14)
    S = []
    for c in clods:
        d = .95 + (3300 - c[0]) / 210 + max(c[4], 0) * .001 + rng.uniform(0, .1) + (630 - c[1]) / 700
        S.append(dict(c=c, x=c[0], y=c[1], vx=0.0, vy=0.0, t=d, stay=None, on=False, rest=False))
    left = sorted([s for s in S if s["c"][5] == "lower" and s["x"] < 3236 and s["c"][2] <= 5 or s["x"] < 3222], key=lambda s: s["x"])[:22]
    right = sorted([s for s in S if s["c"][5] == "lower" and s["c"][2] in (3, 4, 5, 6) and not any(s is q for q in left)], key=lambda s: -s["x"])[:16]
    for x0, k, pile in ((3206, 1, left), (3266, 1, right)):      # 洞口两边各留一小堆：底下一排宽，往上收
        q, row = sorted(pile, key=lambda s: -s["c"][2]), 0
        while q:
            n = max(7 - row * 2, 2)
            for i in range(min(n, len(q))): s = q.pop(0); s["stay"] = (x0 + row * 5 + i * 5 + rng.uniform(-1, 1), row * 5)
            row += 1
    go, t = [], 0.0
    while t < 4.4:
        it = []
        for s in S:
            c = s["c"]
            if t >= s["t"] and s["stay"]:                 # 留下来的那两堆：塌下去，挪到自己的位置
                f = min((t - s["t"]) / .5, 1); tx, up = s["stay"]; s["x"] = c[0] + (tx - c[0]) * ease(f); s["y"] = c[1] + (float(FLOOR(tx)) - c[2] * .5 - up - c[1]) * f * f; s["rest"] = f >= 1
            elif t >= s["t"] and not s["rest"]:
                f = float(FLOOR(s["x"])) - c[2] * .5
                if s["vx"] == 0: s["vx"] = rng.uniform(40, 90) if s["stay"] is None else rng.uniform(-14, 10); s["vy"] = 0
                s["vy"] += 620 * DT; s["x"] += s["vx"] * DT; s["y"] += s["vy"] * DT
                if s["y"] >= f:
                    slope = (float(FLOOR(s["x"] + 3)) - float(FLOOR(s["x"] - 3))) / 6
                    s["y"] = f; s["vy"] = -s["vy"] * .22 if s["vy"] > 60 else 0.0; s["on"] = True
                    s["vx"] += slope * 520 * DT
                    drag = 60 if s["stay"] is None and s["x"] < 3440 else 420
                    s["vx"] += (math.copysign(min(drag * DT, abs(s["vx"])), -s["vx"]))
                    if s["stay"] is None and s["x"] < 3310: s["vx"] = max(s["vx"], 66 + c[2] * 5)               # 后头的推着前头的
                    if s["vx"] == 0 and abs(slope) < .1: s["rest"] = True
                    if s["stay"] is None and rng.random() < .05: dust.puff(t, s["x"], f + 2, 1, 5, s["vx"] * .4, 24, 1)
            it.append(draw(c, s["x"], s["y"]))
        pull = ease(t / .4); fall = max(t - .4, 0)
        lx = 3299 + 15 * pull; ld = min(36 + 10 * pull + 460 * fall * fall, 90); ly = float(FLOOR(lx)) - 20 * math.cos(math.radians(ld)) * (1 - .15 * pull) - 3.5 * math.sin(math.radians(ld)) + 1
        sticks = [stick(0, lx, ly, ld)]
        go.append(r.frame(it + sticks + dust.at(t) + bits.at(t))); t += DT
        if t > 3.2 and all(s["rest"] or s["x"] > 3560 for s in S) and not dust.at(t): break
    r.cue += [[0, "tools_clink"], [12, "wood_knock"], [30, "pat"], [36, "pat"], [44, "pat"]]; r.more = dict(look=[3350, 650], dx=10, near="drip")
    r.spots = [dict(kind="抽掉断木头", dx=30, take="log_b"), dict(kind="抽掉断木头", dx=50, take="log_c")]
    # 停下来以后：留在洞口两边的小堆、坑底散开的几块
    keep = [draw(s["c"], s["x"], s["y"]) for s in S if s["stay"] or s["rest"] and s["x"] >= 3440]
    go.append(r.frame(keep + sticks)); return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


# ---------------------------------------------------------------- 6 深井的盖子和茶桌
def well_lid():
    r = Reel("well_lid"); table = prop("sand_qu_s2", "缸里的矮桌"); TOP = -1576; X = 2920
    a = np.array(table); desk = r.cell(Image.fromarray(a[7:20])); pot = r.cell(Image.fromarray(a[0:7])); H = 13
    wood = np.array(prop("sand_qu_x2", "淘家的饭桌"))[0:4, 0:44]
    lid = np.zeros((6, 46, 4), np.uint8); lid[0:4, 1:45] = wood; lid[4, 2:44] = (52, 28, 24, 255)
    for x in (6, 7, 36, 37): lid[:5, x] = (186, 146, 94, 255); lid[2, x] = (128, 92, 58, 255)
    lid[0, 1:45][lid[0, 1:45, 3] > 0] = (206, 158, 112, 255); lid = r.cell(lid)
    wheel = []
    for k in range(4):
        w = np.zeros((7, 7, 4), np.uint8); Y, Z = np.mgrid[-3:4, -3:4]; m = Y * Y + Z * Z <= 11; w[m] = (60, 34, 28, 255); w[(Y * Y + Z * Z <= 11) & (Y * Y + Z * Z > 5)] = (112, 72, 50, 255)
        spoke = np.abs(np.sin(k * math.pi / 4) * Z - np.cos(k * math.pi / 4) * Y) < .7; w[m & spoke] = (170, 118, 80, 255); w[3, 3] = (40, 22, 18, 255); wheel.append(r.cell(w))
    # 井身里那道光：盖着的时候暗下去，板缝里漏一线
    cliff = np.array(pic(SRC.parent / "暗渠/sand_qu_s2/cliff.png")); CX, CY = 1840, -1960; x0, x1, y0, y1 = 2928, 2953, -1572, -1396; cliff = np.vstack([cliff[:560], np.array(pic(SRC.parent / "暗渠/sand_qu_x2/cliff.png"))[:40]])      # 井身的底在下面那块里
    shaft = cliff[y0 - CY:y1 - CY, x0 - CX:x1 - CX].copy(); lit = shaft[..., :3].astype(float).sum(2) > 430
    dim = deep(shaft, x0 - CX, 0, k=np.full(shaft.shape[:2], .22)); cold = dim.copy(); Y, Z = np.mgrid[0:shaft.shape[0], 0:shaft.shape[1]]
    for d, v in ((176, .16), (128, .3), (84, .46), (44, .64), (16, .85)):                      # 板缝漏下来两线光，从盖子底下直着下来，越往下越淡
        slit = ((Z == 11) | (Z == 16)) & (Y < d + (Z == 16) * 9) & (Y > 3) & (shaft[..., 3] > 0); dim[slit, :3] = (cold[slit, :3] * (1 - v) + np.array([246, 204, 146]) * v).astype(np.uint8)
    strips = [(x0 + k, r.cell(Image.fromarray(dim[:, k:k + 2]))) for k in range(0, dim.shape[1], 2)]
    # 盖着的时候，底下两摊亮和中间那截井也灭掉。光画死在 x2 的 cliff 里：照同一行两边背阴的地方压暗，三步暗到底（真的光柱归 sun.gd 的开关「深井」）
    from scipy.ndimage import uniform_filter
    low = np.array(lift("sand_qu_x2", "cliff", pic(SRC.parent / "暗渠/sand_qu_x2/cliff.png")))[4:280, 1020:1180]; L = low[..., :3].astype(float).sum(2); solid_ = low[..., 3] > 0; far = np.abs(np.arange(160) - 80); own = np.array([np.median(v[(far > 62) & m]) if ((far > 62) & m).sum() > 8 else 0 for v, m in zip(L, solid_)])
    own = uniform_filter(np.where(own > 0, own, 90), 9); soft = np.maximum(uniform_filter(np.where(solid_, L, own[:, None]), (5, 9)), 1); well_ = (far[None, :] < 15) & (np.arange(276)[:, None] >= 76) & (np.arange(276)[:, None] < 153); f_ = np.where(well_, .5, np.clip(own[:, None] * 1.04 / soft, .3, 1)) * np.ones(L.shape)
    pool = []
    for g in (1, .66, .33):
        q = low.copy(); f = 1 - (1 - f_) * g; q[..., :3] = np.round(low[..., :3] * f[..., None] ** np.array([1, 1.08, 1.1])); q[(f > .97) | ~solid_] = 0; pool.append(r.cell(q))
    glow_ = [r.cell(np.full((74, 1, 4), (255, 214, 150, v), np.uint8)) for v in (84, 130)]
    def under(k, slip=0):
        """底下那两摊：k = 盖着几成"""
        n = {0: None, 1: 2, 2: 1, 3: 0}[rnd(k * 3)]; return ([("upper", pool[n], 2860, -1396)] if n is not None else []) + ([("upper", glow_[1 if slip else 0], x, -1396) for x in (2939 + slip, 2944 + slip)] if k > .9 else [])
    ground = lambda x: float(np.interp(x, [2836, 2904, 2980, 3040], [-1545.9, -1575.5, -1575.5, -1547.5]))
    raw = lambda c: r.cells[c]
    def unit(cup, spin, deg):                           # 盖子、轮子、桌子、茶壶拼成一件，绕右轮着地的那一点歪
        im = Image.new("RGBA", (90, 70)); x, y = 14, 50
        for c, px, py in ((lid, x - 3, y - 6), (wheel[spin % 4], x + 4, y - 7), (wheel[spin % 4], x + 29, y - 7), (desk, x, y - 5 - H), (pot, x + cup, y - 12 - H + 0)): im.alpha_composite(raw(c), (px, py))
        return r.cell(im.rotate(deg, Image.NEAREST, center=(x + 32, y)) if deg else im)
    def look(dx, hop=0, cup=0, spin=0, gap=0):
        x = X + dx; edge = x + 43; yl, yr = ground(x + 7), ground(x + 32); deg = int(round(math.degrees(math.atan2(yl - yr, 25)) / 2.0)) * 2
        it = [("upper", c, sx, y0) for sx, c in strips if sx + 1 < edge and sx + 2 > x and not (gap and 3 < (sx - x0) < 21)] + under(1 - ease(-dx / 30), 1 if hop or gap or cup else 0)
        return it + [("main", unit(cup, int(spin), deg), x - 14, yr - 50 - hop - gap)]
    dust, bits = Dust(r, "main", SAND, 6), Bits(r, "main", [(178, 116, 90), (120, 74, 58)], 6)
    # 盖着的时候不是死的：上头有人把茶桌挪一挪，板缝里的光跟着晃，土粒一路掉到井底。九秒一回，站在底下听得见
    q = random.Random(66); shut = []
    for k in range(3): bits.drop(1.2 + k * .22, 2940, -1568, 5, -1324, 8)
    for k in range(4): bits.drop(3.4 + k * 1.5, q.uniform(2932, 2948), -1568, 1, -1324, 1)
    for k in span(9.0): t = k * DT; a_ = t - 1.1; push = rnd(1.5 * math.sin(math.tau * a_ / .7)) if 0 < a_ < .7 else 0; shut.append(r.frame(look(push, 0, rnd(math.sin(a_ * 22)) if 0 < a_ < 1 else 0) + bits.at(t)))
    r.cues["shut"] = [[33, "chair_drag"], [48, "cup_clink"], [64, "crumbs"]]; bits.q.clear()
    no = []; bits.drop(.1, 2940, -1568, 9, -1450, 9)
    for k in span(1.0): t = k * DT; no.append(r.frame(look(0, 0, rnd(4 * math.exp(-3 * t) * math.sin(math.tau * 1.7 * t)), 0, 2 if .08 < t < .3 else 0) + bits.at(t)))
    go, t = [], 0.0; W = 2.0
    while t < W + .8:
        k = ease(t / W); wob = math.sin(t * 23) * (1 if t < W else math.exp(-9 * (t - W))); dx = -36 * k - (2 * math.sin(math.tau * 2.2 * (t - W)) * math.exp(-6 * (t - W)) if t > W else 0)
        if .15 < t < W and int(t / DT) % 3 == 0: dust.puff(t, X + dx + 8, ground(X + dx + 8), 1, 4, 16, 14, 2); dust.puff(t, X + dx + 33, ground(X + dx + 33), 1, 4, 16, 14, 2)
        go.append(r.frame(look(dx, 1 if t < W and int(t * 9) % 4 == 0 else 0, 1 if wob > .5 else -1 if wob < -.5 else 0, -dx / 3.5) + dust.at(t))); t += DT
    go.append(r.frame(look(-36, 0, 0, 10))); r.cue += [[0, "chair_drag"], [18, "wire_scrape"], [58, "tools_clink"]]
    r.more = dict(look_no=[2940, -1500], light="深井"); return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


# ---------------------------------------------------------------- 10 桥面上的活板
def hatch():
    r = Reel("hatch"); X, Y = 6656, 319
    wood = np.array(prop("sand_ji_x4", "茶座的桌一"))[0:4, 0:44]; L = 28; a = np.zeros((7, L, 4), np.uint8); a[1:5] = wood[:, 8:8 + L]; a[0, 1:L - 1] = (218, 172, 122, 255); a[5, 1:L - 1] = (48, 26, 22, 255)
    for x in (5, 6, 21, 22): a[1:7, x] = (74, 44, 34, 255); a[1, x] = (150, 104, 74, 255)
    a[1:3, 13:16] = (40, 24, 22, 255); lid0 = Image.fromarray(a); big = Image.new("RGBA", (80, 80)); big.paste(lid0, (40, 34))              # 合页在左边：绕 (40, 40) 转
    lids = {d: r.cell(big.rotate(d, Image.NEAREST, center=(40, 40))) for d in range(0, 121, 4)}
    pole = Image.new("RGBA", (40, 40)); px = pole.load()
    for k in range(20): [px.__setitem__((8 + k // 2 + j, 34 - k), (*c, 255)) for j, c in enumerate([(130, 88, 60), (76, 46, 36)])]
    pole = r.cell(pole.crop(pole.getbbox())); HX, HY = X - 14, Y - 1
    # 板缝漏光：盖着是三线，开了是一片。半透明的暖黄，一截比一截淡，不挡后头的梯子和墙
    def beam(w0, w1, rows, alpha):
        h = sum(rows); im = np.zeros((h, w1, 4), np.uint8); y = 0
        for n, v in zip(rows, alpha):
            for j in range(y, y + n): w = w0 + (w1 - w0) * j / h; x = (w1 - w) / 2; im[j, int(x):int(x + w + .5)] = (255, 212, 148, v)
            y += n
        return r.cell(im)
    crack = [beam(1, 1, (12, 14, 16, 14, 12), (150, 100, 58, 30, 14)), beam(2, 2, (9, 12, 12, 11, 10), (120, 78, 46, 24, 12)), beam(1, 1, (16, 16, 18, 16, 14), (140, 92, 54, 28, 13))]; wide_ = [beam(8, 16, (14, 16, 16, 14, 12), (96, 62, 38, 20, 10)), beam(20, 36, (18, 20, 20, 18, 16), (96, 64, 40, 22, 10))]; TOP = Y + 6
    slits = lambda dark=(): [("main", c, HX + x, TOP) for i, (c, x) in enumerate(zip(crack, (2, 13, 26))) if i not in dark]
    look = lambda d, dy=0: (slits() if d < 6 else [("main", wide_[0], HX + 12, TOP)] if d < 40 else [("main", wide_[1], HX - 2, TOP)]) + [("main", lids[max(min(int(round(d / 4.0)) * 4, 120), 0)], HX - 40, HY - 40 - dy)]
    dust, bits = Dust(r, "main", SAND, 10), Bits(r, "main", [(178, 124, 90), (112, 70, 54)], 10)
    # 盖着的时候上头有人走来走去：脚踩过去，板缝一条一条暗一下，落点灰。底下抬头看得出那是块板，板上是街
    shut, steps = [], [(1.0, 1), (1.42, 1), (1.84, 1), (4.6, -1), (5.0, -1), (5.4, -1)]
    for n, (q, way) in enumerate(steps): bits.drop(q + .05, HX + (4 + 10 * (n % 3) if way > 0 else 24 - 10 * (n % 3)), Y + 6, 3, Y + 120, 4)
    for k in span(7.0): t = k * DT; dark = {(n % 3) if way > 0 else 2 - n % 3 for n, (q, way) in enumerate(steps) if q <= t < q + .3}; shut.append(r.frame(slits(dark) + look(0, 0)[-1:] + bits.at(t)))
    r.cues["shut"] = [[int(q / DT), "pat"] for q, _ in steps]; bits.q.clear(); no = []
    for q in (.06, .34): bits.drop(q, X, Y + 5, 9, Y + 170, 9); dust.puff(q, X, Y - 1, 3, 13, 0, 10, 3)
    for k in span(1.0): t = k * DT; no.append(r.frame(look(0, 2 if .06 < t < .12 or .34 < t < .4 else 1 if .12 <= t < .16 or .4 <= t < .44 else 0) + dust.at(t) + bits.at(t)))
    dust.q.clear(); bits.q.clear(); go, t, d, v = [], 0.0, 0.0, 0.0
    dust.puff(.12, X, Y - 1, 9, 14, 0, 26); bits.drop(.15, X, Y + 4, 16, Y + 170, 10)
    while t < 1.7:
        if t > .1: v += ((112 - d) * 60 - v * 7.0) * DT; d += v * DT
        if d > 116: d, v = 116, -abs(v) * .3
        go.append(r.frame(look(d) + ([("main", pole, HX - 17, HY - 19)] if t > .9 else []) + dust.at(t) + bits.at(t))); t += DT
    go.append(r.frame(look(112) + [("main", pole, HX - 17, HY - 19)])); r.cue += [[2, "wood_knock"], [16, "wood_knock"], [28, "small_click"]]
    r.more = dict(look_no=[6656, 420]); return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


# ---------------------------------------------------------------- 11 卡在半空的粮包
def goods_lift():
    r = Reel("goods_lift"); X, Y0, FL = 8180, 279, 415; bag = prop("sand_ji_x3", "下货的麻袋"); LONG = 44; W, H = bag.size
    lean = {d: r.cell(turn(bag, d)) for d in range(-28, 29, 4)}; flat = bag.resize((W + 4, H - 3), Image.NEAREST); wide = bag.resize((W + 2, H - 1), Image.NEAREST); flats = [r.cell(flat), r.cell(wide), lean[0]]
    rope = [r.cell(np.array([[(204, 166, 110, 255), (112, 76, 48, 255)]] * 2 + [[(142, 100, 62, 255), (84, 54, 38, 255)]] * 2, np.uint8))]; knot = r.cell(np.array([[(0, 0, 0, 0), (204, 166, 110, 255), (204, 166, 110, 255), (0, 0, 0, 0)], [(170, 128, 80, 255)] * 4, [(112, 76, 48, 255)] * 4, [(0, 0, 0, 0), (84, 54, 38, 255), (84, 54, 38, 255), (0, 0, 0, 0)]], np.uint8))
    def line(ang, n, curl=0.0): return [("main", rope[0], X - 1 + math.sin(ang * (1 + curl * k / n)) * k, Y0 + math.cos(ang) * k) for k in range(0, n, 4)]
    def hung(ang):
        ex, ey = X + math.sin(ang) * LONG, Y0 + math.cos(ang) * LONG; d = max(min(int(round(math.degrees(ang) / 4)) * 4, 28), -28); im = r.cells[lean[d]]
        return line(ang, LONG) + [("main", lean[d], ex + math.sin(ang) * H / 2 - im.width / 2, ey + math.cos(ang) * H / 2 - im.height / 2), ("main", knot, ex - 2, ey - 2)]
    P = 66; shut = [r.frame(hung(.075 * math.sin(math.tau * k / P))) for k in range(P)]
    bits, dust = Bits(r, "main", [(216, 176, 112), (178, 134, 84)], 11), Dust(r, "main", SHADE, 11)
    bits.drop(.1, X, Y0 + LONG + H, 8, 446, 8); no = [r.frame(hung(.22 * math.exp(-1.9 * t) * math.sin(math.tau * 1.0 * t) + .0) + bits.at(t)) for k in span(1.4) for t in [k * DT]]; bits.q.clear()
    go, t = [], 0.0
    # 够着了拉一把：往左让一下，荡到右边最高处绳结松开
    while t < .95: ang = -.18 * math.sin(math.pi * t / .4) if t < .4 else .46 * math.sin(math.pi / 2 * (t - .4) / .55); go.append(r.frame(hung(ang))); t += DT
    ex, ey = X + math.sin(.46) * LONG - W / 2 + math.sin(.46) * H / 2, Y0 + math.cos(.46) * LONG; x, y, v, t0, land = ex, ey, 0.0, t, None; r.cue += [[0, "rope_throw"], [len(go), "small_click"]]
    while t < t0 + 2.6:
        a = t - t0; ang = .46 * math.exp(-1.5 * a) * math.cos(math.tau * 1.15 * a); loose = line(ang, LONG - 4, .5) + [("main", knot, X - 2 + math.sin(ang * 1.5) * (LONG - 4), Y0 + math.cos(ang) * (LONG - 4) - 1)]
        if land is None:
            v += 640 * DT; y += v * DT; x += 26 * DT; d = max(min(int(round((26 - 60 * a) / 4)) * 4, 28), 0)
            if y + H >= FL: land = t; r.cue.append([len(go), "pat"]); r.cue.append([len(go) + 1, "wood_knock"]); dust.puff(t, x + W / 2, FL, 18, 20, 0, 34); bits.drop(t, x + W / 2, FL - 20, 12, FL, 14)
            bagat = [("main", lean[d], x, y)]
        if land is not None: b = t - land; k = 0 if b < .07 else 1 if b < .14 else 2; im = r.cells[flats[k]]; bagat = [("main", flats[k], x + W / 2 - im.width / 2, FL - im.height)]
        go.append(r.frame(loose + bagat + dust.at(t) + bits.at(t))); t += DT
    go.append(r.frame(line(0, LONG - 4) + [("main", knot, X - 2, Y0 + LONG - 5), ("main", flats[2], x, FL - H)])); return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


# ---------------------------------------------------------------- 17 沟口的老吊桥
def top_bridge():
    """桥板全收在东头，像帘子一样一块块竖着挂在大绳上。绞盘一松，板顺着绳哗啦啦往西跑，跑到头，整座桥一震"""
    r = Reel("top_bridge", hang="沟口的老吊桥"); d, cut = gou_things(); b = d["沟口的老吊桥"]; ox, oy = GOU; z = "gou"; x0, x1 = b["x0"], b["x1"]
    line = lambda x: float(np.interp(x, [p[0] for p in b["line"]], [p[1] for p in b["line"]])); deck, rope, rail = cut(b["deck"]), cut(b["rope"]), cut(b["rail"])
    def runs(im, c, top, a, e, dy=lambda x: 0.0):            # 一列列跟着弧线放，和 hang.gd 的 strip() 一样；挨着的并成一段
        out, i = [], a
        while i < e:
            y = rnd(c[i] + dy(x0 + i)); j = i + 1
            while j < e and rnd(c[j] + dy(x0 + j)) == y and j - i < 24: j += 1
            out.append((z, r.cell(im.crop((i, 0, j, im.height))), x0 + i + ox, y + top + oy)); i = j
        return out
    n = len(b["planks"]); plank = [deck.crop((p[0] - x0, 0, p[1] - x0, 20)).crop((0, 0, p[1] - p[0], 9)) for p in b["planks"]]; dot = r.cell(np.full((1, 1, 4), (*bytes.fromhex(b["ink"][0][1:]), 255), np.uint8))
    def upright(p, j):                                      # 竖着挂的板：亮的那条边转到侧面去了，露出来的是木头面，一块深一块浅，才分得出一块块
        a = np.array(p)[2:].copy(); a[..., :3] = np.clip(a[..., :3] * (1.0, 1.5, .8, 1.25)[j % 4], 0, 255); a[a[..., 3] > 0, 3] = 255; q = np.array(turn(Image.fromarray(a), 90)); q[0][q[0][:, 3] > 0, :3] = (196, 170, 118); return Image.fromarray(q)
    flips = [[r.cell(turn(p, a)) for a in (0, 22, 45, 68)] + [r.cell(upright(p, j))] for j, p in enumerate(plank)]
    ink = r.cell(np.full((4, 1, 4), (*bytes.fromhex(b["ink"][0][1:]), 255), np.uint8)); knot = r.cell(np.full((3, 3, 4), (*bytes.fromhex(b["ink"][1][1:]), 255), np.uint8))
    wrap = {(X + i, Y, min(8, w - i), h): r.cell(cut([X + i, Y, min(8, w - i), h])) for X, Y, w, h in (g["cell"] for g in b["wraps"]) for i in range(0, w, 8)}
    stack = [x1 - 8 - (n - 1 - j) * 1.15 for j in range(n)]; head = stack[0]
    legs = pic(ROOT / "art/newlook/lianggou/绞盘架.png").crop((0, 114, 40, 166)); legs = r.cell(legs.crop(legs.getbbox())); wh = pic(ROOT / "art/newlook/lianggou/绞盘轮.png"); wheel = [r.cell(wh.crop((0, 59 * k, 59, 59 * k + 59))) for k in range(8)]
    WX, WY = 7886, -2429; lw, lh = r.cells[legs].size; hub = WY - lh + 4
    winch = lambda k, slack=0.0: [("main", legs, WX - lw / 2, WY - lh), ("main", wheel[int(k) % 8], WX - 29, hub - 29)] + [("main", cord, WX + 20 + (slack * math.sin(q / 9.0) if slack else 0), hub - 6 - q * 6) for q in range(int((hub - 6 - tied) / 6) + 1)] + [("main", loop, WX + 18, tied - 3)]
    tied = rnd(b["rope_c"][WX + 20 - ox - x0]) + oy + 3; loop = r.cell(np.array([[(0, 0, 0, 0)] + [(170, 128, 80, 255)] * 3 + [(0, 0, 0, 0)], [(170, 128, 80, 255), (104, 72, 46, 255), (170, 128, 80, 255), (104, 72, 46, 255), (170, 128, 80, 255)], [(170, 128, 80, 255), (104, 72, 46, 255), (104, 72, 46, 255), (104, 72, 46, 255), (170, 128, 80, 255)], [(104, 72, 46, 255)] * 5, [(0, 0, 0, 0), (170, 128, 80, 255), (170, 128, 80, 255), (104, 72, 46, 255), (0, 0, 0, 0)]], np.uint8))      # 绞盘绳拴在大绳上，打个结
    cord = r.cell(np.array([[(170, 128, 80, 255)], [(170, 128, 80, 255)], [(104, 72, 46, 255)], [(170, 128, 80, 255)], [(170, 128, 80, 255)], [(104, 72, 46, 255)]], np.uint8))
    def look(F, dy=lambda x: 0.0, west=x0, wild=0.0):
        """F：最前头那块板跑到哪了。west：再往西的不写（镜头看不见）"""
        it = runs(rope, b["rope_c"], b["rope_top"], max(int(west) - x0, 0), x1 - x0 + 1, dy); back, front = [], []
        shown = max(F, west)
        if F < head - 4:
            back += runs(rail, b["rail_c"], b["rail_top"], int(shown) - x0, x1 - x0 + 1, lambda x: dy(x) * .6)
            for g in b["hangers"]:
                if g["x"] < shown + 4: continue
                q = rnd(dy(g["x"]) * .6); back += [(z, ink, g["xs"][min(k, len(g["xs"]) - 1)] + ox, g["top"] + q + k + oy) for k in range(0, len(g["xs"]) - 3, 4)] + [(z, dot, g["xs"][k] + ox, g["top"] + q + k + oy) for k in range(len(g["xs"]) // 4 * 4, len(g["xs"]))] + [(z, knot, g["knot"][0] + ox, g["knot"][1] + q + oy)]
            for g in b["wraps"]:                             # 缠在扶手上的藤、挂着的辣椒：扶手拉到哪，它们跟到哪
                X, Y, w, h = g["cell"]; gx = g["at"][0]; k = 0.6 if g["on"] == "rail" else 1.0
                for i in range(0, w, 8):
                    if gx + i >= shown + 6: back.append((z, wrap[(X + i, Y, min(8, w - i), h)], gx + i + ox, g["at"][1] + rnd(dy(gx + i) * k) + oy))
        if F <= x0:                                          # 全落平了：照 hang.gd 停着的样子画，交过去的时候一个像素不跳
            hang_ = [(z, r.cell(np.full((q, 1, 4), (*bytes.fromhex(b["ink"][0][1:]), 255), np.uint8)), g["x"] + c + ox, t + rnd(dy(g["x"])) + oy) for g in b["dangle"] for c, (t, q) in enumerate(zip(g["tops"], g["ns"])) if g["x"] >= west]
            return back + it + runs(deck, b["deck_c"], b["deck_top"], max(int(west) - x0, 0), x1 - x0, dy) + hang_
        for j, p in enumerate(b["planks"]):
            lead = F + (p[0] - x0); x = max(min(stack[j], lead), p[0]) if F < head else stack[j]
            if x < west: continue
            free = min(max((stack[j] - x) / 26.0, 0.0), 1.0); f = 4 - int(round(free * 4)); im = r.cells[flips[j][f]]
            y = line(x) + dy(x) + (wild * 3.0 * math.sin(j * 1.9 + F * .09) if 0 < free and x > p[0] + .5 else 0)
            front.append((z, flips[j][f], x + ox, y - 1 + oy + (6 if f == 4 else 6 - f if f == 3 else 0) * (1 if f >= 3 else 0)))
        return back + it + front
    dust, bits = Dust(r, "top", [(196, 176, 128), (150, 130, 88)], 17), Bits(r, "top", [(150, 130, 88), (112, 94, 60)], 17)
    shut = [r.frame(look(head) + winch(0))]
    no = [r.frame(look(head, lambda x: 4.0 * math.exp(-1.6 * t) * math.sin(math.tau * 1.4 * t - (x - x0) / 110) * min((x - x0) / 60, 1) * min(max((head + 40 - x) / 120, 0), 1)) + winch(0)) for k in span(1.6) for t in [k * DT]]
    go, t = [], 0.0; WEST = 2040; A, B = 1.0, 2.5                                         # 1 秒看绞盘转起来、镜头抬上去；2.5 秒板跑到头
    while t < A + B:
        F = head - (head - x0) * ease((t - A) / B) ** .9 if t > A else head; run = t > A
        dy = lambda x, F=F: 5.0 * math.exp(-max(x - F, 0) / 130) * math.sin((x - F) / 24 - t * 16) * min(max((x1 - x) / 70, 0), 1) if run and x > F - 60 else 0.0
        if run and int(t / DT) % 2 == 0 and F + 60 > WEST: bits.drop(t, F + ox + 30, line(F) + oy + 10, 3, line(F) + oy + 180, 14)
        go.append(r.frame(look(F, dy, WEST, 1.0) + winch(t * t * 9 if t < A else 9 + (t - A) * 30, 1.5 if run else 0) + bits.at(t))); t += DT
    end = t; r.cue += [[0, "tools_clink"], [14, "wire_scrape"], [30, "tools_clink"], [50, "tools_clink"], [70, "tools_clink"], [len(go), "wood_knock"]]
    dust.puff(end, x1 + ox - 6, line(x1) + oy + 4, 16, 18, 0, 36); bits.drop(end, x1 + ox - 120, line(2480) + oy + 9, 26, line(2480) + oy + 200, 130)
    while t < end + 1.5:
        a = t - end; dy = lambda x: 9.0 * math.exp(-2.6 * a) * math.sin(math.tau * 1.9 * a + (x1 - x) / 90) * math.sin(math.pi * min((x1 - x) / 420, .5)); last = t > end + .75
        go.append(r.frame((look(x0, dy, WEST) if t < end + 1.2 else look(x0, west=WEST)) + winch(9 + B * 30, 1.5) + dust.at(t) + bits.at(t))); t += DT
    done = winch(9 + B * 30, 1.5); go.append(r.frame(look(x0) + done)); r.more["look"] = [7830, -2940]; r.more["look_from"] = .45
    return r, dict(shut=shut, go=go, open=[r.frame(done)], no=no)


# ---------------------------------------------------------------- 堵哪几条路，站在哪按
DO = dict(goods_stairs=goods_stairs, rope_ladder=rope_ladder, old_tunnel=old_tunnel, short_well=short_well, well_lid=well_lid, hatch=hatch, goods_lift=goods_lift, gully_ladder=gully_ladder, top_bridge=top_bridge)
# flag: 第几处, 按键写什么, 站在哪按, 堵着的那头在哪, 堵住的路两头
ROAD = dict(
    goods_stairs=(1, "拉绳子", "sand_huaishu/大台阶顶", "sand_huaishu/大台阶中段", ("sand_huaishu/大台阶中段", "sand_huaishu/大台阶顶")),
    rope_ladder=(2, "推下去", "sand_zhenxi/绳梯顶", "sand_zhenxi/绳梯脚", ("sand_zhenxi/绳梯顶", "sand_zhenxi/绳梯脚")),
    old_tunnel=(3, "抽掉断木头", "sand_tukeng/坑里洞口", "sand_tukeng/土堆西", ("sand_tukeng/土堆西", "sand_tukeng/坑里洞口")),
    short_well=(5, "放下来", "sand_qu_x1/灯洞", "sand_qu_x1/短井脚", ("sand_qu_x1/灯洞", "sand_qu_x1/短井脚")),
    well_lid=(6, "推开桌子", "sand_qu_s2/深井口", "sand_qu_x2/旧渠井", ("sand_qu_s2/深井口", "sand_qu_x2/旧渠井")),
    hatch=(10, "掀开", "sand_ji_s1/活板一", "sand_ji_x1/挂铺一上", ("sand_ji_s1/活板一", "sand_ji_x1/挂铺一上")),
    goods_lift=(11, "拉绳结", "sand_ji_x3/下货台上", "sand_ji_s3/下货口", ("sand_ji_s3/下货口", "sand_ji_x3/下货台上")),
    gully_ladder=(15, "放下来", "sand_lg_yao/沟底梯口", "sand_lg_di/沟底梯脚", ("sand_lg_yao/沟底梯口", "sand_lg_di/沟底梯脚")),
    top_bridge=(17, "松绞盘", "sand_lg_kou/葱家门口", "sand_lg_kou/吊桥西头", ("sand_lg_kou/吊桥西头", "sand_lg_kou/吊桥东头")))


def main(only):
    more, p = {}, ROOT / "data/maps/sand_locks.json"
    if p.exists(): more = {a["flag"]: {k: v for k, v in a.items() if k.startswith("look") or k in ("hang", "box", "dx", "wait", "early", "near", "light")} for a in json.loads(p.read_text())["actions"] if "of" not in a}
    spots = {}
    if p.exists():
        for a in json.loads(p.read_text())["actions"]: "of" in a and spots.setdefault(a["of"], []).append({k: a[k] for k in ("kind", "dx", "try", "take", "look") if k in a})
    for flag, do in DO.items():
        if only and flag not in only: continue
        reel, seqs = do(); reel.save(seqs); more[flag] = reel.more; spots[flag] = reel.spots
    book = dict(_comment="tools/locks_make.py 出的，别手改。堵着的路，只有新画面读（sand_new.json 的 locks）：locks = 哪条路堵着；actions = 站在哪按、动作在 data/locks/ 哪一份（写法看 scripts/opens.gd）；roads = 多出来的路口。编号和道理看 云/docs/砂岩星球/玩法_打通和时机.md 第三节",
                locks=[dict(no=no, a=cut[0], b=cut[1], requires=f) for f, (no, _, _, _, cut) in ROAD.items()],
                actions=[dict(at=at, flag=f, kind=word, other=other, reel=f"res://data/locks/{f}.json", **more.get(f, {})) for f, (_, word, at, other, _) in ROAD.items()] + [dict(at=ROAD[f][2], flag=f, of=f, **q) for f, qs in spots.items() for q in qs],
                roads=[dict(no=7, a="sand_tukeng/洞口台东", b="sand_qu_x3/岔渠口", requires="wet_wall")])
    s = json.dumps({k: v for k, v in book.items() if not isinstance(v, list)}, ensure_ascii=False, indent=1)[:-2]
    for k in ("locks", "actions", "roads"): s += f',\n "{k}": [\n  ' + ",\n  ".join(json.dumps(q, ensure_ascii=False) for q in book[k]) + "\n ]"
    p.write_text(s + "\n}\n")


if __name__ == "__main__": main(sys.argv[1:])
