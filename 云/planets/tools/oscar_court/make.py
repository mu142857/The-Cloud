"""星球最高法院定调图，总出图：python -B -m oscar_court.make [字母…]，不给就全出（m 要先有 _旧版_方砖墙）。
a 街上第一眼  b 门和台阶  c 候审长廊  d 法庭两套颜色  e 法官三种  f 街道平面图  g 里头平面图  h 新旧长拼  i 接缝核对  j 走动预览  k 检查用图  l 只出法庭甲  m 里头的墙旧新对比  n 法官陆龟和缩头三格
o 公正雕像单独  p 街上机位（从旧街往西走）  q 去色缩小长条  r 街上改前改后（要先有 _旧版_街上）
全部写到 docs/奥斯卡最高法院/，不碰别处。"""
import sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import oscar_law_gate as g
from . import wall as V, comp as Q, hall, court, people as P, look
OUT = g.ROOT / "docs/奥斯卡最高法院"; CHK = OUT / "检查"; F = lambda n: ImageFont.truetype(str(g.ROOT / "fonts/PixelFont_ui.ttf"), n)
INK, DIM, BG = (226, 224, 208), (150, 156, 150), (14, 16, 17)
im_ = lambda a: a if isinstance(a, Image.Image) else Image.fromarray(a)
def save(a, n, big=True, d=OUT):
    d.mkdir(parents=True, exist_ok=True); a = im_(a).convert("RGB"); a.save(d / (f"{n}_1倍.png" if big else f"{n}.png"))
    if big: a.resize((a.width * 4, a.height * 4), 0).save(d / f"{n}_4倍.png")
def side(ims, names=None, gap=6, up=22):
    ims = [im_(a).convert("RGB") for a in ims]; up = up if names else 0; o = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims) + up), BG); d = ImageDraw.Draw(o); d.fontmode = "1"; x = 0
    for k, i in enumerate(ims):
        o.paste(i, (x, up))
        if names: d.text((x + 4, 3), names[k], font=F(14), fill=INK)
        x += i.width + gap
    return o
def street_first(): return Q.street(-250, hero=(Q.stand(4, 228, True), False), clock=4.4)
def street_door(**k): return Q.street(-730, -12, hero=(Q.stand(-500, 194, True), True), clock=4.4, **k)
# ---------------------------------------------------------------- 法官
def judges():
    L = court.lamps(); W, H = 176, 128; T = court.TOP + 12; o = Image.new("RGB", (W * 3 + 12, T + H + 66), BG); d = ImageDraw.Draw(o); d.fontmode = "1"; X = court.JX - 88; from oscar_terminal.kit import K
    for i, (n, s, u) in enumerate((("陆龟", "甲 陆龟（推荐）", "头缩回去就是休庭"), ("猫头鹰", "乙 猫头鹰", "脸永远转向被告"), ("投币敲槌机", "丙 没有法官", "投一枚币，敲一下槌"))):
        x = i * (W + 6); c = K(); look.person(c, P.sprite(P.JUDGES[n]), court.JX - 2, court.TOP + 2, L); q = np.arange(270)[:, None] < court.TOP; m = (c.m > 0) & q; z = (court.seat(L, None).m > 0) & q & (np.abs(np.arange(480) - court.JX + 4) < 34)
        s0 = np.full((270, 480, 3), (74, 84, 74), np.uint8); s0[z] = (54, 62, 55); s0[court.TOP:] = (30, 36, 32); s0[m] = (12, 15, 14); o.paste(Image.fromarray(s0[:T, X:X + W]), (x, 22)); o.paste(court.draw("甲", n, hero_=False).crop((X, 0, X + W, H)), (x, 28 + T)); d.text((x + 3, 4), s, font=F(14), fill=INK); d.text((x + 3, 34 + T + H), u, font=F(14), fill=DIM)
    return o
# ---------------------------------------------------------------- 平面图
def tag(d, x, y0, y1, s, y, col=INK, f=14, dx=0):
    d.line([(x, y0), (x, y1)], fill=col); d.text((x + dx - d.textlength(s, font=F(f)) / 2, y), s, font=F(f), fill=col)
def long(crowd=True, **k): return Q.street(-960, wide=2400, clock=4.4, crowd=crowd, **k)
def plan_street():
    a = Image.fromarray(long()).crop((0, 0, 2400, 236)); o = Image.new("RGB", (2400, 480), BG); o.paste(a, (0, 96)); d = ImageDraw.Draw(o); d.fontmode = "1"; A = lambda x: x + 960
    d.text((10, 8), "法务街平面图：1 格 = 1 像素，数字是世界 x。左边 960 是新接的，右边 1440 是现在的街，一格没动", font=F(18), fill=INK)
    for n, x, s in (("新街西头", -905, "西头收口的楼"), ("侧", -787, "侧门（穿律师袍走）"), ("机", -682, "排号机"), ("门", V.C, "正门、台阶（没穿袍子走）"), ("牌", V.SIGN[0], "路牌"), ("雾", -104, "公正雕像"), ("西", 92, "西地铁口"), ("事", 546, "见习律师事务所"), ("东", 1370, "东地铁口（主角从这儿来）")): tag(d, A(x), 74, 96, s, 54, dx=-60 if x == 1370 else 0)
    y = 352
    for x0, x1, s, c in ((-960, 0, "新接 960（两屏）", (170, 190, 150)), (0, 1440, "原来的街 1440（三屏）", DIM)): d.rectangle([A(x0) + 2, y, A(x1) - 3, y + 5], fill=c); d.text((A((x0 + x1) / 2) - 70, y + 10), s, font=F(16), fill=c)
    y = 392; d.rectangle([A(V.AT["法院西"]), y, A(V.AT["法院东"]), y + 5], fill=(214, 206, 160)); d.text((A(V.C) - 150, y + 10), "法院 680：比一屏 480 还宽，走着才看得全", font=F(16), fill=(214, 206, 160))
    d.rectangle([A(392), y, A(700), y + 5], fill=DIM); d.text((A(456), y + 10), "事务所 308，一屏装得下", font=F(16), fill=DIM)
    for x in Q.LAMPS:
        if -960 < x < 1440: d.rectangle([A(x) - 1, 336, A(x) + 1, 344], fill=(190, 214, 224))
    d.text((10, 440), "图底下一排小竖线是路灯：隔 240 一盏，雕像那里让给它自己的灯。律师只有零星几个走到法院，别的进西口地铁。主角：东口下车 → 走完整条街 → 先看见公正雕像 → 路牌 → 台阶。", font=F(16), fill=DIM); return o
def plan_inside():
    """里头的横剖面：长廊三屏半、法庭一屏半，都是一层。走着往左"""
    S = .5; W = 1500; o = Image.new("RGB", (W, 470), BG); d = ImageDraw.Draw(o); d.fontmode = "1"; d.text((10, 8), "法院里头的布局：半倍大小，全在一层，从右往左走。两张定调图贴在它们自己的位置上", font=F(18), fill=INK); y0, h = 150, 135; fl = y0 + 113
    c = court.draw(); c = c.resize((240, 135), Image.LANCZOS); hl = hall.draw(hx=0); hl = hl.resize((240, 135), Image.LANCZOS)
    R = [("更衣廊", 20, 110), ("法庭", 110, 490), ("候审长廊", 520, 1220), ("前厅", 1220, 1400)]
    for n, a, b in R: d.rectangle([a, y0, b - 1, y0 + h - 1], fill=(34, 42, 38)); d.rectangle([a, fl, b - 1, y0 + h - 1], fill=(24, 30, 28))
    for i in range(0, 700, 70): d.rectangle([520 + i, y0, 520 + i + 14, fl], fill=(44, 53, 48))
    for i in range(35, 700, 70): d.polygon([(520 + i + 5, y0 + 42), (520 + i + 9, y0 + 42), (520 + i + 26, fl), (520 + i - 12, fl)], fill=(62, 70, 58) if i // 70 in (1, 3, 4, 7) else (34, 42, 38))
    d.rectangle([534, fl - 24, 1206, fl - 11], fill=(66, 66, 50)); o.paste(c, (165, y0)); o.paste(hl, (820, y0))
    for k in range(6): d.rectangle([110, y0 + 60 + k * 9, 165, y0 + 63 + k * 9], fill=(52, 56, 44))
    for k in range(4): d.rectangle([420 + k * 17, fl - 10 - k * 9, 432 + k * 17, fl], fill=(66, 66, 50))
    for n, a, b in R: d.text(((a + b) / 2 - d.textlength(n, font=F(18)) / 2, y0 + h + 40), n, font=F(18), fill=INK)
    for s, a in (("180", 65), ("760：一屏半", 300), ("1400：三屏", 870), ("360", 1310)): d.text((a - d.textlength(s, font=F(14)) / 2, y0 + h + 64), s, font=F(14), fill=DIM)
    door = lambda x, col: d.rectangle([x - 6, fl - 36, x + 6, fl], fill=col)
    door(1401, (206, 210, 160)); door(505, (206, 210, 160)); door(20, (190, 200, 206)); door(111, (190, 200, 206)); d.rectangle([490, fl, 520, y0 + h - 1], fill=(24, 30, 28))
    ye, gr = (216, 208, 150), (176, 196, 206)
    y = 134; d.line([(1401, fl - 40), (1401, y), (364, y), (364, y0 + 68)], fill=ye, width=2); d.polygon([(358, y0 + 66), (370, y0 + 66), (364, y0 + 76)], fill=ye); d.text((600, y - 20), "没穿律师袍：正门 → 取号过闸 → 候审长廊 → 旁听席 → 原告席", font=F(16), fill=ye)
    y = 104; d.line([(20, fl - 40), (20, y), (240, y), (240, y0 + 84)], fill=gr, width=2); d.polygon([(234, y0 + 82), (246, y0 + 82), (240, y0 + 92)], fill=gr); d.text((30, y - 20), "穿律师袍：侧门 → 更衣廊 → 被告席底下", font=F(16), fill=gr)
    for s, a, k in (("侧门", 28, 0), ("法庭小门", 505, 0), ("正门", 1401, 0)): d.text((a - d.textlength(s, font=F(14)) / 2, y0 + h + 6), s, font=F(14), fill=INK)
    for s, a in (("被告席，八排", 205), ("法官席", 285), ("原告席", 364), ("旁听席", 446)): d.text((a - d.textlength(s, font=F(12)) / 2, y0 + h + 22), s, font=F(12), fill=DIM)
    d.text((10, 392), "长廊只有一条横路，没有台阶、梯子和岔口。灯是投币的，人都挤在还亮着的灯底下，灯和灯之间是黑的。", font=F(16), fill=DIM); d.text((10, 416), "法庭里谁都不用爬：高的是桌子，主角一直站在最低的那一格。状子靠篮子吊上去。里头一共 2700，比外面的 680 长得多。", font=F(16), fill=DIM); return o
# ---------------------------------------------------------------- 接缝
def seam():
    """新墙不许盖到 x≥0；x=0 两边每一行差多少，和旧街自己相邻两列差多少比一比；旧街那半逐点和 oscar_law_gate.street() 对"""
    a = Q.layer(); print("新墙盖到旧街的像素", int((a[:, V.OX:, 3] > 0).sum()))
    k = dict(crowd=False, near=False, folks=False, text=False); s = Q.street(-240, wide=480, vig=False, **k).astype(int); dif = lambda x: np.abs(s[40:188, x] - s[40:188, x - 1]).sum(1).mean(); old = [dif(x) for x in range(242, 460)]; print("接缝两列差", round(dif(240), 2), " 旧街相邻两列差：中位", round(float(np.median(old)), 2), "九成以内", round(float(np.percentile(old, 90)), 2))
    n = Q.street(0, court=True, vig=False, **k).astype(int); o = Q.street(0, court=False, vig=False, **k).astype(int); print("旧街第一屏，加法院前后差的像素", int((np.abs(n - o).sum(2) > 0).sum()))
    return Image.fromarray(s.astype(np.uint8))
# ---------------------------------------------------------------- 走动
FPS, X0, X1 = 24, 60, -476
def frame(q): return np.array(Image.fromarray(Q.street(q[0], q[1], hero=(q[2], q[3]), clock=q[4])))
def lift(x):
    """镜头上沿：和 oscar_law.gd 的 _rise 同一条。走近雕像抬 26，离开放下"""
    q = lambda a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); return 40 - 26 * q(20, -84) * (1 - q(-124, -230))
def path():
    """先沿街往左走，到台阶前往上迈八级；镜头跟着人横走，上台阶时再抬"""
    h = Q.stand(X0, 228, True); y = 228.; o = []; f = 0
    while f < 420:
        up = h.x <= X1; h.dir = -1 if f > 6 and h.y > 171 else 0
        if up:
            h.vel = 0; y = max(170., y - 1.0); t = min((q for q in V.TREADS + [228] if q >= y - 1), default=170); ny = t if y < 219 else 228; dy = ny - h.y; h.ground = lambda _, v=ny: v
            for l in h.legs: l.tip = (l.tip[0], l.tip[1] + dy); l.frm = (l.frm[0], l.frm[1] + dy); l.goal = (l.goal[0], l.goal[1] + dy); l.probe = (l.probe[0], l.probe[1] + dy); l.nodes = [(a, b + dy) for a, b in l.nodes]
            h.y = h.goal_y = ny; x = h.x
        for _ in range(2): h.step(1 / 48)
        if up: h.x = x - (.35 if h.y > 171 else 0)
        s = 1 - (y - 170) / 58; s = s * s * (3 - 2 * s); o.append((int(round(h.x)) - 240, int(round(lift(h.x) - 52 * s)), _Pic(h), h.y < 226, f / FPS)); f += 1
        if h.y <= 170 and y <= 170: break
    return o
class _Pic:
    """一帧里的主角：先画好，免得一格一格存六条触手"""
    def __init__(s, h): from oscar_terminal import hero as HE; s.x, s.y = h.x, h.y; a, s.at = HE.pose(h); s.im = a.copy()
def walk():
    from multiprocessing import Pool
    from oscar_terminal import hero as HE
    p = path(); Q.layer(); Q.crowd_steps()
    with Pool(6) as pool: fr = pool.map(frame, p, 8)
    ims = [Image.fromarray(a) for a in fr]; k = [ims[int(i * (len(ims) - 1) / 5)] for i in range(6)]; pal = side(k, gap=0).quantize(255, dither=0); q = [i.quantize(palette=pal, dither=0) for i in ims] ; q += [q[-1]] * 20
    big = [i.resize((960, 540), 0) for i in q]; big[0].save(OUT / "7_走动预览_2倍.gif", save_all=True, append_images=big[1:], duration=40, loop=0, optimize=False)
    o = Image.new("RGB", (480 * 3 + 12, 292 * 2), BG); d = ImageDraw.Draw(o); d.fontmode = "1"
    for i in range(6): n = int(i * (len(ims) - 1) / 5); x, y = i % 3 * 486, i // 3 * 292; o.paste(ims[n], (x, y + 22)); d.text((x + 4, y + 3), f"第 {n} 帧，镜头 {p[n][0]}，上沿 {p[n][1]}", font=F(14), fill=INK)
    o.save(OUT / "7_走动预览_六个机位.png"); print(len(ims), "帧，镜头", p[0][0], "到", p[-1][0]); print("\n".join(parallax([a[0] for a in p])))
def parallax(cs):
    """每层的位移就是倍率乘镜头，查三件事：不反着走，不比前面的层快，镜头每帧不跳"""
    R = dict(天=0, 山脊=.06, 远楼=.18, 中远=.38, 中=.62, 法院和街=1.); o = []; mv = {n: [round(b * k) - round(a * k) for a, b in zip(cs, cs[1:])] for n, k in R.items()}
    o.append("每层总共挪了 " + str({n: sum(v) for n, v in mv.items()})); o.append("反着走的帧 " + str({n: sum(x > 0 for x in v) for n, v in mv.items()})); o.append("镜头一帧最多挪 " + str(max(abs(x) for x in mv["法院和街"]))); return o
# ---------------------------------------------------------------- 检查用图
def checks():
    A = [im_(a).convert("RGB") for a in (street_first(), street_door(), hall.draw(), court.draw("甲"))]; N = ("街上第一眼", "门和台阶", "候审长廊", "法庭")
    save(side([a.convert("L").resize((240, 135), Image.LANCZOS) for a in A], N), "一_去色缩小", False, CHK)
    save(side([im_(street_door(folks=False, crowd=False)), hall.draw(people=False, hx=0), court.draw("甲", None, people=False, hero_=False)], ("门：去掉人", "长廊：去掉人", "法庭：去掉人")), "三_去掉人", False, CHK)
    D = g.ROOT / "docs"; old = [Image.fromarray(Q.street(480, court=False, clock=4.4)), Image.open(D / "奥斯卡事务所/定调.png")]
    old = [o.convert("RGB") if o.size == (480, 270) else o.convert("RGB").resize((480, round(480 * o.height / o.width)), Image.LANCZOS) for o in old]; t = Image.open(D / "奥斯卡探监区/三站并排.png").convert("RGB"); t = t.resize((1452, round(1452 * t.height / t.width)), Image.LANCZOS)
    a, b = side(old + [A[1]], ("旧：法务街", "旧：事务所", "新：法院门口")), side([A[2], A[3], im_(court.draw("乙"))], ("新：候审长廊", "新：法庭甲", "新：法庭乙")); o = Image.new("RGB", (1452, a.height + b.height + t.height + 20), BG); o.paste(a, (0, 0)); o.paste(b, (0, a.height + 6)); o.paste(t, (0, a.height + b.height + 14)); save(o, "五_和别的地方放一起", False, CHK)
    J = [(A[1], (60, 130, 180, 220), "机座和台阶"), (A[1], (180, 60, 300, 150), "门、匾、闸机"), (A[1], (330, 120, 450, 210), "台阶收边、像座"), (A[2], (60, 150, 180, 240), "树盆、长凳、地"), (A[2], (300, 90, 420, 180), "灯、窗台、投币盒"), (A[3], (120, 160, 240, 250), "被告席、底座"), (A[3], (230, 70, 350, 160), "木臂、滑轮、柱身"), (A[3], (290, 170, 410, 260), "篮子、绳桩、原告席")]
    o = Image.new("RGB", (4 * 486, 2 * 388), BG); d = ImageDraw.Draw(o); d.fontmode = "1"
    for i, (a, b, n) in enumerate(J): x, y = i % 4 * 486, i // 4 * 388; o.paste(a.crop(b).resize((480, 360), 0), (x, y + 22)); d.text((x + 4, y + 3), n, font=F(14), fill=INK)
    save(o, "四_接头", False, CHK)
def compare():
    """重画墙以前、以后，上下并排"""
    O = OUT / "_旧版_方砖墙"; r = [side([Image.open(O / f"{n}_1倍.png"), Image.open(OUT / f"{n}_1倍.png")], (f"{t}，旧：方砖", f"{t}，新")) for n, t in (("4_法庭_甲", "法庭"), ("3_候审长廊", "候审长廊"))]; o = Image.new("RGB", (r[0].width, r[0].height * 2 + 6), BG); [o.paste(a, (0, i * (a.height + 6))) for i, a in enumerate(r)]; save(o, "8_里头的墙_旧新对比")
def turtle():
    """定下来的法官：1 倍、6 倍、旧新对比、缩头三格"""
    six = lambda a, n: (a.save(OUT / f"{n}_1倍.png"), a.resize((a.width * 6, a.height * 6), 0).save(OUT / f"{n}_6倍.png")); r = [court.draw("甲", frame=i).crop((180, 0, 310, 90)) for i in range(3)]; six(r[0], "4_法官_陆龟"); O = Image.open(OUT / "_旧版_陆龟/陆龟_旧_1倍.png")
    for ims, names, n in (((O, r[0]), ("旧", "新"), "旧新对比"), (r, ("一 开庭：伸着", "二 缩一半", "三 休庭：全缩进去"), "缩头三格")):
        z = side([a.resize((a.width * 6, a.height * 6), 0) for a in ims], names, 12); z.save(OUT / f"4_法官_陆龟_{n}_6倍.png")
    side(r, None, 2).save(OUT / "4_法官_陆龟_缩头三格_1倍.png")
def statue():
    """像单独一张：垫一块街上夜雾的颜色，不带雨"""
    from . import statue as ST
    a, _ = ST.image(); k = a[..., 3:] / 255; Y = np.linspace(0, 1, a.shape[0])[:, None, None]; bg = np.array([20, 27, 31]) * (.75 + .5 * np.exp(-((Y - .5) / .3) ** 2)); bg = np.floor(bg / 2 + .5) * 2; return (bg * (1 - k) + a[..., :3] * k).astype(np.uint8)[18:236, 24:176]
SHOTS = ((210, 40, 228, "一 旧街，西地铁口东边"), (60, 40, 228, "二 雾口前，像先露全身"), (-104, 14, 228, "三 像跟前，镜头抬 26"), (-262, 40, 228, "四 过了路牌，看见台阶"), (-500, 40, 228, "五 台阶下，平地的镜头"), (-500, -12, 194, "六 上了台阶，匾露出来"))
def shots(): return [im_(Q.street(x - 240, t, hero=(Q.stand(x, y, True), y < 228), clock=4.4)) for x, t, y, _ in SHOTS]
def shots_sheet():
    a = shots(); up = [side(a[i:i + 3], [q[3] for q in SHOTS[i:i + 3]]) for i in (0, 3)]; o = Image.new("RGB", (up[0].width, up[0].height * 2 + 6), BG); o.paste(up[0], (0, 0)); o.paste(up[1], (0, up[0].height + 6)); save(o, "10_从旧街往西走_六个机位", False)
    for i, q in enumerate(a): save(q, f"10_机位{'一二三四五六'[i]}")
def stack(ims, names, up=22):
    o = Image.new("RGB", (max(i.width for i in ims), sum(i.height + up for i in ims)), BG); d = ImageDraw.Draw(o); d.fontmode = "1"; y = 0
    for i, n in zip(ims, names): d.text((4, y + 3), n, font=F(14), fill=INK); o.paste(i, (0, y + up)); y += i.height + up
    return o
def grey():
    O = OUT / "_旧版_街上"; w = lambda a: (lambda b: b.convert("L").resize((b.width // 2, b.height // 2), Image.LANCZOS))(im_(a).convert("RGB").crop((0, 0, 1440, 200))); save(stack([w(Image.open(O / "6_新旧长拼_1倍.png")), w(long())], ("改前：去色、缩一半，世界 x -960 到 480", "改后")), "11_去色缩小长条", False)
def before():
    O = OUT / "_旧版_街上"; a, b = Image.open(O / "6_新旧长拼_1倍.png"), im_(long()); r = []
    for x, n in ((-330, "雾口"), (-730, "法院，平地上看")): r.append(side([i.crop((x + 960, 0, x + 1440, 270)) for i in (a, b)], (n + "，改前", n + "，改后")))
    r.append(side([Image.open(O / "2_门和台阶_1倍.png"), im_(street_door())], ("上了台阶，改前", "上了台阶，改后"))); o = Image.new("RGB", (r[0].width, sum(i.height + 6 for i in r)), BG); y = 0
    for i in r: o.paste(i, (0, y)); y += i.height + 6
    save(o, "12_街上_改前改后")
JOBS = dict(a=lambda: save(street_first(), "1_街上第一眼"), b=lambda: save(street_door(), "2_门和台阶"), c=lambda: save(hall.draw(), "3_候审长廊"), d=lambda: (save(side([court.draw("甲"), court.draw("乙")], ("甲 苔石灰 + 骨白灯（选这套）", "乙 冷墨紫 + 月白灯")), "4_法庭_两套颜色"), save(court.draw("甲"), "4_法庭_甲"), save(court.draw("乙"), "4_法庭_乙")),
 e=lambda: save(judges(), "4_法官三种"), f=lambda: save(plan_street(), "5_街道平面图", False), g=lambda: save(plan_inside(), "5_里头平面图", False), h=lambda: (save(long(), "6_新旧长拼"), save(long(False, near=False, folks=False), "6_新旧长拼_没有人", False)), i=lambda: save(seam().crop((120, 0, 360, 200)), "接缝_去掉人", True, CHK), j=walk, k=checks, l=lambda: save(court.draw("甲"), "4_法庭_甲"), m=compare, n=turtle, o=lambda: save(statue(), "9_公正雕像"), p=shots_sheet, q=grey, r=before)
if __name__ == "__main__":
    for n in (sys.argv[1] if len(sys.argv) > 1 else "".join(JOBS)): t = time.time(); JOBS[n](); print(n, round(time.time() - t, 1), "秒")
