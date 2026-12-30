"""探监区 · 红砖成品：站内图层、地铁进站那一屏、窗外的颜色（2026-12-30，作者选了乙，「整面暗红砖换进游戏，地铁进站那屏一起换」）。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_visit_brick.py       写 art/oscar/station/visit/；后面加「图」写 docs/奥斯卡探监区/ 的交图
    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_metro_art.py visit ride   写地铁那几张

色阶、电话间、窗、柜台借 oscar_visit_tone.py；这里只重排砖、加踢脚、把窗外拆成层。
窗外五层（天、楼脊、远楼、中楼、监楼）只存「第几档」，颜色在 metro/lut_visit.png 里，和地铁别的站一样；
站内的图也从这两样拼出来，所以车停稳那一屏和站台开场是同一套图，换场景不跳。作者的 art/city/ 只读。
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image

import oscar_visit_tone as t

art, pv, kit, W, H, X, Y = t.art, t.pv, t.kit, t.W, t.H, t.X, t.Y
OUT = art.OUT / "visit"
BW, BH, TOP = 12, 5, 12                                               # 一块砖连缝 12×5，第一皮从 12 起
FOOT = 197                                                            # 踢脚上沿，正好在一皮砖的缝上

# ---------------------------------------------------------------- 砖

WALLS = [(0, 366), (366, 400), (400, 634), (634, 662), (662, 944), (944, 966), (966, 1354), (1354, 1374), (1374, 1440)]      # 一段一段砌，墩子和墙各砌各的
HOLES = [(418, 616, 72, 160), (704, 948, 26, 173)] + [(966 + i * 130 + a, 966 + i * 130 + b, 58, 208) for i in range(3) for a, b in ((-9 if i else 0, 9), (121, 130))]      # 窗框、电话间的隔板：砖到这里收头
HOLES += [(966 + i * 130 + 38, 966 + i * 130 + 121, 88, 150) for i in range(3)]
# 砖缝淡掉的几片：人站的地方、看点后面。柜台左右、三号机四周不放。 (中心 x, y, 半宽, 半高)
CALM = [(183, 186, 190, 14), (383, 96, 26, 46), (548, 28, 62, 13), (648, 160, 22, 36), (684, 62, 30, 26), (682, 176, 34, 26), (846, 188, 92, 16), (955, 104, 18, 58),
        (1012, 184, 52, 20), (1040, 72, 40, 12), (1176, 180, 48, 20), (1124, 74, 24, 13), (1364, 116, 16, 52)]


def courses():
    """每一格属于哪块砖：这块砖的左沿、右沿。一段墙里从头砌起，奇数皮先放半块；收头不够 4 格的并进前一块，不留碎渣。"""
    lo, hi = np.zeros((H, W), int), np.zeros((H, W), int)
    for y in range(TOP, H, BH):
        cut = sorted({v for a in WALLS for v in a} | {v for a, b, y0, y1 in HOLES if y < y1 and y + BH > y0 for v in (a, b)})
        for a, b in zip(cut, cut[1:]):
            q = list(range(a + (6 if (y - TOP) // BH % 2 else BW), b, BW))
            while q and b - q[-1] < 4: q.pop()
            for u, v in zip([a] + q, q + [b]): lo[y:y + BH, u:v] = u; hi[y:y + BH, u:v] = v
    return lo, hi


def calm(cx, cy):
    """这块砖在不在安静的那几片里：边是砖和砖交错的，不是一刀切。"""
    j = np.random.default_rng(11).random((60, W))[(cy.astype(int) - TOP) // BH, cx.astype(int)]
    n = t.RAGGED[cy.astype(int), cx.astype(int)]
    return np.any([np.abs((cx - x) / a) ** 2.6 + np.abs((cy - y) / b) ** 2.6 + (n - .5) * 1.1 + (j - .5) * .35 < 1 for x, y, a, b in CALM], 0)


def bricks():
    w = t.Wall(); g = w.g; lo, hi = courses(); row = np.clip((Y - TOP) // BH, 0, 59); iny = (Y - TOP) % BH
    r = np.random.default_rng(3); v, v2 = r.random((60, W))[row, lo], r.random((60, W))[row, lo]
    cx, cy = (lo + hi) / 2, np.maximum(TOP, TOP + (Y - TOP) // BH * BH + 2.); quiet = calm(np.minimum(cx, W - 1), np.minimum(cy, H - 1))
    seam = (X == hi - 1) & ~np.isin(hi, [q for a in WALLS for q in a] + [q for a in HOLES for q in a[:2]]) | (iny == BH - 1)
    tone = np.select([v < .13, v < .3, v > .93, v > .74], [-1.7, -.8, 1.7, .8], 0)
    field = np.zeros((H, W))
    for _ in range(120): field[w.blob(g.uniform(0, W), g.uniform(12, 208), g.uniform(14, 54), g.uniform(8, 26))] += g.choice((-1, 1))
    field = np.clip(field, -1, 1) * .45
    w.m[:] = "brick"; w.l[:] = 5.7 + tone + field
    full = field >= 0
    k = seam & (full | (v2 < .25)); w.m[k] = "mortar"; w.l[k] = 4.75 + field[k] * .67
    k = seam & ~(full | (v2 < .25)); w.l[k] = 5.2 + field[k]
    k = ~seam & (iny == 0) & (v2 > .72); w.l[k] += .9
    k = ~seam & (iny == BH - 2) & (v2 > .72); w.l[k] -= .8
    k = ~seam & (v2 < .05); w.l[k] -= 1.2
    # 安静的几片：缝被灰抹平了，几块砖并成一大块，只剩零星一两块看得出来
    big = np.zeros((H, W))
    for x, y, a, b in CALM:
        for _ in range(4): big[w.blob(x + g.uniform(-a, a) * .7, y + g.uniform(-b, b) * .7, a * g.uniform(.3, .6), b * g.uniform(.4, .8), 7)] += g.choice((-.5, .5))
    k = quiet & (v2 < .82); w.m[k] = "brick"; w.l[k] = 5.55 + field[k] * .6 + np.clip(big, -.5, .5)[k] + tone[k] * .12
    k &= (seam & (v > .62)); w.l[k] -= .75                             # 零星留几道浅缝，只暗一档
    # 窗上头立着砌的一皮砖，上下都落在横缝上
    for x0, x1, y, h in ((410, 624, 72, 6), (700, 952, 17, 9)):
        k = t.box(x0, y, x1 - x0, h); e = (X - x0) % 6; q = r.random(400)[np.clip((X - x0) // 6, 0, 399)]
        w.m[k] = "brick"; w.l[k] = (6.4 + np.select([q < .25, q > .75], [-.9, .9], 0))[k]; k &= (e == 5) | (Y == y + h - 1); w.m[k] = "mortar"; w.l[k] = 4.7
    # 后来补的砖：新一点、齐；几处直接抹了水泥
    for x, y, a, b in ((690, 86, 16, 14), (406, 156, 7, 20), (596, 38, 32, 12), (955, 130, 12, 20), (1326, 186, 22, 9)):
        k = (np.abs(cx - x) < a) & (np.abs(cy - y) < b) & (Y >= TOP); q = k & ~seam; w.m[k] = "brick"; w.l[q] = 6.6 + (v[q] - .5) * .8; q = k & seam; w.m[q] = "mortar"; w.l[q] = 5.5
    for x, y, a, b in ((690, 118, 9, 13), (1022, 186, 12, 9), (1188, 176, 13, 8), (476, 33, 18, 7)):
        k = t.chip(x, y, a, b, 4, 1.1); w.m[k] = "mortar"; w.l[k] = 4.9 + (t.RAGGED[k] - .5) * 2.4
        e = k & ~np.roll(k, 1, 0); w.l[e] += 1; e = k & ~np.roll(k, -1, 0); w.l[e] -= 1.2
    t.daylight(w)
    for x in g.integers(392, W, 40): w.streak(int(x), 14, int(g.integers(30, 130)), int(g.integers(3, 9)), -.9)
    for x in g.integers(392, W, 26):                                  # 返碱
        y = int(g.integers(176, 194)); k = w.blob(int(x), y, g.uniform(7, 20), g.uniform(3, 8)); w.l[k] += .6; w.l[k & (w.m == "mortar")] += 1
    for x, y in ((404, 60), (694, 44), (956, 70), (1362, 60)): t.crack(w, x, y, 34, x % 2)
    # 墙脚的阴影：主角的红触手站在这儿，墙要沉下去
    d = t.rag(np.random.default_rng(9), 1.5, 30)[None]
    for y, q in ((184, -.6), (190, -.9), (194, -1.)): w.l[Y >= y + d] += q
    return w.rgb()


def skirt(p, x, w):
    """墙脚一道旧铁踢脚：上沿一道窄亮边，面是暗的。"""
    K = t.IRON
    p.r(x, FOOT, w, 208 - FOOT, K[3]); p.r(x, FOOT, w, 1, K[7]); p.r(x, FOOT + 1, w, 1, K[4]); p.r(x, 206, w, 2, K[1])
    for u in range(x + 20, x + w - 4, 56): p.r(u, FOOT + 1, 1, 9, K[1]); p.r(u + 1, FOOT + 1, 1, 9, K[5])


_made = {}


def stage():
    """(墙, 站厅整张, 盖在站台上的人前面的墩子)"""
    if "s" not in _made: w = bricks(); _made["s"] = (w, *t.stage("乙", w, skirt))
    return _made["s"]


# ---------------------------------------------------------------- 窗外

STEP = .024
NAMES = ["sky", "ridge", "far", "midfar", "mid"]                      # mid 就是监楼那一层
WIDE = 960


def _raw(n):
    if n == "mid": return t.raw(art.yard)
    a = pv.load(f"art/city/{n}.png"); a = np.concatenate([a[40:], np.repeat(a[-1:], 40, 0)])      # 镜头高度和法务部一样，往上 40
    return np.tile(a, (1, WIDE // a.shape[1], 1))


def outside():
    """五层窗外：({名字: 档位图}, 每层每行正中那一档多亮, 亮窗的两种颜色)。红 = 第几档，绿 = 窗号，蓝 = 暗一点的那种窗。"""
    if "o" in _made: return _made["o"]
    idx, base, lit = {}, {}, {}
    for n in NAMES:
        a = _raw(n); v = pv.View(); v.a = a[..., :3].astype(float); t.outdoors(v)
        l = kit.lab(v.a.reshape(-1, 3))[:, 0].reshape(H, WIDE); on = a[..., 3] > 0
        m = np.array([np.median(l[y][on[y]]) if on[y].any() else np.nan for y in range(H)]); ok = ~np.isnan(m); m = np.interp(range(H), np.nonzero(ok)[0], m[ok])
        m = np.convolve(np.pad(m, 8, "edge"), np.ones(17) / 17, "valid"); base[n] = b = np.round(m / STEP) * STEP
        d = np.round((l - b[:, None]) / STEP).astype(int); hot = on & (d > 6)
        lit[n] = np.array([[np.median(l[y][hot[y] & q]) if (hot[y] & q).any() else b[y] + .17 for q in (l[y] >= np.median(l[y][hot[y]]) if hot[y].any() else hot[y], l[y] < np.median(l[y][hot[y]]) if hot[y].any() else hot[y])] for y in range(H)])
        c = np.zeros((H, WIDE, 4), np.uint8); c[..., 0] = np.clip(8 + d, 1, 14) * 16 + 8; c[..., 3] = 255
        c[hot, 1] = 1; c[..., 2] = np.where(hot & (np.abs(l - lit[n][:, :1]) > np.abs(l - lit[n][:, 1:])), 255, 0); c[~on] = 0; idx[n] = c
    _made["o"] = idx, base, lit
    return _made["o"]


def grey(l): l = np.asarray(l, float); return np.floor(kit.rgb(np.stack([l, np.full_like(l, -.006), np.full_like(l, -.002)], -1)) + .5)


def table():
    """颜色表的左半张（270 × 16 档 × 6 层）：灰白的雾，没有红。最后一层是路边的电杆，近，暗。"""
    _, base, lit = outside(); o = np.zeros((H, 96, 4), np.uint8); o[..., 3] = 255
    for i, n in enumerate(NAMES + ["pole"]):
        b = base[n] if n != "pole" else np.full(H, .27)
        for v in range(16):
            l = b + (v - 8) * (STEP if n != "pole" else .018)
            if n != "pole" and v in (15, 0): l = lit[n][:, 0 if v else 1]
            o[:, i * 16 + v, :3] = grey(np.maximum(l, .04))
    return o


def front(): return t.lift(t.raw(art.visit_front), 1.1, (15, 18, 20))


def painted(n):
    """站内用的那张：同一张档位图，查同一张颜色表。"""
    import oscar_metro_art as metro
    return metro.paint(outside()[0][n], table(), n, 1.0)


# ---------------------------------------------------------------- 地铁进站

def platform():
    """车停稳时屏幕左沿对着第 420 列，往右 480 格就是站台开场那一屏。车顶以上（y < 85）原样照搬；
    底下露天那段站内是轨道沟，从车里看出去换成矮砖墙和站台。右头接完登记窗口收在一根墩子上。"""
    w, a, n = stage(); full = np.where(n[..., 3:] > 0, n, a); o = np.zeros((H, WIDE, 4), np.uint8); K = t.IRON
    q = art.Art(W); q.a[:] = full; open_ = t.box(0, 85, 366, H) & ~(n[..., 3] > 0); q.a[open_ & (Y < 208)] = 0
    f = np.dstack([t.lift(t.raw(art.fence), 1.3, (22, 24, 25))[:, :W], ]); k = open_ & (Y >= 100) & (Y < 158); u = np.zeros_like(q.a); u[:, :f.shape[1]] = f; q.a[k] = u[k]
    k = open_ & (Y >= 158) & (Y < 208); q.a[k, :3] = np.clip(w[k] * .92, 0, 255); q.a[k, 3] = 255
    with t.Patched():
        g = art.Art(W)
        g.r(0, 155, 366, 5, K[6]); g.r(0, 155, 366, 1, K[12]); g.r(0, 159, 366, 1, K[2]); skirt(g, 0, 366)
    k = open_ & (g.a[..., 3] > 0); q.a[k] = g.a[k]
    for y, d in ((160, .6), (161, .8)): q.a[y, :366, :3][open_[y, :366]] = (q.a[y, :366, :3][open_[y, :366]] * d).astype(np.uint8)
    q.a[208:, :366] = a[208:, :366]; q.a[208:215, 14:26] = n[208:215, 14:26]
    full = q.a
    f = front(); k = (f[..., 3] > 0)[:85, :480]; full[:85, :480][k] = f[:85, :480][k]      # 柱子顶上的喇叭：站内是近景那层，开场正好在这儿
    o[:, 54:420] = full[:, :366]; o[:, 20:54] = full[:, 366:400]; o[:, 420:900] = full[:, :480]
    o[:, 900:956] = full[:, 606:662]; o[45:76, 900:906] = full[45:76, 584:590]
    wait = pv.load(pv.D + "people/wait.png")
    for who, x, flip in (("toad_box", 174, 0), ("hare", 300, 1), ("tortoise", 560, 0), ("mice", 690, 1), ("ibex", 880, 0)):
        c = wait[pv.Folk.WAIT[who][0] * 100:][:100, :112]; c = t.pv.cloth(c, *t.DYE[who]); c = c[:, ::-1] if flip else c
        d = o[122:222, x - 56:x + 56]; k = c[:d.shape[0], :d.shape[1], 3] > 0; o[222:224, x - 14:x + 14, :3] = o[222:224, x - 14:x + 14, :3] // 3; d[k] = c[:, :d.shape[1]][k]
    return o


# ---------------------------------------------------------------- 写

def yard_folk():
    """放风的人：原来乘 (.40, .42, .44) 压黑，再换到同一片雾里。乘法提不亮，所以另存一张。"""
    a = pv.load(pv.D + "people/yard.png"); g = a[..., :3] * np.array((.40, .42, .44)); v = pv.View(); v.a = np.zeros((H, W, 3)); o = a.copy()
    for y in range(a.shape[0]):                                       # 雾按高度算：第 r 行的人脚踩在 145
        v.a[:] = 0; v.a[135 + y % 11, :a.shape[1]] = g[y]; t.outdoors(v); o[y, :, :3] = v.a[135 + y % 11, :a.shape[1]]
    return o


def layers():
    _, back, near = stage(); put = {n if n != "mid" else "yard": painted(n) for n in NAMES}
    put.update(stage=back, near=near, fence=t.lift(t.raw(art.fence), 1.3, (22, 24, 25)), front=front(), walkers=yard_folk(), kiosk=t.tint_kiosk("kiosk"), reader=t.tint_kiosk("reader"))
    for n, a in put.items():
        a = np.asarray(a).astype(np.uint8).copy(); a[a[..., 3] == 0] = 0; Image.fromarray(a).save(OUT / (n + ".png"))


# ---------------------------------------------------------------- 交图

DOC = t.ROOT / "docs/奥斯卡探监区"


def sheets():
    """整站长图、三屏和定调乙并排、列车进站停稳前后、沿路走着看。都是离线拼的。"""
    from PIL import ImageDraw
    import oscar_metro_preview as m
    def grid(rows, cols, path, k=2):
        w, h = 480 * k, 270 * k; o = Image.new("RGB", (cols * (w + 10) + 10, -(-len(rows) // cols) * (h + 34) + 10), (20, 20, 22)); d = ImageDraw.Draw(o); d.fontmode = "1"
        for i, (n, im) in enumerate(rows): x, y = 10 + i % cols * (w + 10), 10 + i // cols * (h + 34); d.text((x, y + 10), n, font=pv.FONT, fill=(214, 214, 214), anchor="lm"); o.paste(im.convert("RGB").resize((w, h), 0), (x, y + 24))
        o.save(DOC / path)
    o = Image.new("RGB", (W, H))
    for x in range(0, W, 480): o.paste(pv.visit(x, 705 if x == 480 else None, front=634 + x - 480, dark=0), (x, 0))
    o.save(DOC / "红砖_整站.png")
    grid([q for n, c, h in t.SHOTS for q in (("定调乙　" + n, Image.open(t.DOC / f"{t.NAME['乙']}_{n}.png")), ("游戏图层　" + n, pv.visit(c, h)))], 2, "红砖_三屏对定调.png")
    T = m.D["total"]; a = [(f"商业城 → 探监区　停稳前 {q} 秒", m.frame("central", "visit", T - q, hx=330)) for q in (2.6, 1.6, .8)]
    a += [("停稳", m.frame("central", "visit", T, hx=330)), ("开门", m.frame("central", "visit", T + .9, hx=330)), ("站台开场", pv.visit(0, 312))]
    a += [(f"探监区 → 商业城　开出 {q} 秒", m.frame("visit", "central", q, hx=330)) for q in (0, 1.2, 2.)]
    grid(a, 3, "红砖_列车进站停稳前后.png")
    grid([(f"主角 x {x}", pv.visit(min(960, max(0, x - 240)), x, t=x / 90)) for x in range(312, 1330, 92)], 3, "红砖_沿路走.png")


if __name__ == "__main__":
    sheets() if "图" in sys.argv else layers()
