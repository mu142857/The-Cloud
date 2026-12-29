#!/usr/bin/env python3
"""堵着的九处路：堵着的样子、按下去怎么动、打通以后留下什么。数和图都从这里出，scripts/opens.gd 照着放。
  python3 -B tools/locks_make.py          出 data/maps/sand_locks.json（堵哪几条路、站在哪按）、data/locks/<名字>.json（零件每一拍摆在哪）、art/newlook/locks/<名字>.png（零件）
  python3 -B tools/locks_make.py 名字…     只重出这几处（sand_locks.json 照样整份写）
零件全是现成的：瓦坯垛、茶桌、麻袋、窖里的土、坑边的支柱、凉沟会动的梯子和桥。两架梯子（绳梯、短井的下半截）原来画死在底图里，newlook_art.py 拷图时叫 lift() 把它们剪掉，换成这里画。
换了底图、凉沟的 件.json 重出过，就重跑一次。坐标都是镇坐标（data/maps/sand.json 里 at 的那套）。一拍 33 毫秒。
"""
import importlib, json, math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
NEW, OUT, BOOK = ROOT / "art/newlook/areas", ROOT / "art/newlook/locks", ROOT / "data/locks"
SRC = ROOT / "../art/sand_town/逆光/陶瓦镇"
ART = ROOT / "../tools/sand_town/沙漠房子"          # 头三处的画法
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
        ("sand_qu_s2", "cliff"): (1086, 1114, 387, [(387, 560, False)]), ("sand_qu_x2", "cliff"): (1086, 1114, -173, [(0, 6, True), (80, 156, False)])}
TOUCH = {*LIFT, *WELL}


def deep(a, x0, top, end=None, rows=0, k=None):
    """井壁上每一点该多亮。太阳斜着照进来一小截，断口是斜的；往下一层层暗，断口咬着砖缝，不是一刀齐。end = 底下通到有光的地方，最后一截慢慢亮回来"""
    H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W]; Y = Y + rows - top; tooth = np.array([0, 3, 1, 4, 2, 5, 1, 3])[((X + x0) // 3 + Y // 15 * 3) % 8]
    bare = k is None
    if bare:
        k = np.full((H, W), .27)
        for d, v in ((150, .32), (116, .39), (88, .48), (66, .6), (48, .78)): k[Y + tooth + X * .7 < d + 8] = v
        k[Y + tooth * .5 + X * .9 < 44] = 1
        if end is not None:
            for d, v in ((26, .36), (15, .46), (6, .58)): k[(end - (Y + top) + tooth < d + 4)] = np.maximum(k[(end - (Y + top) + tooth < d + 4)], v)
    out = a.copy(); m = np.clip((1 - k) * 1.05, 0, .82)[..., None]; out[..., :3] = np.round(a[..., :3] * k[..., None] ** np.array([.8, 1, 1.15]) * (1 - m) + np.array([104, 50, 36]) * (.42 + a[..., :3].sum(2, keepdims=True) / 1250) * m).clip(0, 255)
    if bare: brick(out, X, Y, tooth)
    return out


BRICK = np.array([(52, 28, 24), (70, 38, 30), (90, 51, 38), (114, 68, 49), (142, 90, 64), (176, 120, 83), (212, 160, 112)], float)


def brick(out, X, Y, tooth):
    """井口往下八十来格的井壁。原稿中间一道近白，梯子一挡像漏出了天：改成一圈圈砖，上头浅往下暗，太阳只照着左边那几块"""
    row = Y // 15; across = X + (row % 2) * 5; one = across // 10; odd = (row * 7 + one * 5) % 9
    v = 3.7 - Y / 62 - .9 * (np.abs(X - 13.5) > 9) - .7 * (np.abs(X - 13.5) > 12) + np.array([0, .35, -.3, .2, 0, -.4, .3, 0, -.15])[odd]      # 圆的：两边背着光
    sun = (X > 1) & (X < 12 - Y * .06 + tooth * .3) & (Y + tooth * .6 + X * 1.6 < 58) & (Y > 5); v = v + 2 * sun
    v = v - .9 * ((Y % 15 == 14) & (odd % 5 != 1)) - .7 * ((across % 10 == 0) & (Y % 15 > 1) & (odd % 3 > 0)) + .6 * ((Y % 15 == 0) & (odd % 4 < 2)) - 1.2 * (Y < 5)      # 缝只深一档，有的缝糊住了；井沿压下来一道影
    mix = np.round(np.clip((Y + tooth - 40) / 96, 0, 1) * 6)[..., None] / 6; z = Y >= 0      # 越往下，砖越融进底下那段原稿里
    out[z, :3] = np.round(BRICK[np.clip(np.round(v), 0, 6).astype(int)] * (1 - mix) + out[..., :3] * mix)[z]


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
    def __init__(s, flag, **more): s.flag, s.more, s.cells, s.key, s.frames, s.seen, s.cue, s.cues, s.side, s.spots, s.tie = flag, more, [], {}, [], {}, [], {}, {}, [], None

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
        x = y = h = 0; at = [None] * len(s.cells); W = max(256 if sum(c.width * c.height for c in s.cells) < 400000 else 1024, max(c.width for c in s.cells))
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
        book = dict(pic=f"res://planets/art/newlook/locks/{s.flag}.png", ms=MS, cells=at, cue=s.cue, **({"cues": s.cues} if s.cues else {}), **({"side": s.side} if s.side else {}), **({"tie": s.tie} if s.tie else {}), **seqs, layers=zs, frames=[[f.get(z, []) for z in zs] for f in s.frames])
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


def thread(r): return r.cell(np.array([[(206, 170, 112, 255), (0, 0, 0, 0)], [(206, 170, 112, 255), (0, 0, 0, 0)], [(134, 98, 60, 255), (0, 0, 0, 0)], [(0, 0, 0, 0), (206, 170, 112, 255)], [(0, 0, 0, 0), (206, 170, 112, 255)], [(0, 0, 0, 0), (134, 98, 60, 255)]], np.uint8))


def gou_things():
    d = {t["name"]: t for t in json.loads((ROOT / "art/newlook/lianggou/踩上去会动/件.json").read_text())["things"]}
    T = pic(ROOT / "art/newlook/lianggou/踩上去会动/图.png"); return d, lambda c: T.crop((c[0], c[1], c[0] + c[2], c[1] + c[3]))


def gully_ladder():
    """15 沟底梯：竹管往桶里接水，满桶把梯脚一直提到上头。竹管拨开，桶漏轻了，梯子自己坠下来，空桶蹿到滑轮底下。
    抻直的那截从头到尾用 hang.gd 那架绳梯的零件（落到底交还给它接着晃，看不出换过），折着的一摞照 sand-buildings 的画法"""
    r = Reel("gully_ladder", hang="梯2000_2010"); W_ = art("堵路_沟梯"); ink = Ink(r, W_); d, cut = gou_things(); g = d["梯2000_2010"]; X0, Y0, X1, Y1 = W_.框; TOP, MID = g["y0"] + GOU[1], W_.梯x
    side, rungs = cut(g["side"]), g["rungs"]; YS = [q["y"] + GOU[1] for q in rungs]; N = len(YS); sx, sy = g["side_at"][0] + GOU[0], g["side_at"][1] + GOU[1]; END, LEN = YS[-1], g["y1"] - g["y0"]
    phase = [0.0]                                     # 水流到哪了，0～1 一圈 0.8 秒：明暗一段段往下走
    def fall(p, pts, thick=2, v=3.4, seed=1): a, b = W_.乱(seed, 32).uniform(0, 6, 2); p.线(W_.软(pts), "沟水", lambda i: v + .9 * math.sin(i / 7 + a - math.tau * 4 * phase[0]) + .5 * math.sin(i / 2.9 + b - math.tau * 8 * phase[0]), thick)
    W_.水柱 = fall
    def bands(p, z="gou", tall=40):
        """切成一条条 40 格高的：好几拍里没动的那几条只存一份"""
        im, out = p.图(), []
        for y in range(0, p.h, tall):
            c = im.crop((0, y, p.w, min(y + tall, p.h)))
            if b := c.getbbox(): out.append((z, r.cell(c.crop(b)), p.x0 + b[0], p.y0 + y + b[1]))
        return out
    slack = W_.乱(15, 35).uniform(-1, 1, (N, 4))
    def rows(foot):
        """每一档在哪：上头 n 档抻直，剩下的一档压一档"""
        n = next((k for k in range(N, 1, -1) if YS[k - 1] + (N - k) * 3.05 <= foot + .01), 1); Y = YS[:n] + [YS[n - 1] + 3.05 * (i + 1) + .9 * math.sin((n + i) * 2.1) for i in range(N - n)]
        k = foot - Y[-1] if n < N else 0; Y = Y[:n] + [v + k for v in Y[n:]]; return n, Y, [MID + (0 if i < n else 1.5 * slack[i, 0] + 2.4 * math.sin(i * .9)) for i in range(N)]
    def ladder(foot, sway=0.0):
        n, Y, X = rows(foot); p = W_.纸(X0, Y0, X1, Y1 + 12); off = lambda y: rnd(sway * min(max((y - TOP) / LEN, 0), 1.05)); cut_y = sy + side.height if n == N else int(Y[n - 1]) + 1; im = Image.new("RGBA", (p.w, p.h))
        for i in range(cut_y - sy): q = side.crop((0, i, side.width, i + 1)); im.paste(q, (sx + off(sy + i) - X0, sy + i - Y0), q)
        for i in range(n): c = cut(rungs[i]["cell"]); im.alpha_composite(c, (rungs[i]["at"][0] + GOU[0] + off(YS[i]) - X0, rungs[i]["at"][1] + GOU[1] - Y0))
        p.a[:] = np.array(im); px, py = MID, Y[n - 1] + 1
        for i in range(n, N):
            for s in (-6.1, 6.1): b = (3.6 + 3.8 * abs(slack[i, 1 + (s > 0)])) * (1 if (i // 2 + (s > 0)) % 2 else .3); c = math.copysign(1, s); W_.沟线(p, [(px + s, py), (px + s + c * b, (py + Y[i]) / 2 + 1.2), (X[i] + s, Y[i])], 2, 2.7 + (s < 0) * 1.1, 0., "沟木")
            px, py = X[i], Y[i]
        for i in range(N - 1, n - 1, -1): W_.横档(p, X[i], Y[i], 4 * slack[i, 3] + 5 * math.sin(i * 1.3), i + 40)
        if n < N - 1:
            for s in (-3., 4.): W_.沟线(p, [(X[-1] + s, Y[-1] + 2), (X[-1] + s * 1.5, Y[-1] + 5.5)], 1, 3.)
        return bands(p), (X[-3] - 8.5 + sway, Y[-3] + W_.地 - 13 - YS[-3])
    def rig(low, water, hook, lean, wag, slackness=0.0, rope=True):
        """轮子两边的绳和桶。rope = False：右边那根不画（归 opens.gd，跟着梯子晃）"""
        a, b = W_.纸(*W_.框), W_.纸(*W_.框); at = W_.吊(a, low, water, hook, lean, wag, slackness); x = W_.轮心[0] + W_.R - .4; W_.沟线(b, [(x, W_.轮心[1]), ((x + hook[0]) / 2 + slackness * 4, (W_.轮心[1] + hook[1]) / 2), hook], 2); b.贴(lambda u, h: [(np.hypot(u, h) < 2.4, "沟绳", 2.9 + (h > .5) * 1.3 - (h < -.8) * 1.4)], *hook)
        if not rope: a.a[(b.a[..., 3] > 0) & (a.Y > W_.轮心[1] + 1)] = 0; b.a[b.Y <= W_.轮心[1] + 1] = 0
        return bands(a), at, b
    keep = {}
    def pipe(deg): k = rnd(deg); return keep.setdefault(("管", k), ink.at("gou", lambda p: W_.管子(p, k)))
    def frame_(turn_): k = rnd(turn_ / 5) * 5; return keep.setdefault(("架", k), ink.at("gou", lambda p: W_.架(p, k)))
    def pool(big, v): k = (rnd(big), rnd(v * 5) / 5); return keep.setdefault(("洼", k), ink.at("top", lambda p: W_.水洼(p, 7389 - (k[0] > 17), *k)))
    def wet(f, z="gou"): p = W_.纸(*W_.框); f(p); return bands(p, z)
    def wall(p, deg, a, tail=0.0):                    # 贴着石壁往下爬的那股：a 秒前刚改道，只爬到 180 a 那么远
        q = W_.纸(*W_.框); x, y = W_.竹嘴(deg); W_.壁水(q, x - 1, y + 1); q.a[q.Y > y + 190 * a] = 0; p.盖(q)
    def stream(p, deg, by, cut_=-9999.0):                 # 从竹管嘴到桶里的那股；cut_ = 断了以后上头那截掉到哪了
        q = W_.纸(*W_.框); x, y = W_.竹嘴(W_.角0); fall(q, [(x - 1, y + 1), (x + .6, y + 9), (x + 1, y + 60), (x + .8, by - 25)], 2, 3.8, 2); q.a[q.Y < cut_] = 0; p.盖(q)
    HY0 = rows(W_.折脚)[1][-3] + W_.地 - 13 - YS[-3]; HY1 = W_.地 - 13.0; bucket = lambda hy: W_.桶低 + (-1372 - W_.桶低) * (hy - HY0) / (HY1 - HY0)
    # 堵着：水一直流，桶一直漏，底下一摊水溅着；满桶慢慢地转来转去
    shut, L0 = [], ladder(W_.折脚); q_ = [rig(W_.桶低, 1., L0[1], .9 * math.sin(math.tau * k / 16), 1.1 * math.sin(math.tau * k / 16)) for k in range(16)]
    for k in range(96):
        phase[0] = k % 24 / 24; h, (bx, by), _ = q_[k // 6]; k3 = k // 3
        def w(p): stream(p, 0, by); W_.水花(p, 7404.4, by - 24.6, 3 + k3 % 8, .75); end = W_.漏(p, bx, by, 1.); W_.水花(p, end, W_.地 - .4, 14 + k3 % 8, .6)
        shut.append(r.frame([pool(15, 2.4), pipe(W_.角0)] + L0[0] + [frame_(0)] + h + wet(w)))
    r.cues["shut"] = [[8, "crumbs"], [56, "crumbs"]]; no = []
    for k in span(1.0):                                # 从底下够不着：桶让人碰得晃两下
        t = k * DT; phase[0] = k % 24 / 24; s = math.exp(-2.6 * t) * math.sin(math.tau * 1.4 * t); h, (bx, by), _ = rig(W_.桶低, 1., L0[1], 9 * s, 5 * s)
        def w(p): stream(p, 0, by); W_.水花(p, 7404.4, by - 24.6, 3 + k // 3 % 8, 1.); end = W_.漏(p, bx, by, 1.); W_.水花(p, end, W_.地 - .4, 14 + k // 3 % 8, .6)
        no.append(r.frame([pool(15, 2.4), pipe(W_.角0)] + L0[0] + [frame_(0)] + h + wet(w)))
    moss, drops = Bits(r, "top", [(38, 76, 40), (70, 106, 50), (112, 94, 60)], 15), Bits(r, "gou", [(150, 186, 146), (200, 222, 182)], 16); dust = Dust(r, "top", [(128, 134, 88), (96, 104, 66)], 15)
    SHUT_, LOOSE, HIT, STOP = .14, 1.0, 1.92, 3.52            # 水改道、桶开始往上走、梯子到底、全停
    moss.drop(HIT, MID, W_.地 - 6, 26, W_.地 + 3, 15); dust.puff(HIT, MID, W_.地 + 3, 16, 20, 0, 16); dust.puff(HIT + .04, MID - 14, W_.地 + 3, 8, 8, -60, 8); dust.puff(HIT + .04, MID + 14, W_.地 + 3, 8, 8, 60, 8); moss.drop(LOOSE, MID, -1400, 8, W_.地, 10)
    for t0, n, y, up in ((HIT - .06, 20, -1398, 1), (HIT + .3, 9, -1392, .6), (HIT + .02, 10, -1370, 0)):                 # 桶蹿到头一顿：剩的水从桶沿甩出去，底下漏眼也喷几滴
        for _ in range(n): u = drops.rng.uniform; a = u(-1.2, .5); drops.q.append((t0 + u(0, .22), 7408 + 9 * a + u(-2, 2), y + u(-3, 3), 34 * a + u(-8, 8), -u(20, 85) * up, W_.地 + u(-1, 1), drops.rng.randrange(6)))
    go, foot0 = [], W_.折脚
    for k in range(rnd(STOP / DT)):
        t = k * DT; phase[0] = ((t - STOP) / .8) % 1; s = t - HIT; a = t - SHUT_
        deg = float(np.interp(t, [.06, .1, SHUT_, .3, .4, .5], [W_.角0, W_.角0 + 2, W_.角0 - 3, W_.角1 - 5, W_.角1 + 2, W_.角1])); water = float(np.interp(t, [.7, 1.2, 1.9, 2.3], [.95, .6, .2, .05]))
        if s < 0: u = max(t - LOOSE, 0) / (HIT - LOOSE); foot = foot0 + (END - foot0) * (.05 * ease(min(u / .3, 1)) + .95 * max((u - .25) / .75, 0) ** 1.9); foot = min(foot, END); sway = 0; lean, wag = 1.6 * math.sin(t * 9) * min(max(t - .3, 0), 1) * (1 + 3 * u), .8 * math.sin(t * 7) * min(t, 1) * (t < HIT)
        else:
            foot = END - (13 * math.sin(math.pi * s / .26) if s < .26 else 4 * math.sin(math.pi * (s - .26) / .16) if s < .42 else 0); e = math.exp(-2.9 * s); sway = 0 if s > 1.35 else 3.4 * e * math.sin(math.tau * 1.25 * s); lean = -2 - 15 * e * math.cos(math.tau * 1.15 * s) if s < 1.5 else -2; wag = 0 if s > 1.35 else -2.4 * e * math.sin(math.tau * 1.15 * s)
        lad, hook = ladder(foot, sway); low = bucket(hook[1]) - (5 * math.exp(-5 * s) * abs(math.cos(math.tau * 1.6 * s)) if s >= 0 and s < 1.2 else 0); 
        if s > 1.35: hook = (7431.5, HY1); low = -1372
        h, (bx, by), _ = rig(low, water, hook, lean, wag, 1.0 * math.exp(-4 * s) if 0 <= s < 1.2 else 0); turn_ = 45 - 1.0 * (HY1 - hook[1]) if s < 1.35 else 45
        def w(p):
            cut_ = -1462 + 340 * a * a if a > 0 else -9999
            if cut_ < by - 27: stream(p, 0, by, cut_)
            if t < .95: W_.水花(p, 7404.4, by - 24.6, 3 + k // 3 % 8, .75)
            if a > .1: wall(p, deg, a - .1)
            if t < HIT:
                f = float(np.interp(t, [.7, 1.2, 1.9], [1., .7, .3])); end = W_.漏(p, bx, by, f)
                if by > W_.地 - 40: W_.水花(p, end, W_.地 - .4, 14 + k // 3 % 8, .7)
            elif s < .8: W_.漏(p, bx, by, .1)
        big = float(np.interp(t, [.2, 1.2, 1.9, 3.2], [15, 21, 22, 18])); go.append(r.frame([pool(big, float(np.interp(t, [.2, 1.2, 2.4, 3.2], [2.4, 2.8, 2.8, 2.2]))), pipe(deg)] + lad + [frame_(turn_)] + h + wet(w) + drops.at(t) + moss.at(t) + dust.at(t)))
    # 打通以后：水还顺着石壁流，桶空着吊在上头。梯子和右边那根绳不画在这儿（绳写在 tie 里，跟着梯子晃）
    h, _, rope = rig(-1372, .05, (7431.5, HY1), -2, 0, 0, False); im, x, y = rope.裁(); r.tie = dict(thing="梯2000_2010", layer="gou", cell=r.cell(im), at=[x, y], hook=HY1 - GOU[1], top=W_.轮心[1])
    open_ = []; phase[0] = 0
    for k in range(24): phase[0] = k / 24; open_.append(r.frame([pool(18, 2.2), pipe(W_.角1), frame_(45)] + h + wet(lambda p: wall(p, W_.角1, 9))))
    phase[0] = 0; go.append(r.frame([pool(18, 2.2), pipe(W_.角1)] + ladder(END)[0] + [frame_(45)] + h + [("gou", r.tie["cell"], x, y)] + wet(lambda p: wall(p, W_.角1, 9))))
    r.cue += [[3, "wood_knock"], [rnd(LOOSE / DT), "wire_scrape"], [rnd(HIT / DT), "wood_knock"], [rnd(HIT / DT) + 1, "tools_clink"], [rnd(HIT / DT) + 8, "pat"]]
    r.more["look"] = [7430, -1320]; return r, dict(shut=shut, go=go, open=open_, no=no)


def short_well():
    """5 短井：下半架梯子让人拿绳子连脚提上去，歪在井筒里。绳一松，它顺着上半架溜下来，铁脚落回地上磨出来的两个窝"""
    r = Reel("short_well"); W_ = art("堵路_短井"); ink = Ink(r, W_); X, G, HI = W_.X, W_.地, W_.提; peg = [(W_.桩[0] + 1, W_.桩[1] - 4), (W_.桩[0] + 3, W_.桩[1] + 1)]
    ground = ink.at("main", lambda p: (W_.窝(p), W_.桩子(p)))
    def look(up, lean, dx, lit, bow=0.0, cord=None):
        """cord = None：绳还绷着，钩住最底下那根横档"""
        def f(p): W_.梯(p, G - up + .6 * (1 - min(up / HI, 1)), lean, bow, dx, lit); W_.绷绳(p, G - up, dx, lean) if cord is None else W_.松绳(p, peg + cord)
        return [ink.at("lower", f), ground]
    def even(q, n=4):
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(q, float), axis=0).T))]); u = np.linspace(0, d[-1], n); return np.stack([np.interp(u, d, [v[k] for v in q]) for k in (0, 1)], 1)
    taut = [(peg[1][0] + 1, peg[1][1] + 30), (X + 1.8, G - HI - 16)]; END = [(1527.6, -1290.), (1527., -1240.)]
    CORD = [even([peg[1]] + q)[1:] for q in (taut, [(1530, -1290), (1525.5, -1262), (1531, -1236), (1524, -1222)], [(1527, -1292), (1531, -1262), (1527, -1238)], [(1529, -1290), (1526, -1256), (1523, -1236)], [(1528, -1290), (1528, -1238)], END)]
    def cord(u): k = min(int(u), 4); return [tuple(v) for v in CORD[k] + (CORD[k + 1] - CORD[k]) * (u - k)]
    def slide(up): return [float(np.interp(up, [0, 6, 24, 38, HI], v)) for v in ((0, .6, 2.5, -4, 8.5), (0, .3, 1, -1, 7), (0, .1, .8, 1.2, 1.4))]      # 溜到多高的时候歪几度、偏几格、底下几档多亮
    bits, smoke = Bits(r, "main", [(150, 92, 74), (112, 62, 52), (126, 94, 71)], 5), Smoke(ink, "main", -1.4)
    keep = {}
    def hang(k): return keep.setdefault(k, look(HI, 8.5 + .7 * math.sin(math.tau * k / 12), 7 + .5 * math.sin(math.tau * k / 12), 1.4))
    shut = []; bits.drop(1.6, X + 4, -1180, 3, G, 5); bits.drop(3.3, X + 2, -1172, 1, G, 4)
    for k in span(4.8): shut.append(r.frame(hang(int(k * DT / 4.8 * 12)) + bits.at(k * DT)))      # 吊着的，一直慢慢地晃
    r.cues["shut"] = [[60, "wire_scrape"]]; bits.q.clear(); no = []; bits.drop(.05, X + 4, -1178, 7, G, 8)
    for k in span(1.2): t = k * DT; s = math.exp(-2.6 * t) * math.sin(math.tau * 1.6 * t); no.append(r.frame(look(HI + 1.5 * abs(s), 8.5 + 6 * s, 7 + 3 * s, 1.4) + bits.at(t)))      # 从底下够不着：蹦起来碰了一下铁脚
    bits.q.clear(); LET, g = .14, 400.0; HIT = LET + math.sqrt(2 * HI / g)
    def land(t):
        """落进窝里以后：弹一下，杆子弯过来弯过去"""
        s = t - HIT; e = math.exp(-5.5 * s); up = 3.6 * math.sin(math.pi * s / .17) if s < .17 else 1.2 * math.sin(math.pi * (s - .17) / .1) if s < .27 else 0; return max(up, 0), -1.4 * e * math.sin(math.tau * 2.4 * s), 4.4 * e * math.cos(math.tau * 3.2 * s)
    def drop():
        bits.drop(LET + .02, X, -1222, 7, G, 9); bits.drop(LET + .2, X, -1160, 9, G, 9); bits.drop(HIT, X, G - 9, 8, G, 11)
        for z, sd in ((-W_.半, 3), (W_.半, 6)): smoke.puff(HIT, X + z, G, sd, 20)
        shove(smoke, HIT + .03, X, G, 31, 38, False)
    def fall(seq, last):
        k = 0
        while k * DT < last:
            t = k * DT; u = float(np.interp(t, [0, .06, .2, .36, HIT, HIT + .2, HIT + .75], [0, 0, 1, 2, 3, 4, 5]))
            if t < LET: up, (lean, dx, lit), bow = HI + (1 if k % 2 else 0), slide(HI), 0
            elif t < HIT: up = HI - g / 2 * (t - LET) ** 2; (lean, dx, lit), bow = slide(up), 0
            else: up, lean, bow = land(t); dx = lit = 0
            if t > HIT + .7: up = lean = bow = 0
            seq.append(r.frame(look(up, lean, dx, lit, bow, None if t < .06 else END if u >= 5 else cord(u)) + smoke.at(t) + bits.at(t))); k += 1
        return k
    drop(); go = []; fall(go, HIT + 1.2); go.append(r.frame([ink.at("lower", lambda p: p.盖(W_.通了()[0])), ground])); h = rnd(HIT / DT); r.cue += [[1, "small_click"], [5, "wire_scrape"], [h, "wood_knock"], [h + 1, "tools_clink"], [h + 5, "wood_knock"]]
    # 没赶上吼声就放：哗啦落到底，小耳朵一叫，底下的人一惊，拽着绳子又把它提回去钩上
    bits.q.clear(); smoke.q.clear(); drop(); early = []; back = fall(early, HIT + .62)
    for k in span(1.0):
        t = back * DT + k * DT; a = k * DT; f = min(a / .42, 1); s = max(a - .42, 0); wag = math.exp(-5 * s) * math.sin(math.tau * 2.2 * s) if s else 0; up = HI * ease(f) + 5 * wag; lean, dx, lit = slide(min(up, HI))
        early.append(r.frame(look(up, lean + 5 * wag, dx + 1.5 * wag, lit, 0, None if f >= 1 else cord(5 * (1 - f))) + smoke.at(t) + bits.at(t)))
    early.append(shut[0]); r.cues["early"] = [[1, "small_click"], [h, "tools_clink"], [h + 1, "wood_knock"], [h + 6, "nav_alert"], [back, "wire_scrape"], [back + 13, "wood_knock"]]
    r.more = dict(look=[1540, -1200], wait="roar", early="early", unlock="短井下半截", startle=[["sand_dredger", x, HIT, [[24, 6], [25, 3], [24, 8], [0, 3]]] for x in ("dredge", "idle")])      # 淘叔在旁边挖泥，听见响抬头看一眼。放完这架归 hang.gd 画
    return r, dict(shut=shut, go=go, open=[r.frame([ink.at("lower", lambda p: W_.松绳(p, peg + END)), ground])], no=no, early=early)


# ---------------------------------------------------------------- 正式图：sand-buildings 的画法（云/tools/sand_town/沙漠房子/堵路_阶、堵路_梯、堵路_土）。每一拍都照要的角度、位置重画，不转图。只读它，不改
def art(name):
    if str(ART) not in sys.path: sys.path.append(str(ART))
    return importlib.import_module(name)


class Ink:
    """在它的纸上画，画完变成零件。at：直接画在镇坐标上；piece：画一个单件，以后随便摆（同一个 key 只画一次）"""
    def __init__(s, reel, T): s.r, s.T, s.kept = reel, T, {}
    def at(s, z, f, frame=None):
        p = s.T.纸(*(frame or s.T.框)); f(p); im, x, y = p.裁(); return (z, s.r.cell(im), x, y)
    def piece(s, key, make, deg=0.0, light=0.0, step=5):
        d = int(round(deg / step)) * step; k = (key, d, light)
        if k not in s.kept: p = s.T.纸(-62, -62, 62, 62); p.贴(make(), 0, 0, d, light); im, x, y = p.裁(); s.kept[k] = (s.r.cell(im), x, y)
        return s.kept[k]
    def set(s, z, q, x, y): return (z, q[0], rnd(x) + q[1], rnd(y) + q[2])


class Smoke:
    """一团团翻起来的灰，它画的那四拍：冲出来、翻开、散、剩几缕"""
    def __init__(s, ink, z, tone=0.0): s.ink, s.z, s.q, s.tone = ink, z, [], tone      # tone：背阴的地方压暗几档
    def puff(s, t, x, y, seed, wide=26, lit=False, slow=.13): s.q.append((t, x, y, seed, wide, lit, slow))
    def at(s, t):
        out = []
        for t0, x, y, seed, wide, lit, slow in s.q:
            k = math.floor((t - t0) / slow)
            if 0 <= k < 4: out.append(s.ink.set(s.z, s.ink.piece(("灰", k, seed, wide, lit), lambda: s.ink.T.灰(k, seed, wide, lit), light=s.tone), x, y))
        return out


def shove(smoke, t, x, floor, seed, reach=60, lit=True, sides=(-1, 1)):
    """东西落地，贴着地的浮尘往两边推开：一团接一团往外跑，越跑越慢、越小"""
    for side in sides:
        for k in range(4): smoke.puff(t + .055 * k, x + side * (10 + reach * (1 - math.exp(-.62 * k))), floor, seed + 3 * k + (side > 0), 24 - 4 * k, lit, .1 + .015 * k)


def differ(a, b):
    """a 比 b 多画的、改了的那些像素"""
    a, b = (np.array(p.图()) for p in (a, b)); a[(a == b).all(2)] = 0; return a


def ways(keys, t):
    """[(第几秒, 几个数…)]，中间匀着走"""
    return [float(np.interp(t, [k[0] for k in keys], [k[i] for k in keys])) for i in range(1, len(keys[0]))]


# ---------------------------------------------------------------- 1 大台阶上的坯
def goods_stairs():
    J = art("堵路_阶"); r = Reel("goods_stairs"); ink = Ink(r, J); z = "upper"; rng = random.Random(1); on = J.在; ground = J.地; piles = J.堆
    def paper(*fs):
        p = J.纸(*J.框)
        for f in fs: f(p)
        return p
    board0 = paper(J.滑板); base = [ink.at(z, J.滑板)]
    def patch(a, x0=None, x1=None):
        q = a.copy()
        if x0 is not None: q[:, :max(x0 - J.框[0], 0)] = 0; q[:, max(x1 - J.框[0], 0):] = 0
        im = Image.fromarray(q); b = im.getbbox(); return b and (z, r.cell(im.crop(b)), J.框[0] + b[0], J.框[1] + b[1])
    shade = patch(differ(paper(J.滑板, J.影), board0)); rubbed = differ(paper(lambda p: J.滑板(p, True)), board0)
    dirt = [(x + 6, q) for x in range(440, 700, 12) if (q := patch(rubbed, x, x + 12))]                    # 擦痕：最后一垛滑过去了，那一截才露出来
    # 卡在滑板上的碎块和两片瓦，从左到右：[最后一垛过了哪儿才看得见, 零件]
    stuck = [(s, ink.at(z, lambda p, s=s, n=n: J.贴板(p, int(s) + 200, s, n))) for s, n in ((-118, 2), (-70, 2), (-8, 3), (34, 2))]
    stuck += [(-101, ink.at(z, lambda p: J.散片(p, [(5, *on(-101, -.4), J.角, False)]))), (-53, ink.at(z, lambda p: J.散片(p, [(6, *on(-53, -.4), J.角, True)])))]
    straw = ink.at(z, lambda p: J.草(p, 3)); clamp = ink.at(z, J.卡)
    def pile(i, s, h, da=0.0, up=0.0, layer=z):
        k, _, _, light, sd = piles[i]; x, y = on(s, h); return ink.set(layer, ink.piece((k, sd), lambda: J.类[k](sd), J.角 + J.斜[i] + da, light - .35), x, y - up)
    plank = lambda x, y, deg, layer=z: ink.set(layer, ink.piece("挡板", lambda: J.木杆(37, 7, 11, v=3.3), deg), x, y)
    def held(ds=0.0): return [plank(*on(-3.2 + ds, 0), J.角), ink.set(z, ink.piece("楔", lambda: J.楔件, J.角, step=1), *on(-6.4 + ds, 0))]
    tight = {k: ink.at("top", lambda p, k=k: (J.桩子(p), J.拉绳(p, k))) for k in range(1, 9)}
    still = lambda da=lambda i: 0.0, ds=lambda i: 0.0: [pile(i, q[1] + ds(i), q[2], da(i)) for i, q in enumerate(piles)]
    shut = [r.frame(base + [shade, clamp] + still() + held() + [straw, tight[5]])]
    bits = Bits(r, z, [(168, 119, 93), (127, 84, 66)], 1); smoke, floor = Smoke(ink, z), Smoke(ink, "top")
    no = []; bits.drop(.05, 604, 244, 7, 300, 12)
    for k in span(1.0):
        t = k * DT; a = math.exp(-2.6 * t) * (t > .03); no.append(r.frame(base + [shade, clamp] + still(lambda i: 5 * a * math.sin(math.tau * 1.7 * t + i)) + held() + [straw, tight[rnd(5 + 3 * a * math.sin(math.tau * 3 * t))]] + bits.at(t)))
    # 从上头搬一块：最上头那摞矮的提起来，底下的跟着往下一挪，楔子吱一声、绳子绷直，那摞又滑回去。看得出是谁顶着
    bits.q.clear(); lift_ = []; bits.drop(.62, *on(-14, 0), 6, 300, 6); bits.drop(1.32, *on(60, 4), 8, 250, 10)
    for k in span(1.9):
        t = k * DT; h = 22 * ease(t / .4) if t < 1.05 else 22 * max(1 - ((t - 1.05) / .24) ** 2, 0); push = 3.0 * ease((t - .4) / .2) * (1 - ease((t - 1.25) / .35)); jolt = .7 * math.sin(t * 60) * (.45 < t < .8)
        it = [pile(i, q[1] - (0 if i == 4 else push), q[2], 0 if i != 4 else -6 * h / 22, h if i == 4 else 0, "main" if i == 4 and h > 0 else z) for i, q in enumerate(piles)]
        lift_.append(r.frame(base + [shade, clamp] + it + held(jolt - push * .4) + [straw, tight[rnd(5 - push * 1.3)]] + bits.at(t)))
    r.cues["lift"] = [[3, "pat"], [14, "wood_knock"], [38, "pat"]]; bits.q.clear()
    # 拉绳：楔子蹦出去，挡板往前一栽，整堆活了，一垛接一垛滑到底。四垛摔在墙根还成形，三垛立着的、矮的散了
    order = sorted(range(len(piles)), key=lambda i: piles[i][1]); S = {i: dict(s=float(piles[i][1]), h=float(piles[i][2]), v=15.0, t0=.24 + n * .075, a=0.0, on=0) for n, i in enumerate(order)}
    home = {0: ("瓦", 5, 407, 0, 14, -1.4), 3: ("瓦", 2, 388, -3, 19, -.5), 5: ("小", 6, 411, 10, -58, -.1), 2: ("砖", 1, 422, -1, -13, -.3)}
    lie = lambda k, sd, x, h, a, light: ink.at("top", lambda p: J.落(p, k, sd, x, h, a, light)); heap = {i: lie(*q) for i, q in home.items()}
    shards = [(1, 436, 400, -6, False), (3, 371, 400.5, -12, True), (4, 398, 376, -24, False), (11, 372, 392, 52, False), (14, 379, 401, 8, False), (9, 541, 401, -8, True)]; source = [1, 6, 4, 1, 6, None]
    flat = [ink.at("top", lambda p, q=q: J.散片(p, [q])) for q in shards]
    crumbs = [ink.at("top", lambda p: J.碎(p, 8, 368, 444, 10)), ink.at("top", lambda p: J.碎(p, 12, 531, 553, 3))]
    def hay(p):
        q = J.乱(4)
        for _ in range(7): x = q.uniform(376, 440); p.线([(x, ground - 1), (x + q.uniform(-5, 5), ground - q.uniform(2, 5))], "绳", 4.4)
    hay = ink.at("top", hay); lean = ink.at("top", lambda p: p.贴(J.木杆(37, 7, 11, v=3.3), 440, ground + .5, 52))
    END = -236; B = dict(s=-3.2, v=0.0, t=None); go, t, broke = [], 0.0, {}; split = .46; last = None
    hits = []                                            # 一垛垛是第几秒摔到地上的
    fly = dict(t0=.12, dur=.34)                          # 楔子：顺着绳子飞上来，在桩子底下晃几下停住
    hang = lambda x, y, deg, mid: ink.at("top", lambda p: (J.桩子(p), J.吊(p, x, y, deg, [mid])))
    def wedge(t):
        a = t - fly["t0"]
        if a < 0: return tight[rnd(5 - 4 * ease(t / .1))]
        f = a / fly["dur"]; X, Y = on(-9, 14)
        if f < 1: g = ease(f); return hang(X + (698 - X) * g, Y + (212 - Y) * g - 20 * math.sin(math.pi * f), 75 + (-38 - 75) * g, (X + (692 - X) * min(g + .35, 1), Y + (190 - Y) * min(g + .35, 1) + 10 * math.sin(math.pi * f)))
        b = a - fly["dur"]; w = math.exp(-1.7 * b) * math.cos(math.tau * 1.15 * b); return hang(rnd(686 + 12 * w), rnd(232 - 20 * math.exp(-5 * b) - abs(w) * 2), rnd((-70 + 32 * w) / 4) * 4, (rnd(684.5 + 5 * w), 190))
    while t < 5:
        slide, land, on_top = [], [], []
        # 挡板
        if t < .12: slide_b = [plank(*on(-3.2, 0), J.角)]
        elif B["t"] is None:
            tip = ease((t - .12) / .24); B["v"] = min(B["v"] + (430 if t > .3 else 60) * DT, 330); B["s"] -= B["v"] * DT; slide_b = [plank(*on(B["s"], 1 + 2 * tip), J.角 + 64 * tip)]
            if B["s"] < END: B["t"] = t
        else: slide_b = []
        if B["t"] is not None:
            f = min((t - B["t"]) / .16, 1); up = ease((t - (last or 9)) / .2); X, Y = on(END, 2)
            if up >= 1: on_top.append(lean)
            else: on_top.append(plank(X + (446 - X) * f - 6 * up, Y + (ground - 3 - Y) * f + 3.5 * up, 107 - 17 * f - 38 * up, "top"))
        for i, q in enumerate(piles):
            u = S[i]
            if u["on"] == 0:
                if t < u["t0"]:
                    a = ease((t - .12) / .12); slide.append(pile(i, u["s"] - 2 * a, u["h"], 4 * a * math.sin(t * 40 + i))); continue
                u["v"] = min(u["v"] + 440 * DT, 312 - 6 * order.index(i)); u["s"] -= u["v"] * DT; u["h"] = max(u["h"] - (30 + 160 * (t - u["t0"])) * DT * 1.6, 0); u["a"] = 8 * math.sin(u["s"] / 13 + i) * min((t - u["t0"]) / .3, 1)
                slide.append(pile(i, u["s"], u["h"] + 1.6 * abs(math.sin(u["s"] / 7 + i)), u["a"]))
                if int(t / DT) % 5 == order.index(i) % 5: smoke.puff(t, *on(u["s"] + 6, -1), 6 + i % 3, 24)
                if u["s"] < END: u["on"], u["t"], u["from"] = 1, t, on(u["s"], u["h"])
            if u["on"] == 1:                            # 飞出滑板，摔到墙根
                f = min((t - u["t"]) / .24, 1); x0, y0 = u["from"]; k, _, _, light, sd = q; deg = J.角 + J.斜[i] + u["a"]
                if i in home: _, _, x1, h1, a1, _ = home[i]
                else: x1, h1, a1 = {1: (424, 4, 80), 6: (392, 12, 86), 4: (398, 20, 60)}[i]
                y1 = ground - h1 - 12.5 * math.sin(math.radians(min(abs(a1), 90)))
                if f < 1: (land if f > .5 else slide).append(ink.set("top" if f > .5 else z, ink.piece((k, sd), lambda: J.类[k](sd), deg + (a1 - deg) * f, light - .35), x0 + (x1 - x0) * f, y0 + (y1 - y0) * f * (.4 + .6 * f) - 7 * math.sin(math.pi * f)))
                else:
                    u["on"] = 2; u["t"] = t; hits.append(t); len(hits) in (1, 4, 7) and shove(floor, t, 404, ground, 20 + len(hits), 44 + 5 * len(hits)); r.cue.append([len(go), "wood_knock" if i in (1, 2, 3) else "pat"]); n = order.index(i); last = last or t + .1
                    floor.puff(t, x1, ground + n % 2, 6 + n % 3, 34, True) if n % 2 == 0 else floor.puff(t, x1 + 12, ground, 4, 26); bits.drop(t, x1, ground - 16, 5, ground, 14)
                    if i not in home: broke[i] = (t, x1, y1 - 8)
            if u["on"] == 2 and i in home: land.append((heap[i][0], heap[i][1], heap[i][2], heap[i][3] + (1 if t - u["t"] < .07 else 0)))
        tail = max([S[i]["s"] for i in S if S[i]["on"] == 0], default=-999)
        ends = []
        for j, q in enumerate(shards):                     # 散开的瓦片：从摔碎的那垛里蹦出来，落在该落的地方
            if source[j] is None: t0, x0, y0 = (S[4]["t0"] + .62, *on(-112, 6)); d = .5
            elif source[j] in broke: t0, x0, y0 = broke[source[j]]; d = .3 + .03 * j
            else: continue
            f = (t - t0) / d
            if f < 0: continue
            if f >= 1: ends.append(flat[j]); continue
            ends.append(ink.set("top", ink.piece(("片", q[0], q[4]), lambda: J.一片(q[0], q[4]), q[3] + (1 - f) * (200 if j % 2 else -160), step=20), x0 + (q[1] - x0) * f, y0 + (q[2] - y0) * f * f - 26 * math.sin(math.pi * f) * (source[j] is not None)))
        if broke: ends += crumbs[:1] if len(broke) > 1 else []
        if t > S[4]["t0"] + 1.12: ends.append(crumbs[1])
        if len(broke) == 3: ends.append(hay)
        first = [q for x, q in dirt if x > on(tail + 8, 0)[0]] + [q for s, q in stuck if s > tail + 12]
        wood = [clamp] if t < .2 else [ink.set(z, ink.piece("卡", lambda: J.木杆(6, 6, 13, v=3.2), 43 + 900 * (t - .2), step=20), on(-25, 0)[0] - 130 * (t - .2), on(-25, 0)[1] - 70 * (t - .2) + 420 * (t - .2) ** 2)] if t < .75 else []
        it = base + ([shade] if tail > 20 else []) + first + wood + slide[:] + slide_b + ([straw] if t < .2 else []) + smoke.at(t) + bits.at(t)
        land.sort(key=lambda q: [heap[i][1] for i in home].index(q[1]) if q[1] in [h[1] for h in heap.values()] else 9)      # 落定的几垛谁压着谁，和最后一张一样
        it += [*land, *on_top, *ends] + floor.at(t) + [wedge(t)]
        go.append(r.frame(it)); t += DT
        if len([1 for u in S.values() if u["on"] == 2]) == 7 and t > last + 1.5 and not floor.at(t) and not smoke.at(t) and wedge(t) == wedge(t + DT) == wedge(t + 4 * DT): break
    go.append(r.frame(base + [q for _, q in dirt] + [q for _, q in stuck] + [heap[i] for i in home] + [lean] + flat + crumbs + [hay] + [wedge(t)]))
    a, b = hits[0], hits[-1]; n = lambda t0, t1: max(rnd((t1 - t0) * 10), 1); near = lambda who, doing, t, *q: [who, doing, round(t, 2), [list(v) for v in q]]
    r.cue[:0] = [[0, "small_click"], [5, "wood_knock"]]; r.more = dict(look=[560, 330], dx=18, startle=[
        near("sand_porter", "hitch", a - .4, (18, 4), (10, 1), (11, n(a, b + .25)), (10, 1), (18, 8), (0, 3)),                          # 驼叔：扭头，蹲下去，再扭头看一眼
        near("sand_counter", "count", a - .1, (10, 1), (14, n(a, b + .5)), (10, 6), (0, 3)),                                            # 缸婆：手缩回缸里，瞪着眼；没事了再伸出来
        near("sand_erkeng", "eat", .3, (2, n(.3, b + .9)), (0, 2)), near("sand_yange", "roll", a, (5, 2), (4, 1), (5, 3), (4, 2), (0, 3))])      # 二坑：不吃了，抬着头；檐哥：腿一抽，接着睡
    r.spots = [dict(kind="搬一块坯", dx=-14, **{"try": "lift"}, look=[590, 270])]
    return r, dict(shut=shut, go=go, open=[go[-1]], no=no, lift=lift_)


# ---------------------------------------------------------------- 2 镇口绳梯
def rope_ladder():
    """收成一捆拿绳勒着，沟里垂一根粗绳头。松开往下滚，越滚越小，到底一弹。拉直了的那架是 hang.gd 的「镇口绳梯」，放完就交给它"""
    L = art("堵路_梯"); r = Reel("rope_ladder"); ink = Ink(r, L); z = "upper"; X, KNOT, FOOT = L.X, L.节, L.脚; top = 190.0
    slices, _ = locked("陶瓦镇", "镇口绳梯"); slices = [(r.cell(f), x, y, q) for f, x, y, q in slices]; n = len(slices)
    back = ink.at(z, lambda p: (L.台口(p), L.梯(p, KNOT)))
    pack = ink.at(z, lambda p: (L.捆(p, X, KNOT, 7, 2.5), p.线([(X + 1, KNOT + 12), (X + 13, KNOT + 4), (X + 14.5, 208), (X + 13, 188)], "绳", lambda i: 4.6 if (i // 9) % 4 else 3.8, 1, 1.0)))
    drape = lambda a: ink.at(z, lambda p: L.垂绳(p, X + 3, KNOT + 22, 481, a))
    ropes = {k: drape(k / 2) for k in range(-9, 15)}
    shut = [r.frame([back, ropes[rnd(3.6 + 2.6 * math.sin(math.tau * k / 78))], pack]) for k in range(78)]
    bits, smoke = Bits(r, "main", WOOD, 2), Smoke(ink, z)
    no = []; bits.drop(.05, X, KNOT + 30, 6, 400, 9)
    swing_ = lambda t: math.exp(-2.4 * t) * math.sin(math.tau * 1.5 * t) if t > 0 else 0.0
    for k in span(2.2): t = k * DT; a = swing_(t); no.append(r.frame([back, ropes[rnd(3.6 + 10 * swing_(t - .2))], (*pack[:2], pack[2] + rnd(1.4 * a), pack[3] + (1 if t < .1 else 0))] + bits.at(t)))
    bits.q.clear()
    cords = [ink.at(z, lambda p, q=q, v=v: p.线(q, "绳", v, 2)) for q, v in (([(X + 12, 186), (X + 16, 206), (X + 11, 222), (X + 19, 236), (X + 15, 247)], 5), ([(X + 12, 186), (X + 14, 204), (X + 12, 214)], 4.6), ([(X + 12, 186), (X + 13, 204), (X + 13.5, 216)], 4.6), ([(X + 12, 186), (X + 13, 199), (X + 12.5, 207), (X + 16, 212), (X + 13.5, 218), (X + 16, 223)], lambda i: 4.8 if (i // 7) % 3 else 3.9))]
    def coil(p):
        for k, (l, q) in enumerate(((6.5, 0), (5.4, .8), (3.6, -.4))): p.贴(lambda u, h, l=l: [((abs(u) < l) & (h >= 0) & (h < 1.9) & (abs(u) < l - .8 * (h > 1)), "绳", 4.1 + (h > 1) * .9 - (u > l * .4) * 1.1 - (abs(u) > l - 1.2) * .9)], X + 16 + q, FOOT - .2 - k * 1.7)
        p.线([(X + 8, FOOT - 2), (X + 11, FOOT - 1)], "绳", 3.8, 2)
    coil = ink.at(z, coil)
    def rungs(front, sway, dy=lambda i: 0.0): return [(z, c, x + sway(q), y + dy(i)) for i, (c, x, y, q) in enumerate(slices) if q < front - 1.5]
    go, t, front, v, hit = [], 0.0, KNOT, 0.0, None
    for k in span(.3):                                    # 粗绳头总比捆子慢半拍。扣一松：勒着的绳弹开，捆子鼓起来、往下一坠
        a = k * DT / .3; turn_ = 2.5 - 9.5 * ease(a); q = pack if k < 2 else ink.at(z, lambda p: L.捆(p, X + a, KNOT, 7, turn_, False, 1.2 * a))
        go.append([back, ink.at(z, lambda p: L.垂绳(p, X + 3 + a, KNOT + 22 + 8 * a, 481 + 8 * a, 2.4 - 5.4 * a)), q] + ([cords[0]] if k >= 2 else [])); t += DT
    while hit is None:
        t += DT; v = min(v + 640 * DT, 520); front += v * DT; f = (front - KNOT) / (FOOT - KNOT); n_ = max(int(round(7 * (1 - f) + .3)), 1); low = front + n_ * 3.7 + 4
        wob = lambda y, t=t: 1.9 * math.sin(y / 21 - t * 14) * min(max(y - top, 0) / 110, 1); x = X + wob(front); deg = rnd(10 * math.sin(t * 24) / 2) * 2
        if low >= FOOT - 2: hit = t; r.cue.append([len(go), "wood_knock"]); [smoke.puff(t + d, x_, FOOT + 1, s, 24) for d, x_, s in ((0, X - 12, 3), (.03, X + 14, 5), (.1, X, 8))]; bits.drop(t, X, FOOT - 22, 9, FOOT, 12)
        else:
            it = rungs(front, wob)
            if low < FOOT - 30: it.append(ink.at(z, lambda p: L.垂绳(p, x + 2, low - 2, min(low + 225, FOOT - 5), 4.0 * math.sin((t - .16) * 9))))
            go.append(it + [ink.at(z, lambda p: L.捆(p, rnd(x), rnd(front), n_, deg, False, .6)), cords[0 if f < .15 else 1]])
    while t - hit < 2.3:                                  # 绷直了弹两下，左右晃着停下来
        a = t - hit; t += DT; b = abs(math.sin(math.tau * 1.9 * a)) * 6.0 * math.exp(-4.2 * a); s = 5.0 * math.exp(-1.7 * a)
        go.append(rungs(1e9, lambda y: s * math.sin(math.tau * 1.05 * a + 1.2 - (y - top) / 170) * min(max(y - top, 0) / (FOOT - top), 1), lambda i: -b * i / n) + ([coil] if a > .04 else []) + [cords[2 if a < .5 else 3]] + smoke.at(t) + bits.at(t))
    go = [r.frame(f) for f in go] + [r.frame(rungs(1e9, lambda y: 0.0) + [coil, cords[3]])]
    r.cue.insert(0, [0, "rope_throw"]); r.more = dict(look=[-148, 420], unlock="镇口绳梯", look_no=[-148, 330])
    return r, dict(shut=shut, go=go, open=[r.frame([coil, cords[3]])], no=no)


def locked(region, name):
    """踩上去会动那一套里还收着的梯子（件.json 的 locked）：切成一档一档 [(图, x, y, 横档在哪一行)]，镇坐标。放到底以后 hang.gd 画的就是这几块，接得上"""
    d = ROOT / f"art/newlook/踩上去会动/{region}"; book = json.loads((d / "件.json").read_text()); T = pic(d / "图.png"); cx, cy = book["corner"]; g = next(q for q in book["locked"] if q["name"] == name)
    cut = lambda c: T.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); side = cut(g["side"]); sx, sy = g["side_at"]; left = min([sx] + [q["at"][0] for q in g["rungs"]]); right = max([sx + side.width] + [q["at"][0] + q["cell"][2] for q in g["rungs"]])
    whole = Image.new("RGBA", (right - left, side.height + 12)); whole.alpha_composite(side, (sx - left, 0)); ys = [q["y"] for q in g["rungs"]]
    for q in g["rungs"]: whole.alpha_composite(cut(q["cell"]), (q["at"][0] - left, q["at"][1] - sy))
    edge = [sy] + [int(round((a + b) / 2)) for a, b in zip(ys, ys[1:])] + [sy + whole.height]
    return [(whole.crop((0, a - sy, whole.width, b - sy)), left - cx, a - cy, y - cy) for y, a, b in zip(ys, edge, edge[1:])], (whole, left - cx, sy - cy)


# ---------------------------------------------------------------- 3 旧土洞塌下来的土
def old_tunnel():
    """整堆土一起变形：上沿、底下、料子各自照它六张定的样子一点点走过去。吃着土的那根和坑边的土在一张里；另外两根单独，抽错了躺下，没抽的跟着土一起冲进坑里"""
    G = art("堵路_土"); r = Reel("old_tunnel"); ink = Ink(r, G); rng = random.Random(33); I = G.I; x_ = np.arange(G.框[0], G.框[2]) + .5
    when = [0, .42, .92, 1.5, 2.15, 2.9]                   # 六张各在第几秒
    # 洞里那堆：上沿、料子往右挪多少、往下挪多少
    top = [G.顶0(x_), G.顶0(x_) + np.clip((x_ - 3205) / 45, 0, 1) * 9, I(x_, (3180, 633), (3190, 629), (3202, 618), (3214, 607), (3226, 601), (3238, 604), (3250, 599), (3262, 603), (3300, 612)),
           I(x_, (3180, 633), (3192, 629), (3206, 620), (3220, 615), (3234, 619), (3250, 622), (3270, 621), (3300, 622)), I(x_, (3183, 634), (3190, 630), (3200, 623), (3210, 618), (3220, 619), (3230, 625), (3240, 630), (3247, 634), (3300, 640))]
    move = [(0 * x_, 0 * x_), (0 * x_, I(x_, (3205, 0), (3250, 9))), (I(x_, (3200, 3), (3250, 22)), I(x_, (3200, 4), (3250, 34))), (I(x_, (3200, 4), (3260, 44)), I(x_, (3200, 8), (3260, 52))), (I(x_, (3200, 4), (3260, 50)), I(x_, (3200, 9), (3260, 60)))]
    turf = [(0, 3221, 594, 40), (.42, 3221, 597, 37), (.92, 3220, 602, 22), (1.5, 3218, 616, 9), (2.15, 3211, 619, -7)]
    # 坑边那摊：多厚、挪多少
    thick = [((3284, 0), (3291, 8), (3298, 12), (3306, 10), (3316, 5), (3327, 2), (3333, 0)), ((3282, 0), (3290, 9), (3300, 12), (3312, 9), (3326, 3), (3332, 0)), ((3276, 0), (3286, 20), (3300, 25), (3316, 21), (3334, 17), (3350, 15), (3360, 13), (3368, 5), (3372, 0)),
             ((3276, 0), (3288, 12), (3304, 14), (3330, 12), (3356, 13), (3372, 19), (3392, 22), (3410, 20), (3420, 11), (3430, 3), (3434, 0)), ((3280, 0), (3290, 8), (3302, 9), (3314, 6), (3330, 4), (3356, 5), (3376, 7), (3396, 9), (3412, 14), (3430, 15), (3448, 11), (3464, 5), (3474, 0)),
             ((3284, 0), (3291, 6), (3299, 7), (3309, 4), (3318, 0), (3400, 0), (3410, 8), (3422, 12), (3436, 11), (3450, 7), (3464, 3), (3472, 0))]
    thick = [I(x_, *q) for q in thick]; shift = [(0, 0), (6, 0), (38, 16), (96, 70), (118, 104), (118, 104)]
    prop0 = [(0, 3311, 630, 27), (.16, 3318, 626, 6), (.42, 3324, 622, -20), (.92, 3322, 612, -58), (1.5, 3322, 624, -82), (2.15, 3324, 630, -88)]; under = ((3322, 631.5, 4), (3329, 632, 2.6), (3362, 644, 3.6), (3372, 662, 4.2), (3379, 676, 3), (3388, 692, 4.4), (3399, 712, 3.4), (3478, 743, 4), (3488, 743.4, 2.8), (3452, 741, 3.6))
    def mix(rows, t, i=None):
        k = min(int(np.searchsorted(when, t, "right")) - 1, len(rows) - 1); a, b = rows[k], rows[min(k + 1, len(rows) - 1)]
        if i is not None: a, b = a[i], b[i]
        f = min((t - when[k]) / (when[k + 1] - when[k]), 1) if k + 1 < len(when) else 0; return a + (np.asarray(b) - a) * f
    def cave(t):
        def f(p):
            G.豁口(p); line = mix(top, t); G.土堆(p, lambda X: np.broadcast_to(line, X.shape), lambda X: G.面(X) + .5, mix(move, t, 0)[None], mix(move, t, 1)[None])
            x, y, a = ways(turf, t); G.草皮(p, x, y, a, 1, 17); down = mix(move, t, 1)
            if t < .92:
                for i, (x, y, l, o) in enumerate(((3209, 611, 9, -1), (3233, 585, 13, -1), (3243, 573, 10, 1), (3262, 606, 9, -1))): G.根(p, x, y + float(down[x - G.框[0]]), l, i + 1, o)
            if t <= 0:
                X, Y = p.X + .5, p.Y + .5; g = (X > G.阶底(Y) - 3.4 - 1.6 * np.sin(Y * .9)) & (X < G.阶底(Y)) & (Y > 557) & (Y < 574); p.上(g, "光", 1.3 + (X > G.阶底(Y) - 1.8) * 1.0 + (Y < 566) * .6)
            for x, y, s in ((3193, 631, 4.5), (3187, 631.5, 3)): p.贴(G.碎土(x, s), x, y)
            if t > 1.5: G.散土(p, 10, [(3249, 632, 3.6), (3256, 632.4, 2.4)])
        return ink.at("lower", f)
    def lip(t):
        def f(p):
            if t > 1.75: G.散土(p, 11, [q for q in under if q[0] < 3300 + (t - 1.2) * 190])      # 卡在台阶上的几块：先让土盖着，土过去了才露出来
            h = mix(thick, t); d = [float(mix(shift, t, i)) for i in (0, 1)]
            soil = lambda: G.土堆(p, lambda X: G.面(X) - np.broadcast_to(h, X.shape) + (np.broadcast_to(h, X.shape) < .6) * 4, lambda X: G.面(X) + 1.4, d[0], d[1], False, seed=3, 夹留=0 if t < .4 else 1.)
            soil(); x, y, a = ways(prop0, t); G.根木(p, 1, x, y, a)
            if t < .6:
                for x, y, s in ((3306, 630, 4), (3321, 631.5, 5), (3327, 631.8, 3), (3339, 632, 3.4)): p.贴(G.碎土(int(x), s), x, y)
            if t > 2.15: G.洞口土(p, [(3404, 0), (3414, 6 * min((t - 2.15) / .5, 1)), (3426, 8 * min((t - 2.15) / .5, 1)), (3438, 5 * min((t - 2.15) / .5, 1)), (3446, 0)], 110, 100, 8, .4)
        return ink.at("top", f)
    bits, smoke = Bits(r, "top", SOIL + [(182, 123, 93)], 3), Smoke(ink, "top"); a0, b0 = cave(0), lip(0); shut = [r.frame([a0, b0])]
    for q in ((3214, 606), (3230, 584), (3246, 560)): bits.drop(.05, *q, 6, 630, 5, -12)
    no = [r.frame([a0, b0] + bits.at(k * DT)) for k in span(.9)]
    bits.q.clear(); q = random.Random(9)                  # 走到对的那根跟前，还没碰，土先簌簌往下掉一点
    for k in range(14): bits.drop(k * .16, q.uniform(3286, 3302), q.uniform(596, 610), 2, 629, 4, 4)
    r.aside("drip", "top", near=[[b[1:] for tt in (k * DT, k * DT + 2.2) for b in bits.at(tt)] for k in span(2.2)]); bits.q.clear()
    # 另外两根
    START = .5
    for name, i, stand, flow in (("log_b", 0, (3331, 631.5, 33), [(.5, 3332, 631.5, 37), (.92, 3334, 624, 55), (1.5, 3366, 632, 38), (2.15, 3398, 718, -40), (2.6, 3428, 741, -72)]), ("log_c", 2, (3353, 633, 50), [(.5, 3354, 633, 52), (.92, 3356, 628, 72), (1.5, 3396, 706, -50), (1.62, 3414, 738, -64), (2.0, 3450, 741, -80), (2.3, 3459, 742, -84)])):
        l, w, sd, head, foot = G.木[i]; log = lambda x, y, d: ink.set("top", ink.piece(("木", i), lambda: G.木杆(l, w, sd, head, foot, 3.2), d, step=4), x, y)[1:]
        def drop(t):                                      # 不吃劲的：往外一拽，头顺着墙溜下来，平躺在地上，颠一下
            f = min(t / .42, 1); x, y, d = stand; a = d + (90 - d) * f * f; hop = 3 * abs(math.sin((t - .42) * 16)) * math.exp(-9 * (t - .42)) if t > .42 else 0; return log(x + 5 * ease(f), y + (628.5 - y) * f - hop, a)
        sweep = [[log(*ways([(START, *stand)] + flow[1:], START + k * DT))] for k in span(flow[-1][0] - START)] + [[log(*flow[-1][1:])]]
        r.aside(name, "top", START, **{"in": [[log(*stand)]], "out": [[drop(k * DT)] for k in span(.75)], "gone": [[drop(9)]], "flow": sweep, "flowed": sweep[-1:]}); r.side[name].update(cue=[[0, "small_click"], [12, "wood_knock"]], behind=True)
    # 抽掉吃着土的那根
    for k in range(6): bits.drop(.12 + k * .11, rng.uniform(3284, 3304), rng.uniform(590, 612), 5 + k, 629, 5, 14)
    for k in range(9): bits.drop(.95 + k * .11, 3330 + k * 13, 612 + max(k - 3, 0) * 16, 5, 640 + max(k - 2, 0) * 17, 8, 60)
    for q in ((.3, 3294, 629, 4, 18), (.8, 3352, 631, 7, 30), (.95, 3374, 662, 9, 20), (1.3, 3340, 628, 6, 30), (1.4, 3412, 735, 5, 34), (1.5, 3438, 741, 8, 20), (2.0, 3440, 740, 5, 40), (2.05, 3364, 660, 6, 26), (2.15, 3476, 743, 9, 26)): smoke.puff(*q[:5], slow=.16)
    go, t, seen = [], 0.0, None
    for k in span(3.5):
        t = k * DT
        if k % (2 if t < 1.6 else 3) == 0: seen = [cave(min(t, 2.9)), lip(min(t, 2.9))]
        go.append(r.frame(seen + smoke.at(t) + bits.at(t)))
    go.append(r.frame([cave(2.9), lip(2.9)]))
    r.cue += [[0, "tools_clink"], [12, "wood_knock"], [26, "pat"], [34, "pat"], [44, "pat"]]; r.more = dict(look=[3350, 650], dx=10, near="drip")
    r.spots = [dict(kind="抽掉断木头", dx=30, take="log_b"), dict(kind="抽掉断木头", dx=50, take="log_c")]
    return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


def well_lid():
    """有人在井盖上摆摊：盖子捆在井栏上，带轮子的茶桌停在盖上，拿半块砖塞住。井底的亮和灭是这儿自己的（upper 那层）"""
    r = Reel("well_lid")
    # 井身里那道光：盖着的时候暗下去，板缝里漏一线
    cliff = np.array(pic(SRC.parent / "暗渠/sand_qu_s2/cliff.png")); CX, CY = 1840, -1960; x0, x1, y0, y1 = 2928, 2953, -1572, -1396; cliff = np.vstack([cliff[:560], np.array(pic(SRC.parent / "暗渠/sand_qu_x2/cliff.png"))[:40]])      # 井身的底在下面那块里
    shaft = cliff[y0 - CY:y1 - CY, x0 - CX:x1 - CX].copy(); lit = shaft[..., :3].astype(float).sum(2) > 430
    dim = deep(shaft, x0 - CX, 0, k=np.full(shaft.shape[:2], .22)); cold = dim.copy(); Y, Z = np.mgrid[0:shaft.shape[0], 0:shaft.shape[1]]
    for d, v in ((176, .16), (128, .3), (84, .46), (44, .64), (16, .85)):                      # 板缝漏下来四线光，从盖子底下直着下来，越往下越淡；梯子两边那两线细、断断续续
        slit = ((Z == 11) | (Z == 16) | (Z == 3) & (Y % 47 < 36) | (Z == 22) & ((Y + 20) % 39 < 27)) & (Y < d + (Z == 16) * 9 - (Z == 3) * 6) & (Y > 3) & (shaft[..., 3] > 0); dim[slit, :3] = (cold[slit, :3] * (1 - v) + np.array([246, 204, 146]) * v).astype(np.uint8)
    strips = [(x0 + k, r.cell(Image.fromarray(dim[:, k:k + 2]))) for k in range(0, dim.shape[1], 2)]
    # 盖着的时候，底下两摊亮和中间那截井也灭掉。光画死在 x2 的 cliff 里：照同一行两边背阴的地方压暗，三步暗到底（真的光柱归 sun.gd 的开关「深井」）
    from scipy.ndimage import uniform_filter
    low = np.array(lift("sand_qu_x2", "cliff", pic(SRC.parent / "暗渠/sand_qu_x2/cliff.png")))[4:280, 1020:1180]; L = low[..., :3].astype(float).sum(2); solid_ = low[..., 3] > 0; far = np.abs(np.arange(160) - 80); own = np.array([np.median(v[(far > 62) & m]) if ((far > 62) & m).sum() > 8 else 0 for v, m in zip(L, solid_)])
    own = uniform_filter(np.where(own > 0, own, 90), 9); soft = np.maximum(uniform_filter(np.where(solid_, L, own[:, None]), (5, 9)), 1); well_ = (far[None, :] < 15) & (np.arange(276)[:, None] >= 76) & (np.arange(276)[:, None] < 153); f_ = np.where(well_, .5, np.clip(own[:, None] * 1.04 / soft, .3, 1)) * np.ones(L.shape)
    pool = []
    for g in (1, .66, .33):
        q = low.copy(); f = 1 - (1 - f_) * g; q[..., :3] = np.round(low[..., :3] * f[..., None] ** np.array([1, 1.08, 1.1])); q[(f > .97) | ~solid_] = 0; pool.append(r.cell(q))
    def ray(v, gap, n): c = np.zeros((74, 1, 4), np.uint8); c[:] = (255, 214, 150, v); c[[y for y in range(74) if y % gap >= n]] = 0; return r.cell(c)
    glow_ = [[(ray(int(v * k), g, n), x) for x, k, g, n in ((2931, .8, 31, 23), (2939, 1, 74, 74), (2944, 1, 74, 74), (2950, .7, 26, 17))] for v in (84, 130)]
    spot_ = [r.cell(np.full((1, w, 4), (255, 226, 164, v), np.uint8)) for w, v in ((3, 150), (2, 110))]      # 落到地上的一点亮
    def under(k, slip=0):
        """底下那两摊：k = 盖着几成"""
        n = {0: None, 1: 2, 2: 1, 3: 0}[rnd(k * 3)]; return ([("upper", pool[n], 2860, -1396)] if n is not None else []) + ([("upper", c, x + slip, -1396) for c, x in glow_[1 if slip else 0]] + [("upper", spot_[q % 3 == 0], x - 1 + slip, -1322) for q, (c, x) in enumerate(glow_[0])] if k > .9 else [])
    W_ = art("堵路_井盖"); ink = Ink(r, W_); X0, RIM, TOP_, slope = W_.X, W_.栏, W_.面, W_.坡; at = lambda f: ink.at("main", f)
    def five(q, n=5): d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(q, float), axis=0).T))]); u = np.linspace(0, d[-1], n); return np.stack([np.interp(u, d, [v[k] for v in q]) for k in (0, 1)], 1)
    def mouth(right, slip=0):
        """井身里那道光：盖子右边沿到哪儿，哪儿往左还是暗的"""
        k = max(min((right - x0) / 24, 1), 0); return [("upper", c, sx, y0) for sx, c in strips if sx + 1 < right] + under(k, slip)
    def closed(push=0, rattle=0.0, pull=0.0):
        def f(p): p.贴(W_.盖(), X0, RIM); W_.勒(p); W_.桌(p, X0 - 1 + push, TOP_, 0, (-7, 0, 5 * rattle), ((5, 0, 9 * rattle), (11.5, 0, -8 * rattle))); W_.砖头(p, X0 + 18.6, TOP_, -8 * pull)
        return at(f)
    keep = {}
    def rest(push=0, rattle=0, slip=0):
        k = (push, rattle); keep.setdefault(k, None); keep[k] = keep[k] or closed(*k); return mouth(9999, slip) + [keep[k]]
    bits, smoke = Bits(r, "main", [(178, 116, 90), (120, 74, 58)], 6), Smoke(ink, "main")
    # 盖着的时候不是死的：上头有人把茶桌挪一挪，板缝里的光跟着晃，土粒一路掉到井底。九秒一回，站在底下听得见
    q = random.Random(66); shut = []
    for k in range(3): bits.drop(1.2 + k * .22, 2940, -1568, 5, -1324, 8)
    for k in range(4): bits.drop(3.4 + k * 1.5, q.uniform(2932, 2948), -1568, 1, -1324, 1)
    for k in span(9.0): t = k * DT; a_ = t - 1.1; push = rnd(1.5 * math.sin(math.tau * a_ / .7)) if 0 < a_ < .7 else 0; shut.append(r.frame(rest(push, rnd(math.sin(a_ * 22)) if 0 < a_ < 1 else 0, 1 if push else 0) + bits.at(t)))
    r.cues["shut"] = [[33, "chair_drag"], [48, "cup_clink"], [64, "crumbs"]]; bits.q.clear()
    no = []; bits.drop(.1, 2940, -1568, 9, -1450, 9)
    for k in span(1.0): t = k * DT; no.append(r.frame(rest(-1 if .06 < t < .3 else 0, rnd(1.6 * math.exp(-3 * t) * math.sin(math.tau * 1.7 * t)), 1 if .08 < t < .3 else 0) + bits.at(t)))
    bits.q.clear()
    # 绳一松，砖蹦起来在桌面上磕一下，翻到前头去；桌子推着盖一起走，盖子左头扎到沙上，桌子顺着它冲下去，正好让那块砖垫住
    L31, L28, REST = W_.靠着((2874, -1562.), 31), W_.靠着((2874.5, -1563.), 28), W_.靠
    lid = [(0, X0, RIM, 0), (.35, X0, RIM, 0), (.55, X0 - 3, RIM, 0), (.95, X0 - 24, RIM + .6, 4), (1.22, *L31), (1.45, *L28), (1.6, *REST)]
    ride = [(0, -1, 0, -7, 0, 0, 5, 0, 0, 11.5, 0, 0), (.3, -2, 0, -6.5, 0, 3, 5.5, 0, -6, 11.8, 0, 5), (.55, -5, -1.5, -6, 0, 4, 6, 1, -8, 12, 0, 6), (.95, -5, 0, -7, 0, 8, 4, 2, -16, 9, 0, 10), (1.22, -15, 0, -8, 1.5, 20, 2, 6, -40, 9, 8, 60)]
    hit = 1.5; brick = [(0, X0 + 18.6, TOP_, 0), (.1, X0 + 18.6, TOP_, 0), (.42, X0 - 4, TOP_ - 23.5, 200), (1.02, 2830, slope(2830) - .5, 540), (1.18, 2833.5, slope(2833) - .3, 382)]; hops = [(.1, .42, 20), (.42, 1.02, 26), (1.02, 1.18, 4)]
    loose1 = [[(X0 - 23, RIM - 1), (X0 - 27, RIM + 4), (X0 - 24, RIM + 9), (X0 - 29, RIM + 12)], [(X0 - 16, RIM + 2), (X0 - 19, RIM + 7), (X0 - 14, RIM + 11)], [(X0 + 17, RIM + 1), (X0 + 22, RIM - 5), (X0 + 28, RIM - 3), (X0 + 31, RIM + 3)], [(X0 + 20, RIM + 3), (X0 + 17, RIM + 8), (X0 + 22, RIM + 12)]]
    loose2 = [[(X0 - 15, RIM + 3), (X0 - 19, RIM + 8), (X0 - 13, RIM + 12)], [(X0 + 16, RIM + 3), (X0 + 21, RIM + 7), (X0 + 17, RIM + 12), (X0 + 23, RIM + 13)]]
    tied = [[(X0 + z, TOP_), (X0 + z, RIM + 2), (X0 + z, RIM + 8)] for z in (-18, -16, 16, 18)]; pose = [[five(v) for v in g] for g in (tied, loose1, [loose2[0]] * 2 + [loose2[1]] * 2, [W_.留绳[0]] * 2 + [W_.留绳[1]] * 2)]
    def cords(t): u = float(np.interp(t, [.08, .24, .5, 1.3, 1.7], [0, 1, 2, 2, 3])); k = min(int(u), 2); return [[tuple(v) for v in a + (b - a) * (u - k)] for a, b in zip(pose[k], pose[k + 1])][::1 if u < 2 else 2]
    for t0, x, y, sd, wide, lit in ((.1, X0 + 18, RIM, 4, 16, False), (.62, X0 - 10, RIM, 4, 16, False), (.92, X0 - 14, RIM, 4, 18, False), (1.2, 2868, slope(2868), 5, 24, True), (1.24, 2856, slope(2856), 6, 18, True), (hit, 2840, slope(2840), 5, 28, True)): smoke.puff(t0, x, y, sd, wide, lit)
    for k, x in enumerate((2822, 2808, 2797)): smoke.puff(hit + .06 + .06 * k, x, slope(x), 11 + k, 20 - 4 * k, True, .11 + .015 * k)      # 坡上的浮尘往下坡那边推开
    bits.drop(.95, 2935, RIM + 12, 9, -1396, 8); bits.drop(hit, 2838, slope(2838) - 4, 9, slope(2838), 26)
    go = []
    for k in span(2.7):
        t = k * DT; lx, ly, la = ways(lid, t); bx, by, ba = ways(brick, t); by -= sum(h * math.sin(math.pi * (t - a) / (b - a)) for a, b, h in hops if a < t < b)
        u, da, *m = ways(ride, min(t, 1.22)); shake = 1.4 * math.sin(t * 47) * (.35 < t < 1.3)
        if t < 1.22: tx, ty = W_.盖上(lx, ly, la, u); deg = la + da; cup = (*m[3:5], m[5] + shake * 4); fly = None
        else:                                         # 离了盖子：冲到砖跟前，一顿，往回坐半格
            sx, sy = W_.盖上(*L31, -15); f = min((t - 1.22) / (hit - 1.22), 1); back_ = math.exp(-7 * (t - hit)) * math.sin(math.tau * 3 * (t - hit)) if t > hit else 0
            tx = sx + (2847.6 - sx) * f + .4 * (t > hit) + 1.6 * back_; ty = slope(tx) if f >= 1 else sy + (slope(2848) - sy) * f; deg = (31 + (21 - 31) * f) + 5 * back_
            m[:3] = [-8, 1.5 * (1 - f), 20 * (1 - f) + 9 * back_]; m[6:] = [9 + 4.2 * f, 8 * (1 - f) + 2 * abs(back_), 60 * (1 - f) + 74 * math.exp(-8 * max(t - hit, 0)) * f * abs(math.cos(9 * (t - hit)))]; cup = None
            g = min((t - 1.22) / .42, 1); c0 = (sx + 2, sy - 28); fly = (c0[0] + (2870 - c0[0]) * g, c0[1] + (slope(2870) - c0[1]) * g * g - 12 * math.sin(math.pi * g), -40 - 402 * g)
        def f_(p):
            p.贴(W_.盖(), lx, ly, la)
            if t < .08: W_.勒(p)
            W_.桌(p, tx, ty, deg, tuple(m[:3]), tuple(c for c in (cup, tuple(m[6:9])) if c))
            if hit <= t < hit + .24: p.贴(W_.溅(6 + int((t - hit) / .07), 8, 11, 9), 2858, slope(2858) - 21 + 40 * (t - hit) ** 2 * 6)
            if fly: p.贴(W_.杯, *fly)
            W_.砖头(p, bx, by, ba)
            if t >= .08: W_.散绳(p, cords(t))
        go.append(r.frame(mouth(lx + 24.5 if t > .35 else 9999, 1 if .1 < t < .5 else 0) + [at(f_)] + smoke.at(t) + bits.at(t)))
    done = at(lambda p: p.盖(W_.通了()[0])); go.append(r.frame([done]))
    r.cue += [[2, "small_click"], [12, "cup_clink"], [14, "chair_drag"], [30, "pat"], [36, "wood_knock"], [45, "tools_clink"]]
    r.more = dict(look=[2940, -1430], look_no=[2940, -1500], light="深井", startle=[
        ["sand_roper", "tug", .5, [[3, 4], [0, 14], [1, 2], [0, 6]]], ["sand_roper", "sit", .5, [[11, 4], [15, 14], [11, 6]]],                    # 绳姨站在井口东边：松了手抬头看桌子冲下去
        ["sand_canalkid", "brave", 1.1, [[11, 3], [12, 2], [11, 3], [14, 8], [2, 7], [0, 3]]], ["sand_canalkid", "wait", 1.1, [[24, 14], [22, 3]]]])      # 小渠在井底：渣子掉下来先抱头，再仰着看那片光
    return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


# ---------------------------------------------------------------- 10 桥面上的活板
def hatch():
    """桥面上的活板：销子一拔，木闩往左抽出去、磕在地上翻起来靠住铁鼻子；盖板往后掀，立在梯口后头"""
    r = Reel("hatch"); W_ = art("堵路_活板"); ink = Ink(r, W_); X, Y, G, BAR = W_.X, W_.Y, W_.地, W_.闩y; HX = 6642
    # 板缝漏光：盖着是三线，开了是一片。半透明的暖黄，一截比一截淡，不挡后头的梯子和墙
    def beam(w0, w1, rows, alpha):
        h = sum(rows); im = np.zeros((h, w1, 4), np.uint8); y = 0
        for n, v in zip(rows, alpha):
            for j in range(y, y + n): w = w0 + (w1 - w0) * j / h; x = (w1 - w) / 2; im[j, int(x):int(x + w + .5)] = (255, 212, 148, v)
            y += n
        return r.cell(im)
    crack = [beam(1, 1, (12, 14, 16, 14, 12), (150, 100, 58, 30, 14)), beam(2, 2, (9, 12, 12, 11, 10), (120, 78, 46, 24, 12)), beam(1, 1, (16, 16, 18, 16, 14), (140, 92, 54, 28, 13))]; TOP = 325
    wide_ = [beam(w, 2 * w - 4, (14 + w // 5, 16 + w // 5, 16 + w // 5, 14 + w // 5, 12 + w // 5), (96, 63, 39, 21, 10)) for w in (8, 12, 16, 20)]
    slits = lambda dark=(): [("main", c, HX + x, TOP) for i, (c, x) in enumerate(zip(crack, (2, 13, 26))) if i not in dark]
    def glow(up): k = min(int(up / .3), 3); return slits() if up < .06 else [("main", wide_[k], HX + (12, 8, 3, -2)[k], TOP)]
    def heads(p, up):                                 # 梯子的两个头本来就在盖板底下：前沿抬过它们才看得见
        h = 30 * math.sin(up * math.pi / 2) - 1
        for x, top in ((6651.4, 9.5), (6663.2, 8.4)): p.贴(lambda u, q: [((abs(u) < 1.5) & (q >= -3) & (q < min(top, h)), "索", 3.3 + (u < -.3) * 1.5 - (u > .6) * 1.3 + (q > top - 1.2) * .8)], x, Y + 1)
    def ears(p, right):                               # 闩还穿着的那只，前耳压在闩上
        for z in W_.鼻:
            if X + z < right: p.贴(lambda u, h: [((abs(u + 1.9) < .95) & (h > 1) & (h < 12), "铁", 4.4), ((abs(u) < 2.9) & (abs(h - 11.8) < .95), "铁", 4.8)], X + z, G(X + z) + .8)
    def scene(up=0.0, tilt=0.0, slide=0.0, drop=0.0, bar=None, pin=(X - 27, BAR + 6.4, 0), tie=(X - 27, BAR + 7.5)):
        def f(p):
            W_.鼻子(p); 0 < up < .3 and W_.光缝(p, 30 * math.sin(up * math.pi / 2)); W_.盖板(p, up, tilt, y=Y + 1.4 * (1 - min(up / .93, 1)))
            if up > .3: heads(p, up)
            if bar: W_.闩(p, *bar)
            else: W_.横闩(p, slide, drop, -.6 * min(-slide / 17, 1)); ears(p, X + 26.5 + slide)
            W_.牵(p, *tie); W_.销(p, *pin)
        return ink.at("main", f)
    keep = {}
    def shut_(rattle=0): return keep.setdefault(rattle, scene(drop=rattle))
    smoke, bits, chips = Smoke(ink, "main"), Bits(r, "main", [(178, 124, 90), (112, 70, 54)], 10), Bits(r, "main", [(150, 104, 72), (96, 60, 44)], 12)
    # 盖着的时候上头有人走来走去：脚踩过去，板缝一条一条暗一下，落点灰。底下抬头看得出那是块板，板上是街
    shut, steps = [], [(1.0, 1), (1.42, 1), (1.84, 1), (4.6, -1), (5.0, -1), (5.4, -1)]
    for n, (q, way) in enumerate(steps): bits.drop(q + .05, HX + (4 + 10 * (n % 3) if way > 0 else 24 - 10 * (n % 3)), Y + 6, 3, Y + 120, 4)
    for k in span(7.0): t = k * DT; dark = {(n % 3) if way > 0 else 2 - n % 3 for n, (q, way) in enumerate(steps) if q <= t < q + .3}; shut.append(r.frame(slits(dark) + [shut_()] + bits.at(t)))
    r.cues["shut"] = [[int(q / DT), "pat"] for q, _ in steps]; bits.q.clear(); no = []
    # 从底下顶不开：盖板拱一下，闩在铁鼻子里一跳
    for q in (.06, .34): bits.drop(q, X, Y + 5, 9, Y + 170, 9); smoke.puff(q, X - 12, Y, 5, 14, True, .09); smoke.puff(q + .03, X + 13, Y, 6, 14, True, .09)
    for k in span(1.0): t = k * DT; no.append(r.frame(slits() + [shut_(-1 if .06 < t < .13 or .34 < t < .41 else 0)] + smoke.at(t) + bits.at(t)))
    smoke.q.clear(); bits.q.clear(); go = []
    OUT_, KNOCK, UP, BACK = .52, .78, .6, 1.06                      # 闩抽出来、闩头磕地、盖板动、盖板靠住
    pin = [(0, X - 27, BAR + 6.4, 0), (.08, X - 27, BAR + 6.4, 0), (.16, X - 28, BAR + 1, -14), (.34, X - 35, G(X - 35) - .4, -72), (.5, X - 35.5, G(X - 35.5) - .4, -76), (.7, X - 43, G(X - 43) - .2, -83)]
    tie = [(0, X - 27, BAR + 7.5), (.16, X - 27.5, BAR + 3), (.34, X - 31, G(X - 31) - 2), (.5, X - 31, G(X - 31) - 2), (.7, X - 37, G(X - 37) - 1)]
    bar = [(OUT_, X - 21, BAR, 89), (.66, X - 22, G(X - 22) + .4, 74), (.78, X - 22, G(X - 22) + .4, 54), (1.0, X - 29, G(X - 29) + .6, 30), (1.2, X - 31, G(X - 31) + .8, 0), (1.34, X - 31, G(X - 31) + .8, -17), (1.42, X - 31, G(X - 31) + .8, -13), (1.5, X - 31, G(X - 31) + .8, -17)]
    chips.drop(.3, X - 20, BAR, 5, Y, 6, -20); chips.drop(.66, X - 22, G(X - 22) - 3, 6, G(X - 22), 5); bits.drop(UP, X, Y + 4, 16, Y + 170, 12); bits.drop(BACK, X, Y + 4, 10, Y + 170, 12); chips.drop(BACK, X, Y - 24, 12, Y - 1, 16)
    smoke.puff(.66, X - 24, G(X - 24), 4, 16, True); smoke.puff(UP + .03, X + 4, Y - 1, 3, 26, True); smoke.puff(BACK, X + 3, Y - 1, 5, 32, True); smoke.puff(1.34, X - 22, G(X - 22), 7, 14, True); shove(smoke, BACK + .03, X, Y, 21, 34, True, (1,)); shove(smoke, BACK + .03, X - 6, G(X - 30), 41, 34, True, (-1,))
    for k in span(2.2):
        t = k * DT; s = t - BACK; slide = -47.5 * ease(min(max(t - .2, 0) / (OUT_ - .2), 1)) if t < OUT_ else -47.5
        up = max(t - UP, 0) / (BACK - UP); up = min(up, 1) ** 1.5 if s < 0 else .93 + .07 * math.exp(-7 * s) * math.cos(math.tau * 2.6 * s); tilt = -1.5 * min(up, 1) if s < 0 else 2.2 - 3.7 * math.exp(-7 * s) * math.cos(math.tau * 2.6 * s)
        if s > .75: up, tilt = .93, 2.2
        go.append(r.frame(glow(up) + [scene(up, tilt, slide, -.3 * min(-slide / 17, 1), tuple(ways(bar, t)) if t >= OUT_ else None, tuple(ways(pin, t)), tuple(ways(tie, t)))] + smoke.at(t) + bits.at(t) + chips.at(t)))
    go.append(r.frame(glow(.93) + [ink.at("main", lambda p: p.盖(W_.通了()))]))
    r.cue += [[2, "small_click"], [8, "wire_scrape"], [20, "wood_knock"], [32, "wood_knock"], [41, "small_click"]]
    r.more = dict(look=[6656, 420], look_no=[6656, 420], startle=[["sand_candy", a, .9, [[4, 3], [2, 14], [4, 2], [0, 4]]] for a in ("shout", "idle")])      # 糖嫂就站在旁边：脖子一缩，转头看那块板
    return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


# ---------------------------------------------------------------- 11 卡在半空的粮包
def goods_lift():
    """桥洞口横一根梁吊着滑轮，粮包卡在梯子当中，绳子绕过轮子拴在台上的木橛上。结一松：一坠、荡出去、砸在箱子上压扁；绳头的疙瘩跑到轮子边卡住"""
    B = art("堵路_粮包"); r = Reel("goods_lift"); ink = Ink(r, B); at = lambda f: ink.at("main", f); (wx, wy), R_, (px, py), (hx, hy), lf, rt = B.轮心, B.R, B.橛, B.箱, B.左, B.右; made = {}
    def one(k, f): made[k] = made.get(k) or at(f); return made[k]
    frame_ = lambda deg: one(("架", rnd(deg / 6) * 6 % 90), lambda p: (B.架(p, rnd(deg / 6) * 6), B.搭(p)))
    peg = {k: at(lambda p: B.橛子(p, k)) for k in (True, False)}; cord = lambda q, v=4.4: at(lambda p: B.绳道(p, q, 2, v))
    bag = lambda x, y, deg, squash=1., net=1.: at(lambda p: B.吊着(p, x, y, deg, 3, squash, net)); sit = lambda squash, net, deg=0., up=0.: at(lambda p: p.贴(B.粮包(3, 13.5, 34., squash, net), hx, hy + .4 - up, deg))
    tight = cord([(lf, wy), (px - 1, py - 10)])
    def hung(a, pull=0.):                               # 拴着的时候：短短一截绳底下晃，晃不大
        a = rnd(a); x, y = rt + .6 + 18 * math.sin(math.radians(a)), wy + 18 * math.cos(math.radians(a)); k = ("挂", a); made[k] = made.get(k) or [cord([(rt, wy), (x - .6, y + 2)], 4.6), bag(x, y, 3 + a)]
        return [tight if not pull else cord([(lf, wy), (lf - pull, 372), (px - 1, py - 10)])] + [frame_(20)] + made[k] + [peg[True]]
    P = 66; shut = [r.frame(hung(3.4 * math.sin(math.tau * k / P))) for k in range(P)]
    bits, smoke = Bits(r, "main", [(216, 176, 112), (178, 134, 84)], 11), Smoke(ink, "main")
    bits.drop(.1, rt, 350, 8, 446, 8); no = [r.frame(hung(9 * math.exp(-1.9 * t) * math.sin(math.tau * t), rnd(4 * math.exp(-4 * t) * math.sin(math.tau * 5 * t))) + bits.at(t)) for k in span(1.4) for t in [k * DT]]; bits.q.clear()
    LAND = .86; way = [(0, rt + .6, 318, 3), (.1, rt + .6, 318, 3), (.26, rt + 1.4, 336, -5), (.42, 8191, 343, 6), (.58, 8202, 349, 19), (.7, 8211, 362, 15), (LAND, hx - 1, hy - 34, 0)]
    def eight(q, n=8): d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(q, float), axis=0).T))]); u = np.linspace(0, d[-1], n); return np.stack([np.interp(u, d, [v[k] for v in q]) for k in (0, 1)], 1)
    left = [(0, [(lf, wy), (px - 1, py - 10)]), (.1, [(lf, wy), (px - 1, py - 10)]), (.26, [(lf, wy), (lf - 3, 330), (lf + 3, 366), (lf - 6, 392), (lf + 1, 410), (lf - 5, 420)]), (.58, [(lf, wy), (lf - 4, 314), (lf + 2, 334), (lf - 6, 350)]), (LAND, [(lf, wy), (lf - .5, wy + 5), (lf - 1.5, wy + 10)])]
    last = [(rt, wy), (rt + .4, 356), (8184, 374), (8193, 384), (8203, 382), (8211, 390), (hx - 1, hy - 25)]
    slack = [(LAND + .06, [(rt, wy), (8184, 338), (8203, 372), (hx - 1, hy - 23)]), (LAND + .2, [(rt, wy), (rt + 1, 352), (8190, 378), (8206, 376), (hx - 1, hy - 28)]), (LAND + .55, [(rt, wy), (rt - .6, 358), (8181, 379), (8192, 388), (8204, 385), (hx - 1, hy - 25)]), (LAND + .95, last)]
    def rope_at(rows, t):
        T_ = [q[0] for q in rows]; k = max(min(int(np.searchsorted(T_, t, "right")) - 1, len(rows) - 2), 0); f = ease(min(max((t - T_[k]) / (T_[k + 1] - T_[k]), 0), 1)); a, b = (eight(rows[k + i][1]) for i in (0, 1)); return [tuple(v) for v in a + (b - a) * f]
    for k in (-1, 1): smoke.puff(LAND, hx + k * 7, hy, 6 + k, 14, True, .09); shove(smoke, LAND + .1, hx + k * 14, 446, 12 + 5 * k, 20, True, (k,))      # 箱面窄，只扬一小团；震下来的在台板上往两边推开
    bits.drop(.1, 8180, 356, 6, 446, 8); bits.drop(.42, 8192, 380, 7, 446, 12); bits.drop(LAND, hx, hy - 22, 12, hy, 24); go = []
    stop_ = at(B.疙瘩); wisps = at(lambda p: B.绳道(p, [(8211, 416), (8208, 421), (8211, 427), (8209, 432)], 2, 3.4))
    for k in span(2.3):
        t = k * DT; deg = float(np.interp(t, [0, .1, .26, .58, LAND, LAND + .2, LAND + .5], [20, 20, 75, 190, 264, 252, 250])); b = t - LAND; it = []
        if t < LAND:
            q = rope_at(left, t); it += [cord(q, 4.2)] + ([] if t < .1 else [ink.set("main", ink.piece("结", lambda: B.结(2.8, 4.6)), *q[-1])]) + [frame_(deg)]; x, y, a = ways(way, t); mid = ((rt + x) / 2 + (2.5 if .1 < t < .2 else 0), (wy + y) / 2); it += [cord([(rt, wy), mid, (x - .4, y + 2)], 4.6), bag(x, y, a)]
        else:
            squash, net, up, tilt = (float(np.interp(b, [0, .06, .2, .32, .44, .6], v)) for v in ([.86, .70, .86, .74, .79, .78], [.8, .6, .4, .15, 0, 0], [0, 0, 3.5, 0, 0, 0], [0, 0, -3, -2.5, -2, -2]))
            it += [frame_(deg), stop_, cord(rope_at(slack, t), 4.3) if b < 1.0 else one("末绳", lambda p: B.绳道(p, last, 2, 4.2)), one("末包", lambda p: p.贴(B.粮包(3, 13.5, 34., .78, 0.), hx, hy + .4, -2)) if b >= .6 else sit(squash, net, tilt, up)] + ([wisps] if b > .3 else [])
        go.append(r.frame(it + [peg[t < .1]] + smoke.at(t) + bits.at(t)))
    go.append(r.frame([frame_(250), stop_, one("末绳", None), one("末包", None), peg[False], wisps]))
    r.cue += [[2, "small_click"], [4, "rope_throw"], [int(LAND / DT), "pat"], [int(LAND / DT) + 1, "wood_knock"]]; return r, dict(shut=shut, go=go, open=[go[-1]], no=no)


# ---------------------------------------------------------------- 17 沟口的老吊桥
def top_bridge():
    """桥板全收在东头，像帘子一样一块块竖着挂在大绳上。底下葱爷两脚蹬着坑，拽着绳子不撒手（没有绞盘，绳在木桩上绕三圈）。
    他手一松坐到地上，绳往上一抽，疙瘩卡在桩上，板顺着绳哗啦啦往西跑，跑到头整座桥一震；他爬起来拍拍土，坐回小凳，以后一直坐着。
    葱爷（art/patrol/sand_cong，sand-beings）一格配一拍绳（待审/堵路/9_老吊桥/件.json，sand-houses），名字写在他的 json 的 rope 里，一起画在这一卷里，永远对得上"""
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
    BR = ROOT / "../art/sand_town/沙漠房子/待审/堵路/9_老吊桥"; beat = json.loads((BR / "件.json").read_text())["拍"]; CONG = ROOT / "art/patrol/sand_cong"; me = json.loads((CONG / "sand_cong.json").read_text()); sheet = pic(CONG / "sand_cong.png"); FW, FH = me["frame"]
    made = {}
    def cong(f):                                             # 第几格的葱爷：先画身后的绳和小凳，再画他，再画手边那截绳
        if f not in made:
            q = beat[me["rope"][f]]; c = [("main", r.cell(pic(BR / e["图"])), *e["at"]) for e in q]; assert [e["图"].split("_")[-1] for e in q] == ["垂绳.png", "后面.png", "手边.png"], q
            u, v = f % me["cols"] * FW, f // me["cols"] * FH; made[f] = c[:2] + [("main", r.cell(sheet.crop((u, v, u + FW, v + FH))), 7861 - me["anchor"][0], -2429 - me["anchor"][1])] + c[2:]
        return made[f]
    idle, see, let, stool = (me["anims"][k]["frames"] for k in ("idle", "see", "let_go", "stool")); more = {k: me["anims"][k]["frames"] for k in ("refuse", "peek") if k in me["anims"]}; see = more.get("peek", []) + see; HOLD3 = 3; assert abs(me["ms"] - HOLD3 * DT * 1000) < 2      # 他 100 毫秒一格，这里 33 毫秒一拍，三拍一格
    def look(F, dy=lambda x: 0.0, wild=0.0):
        """两岸都能叫放桥。先画贯通的承重绳，再从领板 F 画到东岸。"""
        it = runs(rope, b["rope_c"], b["rope_top"], 0, x1 - x0 + 1, dy); back, front = [], []
        shown = max(F, x0)
        if F < head - 4:
            back += runs(rail, b["rail_c"], b["rail_top"], int(shown) - x0, x1 - x0 + 1, lambda x: dy(x) * .6)
            if F > x0 + 1:                        # 扶手绳的头拴在最前头那块板上，跟着它跑，不悬在半空
                i = int(F) - x0; hy = b["rail_c"][i] + b["rail_top"] + int(np.nonzero(np.asarray(rail)[:, i, 3])[0][0]) + dy(F) * .6; ly = line(F) + dy(F) + 2; m = int(ly - hy)
                for k in range(m + 1): u = k / max(m, 1); back.append((z, dot, F - 9 * math.sin(math.pi * u) * (1 - .35 * u) + ox, hy + k + oy))
                back.append((z, knot, F - 1 + ox, ly - 2 + oy))
            for g in b["hangers"]:
                if g["x"] < shown + 4: continue
                q = rnd(dy(g["x"]) * .6); back += [(z, ink, g["xs"][min(k, len(g["xs"]) - 1)] + ox, g["top"] + q + k + oy) for k in range(0, len(g["xs"]) - 3, 4)] + [(z, dot, g["xs"][k] + ox, g["top"] + q + k + oy) for k in range(len(g["xs"]) // 4 * 4, len(g["xs"]))] + [(z, knot, g["knot"][0] + ox, g["knot"][1] + q + oy)]
            for g in b["wraps"]:                             # 缠在扶手上的藤、挂着的辣椒：扶手拉到哪，它们跟到哪
                X, Y, w, h = g["cell"]; gx = g["at"][0]; k = 0.6 if g["on"] == "rail" else 1.0
                for i in range(0, w, 8):
                    if gx + i >= shown + 6: back.append((z, wrap[(X + i, Y, min(8, w - i), h)], gx + i + ox, g["at"][1] + rnd(dy(gx + i) * k) + oy))
        if F <= x0:                                          # 全落平了：照 hang.gd 停着的样子画，交过去的时候一个像素不跳
            hang_ = [(z, r.cell(np.full((q, 1, 4), (*bytes.fromhex(b["ink"][0][1:]), 255), np.uint8)), g["x"] + c + ox, t + rnd(dy(g["x"])) + oy) for g in b["dangle"] for c, (t, q) in enumerate(zip(g["tops"], g["ns"]))]
            return back + it + runs(deck, b["deck_c"], b["deck_top"], 0, x1 - x0, dy) + hang_
        # 西头挂着的三块旧板直到领板过来才逐块翻起，跟着绳子抖一下，藏进桥面底下。
        for x, j, k, n in ((x0 + 74, 2, 4, 3), (x0 + 92, 5, 3, 7), (x0 + 168, 9, 4, 5)):
            if F <= x: continue
            y = line(x) + dy(x) + 7
            lift = ease((x + 50 - F) / 50)
            length = rnd(n * (1 - lift))
            tilt = rnd(k * (1 - lift))
            front.append((z, knot, x + ox, y + oy))
            front.extend((z, dot, x + 1 + ox, y + 3 + q + oy) for q in range(length))
            front.append((z, flips[j][tilt], x - (0 if tilt == 4 else 3) + ox, y + 2 + length - 9 * lift + oy))
        for j, p in enumerate(b["planks"]):
            lead = F + (p[0] - x0); x = max(min(stack[j], lead), p[0]) if F < head else stack[j]
            free = min(max((stack[j] - x) / 26.0, 0.0), 1.0); f = 4 - int(round(free * 4)); im = r.cells[flips[j][f]]
            y = line(x) + dy(x) + (wild * 3.0 * math.sin(j * 1.9 + F * .09) if 0 < free and x > p[0] + .5 else 0)
            front.append((z, flips[j][f], x + ox, y - 1 + oy + (6 if f == 4 else 6 - f if f == 3 else 0) * (1 if f >= 3 else 0)))
        return back + it + front
    smooth = lambda v: (lambda k: k * k * (3 - 2 * k))(min(max(v, 0.0), 1.0))
    dust, bits = Dust(r, "top", [(196, 176, 128), (150, 130, 88)], 17), Bits(r, "top", [(150, 130, 88), (112, 94, 60)], 17)
    shut = [k for f in idle for k in [r.frame(look(head) + cong(f))] * HOLD3]
    tug = [1, 2, 2, 2, 3, 4, 4, 4, 5, 6, 6, 6, 6, 6, 6, 0]      # 她在对岸推了一把：绳子把他拖过去，他又坐回来
    no = [r.frame(look(head, lambda x: 4.0 * math.exp(-1.6 * t) * math.sin(math.tau * 1.4 * t - (x - x0) / 110) * min((x - x0) / 60, 1) * min(max((head + 40 - x) / 120, 0), 1)) + cong(tug[min(k // HOLD3, len(tug) - 1)])) for k in span(1.6) for t in [k * DT]]
    # 葱爷松手，疙瘩卡住，桥板顺绳滑过去。绳上的一抖先到西头，旧板会跟着跳起来。
    LET = len(see) * HOLD3 * DT; JAM = LET + let.index(let[4]) * HOLD3 * DT; A, B, UP = JAM + .1, 2.5, 5.2; sat = next(k for k, f in enumerate(let) if f == 19) + 2
    wait = max(int((UP - LET) / DT) // HOLD3 - sat, 0); man = see + let[:sat] + [let[sat]] * wait + let[sat:]; at = lambda t: cong(man[min(int(t / DT + .01) // HOLD3, len(man) - 1)]); LONG = len(man) * HOLD3 * DT
    go, t = [], 0.0
    while t < A + B:
        F = head - (head - x0) * ease((t - A) / B) ** .9 if t > A else head; run = t > A
        kick = 3.0 * math.exp(-9 * max(t - LET, 0)) if t > LET else 0.0      # 手一松，收着的那一摞先往下一沉
        def dy(x):
            # 承重绳两端钉死。绳波从东往西传，领板底下另有一小段起伏。
            lag = t - LET - (x1 - x) / 1480
            wave = 7 * math.sin(math.tau * 2.8 * lag) * math.exp(-3.5 * lag) if 0 < lag < 1 else 0
            ripple = (5 * math.exp(-max(x - F, 0) / 130) * math.sin((x - F) / 24 - t * 16)
                      * smooth((x - F + 200) / 200) if run else kick * smooth((x - head + 160) / 160))
            return (wave + ripple) * smooth((x1 - x) / 70) * smooth((x - x0) / 50)
        if run and int(t / DT) % 2 == 0: bits.drop(t, F + ox + 30, line(F) + oy + 10, 3, line(F) + oy + 180, 14)
        go.append(r.frame(look(F, dy, 1.0) + at(t) + bits.at(t))); t += DT
    end = t; r.cue += [[int(LET / DT), "rope_throw"], [int(JAM / DT), "wood_knock"], [int(A / DT), "wire_scrape"], *[[int((A + q) / DT), "tools_clink"] for q in (.5, 1.1, 1.7)], [len(go), "wood_knock"]]
    dust.puff(end, x1 + ox - 6, line(x1) + oy + 4, 16, 18, 0, 36); bits.drop(end, x1 + ox - 120, line(2480) + oy + 9, 26, line(2480) + oy + 200, 130)
    dust.puff(end, x0 + ox + 11, line(x0) + oy + 3, 11, 10, 16, 34, 1)
    bits.drop(end, x0 + ox + 18, line(x0) + oy + 8, 12, line(x0) + oy + 130, 14)
    while t < max(end + 1.5, LONG):
        a = t - end; dy = lambda x: 9.0 * math.exp(-2.6 * a) * math.sin(math.tau * 1.9 * a + (x1 - x) / 90) * math.sin(math.pi * min((x1 - x) / 420, (x - x0) / 180, .5))
        go.append(r.frame((look(x0, dy) if t < end + 1.2 else look(x0)) + at(t) + dust.at(t) + bits.at(t))); t += DT
    go.append(r.frame(look(x0) + cong(stool[0]))); assert man[-1] == stool[0]
    # 两头都有镜头。哪一拍漏掉一边，玩家都会看见整截桥凭空消失。
    for k in go:
        xs = r.frames[k][z][1::3]
        assert min(xs) <= x0 + ox + 1 and max(xs) >= x1 + ox - 24, (k, min(xs), max(xs))
    # 没打结他不肯：refuse 那几格，图没到先不出这一段，opens.gd 会拿 no 顶着
    if "refuse" in more: extra = dict(refuse=[k for f in more["refuse"] for k in [r.frame(look(head) + cong(f))] * HOLD3])
    else: extra = {}
    r.more.update(need="top_knot", refuse=dict(seq="refuse", who=[7861, -2429], say="cong_no", at=.35, look=1.3, till=2.6), say=[.5, "cong_go"], look_no=[7830, -2940])
    r.spots = [dict(kind="打结", flag="top_knot", at="sand_lg_kou/吊桥西头", tie=dict(post=[6499, -3053], sec=1.6, open="top_bridge")),
               dict(kind="叫他放绳", at="sand_lg_kou/吊桥西头", call=dict(after="top_knot", say=[.5, "cong_go", [7861, -3050]]), look=[6690, -3000], look_from=A - .7, look_till=A + B + .4)]      # 打完结站着就能喊，板一块块落到她跟前。镜头只往东挪一点，她还在画面里；葱爷在画外，话贴在右边
    r.more.update(look=[7830, -2940], look_from=LET + .5, look_till=4.5, dx=-30)      # 看他松手、坐倒，再抬头看桥，桥震完就低下来
    return r, dict(shut=shut, go=go, open=[k for f in stool for k in [r.frame(cong(f))] * HOLD3], no=no, **extra)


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
    top_bridge=(17, "叫他放绳", "sand_lg_kou/葱家门口", "sand_lg_kou/吊桥西头", ("sand_lg_kou/吊桥西头", "sand_lg_kou/吊桥东头")))


def main(only):
    more, p = {}, ROOT / "data/maps/sand_locks.json"
    if p.exists(): more = {a["flag"]: {k: v for k, v in a.items() if k.startswith("look") or k in ("need", "refuse", "say", "hang", "box", "dx", "wait", "early", "near", "light", "unlock", "startle")} for a in json.loads(p.read_text())["actions"] if "of" not in a}
    spots = {}
    if p.exists():
        for a in json.loads(p.read_text())["actions"]: "of" in a and spots.setdefault(a["of"], []).append({k: a[k] for k in ("kind", "dx", "try", "take", "look", "look_from", "look_till", "tie", "call", "at", "flag") if k in a and (k != "at" or "tie" in a or "call" in a) and (k != "flag" or "tie" in a)})
    for flag, do in DO.items():
        if only and flag not in only: continue
        reel, seqs = do(); reel.save(seqs); more[flag] = reel.more; spots[flag] = reel.spots
    book = dict(_comment="tools/locks_make.py 出的，别手改。堵着的路，只有新画面读（sand_new.json 的 locks）：locks = 哪条路堵着；actions = 站在哪按、动作在 data/locks/ 哪一份（写法看 scripts/opens.gd）；roads = 多出来的路口。编号和道理看 云/docs/砂岩星球/玩法_打通和时机.md 第三节",
                locks=[dict(no=no, a=cut[0], b=cut[1], requires=f) for f, (no, _, _, _, cut) in ROAD.items()]
                + [dict(no=7, a="sand_tukeng/坑壁梯顶", b="sand_tukeng/坑壁梯脚", requires="wet_ladder")]
                + [dict(no=7, a="sand_tukeng/坑壁梯顶", b=f"sand_tukeng/洞口台{k}", requires="wet_wall", bare=True) for k in "西东"],      # 湿印子：洞口那架梯子先收着（件.json 的 locked）。wet_wall 是闸板抬了没有，wet_ladder 是她头一回从洞里出来、把梯子放下去了没有，两样都归 wet_gate.gd 记
                actions=[dict(q, of=f) for f, qs in spots.items() for q in sorted((q for q in qs if "tie" in q or "call" in q), key=lambda q: "tie" not in q) for q in [dict(q) if "tie" in q else dict(q, flag=f)]]      # 打结、从对面叫他写在最前头：和「推推看」站在同一处，先轮到它们
                + [dict(at=at, flag=f, kind=word, other=other, reel=f"res://planets/data/locks/{f}.json", **more.get(f, {})) for f, (_, word, at, other, _) in ROAD.items()] + [dict(at=ROAD[f][2], flag=f, of=f, **q) for f, qs in spots.items() for q in qs if "tie" not in q and "call" not in q],
                roads=[dict(no=7, a="sand_tukeng/坑壁梯顶", b="sand_qu_x3/岔渠口", requires="wet_wall"),
                       dict(no=18, a="sand_yaopo/老窑井脚", b="sand_qu_x2/旧渠西头", requires="yao_lid_gone")])      # 大烟囱上那只飞碟给顶飞的时候冲开的砖墙（lid.gd）。它的总开关没开，这个标记就不会有，路口也就不通
    s = json.dumps({k: v for k, v in book.items() if not isinstance(v, list)}, ensure_ascii=False, indent=1)[:-2]
    for k in ("locks", "actions", "roads"): s += f',\n "{k}": [\n  ' + ",\n  ".join(json.dumps(q, ensure_ascii=False) for q in book[k]) + "\n ]"
    p.write_text(s + "\n}\n")


if __name__ == "__main__": main(sys.argv[1:])
