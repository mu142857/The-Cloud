"""量频闪：python -B tools/oscar_metro_flicker.py 甲_亮度.csv 乙_亮度.csv 输出.png
频闪的通行标准（WCAG 2.3.1）：相邻一亮一暗差到最大亮度的一成以上才算闪一次，任何一秒里不许超过三次。这里收得更紧，差百分之三就算。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import oscar_metro_preview as mp


def swings(v, least):
    """来回摆的次数：从一个高点到低点（或反过来）差够 least 才记一次。返回每一次发生在第几张"""
    out = []; ext = v[0]; way = 0; last = 0
    for i, q in enumerate(v):
        if way >= 0 and q > ext or way <= 0 and q < ext or way == 0: 
            if way: ext = q; last = i
            elif abs(q - ext) >= least: way = 1 if q > ext else -1; out.append(i); ext = q
        elif abs(q - ext) >= least: way = -way; out.append(i); ext = q
    return np.array(out)


def relative(v): v = v / 255; return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


def main(files, path):
    im = Image.new("RGB", (1400, 250 * len(files)), (18, 18, 20)); d = ImageDraw.Draw(im); d.fontmode = "1"
    for k, f in enumerate(files):
        a = np.loadtxt(f, delimiter=",", skiprows=1); t = a[:, 0]; y0 = 250 * k + 30; H = 190; X = lambda s: int(40 + (s - t[0]) / (t[-1] - t[0]) * 1340); fps = 1 / np.median(np.diff(t)); top = 90.0
        for g in range(0, int(t[-1]) + 1, 4): d.line([(X(g), y0), (X(g), y0 + H)], fill=(36, 36, 40)); d.text((X(g) + 2, y0 + H + 1), f"{g}", font=mp.FONT, fill=(130, 128, 122))
        for g in (30, 60, 90): d.line([(40, y0 + H - g / top * H), (1380, y0 + H - g / top * H)], fill=(36, 36, 40)); d.text((10, y0 + H - g / top * H - 8), str(g), font=mp.FONT, fill=(130, 128, 122))
        note = []
        for c, name, col in ((3, "车窗那一条", (110, 150, 190)), (0, "整屏", (240, 200, 120))):
            v = a[:, 3] if c else a[:, 1:3].mean(1); d.line([(X(s), y0 + H - min(q, top) / top * H) for s, q in zip(t, v)], fill=col, width=2); r = relative(v); w = swings(r, .03); one = [np.sum((w >= i) & (w < i + fps)) for i in range(len(v))]; j = np.abs(np.diff(v)); note.append(f"{name}：一秒里最多摆 {max(one) if len(w) else 0} 次，相邻两张最多差 {j.max():.1f}"); print(Path(f).stem, note[-1], "最大在第", round(t[int(j.argmax())], 2), "秒")
        d.text((40, y0 - 24), Path(f).stem.replace("_亮度", "") + "　黄：整屏平均亮度，蓝：车窗那一条（满级 255）　" + "；".join(note[::-1]), font=mp.FONT, fill=(230, 220, 200))
    im.save(path)


if __name__ == "__main__": main(sys.argv[1:-1], sys.argv[-1])
