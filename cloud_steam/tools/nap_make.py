#!/usr/bin/env python3
"""（不用了：这几格 12-25 起由 云/tools/beings/liu.py 的 kuai_lie 重画，跑这个会把新图盖掉，所以要加 --旧图 才跑。）
快手在茶馆睡着那几格：python3 -B tools/nap_make.py。都从他躺着的那一格（第 12 格）改出来，不另画人。scripts/nap_pick.gd 用。
接在 sand_pickpocket 那张图 16 格后面：16～21 胸口从瘪到鼓；22 帽子动一下，23、24 翘着的脚放下来；25 翻到一半；26～28 背朝外睡，喘气；
29～31 只有一条胳膊（举起来、压住、抱着），画在主角前面，才压得住触手。
两张图（逆光的、素的）都改，../云/art/characters 和 art/patrol 两处都写。那边 tools/beings/tou.py 重出了图，再跑一遍这个就行：只留前 16 格，后头重接。"""
import json, math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
WHO = "sand_pickpocket"
DIRS = [HERE.parent / "云/art/characters" / WHO, HERE / "art/patrol" / WHO]
W, H, COLS, OLD, X, FOOT = 80, 68, 4, 16, 12, 63      # X = 躺着那格最左边的一列；下面的列都从它数起
GONE = (0, 0, 0, 0)

def cell(im, k): return im.crop((k % COLS * W, k // COLS * H, k % COLS * W + W, k // COLS * H + H))

def column(im, x):
    ys = [y for y in range(H) if im.getpixel((x, y))[3]]
    return (ys[0], [im.getpixel((x, y)) for y in range(ys[0], FOOT + 1)]) if ys else (FOOT + 1, [])

def swell(im, h, a=11, b=26):
    """胸口鼓 h 格：一列一列拉高，顶上两格原样，底边不动"""
    out = im.copy()
    for c in range(a, b + 1):
        x = X + c; top, col = column(im, x)
        k = round(h * math.sin(math.pi * (c - a + 1) / (b - a + 2)) ** 0.7)
        if k <= 0 or len(col) < 4: continue
        rest = col[2:]; n = len(rest) + k
        new = col[:2] + [rest[min(int(i * len(rest) / n), len(rest) - 1)] for i in range(n)]
        for i, p in enumerate(new): out.putpixel((x, top - k + i), p)
    return out

def leg(im, d):
    """翘着的那条腿放下来：越往脚尖放得越多"""
    out = im.copy(); part = {}
    for c in range(27, 51):
        edge = 58 if c >= 38 else 57
        for y in range(44, edge):
            p = im.getpixel((X + c, y))
            if p[3]: part[(c, y)] = p; out.putpixel((X + c, y), GONE)
    for (c, y), p in part.items():
        ny = y + int(d * min((c - 26) / 14, 1.0) + 0.5)
        if ny <= 61: out.putpixel((X + c, ny), p)
    return out

def hat(im, d):
    """帽子往上掀 d 格"""
    out = im.copy()
    for c in range(1, 11):
        for y in range(50, 58):
            p = im.getpixel((X + c, y))
            if p[3] and y - d >= 0: out.putpixel((X + c, y - d), p)
    return out

def back(im, base):
    """背朝外：胸前的白毛换成背上的毛色。上边受光，往下两档暗"""
    g = lambda c, y: base.getpixel((X + c, y))
    rim, fur, mid, low, dark = g(13, 55), g(13, 58), g(12, 61), g(12, 62), g(17, 63)
    out = im.copy()
    for c in range(11, 22):
        top, col = column(im, X + c)
        for i in range(len(col)):
            f = i / max(len(col) - 1, 1)
            out.putpixel((X + c, top + i), rim if i == 0 else fur if f < 0.36 + 0.02 * (c - 11) else mid if f < 0.62 else low if f < 0.84 else dark)
    return out

def arm(base, pts, paw):
    """只有一条胳膊：三格粗，上边亮，头上一只手"""
    g = lambda c, y: base.getpixel((X + c, y))
    rim, fur, low, hand, shade = g(13, 55), g(13, 58), g(12, 61), g(47, 47), g(45, 49)
    out = Image.new("RGBA", (W, H), GONE)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            flat = abs(x1 - x0) >= abs(y1 - y0)
            for k, p in ((-1, rim), (0, fur), (1, low)): out.putpixel((X + x + (0 if flat else k), y + (k if flat else 0)), p)
    px, py = paw
    for dy, row in enumerate(["_aa_", "aaaa", "abbb", "_bb_"]):
        for dx, ch in enumerate(row):
            if ch != "_": out.putpixel((X + px + dx, py + dy), hand if ch == "a" else shade)
    return out

def frames(im):
    b = cell(im, 12); down = leg(b, 7); rolled = lambda h: back(swell(down, h), b)
    out = [swell(b, h) if h else b for h in range(6)]
    out += [hat(b, 2), hat(leg(b, 4), 1), swell(down, 2)]      # 胸口还瘪着，看着像能下手，其实要翻身了
    out += [back(swell(down, 7), b), rolled(4), rolled(5), rolled(6)]
    out += [arm(b, [(10, 58), (12, 51), (15, 46)], (14, 42)), arm(b, [(10, 58), (14, 54), (19, 54)], (19, 52)), arm(b, [(11, 59), (15, 58), (20, 56)], (20, 54))]
    return out

def main():
    for d in DIRS:
        p = d / f"{WHO}.json"; book = json.loads(p.read_text()); n = 0
        for tail in ("", "_素"):
            f = d / f"{WHO}{tail}.png"
            if not f.exists(): continue
            im = Image.open(f).convert("RGBA").crop((0, 0, W * COLS, H * OLD // COLS)); new = frames(im); n = len(new)
            out = Image.new("RGBA", (W * COLS, H * ((OLD + n + COLS - 1) // COLS)), GONE); out.paste(im, (0, 0))
            for i, c in enumerate(new): out.paste(c, ((OLD + i) % COLS * W, (OLD + i) // COLS * H))
            out.save(f)
            if not tail: tops = [c.getbbox()[1] for c in new]
        book["count"] = OLD + n; book["eyes"] = book["eyes"][:OLD] + [None] * n; book["look"] = book["look"][:OLD] + [0] * n
        if "tops" in book: book["tops"] = book["tops"][:OLD] + tops
        book["_nap"] = "16 格以后是 cloud_steam/tools/nap_make.py 接上的：睡着喘气、翻身、抱住触手"
        p.write_text(json.dumps(book, ensure_ascii=False, indent=1 if p.read_text().startswith("{\n \"") else None))
        print(d, OLD + n)

if __name__ == "__main__":
    import sys
    if "--旧图" not in sys.argv: sys.exit("没跑：快手睡着那几格归 云/tools/beings/liu.py 画了，跑这个会把新图盖掉")
    main()
