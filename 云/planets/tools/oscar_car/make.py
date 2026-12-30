"""出定调图：在 云/planets/tools 里跑 python -B -m oscar_car.make [图] [走动] [隧道]，三样可以同时开着跑。不开引擎。写到 docs/奥斯卡地铁/车厢重画/"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
from . import shot as X, shell as S
from .kit import ROOT
OUT = X.OUT; FT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 28)
RAIN, TUNNEL = 10.22, 4.86
def tag(d, x, y, s): d.fontmode = "1"; d.text((x, y), s, font=FT, fill=(226, 218, 196))
def stills():
    a, b = X.frame(RAIN), X.frame(TUNNEL)
    for im, n in ((a, "法务街_雨夜"), (b, "法务街_隧道")): im.save(OUT / f"{n}.png"); im.resize((1920, 1080), 0).save(OUT / f"{n}_4倍.png")
    old = [X.mp.frame("central", "law", t, seat=310) for t in (RAIN, TUNNEL)]; o = Image.new("RGB", (1960, 1190), (16, 15, 14)); d = ImageDraw.Draw(o)
    for i, (p, q, n) in enumerate(zip(old, (a, b), ("雨夜", "隧道"))): tag(d, 10 + i * 980, 8, f"旧 · {n}"); o.paste(p.resize((960, 540), 0), (10 + i * 980, 46)); tag(d, 10 + i * 980, 600, f"新 · {n}"); o.paste(q.resize((960, 540), 0), (10 + i * 980, 638))
    o.save(OUT / "旧新对比.png")
    dock()
def dock():
    """进站对位：门在屏幕 312，正好是站台主角下车的地方；车厢淡掉，窗外一格不动，剩下的就是站台背景"""
    k = dict(cam=X.C0, a="law", b="central", sign=X.mp.NAMES["central"][1], who=X.Stand(552)); full = np.array(X.frame(X.mp.D["total"] + .8, **k)).astype(float); bg = X.mp.outside("law", "central", X.mp.D["total"])[0]; import oscar_station_preview as pv
    st = pv.central(280, 592, pv.art.FLOOR if hasattr(pv.art, "FLOOR") else 218); st = np.asarray(st.a if hasattr(st, "a") else st).astype(float)[..., :3]; L = lambda q: np.sign(np.diff(q[:85].sum(-1), axis=1)) * (np.abs(np.diff(q[:85].sum(-1), axis=1)) > 24); A, B = L(bg), L(st); same = {s: float((A[:, 8:-8] == np.roll(B, s, 1)[:, 8:-8])[(A[:, 8:-8] != 0)].mean()) for s in range(-6, 7)}
    print("车顶以上的轮廓线，和站台开场错开几格时对上多少：", {s: round(v, 3) for s, v in same.items()}); dif = np.abs(bg - st)[:85].max(-1); print("颜色差（中位数、最大）", np.median(dif), dif.max())
    pics = [("停稳，开门", full), ("车厢淡掉一半，窗外不动", full * .5 + bg * .5), ("车厢没了，剩下站台背景", bg), ("站台开场", st)]; o = Image.new("RGB", (1960, 1190), (16, 15, 14)); d = ImageDraw.Draw(o)
    for i, (n, p) in enumerate(pics): x, y = 10 + i % 2 * 980, 8 + i // 2 * 592; tag(d, x, y, f"{i + 1} {n}"); o.paste(Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).resize((960, 540), 0), (x, y + 38))
    o.save(OUT / "进站对位.png")
def gif(name, ims, ms, focus):                                              # focus：主角在第一帧哪里。调色板里多给他几格，不然橙色会被挤掉
    n = len(ims); pal = Image.new("RGB", (480 * 4, 270)); [pal.paste(ims[int(i * (n - 1) / 3)], (i * 480, 0)) for i in range(4)]; pal.paste(ims[0].crop(focus).resize((480, 270), 0), (480, 0)); pal.paste(ims[0].crop(focus).resize((480, 270), 0), (960, 0)); pal = pal.quantize(255, dither=0); q = [im.quantize(palette=pal, dither=0).resize((960, 540), 0) for im in ims]; q[0].save(OUT / name, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=False); print(name, n, "帧")
BLINK = ((.50, .06, .62), (.64, .05, .4), (.78, .12, .75))
class Still:
    """主角这一格的样子，先走好存下来，好让几个进程分着画"""
    def __init__(s, im, at): s.im, s.at = im.copy(), at
    def image(s, t): return s.im, s.at
def one(a): t, cam, who, k = a; return X.frame(t, cam, who, k=k)
def many(jobs):
    with Pool(3) as p: return p.map(one, jobs, 7)
def walk():
    """走动 3.2 秒：主角往前走，镜头跟着，窗外进站"""
    w = X.Stand(300); ims = []; cams = []
    for i in range(80): w.step(1 if i < 62 else 0); cam = int(min(X.C0, max(0, round(w.h.x) - 236))); cams.append(cam); ims.append((8.55 + i / 25, cam, Still(*w.image(0)), 1.0))
    ims = many(ims)
    gif("走动预览.gif", ims, 40, (208, 160, 272, 232)); print("镜头", cams[0], "到", cams[-1], "一帧最多挪", max(abs(a - b) for a, b in zip(cams, cams[1:])), "格；主角走到", round(w.h.x))
def tunnel():
    """隧道 3 秒：坐着，过道岔灯闪三下"""
    s = X.Sit(S.HERO); ims = []
    for i in range(75): u = i / 25; k = 1 - max([b for a, n, b in BLINK if a <= u < a + n] + [0]); ims.append((3.6 + u, X.MAIN, s, k))
    ims = many(ims)
    gif("隧道预览.gif", ims, 40, (228, 140, 296, 230))
if __name__ == "__main__":
    todo = sys.argv[1:] or ["图", "走动", "隧道"]
    if "图" in todo: stills()
    if "走动" in todo: walk()
    if "隧道" in todo: tunnel()
