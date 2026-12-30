"""布局草图：把整座塔竖着剖开，按 layout.py 的尺寸画。画过的三屏、电梯间、轿厢直接缩小贴在它们真正的位置上，没画的地方是平涂。
python -B -m oscar_terminal.plan（在 planets/tools 下跑）"""
from PIL import Image, ImageDraw, ImageFont
from . import layout as L, lift as A, tower as T, shot1 as S1, shot2 as S2, shot3 as S3, folk2
from .kit import ROOT, light, Light
OUT = ROOT / "docs/奥斯卡折跃站"; F = lambda n: ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), n)
Z = .75; X0, W, H = 1240, 2500, 2560                                        # 井正中画在第几列；整张多大（缩小前）
ROOM = {6: (24, 34, 32), 5: (46, 38, 28), 4: (40, 40, 34), 3: (30, 44, 38), 2: (42, 44, 38), 1: (52, 42, 28)}; DOT = {"碰": (120, 230, 208), "人": (246, 178, 96)}
def pic():
    im = Image.new("RGBA", (W, H), (12, 16, 15, 255)); d = ImageDraw.Draw(im); y_ = lambda y: y - L.TOP + 50; big = T.big()
    d.rectangle((X0 - 226, y_(L.TOP), X0 + 226, y_(L.BOTTOM)), fill=(22, 32, 29)); d.rectangle((X0 - 210, y_(L.TOP), X0 + 210, y_(L.BOTTOM)), fill=(16, 22, 20))
    for y in range(L.TOP, L.BOTTOM, 400): b = big["wall"].crop((12, 300, 432, 700)); im.paste(b.crop((0, 0, 420, min(400, L.BOTTOM - y))), (X0 - 210, y_(y)))
    a = X0 + T.PIPE_X
    for y in range(L.TOP, L.PIPE[1], 264):                                 # 接收管：这里按世界尺寸接起来，箍 88 一道
        h = min(264, L.PIPE[1] - y)
        for k in ("in", "out"): b = big[k].crop((0, 0, A.PW, h)); im.alpha_composite(b, (a - A.PX, y_(y)))
    e = big["elbow"]; im.alpha_composite(e, (a + 4 - L.SHAFT, y_(L.PIPE[1]))); y2, y3 = y_(L.PIPE[1]) + 12, y_(L.PIPE[1]) + 117; m = X0 - 226 - 700 + 226
    for f, q in L.FLOORS.items():
        s = q["side"]; a0, a1 = sorted((X0 + s * 226, X0 + s * (226 + q["w"]))); y = y_(q["y"]); d.rectangle((a0, y - q["h"], a1, y), fill=ROOM[f]); d.rectangle((a0, y, a1, y + 14), fill=(38, 54, 48)); d.rectangle((a0, y, a1, y + 2), fill=(130, 150, 128)); d.rectangle((a0 - 6, y - q["h"] - 8, a1 + 6, y - q["h"]), fill=(38, 54, 48)); o = a0 if s < 0 else a1; d.rectangle((o - 8, y - q["h"], o + 8, y + 14), fill=(38, 54, 48))
        for v in range(a0, a1, 480): 0
    d.rectangle((m - 53, y2, X0 - 205, y3), fill=(58, 74, 68)); d.rectangle((m - 53, y2, X0 - 205, y2 + 3), fill=(126, 148, 130)); d.rectangle((m - 53, y3 - 5, X0 - 205, y3), fill=(26, 38, 34)); d.rectangle((m - 53, y2, m + 53, y_(L.FLOORS[2]["y"]) - S1.FL + 4), fill=(58, 74, 68)); d.rectangle((m - 53, y2, m - 49, y_(L.FLOORS[2]["y"]) - S1.FL + 4), fill=(126, 148, 130))
    im.alpha_composite(S1.hall(), (X0 - 226 - S1.W1, y_(L.FLOORS[2]["y"]) - S1.FL)); o = S2.layers(); w = X0 - 226 - S2.WIDE; y = y_(L.FLOORS[4]["y"]) - S2.FL2; sk = o["天"].crop((0, 0, 480, 270)); ct = o["城"].crop((0, 0, 480, 270))
    for i in range(2): c = 480 if i == 0 else S2.WIDE - 480; im.paste(sk.crop((0, 0, c, 230)), (w + i * 480, y)); im.alpha_composite(ct.crop((0, 0, c, 230)), (w + i * 480, y))
    im.alpha_composite(o["墙"], (w, y)); im.alpha_composite(S3.draw().crop((0, 0, 436, 264)), (X0 - 226 - 560, y_(L.FLOORS[6]["y"]) - S3.FL3))
    for f in L.FLOORS: c = T.dup(T.alcove(f)); s = L.FLOORS[f]["side"]; light(c, [Light(48, 26, 1.6, 50, 22, L.FLOORS[f]["glow"][0])], .5, 1.2, .55); im.alpha_composite(c.image(), (X0 + T.alcove_x(f), y_(L.FLOORS[f]["y"]) - T.AF))
    for yc in (1240,):                                                     # 轿厢停在候车厅和柜台之间
        c = A.car_back(); A.panel(c, 4); A.needle(c, A.CX0 + A.DIAL[0], A.CY0 + A.DIAL[1], 18, 3.5); light(c, [Light(A.CX0 + 12, 72, 2, 66, 26, "a")], .5, 1.2, .5); im.alpha_composite(c.image(), (X0 - A.CX0, y_(yc) - A.CY0)); c = A.car_front(); light(c, [Light(A.CX0 + 12, 68, 1.1, 60, 26, "a")], .2, 1.2, .4); im.alpha_composite(c.image(), (X0 - A.CX0, y_(yc) - A.CY0)); im.alpha_composite(big["weight"], (X0 + T.WEIGHT_X - 20, y_(2640 - yc) - 100))
    return im
def label(d, x, y, s, f, c, anchor="mm"):
    b = d.textbbox((x, y), s, font=f, anchor=anchor); d.rectangle((b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4), fill=(10, 14, 13)); d.text((x, y), s, font=f, fill=c, anchor=anchor)
def draw():
    im = pic().convert("RGB").resize((int(W * Z), int(H * Z)), Image.LANCZOS); o = Image.new("RGB", (im.width, im.height + 60), (12, 16, 15)); o.paste(im, (0, 0)); d = ImageDraw.Draw(o); d.fontmode = "1"; X = lambda x: int((X0 + x) * Z); Q = lambda y: int((y - L.TOP + 50) * Z)
    for f, q in L.FLOORS.items():
        s = q["side"]; e = s * (226 + q["w"]); y = Q(q["y"]); top = Q(q["y"] - q["h"]); an = "lm" if s < 0 else "rm"; tx = X(e) + (18 if s < 0 else -18); label(d, tx, top - 28, f"{f}  {q['name']}", F(28), (250, 244, 214), an); label(d, tx, top + 2, f"宽 {q['w']}  层高 {q['h']}", F(21), (160, 176, 160), an)
        row = {}
        for n, u, k in q["spots"]: x = X(s * (141 + u)); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=DOT[k], outline=(10, 14, 13), width=2)
        for i, (n, u, k) in enumerate(sorted(q["spots"], key=lambda t: s * t[1])):
            x = X(s * (141 + u)); w = d.textlength(n, font=F(21)) / 2 + 12; r = 0
            while any(abs(x - a) < w + b for a, b in row.get(r, [])): r += 1
            row.setdefault(r, []).append((x, w)); label(d, x, y + 34 + r * 30, n, F(21), DOT[k])
    label(d, X(0), Q(L.TOP) - 14, "一口井，一部电梯", F(28), (250, 244, 214)); label(d, X(120), Q(500), "接收管", F(21), (120, 230, 208), "mm"); d.line((X(56), Q(500), X(20), Q(500)), fill=(120, 230, 208), width=2); label(d, X(120), Q(1250) - 150, "轿厢", F(21), (250, 246, 220)); label(d, X(-173), Q(1455), "配重", F(21), (170, 180, 170))
    y = o.height - 28; x = 40
    for c, t in ((DOT["碰"], "能碰的"), (DOT["人"], "人在哪"), ((90, 110, 100), "贴了画的是已经画好的，平涂的还没画"), ((90, 110, 100), "一屏 480×270；层和层之间只有这部电梯，厅里全是平地")): d.ellipse((x, y - 8, x + 16, y + 8), fill=c); d.text((x + 28, y), t, font=F(21), fill=(220, 220, 200), anchor="lm"); x += 70 + int(d.textlength(t, font=F(21)))
    o.save(OUT / "布局草图.png"); return o
if __name__ == "__main__": draw()
