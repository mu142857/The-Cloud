"""地铁窗外的折跃站：一座墨绿的塔，和它附近那片城的颜色。由 oscar_metro_art.py 调用（terminal）。

塔照 docs/奥斯卡折跃站/说明.md：接收管从塔顶直着下来，所以塔顶是一只朝天的浅碗，碗里存着一点青绿的光；石头、铜、灯的颜色直接取 oscar_terminal/kit.py，和站里一样。
塔在天边，倍率 .0002，在天（0）和楼脊（.02）之间，两边来都是这一个数；前面的楼一排排从它前面过，它就从楼缝里露出来。
那片城用金融街同一套楼，天边还是那道红光，楼换成墨绿，见 table()。站台图归 oscar_terminal，这里只收，见 platform()、backs()。
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
VIEW = ROOT / "planets/art/oscar/terminal/platform"                   # 站台会话出的图。stop.png 960×270：第 c 列是站台的 x + 140
W, H, TOP, MID = 48, 208, 62, 24                                       # 塔图多大、第 0 行在屏幕第几行、中线在第几列
HEAD, HALO = (11, 1, 37, 16), (56, 36)                                 # 塔头（桅杆尖到亮窗底）在图里的框 [左, 上, 右, 下)，再往下一行檐正好压在行李架后面；光的中心
# 站台上的灯在图里第几列、灯光颜色；站名牌的字框 [左, 上, 宽]，只有一块；字的颜色和站台场景里的一样
LAMPS, TINT, SIGN, INK = [125, 281, 437, 593, 749, 905], "#ffcd82", [625, 24, 103], "#d8dcc6"
RATE, CX = .0002, 175                                                  # 塔的倍率：在天边，比楼脊（.02）慢得多，露面那几秒只挪一两格。CX：停稳时塔的中线在屏幕第几列。
                                                                       # 能看的只有没拉帘子那扇窗：站门口时是屏幕 98～190 列，坐最靠门的椅子时是 160～264，两头都有的只有 160～190，见 clear()
PHASE = dict(ridge=379, far=854, midfar=47, mid=0)                     # 前面四层楼各挪开多少列，让塔前面正好有楼缝，见 gaps()
SINK = dict(ridge=4, far=20, midfar=30)                                # 折跃站附近的城矮一截：这几层各往下沉几行。不沉的话总有几栋高楼从塔前面整个盖过去


def ramps():
    from oscar_terminal.kit import SRC
    f = lambda s: np.array([[int(q[i:i + 2], 16) for i in (0, 2, 4)] for q in s.split()], float)
    return {n: f(SRC[n]) for n in ("stone", "brass", "warp", "lamp", "glass")}


class C:
    """每格记颜色号和第几档，最后取整。x 从中线往两边数"""
    def __init__(s): s.m = np.full((H, W), "", object); s.l = np.zeros((H, W)); s.Y, s.X = np.mgrid[:H, :W]; s.u = s.X - MID
    def put(s, a, m, l): s.m[a] = m; s.l[a] = np.broadcast_to(l, s.l.shape)[a]
    def r(s, x0, y0, x1, y1, m, l): s.put((s.u >= x0) & (s.u < x1) & (s.Y >= y0) & (s.Y < y1), m, l)
    def out(s):
        P = ramps(); o = np.zeros((H, W, 4), np.uint8)
        for n, p in P.items():
            a = s.m == n; o[a, :3] = p[np.clip(np.floor(s.l[a] + .5), 0, len(p) - 1).astype(int)]; o[a, 3] = 255
        return o


def tower():
    """远远的一座。塔头（桅杆尖到亮窗）只有 15 行高、26 格宽：车厢里行李架上头能看见的就是第 62 到 77 行，再大就塞不下。HEAD 是塔头，见 clear()"""
    c = C(); g = np.random.default_rng(77); side = np.where(c.u < -4, 1, np.where(c.u >= 4, -1, 0))

    def body(hw, y0, y1, v, bays):
        """楼身：壁柱通高，窗凹在中间。左边接一点天光，右边背光，越往下越沉进雾里"""
        c.put((abs(c.u + .5) < hw) & (c.Y >= y0) & (c.Y < y1), "stone", v + side * .7 - np.floor((c.Y - y0) / 26) * .4); c.r(-hw, y0, 1 - hw, y1, "stone", v + 2); c.r(hw - 1, y0, hw, y1, "stone", v - 1.6); n = (2 * hw - 2) / bays
        for i in range(bays):
            x = round(1 - hw + n * i + n * .3); c.r(x, y0 + 2, x + 2, y1 - 1, "stone", v - 1.8); y = y0 + 3
            while y < y1 - 4: h = int(g.integers(3, 6)); q = g.random(); c.r(x, y, x + 2, min(y + h, y1 - 2), "lamp" if q < .22 else "glass", 4.4 if q < .22 else 2.4); y += h + int(g.integers(2, 4))

    def ledge(hw, y): c.r(-hw, y, hw, y + 2, "stone", 4.4); c.r(-hw, y, hw, y + 1, "brass", np.where(c.u < 0, 5.4, 4.2)); c.l[(abs(c.u + .5) < hw - 1) & (c.Y == y + 2)] -= 1.2
    body(19, 42, H, 3.2, 5); ledge(20, 40); body(15, 27, 40, 3.5, 4); ledge(16, 25); body(11, 18, 25, 3.8, 3); ledge(12, 16)
    for s in (-1, 1): c.put((abs(c.u + .5 - s * 17.5) < 1 + (c.Y - 36) * .5) & (c.Y >= 36) & (c.Y < 40), "stone", 4 - s)               # 肩膀上的石墩，轮廓才不是楼梯
    # 灯室：四扇亮窗，青绿的光从管子里漏出来
    c.r(-7, 12, 7, 16, "stone", 3.4); c.r(-7, 12, -6, 16, "stone", 6); c.r(5, 12, 7, 16, "stone", 2.2)
    for x, l in ((-5, 5), (-2, 5.6), (1, 5.6), (4, 4.6)): c.r(x, 12, x + 2 - (x == 4), 16, "warp", l); c.r(x, 15, x + 2 - (x == 4), 16, "warp", l - 1.2)
    for y, hw in zip(range(7, 12), (10, 9, 8, 6, 5)): u = (c.u + .5) / hw; c.put((abs(u) < 1) & (c.Y == y), "stone", np.select([u < -.5, u < .1, u < .6], [5.6, 4.4, 3.4], 2.2) - .5 * (y == 11))       # 碗：吃光分四面，越往下收得越快
    for x, y in ((-7, 7), (-6, 8), (-5, 9), (-4, 10), (6, 7), (5, 8), (4, 9), (3, 10)): c.r(x, y, x + 1, y + 1, "brass", 4.8 - (x > 0))                             # 两道铜筋跟着碗收
    c.r(-11, 6, 11, 7, "brass", np.where(c.u < 2, 6.2, 4.8)); c.r(-10, 5, 10, 6, "warp", np.where(abs(c.u + .5) < 7, 6, 4.6)); c.r(-6, 4, 6, 5, "warp", np.where(abs(c.u + .5) < 4, 7.4, 6.2))
    for s in (-1, 1):                                                   # 两根桅杆，从肩上升过碗口，朝碗那面染上青绿
        x = -13 if s < 0 else 12; c.r(x, 1, x + 1, 5, "brass", 5.4); c.r(x, 5, x + 1, 18, "stone", 5.8 if s < 0 else 4.4); c.r(x - min(s, 0), 8, x - min(s, 0) + 1, 18, "stone", 3) if s < 0 else c.r(x - 1, 8, x, 18, "stone", 3); q = x + 1 if s < 0 else x - 1; c.r(q, 8, q + 1, 13, "warp", 3)
        c.r(min(x, x - 2 * s), 16, max(x, x - 2 * s) + 1, 18, "stone", 3.6)
    return c.out()


def halo():
    """塔顶那团淡光，加亮画在塔后面。三档，边是一片片缺口，不是圆圈。中线 HALO[0]，碗口在第 HALO[1] 行"""
    w, h = 112, 58; g = np.random.default_rng(5); y, x = np.mgrid[:h, :w]; a = np.arctan2(y - HALO[1], x - HALO[0] + .5); k = sum(q * np.sin(n * a + p) for n, q, p in ((3, .07, .4), (5, .06, 2.1), (9, .04, 1.2), (17, .025, .3)))
    d = np.hypot((x - HALO[0] + .5) / 50, (y - HALO[1]) / np.where(y < HALO[1], 32, 20)) * (1 + k); d += np.repeat(np.repeat(g.normal(0, .035, (h // 2, w // 4)), 2, 0), 4, 1); o = np.zeros((h, w, 4), np.uint8); t = ramps()["warp"]
    for e, l, v in ((.95, 26, 3), (.62, 34, 4), (.34, 48, 4)): m = d < e; o[m, :3] = t[v]; o[m, 3] = l
    return o


def table():
    """折跃站附近的城：图是金融街那套。天边那道红光一格不动，楼往墨绿里偏，越近偏得越多；亮窗压暗一点，还是黄的"""
    import oscar_metro_mall as mall
    a = mall.table("central").copy(); full = a[..., :3].astype(float) / 255
    for i, k in ((1, .55), (2, .80), (3, .92), (4, 1.0), (5, 1.0)):
        for v in range(16):
            c = mall.lab(a[0, i * 16 + v, :3]); lamp = i > 0 and c[0] > .5 and v in (0, 1, 13, 14, 15)
            q = np.array([c[0] * .92, c[1] * .8, c[2] * .8]) if lamp else np.array([c[0] * (1 - .10 * k), *(c[1:] * (1 - k) + np.array([-.020, .006]) * (.5 + c[0] * 1.6) * k)]); a[:, i * 16 + v, :3] = np.clip(mall.unlab(q), 0, 255)
    return a


def platform():
    """站台三张：近处的拱廊和地（拱洞是透的），洞里的铁柱、对面站台。图是 oscar_terminal/stop.py 出的，改了那边再跑一次 terminal ride"""
    return {n: np.array(Image.open(VIEW / f"{n}.png").convert("RGBA")) for n in ("stop", "mid", "far")}


def backs():
    """拱洞里那两层：[图, 站台镜头左沿是 0 时贴在屏幕第几列, 倍率]，和站台场景用同一份数"""
    b = json.loads((ROOT / "planets/data/oscar_terminal_platform.json").read_text()); return [["stop_terminal_" + n, *b[n]] for n in ("far", "mid")]


def clear(cam, x, law=False):
    """主角站在 cam + 240 那一处，塔图贴在屏幕第 x 列：塔头哪些格子没被车厢挡住。照游戏自己的图算：车壁、帘子、窗框、行李架、扶手横杆、灯牌（body），近处的扶手杆和伞（near），拉环在横杆底下，碰不着"""
    C_ = ROOT / "planets/art/oscar/metro/car"; al = lambda n: np.array(Image.open(C_ / f"{n}.png").convert("RGBA"))[:270, :, 3] > 0; x0, y0, x1, y1 = HEAD; b = al("body")[TOP + y0:TOP + y1]; n = al("near_law" if law else "near_zoo")[TOP + y0:TOP + y1]
    X = np.arange(x0, x1) + x; bx = X + cam; nx = X + round((cam - 130) * 1.35); at_ = lambda a, q: np.where((q >= 0) & (q < a.shape[1]), a[:, np.clip(q, 0, a.shape[1] - 1)], False); return ~(at_(b, bx) | at_(n, nx))


def gaps():
    """挑 PHASE：从出隧道到再进隧道（离站 15600 到 2500 格），前面四层楼各挪多少列，塔头才一直在楼缝里露着。左右两个方向一起算，一层层轮着挑。改了 SINK、CX、塔头，都要再跑一次"""
    x0, y0, x1, y1 = HEAD; tw = tower()[y0:y1, x0:x1, 3] > 0; R = dict(ridge=.02, far=.06, midfar=.12, mid=.20); D = np.linspace(15600, 2500, 66); X = np.arange(x0, x1); S = []
    for n, r in R.items(): k = SINK.get(n, 0); a = np.array(Image.open(ROOT / f"planets/art/oscar/metro/mall_{n}.png").convert("RGBA"))[TOP + y0 - k:TOP + y1 - k, :, 3] > 0; S.append(np.array([[[(a[:, (round(CX - MID + w * d * RATE) + X + round(-w * d * r) + p) % 960] & tw).sum() for p in range(960)] for d in D] for w in (1, -1)]) / tw.sum())
    p = [0] * 4; show = lambda q: 1 - np.minimum(1, q)
    for _ in range(4):
        for k in range(4): v = show(sum(S[j][:, :, p[j]] for j in range(4) if j != k)[..., None] + S[k]); late = v[:, 26:]; p[k] = int((np.minimum(late, .95).mean((0, 1)) + .5 * np.minimum(v, .95).mean((0, 1)) + .5 * np.sort(late, 1)[:, :6].mean((0, 1))).argmax())
    v = show(sum(S[j][:, :, p[j]] for j in range(4))); print("最少露", v.min().round(2), "平均", v.mean().round(2)); return dict(zip(R, p))

DOC = ROOT / "docs/奥斯卡地铁/折跃站"


def dock():
    """停稳对位：从三站开来、往三站开走，六屏互相比；再和站台会话自己拼的第一屏（stop_screen.png，站台 x 280 起的 480 列，没画车和车前面的东西）整屏逐像素比。字两边都是脚本写的，比之前不写字"""
    import oscar_metro_preview as mp, oscar_metro_fast as F
    q = lambda *k: np.floor(np.clip(F.window(mp.D, *k)[0], 0, 255)).astype(int); others = ("central", "visit", "law"); base = np.array(Image.open(VIEW / "stop_screen.png").convert("RGB")).astype(int)
    for n in others: print("从", mp.NAMES[n][1], "来，停稳，和站台第一屏差", int((q(n, "terminal", mp.route(n, "terminal")["total"]) != base).any(-1).sum()), "个像素；往", mp.NAMES[n][1], "走，开动前差", int((q("terminal", n, 0) != base).any(-1).sum()), "个")


STAND, SEAT = 552, 418                                                 # 上车时站的地方；从门口走过去先碰到的那张椅子
PLACES = (("站门口", STAND), ("坐最靠门的椅子", SEAT), ("坐中间的椅子", 392), ("坐最里的椅子", 366), ("车厢左头", 44), ("左边那扇门", 168), ("长椅右边", 460), ("车厢右头", 676))


def bare(a, t):
    """第 t 秒塔头每一格有没有被前面的楼、信号灯挡住：照真的窗外画一遍（带糊开），颜色还是塔的就算露着。返回露着的格子、塔图贴在第几列"""
    import oscar_metro_preview as mp, oscar_metro_fast as F
    o, s = F.window(mp.D, a, "terminal", t, 0); x = int(np.floor(CX - MID - (s["pos"] - s["anchor"]) * RATE + .5)); x0, y0, x1, y1 = HEAD; tw = tower()[y0:y1, x0:x1]; on = tw[..., 3] > 0; return on & (np.abs(o[TOP + y0:TOP + y1, x + x0:x + x1] - tw[..., :3]).max(-1) < 2), on, x


def times(a):
    """塔在窗外的那几秒：出隧道到再进隧道"""
    import oscar_metro_preview as mp, oscar_metro_fast as F
    T = np.arange(0, mp.route(a, "terminal")["total"], .1); out = []
    for t in T:
        s = F.state(mp.D, a, "terminal", t, 0, 1.0, None); ip = int(np.floor(s["pos"] + .5)); on = s["stops"][s["leg"]] == "terminal" and not any(A - 72 < ip + 206 and ip + 98 < B + 72 for A, B in s["S"]["tunnels"])
        if on: out.append(round(float(t), 1))
    return [t for i, t in enumerate(out) if t - out[0] < i * .1 + .05]                                                    # 只要连着的那一段，进站以后不算


def watch():
    """塔头露出几成：楼挡的、车厢挡的一起算。每个方向、主角在车厢里的每个地方"""
    import oscar_metro_preview as mp
    best = {}
    for a in ("law", "central", "visit"):
        T = times(a); B = [bare(a, t) for t in T]; print(f"从{mp.NAMES[a][1]}来：塔露面 {T[0]} 到 {T[-1]} 秒，塔图从第 {B[0][2]} 列挪到第 {B[-1][2]} 列")
        for name, hx in PLACES:
            cam = min(240, max(0, hx - 240)); v = np.array([(b & clear(cam, x, a == "law")).sum() / on.sum() for b, on, x in B]); print(f"  {name}（镜头 {cam}）：平均 {v.mean():.0%}，最少 {v.min():.0%}，八成以上占 {(v >= .8).mean():.0%}")
            if hx in (STAND, SEAT): k = v + np.arange(len(v)) * 1e-4; best[a, hx] = T[int(k.argmax())], v.max()
    return best


def sheets():
    """交付图：三语线路图、从三站开来的几个时刻、从折跃站开出去"""
    import oscar_metro_preview as mp
    from oscar_metro_trip import frame
    DOC.mkdir(exist_ok=True); from oscar_car import shot as SH
    for (a, hx), (t, _) in watch().items():                             # 看塔：上面 1 倍整屏，下面 6 倍车窗
        cam = min(240, hx - 240); f = frame(a, "terminal", t, cam, SH.Stand(hx, True) if hx == STAND else SH.Sit(hx))[0].convert("RGB"); w = f.crop((338 - cam - 12, 50, 338 - cam + 118, 116)); o = Image.new("RGB", (780, 270 + 6 + 396), (20, 14, 16)); o.paste(f, (150, 0)); o.paste(w.resize((780, 396), 0), (0, 276)); o.save(DOC / f"看塔_从{mp.NAMES[a][1]}来_{'站门口' if hx == STAND else '坐下'}.png")
    mp.grid([mp.panel(a, b, lang=l) for a, b in (("terminal", None), ("central", "terminal"), ("visit", "terminal"), ("law", "terminal")) for l in (1, 0, 2)], 3, 2).save(DOC / "线路图_四站_三语.png")
    ims = [frame(a, "terminal", t, 200)[0].convert("RGB") for a, T in (("central", (3.4, 20.6, 22.4, 23.6, 26.6, 32.9)), ("law", (3.4, 20.6, 22.4, 23.6, 26.6, 32.9)), ("visit", (18.45, 30.4, 32.4, 33.6, 36.6, 42.9))) for t in T]
    mp.grid(ims, 6, 2).save(DOC / "开到折跃站_六个时刻.png")
    mp.grid([frame("terminal", b, t, 200)[0].convert("RGB") for b, T in (("central", (0, 3.4, 6, 18.6, 28, 32.9)), ("law", (0, 3.4, 6, 18.6, 28, 32.9)), ("visit", (0, 3.4, 6, 18.45, 38, 42.9))) for t in T], 6, 2).save(DOC / "从折跃站开_六个时刻.png")


if __name__ == "__main__":
    import sys
    {"对位": dock, "图": sheets}[sys.argv[1]]()
