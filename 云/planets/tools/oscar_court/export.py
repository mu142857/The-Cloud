"""把街上那一段拆成层，写进 planets/art/oscar/law/court_*。cd planets/tools && python3 -B -m oscar_court.export
wall 后墙（门洞是空的）  columns 六根柱子和它们的影子  door 门里和两扇门五格  arms 闸杆两格（拦、放）  spill 门全开时台阶上的光
statue 像  beam 泛光灯打出来的一片（加亮）  way 地铁口的指路牌  folk 台阶上等着的人，一人一行  court.json 位置和格子，oscar_court/front.gd 从里面拿"""
import json, math, sys, time
import numpy as np
from PIL import Image
import oscar_law_gate as g
from . import wall as V, statue as ST, people as P, comp as Q
OUT = g.ROOT / "planets/art/oscar/law"; INFO = {}
DOOR = (V.C - 24, 62, V.C + 24, V.DECK); ARMS = (V.C - 26, 146, V.C + 26, V.DECK); SPILL = (V.C - 58, V.DECK, V.C + 58, V.FOOT)
def cut(a, box): x0, y0, x1, y1 = box; return a[y0 + V.OY:y1 + V.OY, x0 + V.OX:x1 + V.OX].copy()
def save(a, n, at=None, **k): Image.fromarray(a).save(OUT / f"court_{n}.png"); INFO[n] = {**({"at": [int(v) for v in at]} if at is not None else {}), **k}
def trim(a): ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())
def inside(a, k):
    """门里看得见的那一点：同一片灯光，里头是长廊的窗台、长凳和一盏灯，离得远，只有深浅"""
    from . import hall
    if "h" not in _c: h = np.array(hall.draw(people=False, hx=0)).astype(float).mean(-1)[88:196, 326:374]; _c["h"] = np.clip(h / h.mean(), .35, 2.2)
    m = np.zeros((108, 48), bool); m[:, 24 - (13, 15, 18, 20, 21)[k]:24 + (-1, 5, 12, 17, 20)[k]] = True; o = a.astype(float); o[..., :3] = np.where(m[..., None], np.floor(o[..., :3] * (.62 + .36 * _c["h"][..., None]) / 3 + .5) * 3, o[..., :3]); return np.clip(o, 0, 255).astype(np.uint8)
_c = {}
def walls():
    full = V.paint(arms="无"); bare = V.paint(arms="无", columns=False); d = (full != bare).any(-1); col = full * d[..., None]; hole = np.zeros(d.shape, bool); x0, y0, x1, y1 = DOOR; hole[y0 + V.OY:y1 + V.OY, x0 + V.OX:x1 + V.OX] = True; hole[140 + V.OY:, :x0 + 2 + V.OX] = False; hole[140 + V.OY:, x1 - 2 + V.OX:] = False
    bare[hole] = 0; col[hole] = 0; save(bare[:, :V.OX], "wall", (-V.OX, -V.OY)); c, x, y = trim(col); save(c, "columns", (x - V.OX, y - V.OY))
    op = [V.paint(arms="无", door=k) for k in range(1, 5)]; fr = [cut(full, DOOR)] + [inside(cut(a, DOOR), k + 1) for k, a in enumerate(op)]; save(np.hstack(fr), "door", DOOR[:2], cell=[48, 108]); save(cut(op[-1], SPILL), "spill", SPILL[:2])
    fr = []
    for w in ("拦", "放"): a, b = cut(V.paint(arms=w), ARMS), cut(full, ARMS); fr.append(a * (a != b).any(-1)[..., None])
    save(np.hstack(fr), "arms", ARMS[:2], cell=[52, 24])
    # 拼回去要和整张一格不差
    z = bare.copy(); k = col[..., 3] > 0; z[k] = col[k]; q = cut(z, DOOR); m = q[..., 3] == 0; q[m] = cut(full, DOOR)[m]; z[y0 + V.OY:y1 + V.OY, x0 + V.OX:x1 + V.OX] = q; print("拼回去差的像素", int((z[:, :V.OX] != full[:, :V.OX]).any(-1).sum()))
def beam():
    x0, x1, up = -270, -58, 64; v = Q.beam(x0, x1 - x0, Q.UP + 219)[Q.UP - up:]; a = np.zeros((*v.shape, 4), np.uint8); a[..., :3] = 58, 70, 74; a[..., 3] = np.round(v * 255); save(a, "beam", (x0, -up))
def way():
    """指路牌：和台阶口那块一样的墨绿搪瓷，顶上一道灯罩。箭头画在板上，字游戏里写"""
    w_, h_ = 82, 38; a = np.zeros((h_, w_, 4), np.uint8); L = np.zeros((h_, w_)); Y, X = np.mgrid[:h_, :w_]; ab = np.zeros((h_, w_, 2)) + g.GREEN; on = np.zeros((h_, w_), bool)
    m = (Y >= 6) & (X >= 2) & (X < w_ - 2); L[m] = (.19 - .05 * (Y - 6) / 32)[m]; k = m & ((X - 2) * .5 + (Y - 6) < 5); L[k] += .02; L[m & (X == 2)] = .12; L[m & (Y == h_ - 1)] = .1; L[m & (X == w_ - 3)] = .25; on |= m
    k = (Y >= 2) & (Y < 6); L[k] = .2; L[Y == 2] = .28; on |= k; k = (Y == 6) & (X > 4) & (X < w_ - 5); L[k] = .44; ab[k] = g.COOL
    for x in (12, w_ - 14): k = (Y < 2) & (X >= x) & (X < x + 2); L[k] = .2; on |= k; k = (Y >= 9) & (Y < 11) & (X >= x - 6) & (X < x - 4); L[k] = .27
    r = np.random.default_rng(4)
    for x, y in ((74, 33), (7, 34), (69, 12)): k = m & (np.hypot((X - x) / 2.6, (Y - y) / 1.8) < 1); L[k] = .13; ab[k] = g.city._ab(.03, 52)
    for i in range(7): k = (np.abs(Y - 21) <= i) & (X == 8 + i) if i < 6 else (np.abs(Y - 21) <= 1) & (X >= 13) & (X < 21); L[k] = .47; ab[k] = g.city._ab(.012, 130)
    a[..., :3] = np.floor(g.city._rgb(np.dstack([L, ab])) + .5) if hasattr(g.city, "_rgb") else np.floor(P.rgb(np.dstack([L, ab])) + .5); a[..., 3] = on * 255; save(a, "way", (172, 90))
# ---------------------------------------------------------------- 等着的人
from oscar_terminal import folk
R = lambda y, a, b: min(1, max(0, (y - a) / (b - a)))
BR = (0, .55, 1, .55); SH = (.5, 1, 1, 1, .5, 0); QK = (1, -1, 1, -1, .6, 0)
def breath(b, a, z): return lambda x, y: (0, b * 1.1 * R(y, a, z))
def frames(who, move, base=None, flip=False, **o):
    """四格喘气、六格换脚、六格抖雨。move(段, 第几格) 返回 f(x, y) 或 (画法参数, f)"""
    fr = []
    for part, n in (("喘", 4), ("换", 6), ("抖", 6)):
        for i in range(n):
            r = move(part, i); k, f = r if isinstance(r, tuple) else ({}, r); c = base(**k); c = folk.move(c, f) if f else c; fr.append(c.flip() if flip else c)
    return fr
def mossling(p, i):
    if p == "喘": return breath(BR[i], 4, 16)
    if p == "换": s = SH[i]; return lambda x, y: (s * 1.6 * R(y, 6, 34), s * 1.2 * (x < -6) * R(y, 12, 3))                 # 屁股挪一挪，树苗跟着歪
    s = QK[i]; return lambda x, y: (s * 1.4 * R(y, 26, 40), 0)
def sleeper(p, i):
    if p == "喘": return lambda x, y: (0, BR[i] * 1.6 * R(y, 3, 12) * (x < 14))
    if p == "换": s = SH[i]; return lambda x, y: (-s * 1.6 * (x < 12) * R(y, 1, 5) * R(-x, -12, 20), 0)                 # 在睡袋里蜷一下
    s = QK[i]; return lambda x, y: (s * 1.1 * (y > 20), 0)                                                              # 耳朵甩水
def snail(p, i):
    if p == "喘": return dict(eye=(0, 0, 1, 1)[i]), breath(BR[i], 6, 20)
    if p == "换": s = SH[i]; return dict(eye=1), lambda x, y: (s * 2.2 * R(x, 2, 14) * (y < 44), 0)                       # 往前伸一伸脖子
    return dict(shy=(1, 2, 2, 2, 1, 0)[i]), None                                                                       # 雨点打在眼睛上，缩回去
def stilt(p, i):
    if p == "喘": return breath(BR[i], 36, 50)
    if p == "换": s = SH[i]; return lambda x, y: (s * 1.5 * R(y, 18, 40), s * 4 * (x < 1.5) * R(y, 30, 12) * (y < 30))         # 换一只脚站
    s = QK[i]; return lambda x, y: (s * 1.6 * R(y, 70, 88), 0)
def toad(p, i):
    if p == "喘": return breath(BR[i], 14, 26)
    if p == "换": s = SH[i]; return lambda x, y: (s * 1.3 * R(y, 13, 30), 0)
    s = (1, 0, 1, 0, 1, 0)[i]; return lambda x, y: (0, s * 1.2 * (x > 4) * (18 < y < 30))                                 # 织两针
def crab(p, i):
    if p == "喘": return {}, breath(BR[i], 24, 32)
    if p == "换": return dict(clawl=(1, 2, 3, 3, 1, 0)[i], look=(0, -1, -1, -1, 0, 0)[i]), None
    return dict(shy=(1, 2, 3, 3, 1, 0)[i]), None
PEOPLE = (("mossling", mossling, lambda **k: P.who("mossling", sit=(4, 9), **k), False, -630, 182), ("sleeper", sleeper, lambda **k: P.sprite(P.sleeper), False, -585, 194), ("snail", snail, lambda **k: P.who("snail", **k), False, -624, 212),
          ("stilt", stilt, lambda **k: P.who("stilt"), True, -424, 176), ("toad", toad, lambda **k: P.sprite(P.toad), True, -376, 188), ("crab", crab, lambda **k: P.who("hermit_sit", **k), True, -346, 206))
def people():
    rows = []
    for n, mv, base, flip, x, y in PEOPLE:
        s = [P.street(c, x, y) for c in frames(n, mv, base, flip)]; X, Y = s[0][1:]; al = np.any([q[0][..., 3] > 0 for q in s], 0); ys, xs = np.nonzero(al); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        save(np.hstack([q[0][y0:y1, x0:x1] for q in s]), "folk_" + n, (X + x0, Y + y0), cell=[int(x1 - x0), int(y1 - y0)], feet=y); print(n, x1 - x0, y1 - y0, "脚底动了" if any((q[0][y1 - 1] != s[0][0][y1 - 1]).any() for q in s[:4]) else ""); rows.append(n)
    a, X, Y = P.street(P.sprite(P.files, n=6, seed=8), -408, 206); a, x, y = trim(a); save(a, "folk_files", (X + x, Y + y), cell=[a.shape[1], a.shape[0]], feet=206); INFO["folk"] = rows + ["files"]
def main():
    t = time.time(); walls(); a, at = ST.image(); a, x, y = trim(a); save(a, "statue", (at[0] + x, at[1] + y)); beam(); way(); people(); INFO["treads"] = V.TREADS; INFO["stair"] = V.STAIR; INFO["door"]["x"] = V.C; INFO["sign"] = list(V.SIGN)
    (OUT / "court.json").write_text(json.dumps(INFO, ensure_ascii=False, indent=1) + "\n"); print(round(time.time() - t, 1), "秒")
if __name__ == "__main__": main()
