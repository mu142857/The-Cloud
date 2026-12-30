"""候车厅横着走一段：python -B -m oscar_terminal.preview。不开引擎，用 shot2.view() 一格一格拼，主角的触手照 hero.gd 走。
出 定调/二_走动预览.gif、二_走动_几个机位.png，并查两遍视差：一遍沿镜头每一格算每层挪了多少，一遍从拼好的画面里量真挪了多少。"""
import numpy as np
from PIL import Image, ImageDraw
from . import shot2 as S, hero as HE
from .make import OUT
from .review import FT
LO, HI, X0, X1, FPS = 1090, 1400, 104, 596, 24
def cam(x): return int(min(HI, max(LO, round(x) + S.OX - 210)))
def walk():
    h = HE.stand(X0, S.FL2, False, S.ground); out = []
    for f in range(12 + 24 * 9):
        h.dir = 1 if f >= 12 and h.x < X1 else 0
        for _ in range(2): h.step(1 / 48)
        out.append((cam(h.x), S.view(cam(h.x), h).convert("RGB")))
        if h.x >= X1 and f > 40 and abs(h.vel) < 1: break
    return out + [out[-1]] * 14
def math_check():
    """镜头每走一格：不许反着走，不许比前面的层快，不许一下跳两格以上；倍率从后往前一层比一层大"""
    k = list(S.RATE); bad = []; r = list(S.RATE.values()); tot = {n: 0 for n in k}
    if r != sorted(r) or len(set(r)) != len(r): bad.append("倍率没有从后往前一层比一层大")
    for way in (1, -1):
        c = range(LO, HI + 1)[::way]
        for a, b in zip(c, c[1:]):
            for n in k:
                m = S.off(n, b) - S.off(n, a); tot[n] += abs(m) / 2
                if m * way > 0: bad.append(f"{n} 在镜头 {b} 反着走")
                if abs(m) > (2 if n == "前" else 1): bad.append(f"{n} 在镜头 {b} 跳了 {m}")
    for n, q in zip(k, k[1:]):
        if tot[n] >= tot[q]: bad.append(f"{n} 比 {q} 走得多")
    return bad, {n: round(v / (HI - LO), 3) for n, v in tot.items()}
def seen_check(fr):
    """从画面里量：取玻璃上段（星）、玻璃下段（楼和车）、墙，前后两帧错开多少格最对得上。前景从那一层的像素认"""
    o = S.layers(); W = np.array(o["墙"])[..., 3] == 0; F = np.array(o["前"])[..., 3] > 0; get = {}
    for c, im in fr: get.setdefault(c, np.array(im).astype(int).sum(2))
    cs = sorted(get); res = {}
    def mask(M, n, c): x = np.arange(480) - S.off(n, c); g = np.zeros((270, 480), bool); q = (x >= 0) & (x < M.shape[1]); g[:, q] = M[:, x[q]]; return g
    R_ = np.array(o["反光"])[..., 3] > 0
    for n, y0, y1, step in (("天", 0, 60, 60), ("城", 96, 152, 40), ("墙", 158, 200, 24), ("前", 232, 270, 24)):
        got = []
        for a in cs[::6]:
            b = min(cs, key=lambda q: abs(q - a - step))
            if b - a < step * .7: continue
            G = [(mask(F, "前", c) if n == "前" else (~mask(F, "前", c)) & ((mask(W, "墙", c) & ~mask(R_, "墙", c)) if n in "天城" else ~mask(W, "墙", c))) for c in (a, b)]; best = None
            for s in range(-10, 46):
                P, Q = get[a][y0:y1, max(0, s):480 + min(0, s)], get[b][y0:y1, max(0, -s):480 - max(0, s)]; w = G[0][y0:y1, max(0, s):480 + min(0, s)] & G[1][y0:y1, max(0, -s):480 - max(0, s)]
                if w.sum() < 200: continue
                e = (np.abs(P - Q)[w] > 24).mean(); best = min(best or (9, 0), (e, s))
            if best and best[0] < .12: got.append((b - a, best[1]))
        res[n] = (len(got), round(sum(s for _, s in got) / max(1, sum(d for d, _ in got)), 3), sum(s < 0 for _, s in got))
    return res
if __name__ == "__main__":
    fr = walk(); ims = [im for _, im in fr]; pal = Image.new("RGB", (480 * 4, 270)); [pal.paste(ims[int(i * (len(ims) - 1) / 3)], (i * 480, 0)) for i in range(4)]; pal = pal.quantize(255, dither=0)
    q = [im.quantize(palette=pal, dither=0) for im in ims]; q[0].save(OUT / "二_走动预览.gif", save_all=True, append_images=q[1:], duration=40, loop=0, optimize=False)
    big = [im.resize((960, 540), 0) for im in q]; big[0].save(OUT / "二_走动预览_2倍.gif", save_all=True, append_images=big[1:], duration=40, loop=0, optimize=False)
    pick = [0, len(fr) // 3, len(fr) * 6 // 11, len(fr) - 1]; o = Image.new("RGB", (966, 588), (16, 16, 18)); d = ImageDraw.Draw(o); d.fontmode = "1"
    for i, k in enumerate(pick): x, y = i % 2 * 486, i // 2 * 294; d.text((x + 4, y + 4), f"镜头 {fr[k][0]}", font=FT, fill=(226, 222, 204)); o.paste(ims[k], (x, y + 24))
    o.save(OUT / "二_走动_几个机位.png"); bad, t = math_check(); print(len(fr), "帧，镜头", fr[0][0], "到", fr[-1][0]); print("算出来每层是墙的几倍", t); print("画面里量出来（量了几对，几倍，反着的几对）", seen_check(fr)); print("\n".join(bad) or "没有反着走的，没有比前面快的，没有跳的")
