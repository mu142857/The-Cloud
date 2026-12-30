"""整栋长图：六层按 layout.py 的高度摞起来，厅和电梯间都是正面看过去的样子，层和层之间露出电梯井。
2、4 两层比一屏高，上半截（走路时看不见，坐电梯从小窗里看得见）在这里画；和下半截隔着一道真的横梁。  python -B -m oscar_terminal.whole"""
from .halls import *
from .halls import _h
from .things import bell
from .floors import strip, pipe
from . import trip as T
from .layout import TOP, BOTTOM
MOUT = HE.ROOT / "docs/奥斯卡折跃站/整层"
def beam_(c, y, h=14, l=3.6, seed=0):
    band(c, 0, c.w, y, h, l, seed, 6); hbar(c, 0, c.w, y + h - 3, 2, 4.4)
def up4():
    """候车厅上半截：高窗到顶，半圆的窗头，吊灯的绳子一直拉到天花板"""
    n = LAY[4]["h"] - FL; s = hall(4); w = s.w; c = K(w, n + 8); f = V.cuts(w, 96, 71); face(c, 0, 0, w, n, 4.0, 72, fall=(-1.1, -.5), cut=f, wave=30); g = K(w, n + 8); g.rect(0, 0, w, n, "night", 1); arch = np.zeros((n + 8, w), bool)
    for i in range(6): a, b = 36 + i * 124, 126 + i * 124; m = (a + b) / 2; o = c.disc(m, 66, 51, 43) & (c.Y < 66); c.put(o, "stone", 3.6); window(c, a, b, 66, n - 14, g, 3, (100,)); q = c.disc(m, 66, 45, 37) & (c.Y < 66); c.put(q, "night", 1, 0); [vbar(c, round(m + v) - 1, 66 - round(37 * math.sqrt(1 - (v / 45) ** 2)), 66, 2, 2.6) for v in (-15, 15)]; e = q & ~c.disc(m, 66, 43, 35); c.put(e, "brass", 2.6); hbar(c, a, b, 64, 3, 3.4); k = c.area([(m - 7, 14), (m + 8, 14), (m + 5, 32), (m - 5, 32)]); c.round(k, "stone", 4.2, 2)
    m = s.lob + 240; o = c.disc(m, 118, 107, 87) & (c.Y < 118); c.put(o, 'stone', 3.6); q = c.disc(m, 118, 100, 80) & (c.Y < 118); c.put(q, 'night', 1, 0); c.put(q & ~c.disc(m, 118, 98, 78), 'brass', 2.6); [vbar(c, round(m + v) - 1, round(118 - 80 * math.sqrt(1 - (v / 100) ** 2)), 118, 2, 2.6) for v in (-62, -22, 22, 62)]; z = c.disc(m, 118, 52, 42) & ~c.disc(m, 118, 50, 40) & (c.Y < 118); c.put(z, 'brass', 2.8); c.rect(m - 112, 118, m + 112, 122, 'stone', 4.8); c.ny[118, m - 112:m + 112] = -1; c.shade(c.box(m - 110, 122, m + 110, 127), -1); k = c.area([(m - 8, 28), (m + 9, 28), (m + 6, 46), (m - 6, 46)]); c.round(k, 'stone', 4.2, 2)
    glass = (c.k == 0) & (c.m == M["night"]); band(c, 0, w, 0, 9, 3.4, 74); beam_(c, n - 12, 12, 3.6, 75); V.seep(c, 800, 12, 80, 5, 3); V.seep(c, 1120, 12, 90, 5, 4); V.crack(c, [(980, 10), (975, 34), (982, 58), (977, 80)], 4); V.fine(c)
    light(c, [Light(g_.x, g_.y + n, g_.p, g_.r, g_.z, g_.tint, g_.cone, .3, g_.wide) for g_ in s.L], *V.FACE[4]); corners(c, .6, 350, n + 40); c.m[glass] = 0; [vbar(c, x, 9, n, 1, 3, "iron") for x in (346, 830, s.lob + 120, s.lob + 372, 508, 573)]; return c.image().crop((0, 0, w, n)), n
def up2():
    """接收大厅上半截：接收管从井里横着出来，拐下来接到机器头上；墙上三扇半圆的高窗"""
    n = LAY[2]["h"] - FL; s = hall(2); w = s.w; c = K(w, n + 60); face(c, 0, 0, w, n, 4.1, 81, w=104, fall=(-1.3, -.2), wave=30); X = 292; Y = 72; e_ = s.lob + 306; g = K(w, n + 60); g.rect(0, 0, w, n, "night", 1)
    for m, r in ((578, 92), (84, 44), (840, 84)):
        o = c.disc(m, 212, r + 7, r * .92 + 7) & (c.Y < 212); c.put(o, "stone", 3.5); q = c.disc(m, 212, r, r * .92) & (c.Y < 212); c.put(q, "night", 1, 0); c.put(q & ~c.disc(m, 212, r - 2, r * .92 - 2), "brass", 2.4)
        for v in (-.55, 0, .55): x = round(m + v * r); vbar(c, x - 1, round(212 - r * .92 * math.sqrt(1 - v * v)), 212, 2, 2.8)
        z = c.disc(m, 212, r * .5, r * .46) & ~c.disc(m, 212, r * .5 - 2, r * .46 - 2) & (c.Y < 212); c.put(z, "brass", 2.8); c.rect(m - r - 9, 212, m + r + 9, 216, "stone", 4.6); c.ny[212, max(0, m - r - 9):m + r + 9] = -1; c.shade(c.box(m - r - 7, 216, m + r + 7, 221), -1)
    glass = (c.k == 0) & (c.m == M["night"]); band(c, 0, w, 0, 10, 3.4, 84); beam_(c, n - 16, 16, 3.7, 85); V.seep(c, 1000, 12, 110, 6, 3); V.crack(c, [(1120, 10), (1114, 40), (1121, 70), (1116, 96)], 4)
    # 机器头：一节铜绕组接上去，收成一只铁罩，管子插在罩顶上
    bell(c, X, n + 74)
    for i in range(34): h = 24 + round(22 * (i / 33) ** 1.5); b = c.box(X - h, 158 + i, X + h, 159 + i); c.put(b, "iron", 3.2); c.nx[b] = np.round((c.X - X) / h * 5)[b] / 5 * .9
    for y, h in ((190, 50), (152, 30)): c.rect(X - h, y, X + h, y + 8, "brass", 4.2); bevel(c, X - h, y, X + h, y + 8, 2, False)
    [hose(c, [(a, n + 6), (a + d * .1, n - 30), (X + sg * 60, 206), (X + sg * 44, 200)], 5) for a, d, sg in ((170, 30, -1), (418, -30, 1))]; [(c.rect(X + sg * 47 - 7, 193, X + sg * 47 + 7, 208, 'brass', 4), bevel(c, X + sg * 47 - 7, 193, X + sg * 47 + 7, 208, 2, False)) for sg in (-1, 1)]; hose(c, [(144, n + 6), (144, n - 34), (152, 150), (176, 128), (196, 128)], 3); c.rect(194, 121, 204, 136, 'brass', 4); bevel(c, 194, 121, 204, 136, 1, False); c.rect(202, 116, 216, 141, 'iron', 2.8); bevel(c, 202, 116, 216, 141, 2, False); vbar(c, 207, 10, 116, 4, 3.4, 'iron')
    # 接收管：玻璃管，铜箍，两头法兰
    def glass_pipe(k):
        r = 17; q = c.box(X + 40, Y - r, e_, Y + r); u = np.abs(c.Y - Y) / r; t = c.box(X - r, Y + 40, X + r, 154); v = np.abs(c.X - X) / r; d = np.hypot(c.X - X - 40, c.Y - Y - 40); el = (d > 40 - r) & (d < 40 + r) & (c.X < X + 40) & (c.Y < Y + 40); z = np.abs(d - 40) / r
        for b, p in ((q, u), (t, v), (el, z)): c.put(b, "warp", 6.6 - np.round(p * 4) / 4 * 3.4, 0)
        c.put((q & (np.abs(c.Y - Y + 9) < 1.6)) | (t & (np.abs(c.X - X + 9) < 1.6)) | (el & (np.abs(d - 49) < 1.6)), "warp", 9, 0)
        c.put((q & (c.Y > Y + r - 2)) | (t & (c.X > X + r - 2)) | (el & (d < 40 - r + 2)), "warp", 1.4, 0)
        for x in list(range(X + 62, e_ - 20, 118)): vbar(c, x, Y - r - 3, Y + r + 3, 8, 4); c.rect(x + 2, 9, x + 6, Y - r - 3, "iron", 2.8)
        for y in (118,): hbar(c, X - r - 3, X + r + 3, y, 8, 4)
        vbar(c, X + 38, Y - r - 3, Y + r + 3, 6, 4); hbar(c, X - r - 3, X + r + 3, Y + 38, 6, 4)
    glass_pipe(1); c.round(c.disc(e_, Y, 27, 27), "brass", 4, 4); c.round(c.disc(e_, Y, 21, 21), "iron", 2.6, 3); [c.round(c.disc(e_ + 24 * math.cos(a), Y + 24 * math.sin(a), 1.8, 1.8), "brass", 6, 1) for a in (.4, 1.45, 2.5, 3.5, 4.6, 5.6)]; q = c.disc(e_ - 6, Y, 17, 17) & (c.X < e_); c.put(q, "warp", 4.4, 0); V.fine(c)
    L = [Light(x, Y, .8, 60, 26, "q", None, 1, 60) for x in range(X + 60, e_, 190)] + [Light(X, 120, 1.0, 60, 26, "q", None, 1, 10)] + [Light(g_.x, g_.y + n, g_.p, g_.r, g_.z, g_.tint, g_.cone, .3, g_.wide) for g_ in s.L if g_.tint == "a"]; light(c, L, .5, 1.3, .55); corners(c, .7, X + 200, 150); c.m[glass] = 0
    im = c.image(); [HE.paste(im, fly(i), x, Y - 12) for i, x in enumerate((502, 640, 872))]; return im.crop((0, 0, w, n)), n
def fly(i):
    """管子里横着飞过去的箱子"""
    c = K(44, 26); bag(c, 22, 14, (26, 20, 24)[i], (15, 13, 16)[i], 0, ("red", "olive", "leather")[i], 4.6, i + 2, ("箱", "布", "箱")[i]); light(c, [Light(20, 0, 1.1, 60, 30, "q")], .5, 1.2, .6); return c.image()
def flat(f, car):
    """一整层正面，不带前景和主角"""
    s = hall(f); im = Image.new("RGBA", (s.w, H), (5, 8, 7, 255))
    if s.sky:
        for k in (0, 1): z = s.sky[k]; zf = z.transpose(Image.FLIP_LEFT_RIGHT); [im.alpha_composite((zf if i % 2 else z).crop((0, 0, min(z.width, s.w - x), H)), (x, 0)) for i, x in enumerate(range(0, s.w, z.width))]          # 长图里窗外一直铺过去：隔一张翻一面，接头处两边一样
    for i, hx, y, half in s.rooms: X = hx - i.width // 2; a, b = max(0, hx - half), min(s.w, hx + half); im.paste(i.crop((a - X, 0, b - X, i.height)), (a, y))
    if getattr(s, "behind", None): HE.paste(im, s.behind, 0, 0)
    HE.paste(im, gate(f) if car else shut(f), s.lob + W.G0, 0); HE.paste(im, s.wall, 0, 0); return Image.fromarray(reflect(np.array(im), FL + 3, H, s.rays, .2, 0, s.w))
def shut(f):
    """轿厢不在这一层：折门合着，里头是井"""
    gate(f); t = T.S(f, "厅", 100, [], []); t.h = HE.stand(-400, FL + 2, False); t.y = LAY[f]["y"] + (900 if f > 3 else -900); return t.hall().crop((W.G0, 0, W.G1, 270))
def tower():
    X0 = 1156 + 40; W_, H_ = X0 + 986 + 40, BOTTOM - TOP + 60; y_ = lambda y: y - TOP + 30; c = K(W_, H_); s = sky_(W_, H_, H_ - 60, 77, False, False); im = s.image(); t = K(W_, 420); towers(t, -4, W_, 420, 150, 300, "far", 4.4, 12, .05, 1); towers(t, -8, W_, 420, 80, 190, "far", 2.6, 15, .08, 1.4); im.alpha_composite(t.image(), (0, H_ - 420))
    # 塔身：每层两头一堵墙，层间是楼板；井一条到底
    def slab(x0, y0, x1, y1, seed):
        a = K(x1 - x0, y1 - y0); a.put(a.X > -1, "marble", 2.2); V.grain(a, a.X > -1, seed); n = noise(a.h, a.w, 70, 40, seed); a.l += n * .5; r = rng(seed); [a.shade(a.box(0, y, a.w, y + 1), -.7) for y in range(26, a.h - 8, 44)]; bevel(a, 0, 0, a.w, a.h, 2, False); light(a, [], .5, 1, .5, .8); im.alpha_composite(a.image(), (x0, y0))
    slab(X0 - 232, y_(TOP) - 20, X0 + 232, H_, 5); st = strip().crop((0, 0, W.GW, BOTTOM - TOP)); sh = K(420, 520); bricks(sh, 0, 0, 420, 520, "cloth", 2.6, 24, 11, 5, seam=.2); [vbar(sh, x, 0, 520, 5, 2.8, "iron") for x in (70, 345)]; [vbar(sh, x, 0, 520, 1, 3.4, "iron") for x in (196, 204, 212, 220)]; light(sh, [Light(210, 260, .5, 300, 60, "a", None, 1, 100)], .4, 1, .4); q = sh.image()
    for y in range(y_(TOP), y_(BOTTOM), 520): im.paste(q.crop((0, 0, 420, min(520, y_(BOTTOM) - y))), (X0 - 210, y))
    pa, pb = pipe(); e = 1980 - LAY[2]["h"] + 40 - TOP; [im.alpha_composite(p.transpose(Image.FLIP_LEFT_RIGHT).crop((0, 0, 34, e)), (X0 + 47, y_(TOP))) for p in (pa, pb)]
    for f, d in LAY.items():
        a = X0 + (-(d["w"] + 226) if d["side"] < 0 else -240); g = flat(f, f == 2); n = 0; u = None
        if f in (2, 4): u, n = up2() if f == 2 else up4()
        y = y_(d["y"]) - FL; w = g.width; slab(a - 16, y - n - 14, a + w + 16, y + H + 6, f)
        if u:
            b = Image.new("RGBA", u.size, (5, 8, 7, 255)); sk = hall(f if f == 4 else 6).sky; b.alpha_composite(sk[0].crop((0, 60, sk[0].width, 60 + 1)).resize((w, u.height), 0)); r = rng(f, 8); p = np.array(b); [p.__setitem__((int(r.integers(0, u.height)), int(r.integers(0, w))), (150, 160, 146, 255)) for _ in range(160)]; b = Image.fromarray(p); b.alpha_composite(u); im.paste(b, (a, y - n))
        im.paste(g, (a, y))
    return im
if __name__ == "__main__":
    MOUT.mkdir(exist_ok=True); im = tower().convert("RGB"); im.save(MOUT / "整栋_1倍.png"); print(im.size)
