"""牌子、选项、说话框的图上版：照 云/scripts/key_tag.gd 的 NIGHT 那套一笔一笔来，进游戏时直接用 KeyTag.plate()/cap()/notch()。"""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[2]
FONT = ImageFont.truetype(str(P / "fonts/PixelFont_ui.ttf"), 14); BIG = ImageFont.truetype(str(P / "fonts/PixelFont_ui.ttf"), 28)
BG, SHEEN, LOW, RIM, TOP, DOWN, INK, FACE, FTOP, SIDE, KEY = "#141c2c #26344c #0d131f #b07a42 #e2b069 #70482c #ffe6b8 #eec784 #fff0c6 #a06a3a #2b1d24".split()
DIM = "#a98f78"
ARROW = ["...#...", "..###..", ".#####.", "#######", "..###..", "..###..", "..###.."]
han = lambda s: re.search("[\u3000-\u9fff\uff00-\uffef]", s) is not None
def wide(s, f=FONT): s = latin(s); return int(ImageDraw.Draw(Image.new("1", (1, 1))).textlength(s, font=f) + .5)
def pen(im): d = ImageDraw.Draw(im); d.fontmode = "1"; return d
def text(im, x, base, s, c=INK, f=FONT): s = latin(s); pen(im).text((round(x), round(base)), s, font=f, fill=c, anchor="ls")
def plate(im, x, y, w, h=19):
    d = pen(im); d.rectangle((x + 1, y + 1, x + w - 2, y + h - 2), fill=BG); d.line((x + 1, y, x + w - 2, y), fill=TOP); d.line((x + 1, y + 1, x + w - 2, y + 1), fill=SHEEN); d.line((x + 1, y + h - 2, x + w - 2, y + h - 2), fill=LOW); d.line((x + 1, y + h - 1, x + w - 2, y + h - 1), fill=DOWN)
    for a in (x, x + w - 1): d.line((a, y + 1, a, y + h - 2), fill=RIM)
    for a in (x + 1, x + w - 2): d.point((a, y + 1), RIM); d.point((a, y + h - 2), DOWN)
def notch(im, x, y, down=False):
    d = pen(im)
    for i in range(4): h = 3 - i; v = y + i if down else y - i; d.line((x - h, v, x + h, v), fill=LOW if down else SHEEN); d.point((x - h, v), DOWN if down else TOP); d.point((x + h, v), DOWN if down else TOP)
def cap(im, x, y, k):
    d = pen(im); w = 13 if k in "←→↑↓B" else 12
    d.rectangle((x + 1, y, x + w - 2, y + 12), fill=SIDE); d.rectangle((x, y + 1, x + w - 1, y + 11), fill=SIDE); d.rectangle((x + 1, y, x + w - 2, y + 10), fill=FACE); d.rectangle((x, y + 1, x + w - 1, y + 9), fill=FACE); d.line((x + 1, y, x + w - 2, y), fill=FTOP)
    if k in "←→↑↓": [d.point(((x + 3) + (a if k in "↑↓" else b if k == "←" else 6 - b), (y + 2) + (b if k == "↑" else 6 - b if k == "↓" else a)), KEY) for b in range(7) for a in range(7) if ARROW[b][a] == "#"]
    else: text(im, x + 3, y + 10, k, KEY)
    return w
def tag(im, x, line, words, key="E"):
    """「E 说话」：挂在 line（脚下那条线）底下，小尖指着人"""
    w = 5 + 12 + 5 + wide(words) + 7; a = int(min(max(round(x - w / 2), 6), 474 - w)); y = min(line + 7, 249); plate(im, a, y, w); notch(im, min(max(x, a + 6), a + w - 7), y); cap(im, a + 5, y + 3, key); text(im, a + 22, y + (14 if han(words) else 13), words)
def menu(im, x, line, words, pick=0):
    """选项：和提示牌是同一块牌子拉长，还挂在这个人脚下。← → 换，选中的那项垫一块亮底"""
    ws = [wide(s) for s in words]; w = 5 + 13 + sum(q + 12 for q in ws) + 13 + 5 + 4; a = int(min(max(round(x - w / 2), 6), 474 - w)); y = min(line + 7, 249); plate(im, a, y, w); notch(im, min(max(x, a + 6), a + w - 7), y); cap(im, a + 5, y + 3, "←"); u = a + 20; d = pen(im)
    for i, s in enumerate(words):
        if i == pick: d.rectangle((u + 1, y + 2, u + ws[i] + 10, y + 16), fill="#5a3524"); d.line((u + 1, y + 2, u + ws[i] + 10, y + 2), fill="#8a5632"); d.line((u + 2, y + 16, u + ws[i] + 9, y + 16), fill=TOP)
        text(im, u + 6, y + (14 if han(s) else 13), s, "#fff3d2" if i == pick else "#c9ab86"); u += ws[i] + 12
    cap(im, u + 2, y + 3, "→")
def goods(im, x, line, pic, name, price, buy, back, more=True, poor=False):
    """一样货：左边小图，上面名字和价钱，下面按键。和 talk_box.gd 的 _good() 同一套数"""
    w = int(46 + max(wide(name) + 14 + wide(price), 33 * more + 46 + wide(buy) + wide(back))); a = int(min(max(round(x - w / 2), 6), 474 - w)); y = min(line + 7, 230); plate(im, a, y, w, 38); notch(im, min(max(x, a + 6), a + w - 7), y); im.paste(pic, (a + 8, y + 7), pic); u = a + 38
    text(im, u, y + (16 if han(name) else 15), name, "#fff3d2"); text(im, a + w - 8 - wide(price), y + 15, price, "#e0705a" if poor else "#e8b860"); y += 20
    if more: u += cap(im, u, y, "←") + 2; u += cap(im, u, y, "→") + 5
    u += cap(im, u, y, "E") + 5; text(im, u, y + (11 if han(buy) else 10), buy); u += wide(buy) + 12; u += cap(im, u, y, "X") + 5; text(im, u, y + (11 if han(back) else 10), back, "#c9ab86")
def purse(im, s): w = wide(s) + 14; plate(im, 474 - w, 6, w); text(im, 481 - w, 20 if han(s) else 19, s)
def latin(s):
    """这套字里弯引号、省略号是汉字那么宽的一格，英法文里换成直的"""
    return s if han(re.sub("[…]", "", s)) else s.replace("’", "'").replace("“", '"').replace("”", '"').replace("…", "...")
def fold(s, w):
    """折行。两行放得下的，先在句号、逗号后面断；断不出来才按宽断。折成几行定了以后，把宽收到刚好还是这么多行：不让最后剩一两个字单独一行"""
    s = latin(s); L = lines(s, w); n = len(L)
    if n == 2 and (two := at_stop(s, w)): return two
    while n > 1 and w > 24 and len(q := lines(s, w - 2)) == n and max(map(wide, q)) <= w - 2: L = q; w -= 2
    return L
def at_stop(s, w):
    """在标点后面断成两行，挑两行最齐的，差不多齐就挑句号。和 book.gd 的 _at_stop() 一样"""
    h = han(s); best = []
    for i in range(1, len(s) - 1):
        full = s[i] in ("。！？…" if h else ".!?")
        if not full and s[i] not in ("，；：、" if h else ",;:") or (s[i + 1] in "，。？！、…」”：；" if h else s[i + 1] != " "): continue
        two = [s[:i + 1], s[i + 1:].strip()]; a, b = map(wide, two)
        if max(a, b) <= w and min(a, b) >= 28: best.append((max(a, b) - 14 * full, i, two))
    return min(best)[2] if best else None
def lines(s, w):
    """按宽折行；标点不放行首，西文按词"""
    o = [""]
    for q in re.findall("(?:[\u2e80-\uffef“”’…—]|[^\u2e80-\uffef“”’…—\\s]+)[，。？！、…」”：；]*\\s*", s) if han(s) else re.findall("\\S+\\s*", s):
        if o[-1] and wide((o[-1] + q).rstrip()) > w: o.append("")
        o[-1] += q
    return [q.rstrip() for q in o]
def bubble(im, x, y, s, w=150, col=INK):
    """说话：尖朝下，停在头顶 y 上面"""
    L = fold(s, w); W = max(map(wide, L)) + 16; H = len(L) * 16 + 7; a = int(min(max(round(x - W / 2), 6), 474 - W)); b = max(4, y - H - 5); plate(im, a, b, W, H); notch(im, min(max(x, a + 8), a + W - 9), b + H - 1, True)
    for i, q in enumerate(L): text(im, a + 8, b + 16 + i * 16 - (0 if han(s) else 1), q, col)
    return b
