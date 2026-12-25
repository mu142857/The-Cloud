"""男性猫娘的小人：一格一格写的字母图。'.' 透明，其余字母到 PAL 里查颜色。"""
import math, sys, os
import numpy as np
from PIL import Image


def oklch(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
    out = []
    for c in rgb:
        c = min(1., max(0., c))
        c = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(int(round(min(1., max(0., c)) * 255)))
    return tuple(out)


def grid(rows, pal, w=None):
    w = w or max(len(r) for r in rows)
    a = np.zeros((len(rows), w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ':
                continue
            if ch not in pal:
                raise KeyError(f'行 {y} 列 {x}: {ch!r}')
            a[y, x] = (*pal[ch], 255)
    return Image.fromarray(a)


def up(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def place(rows, w):
    """每行写成 '起始列:字母'，或几段用空格隔开，省得数点。"""
    out = []
    for r in rows:
        line = ['.'] * w
        for seg in r.split():
            x, t = seg.split(':'); x = int(x)
            for i, ch in enumerate(t):
                if ch != '_':
                    line[x + i] = ch
        out.append(''.join(line))
    return out


def glass(im, box, rgb, t=.45, edge=None):
    """半透明的目镜：一块区域往 rgb 靠 t；上边和左边一格更亮。只动已经有颜色的格子和 edge 指定的空格。"""
    a = np.array(im).astype(float)
    x0, y0, x1, y1 = box
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            k = t + (.25 if (y == y0 or x == x0) else 0)
            if a[y, x, 3] == 0:
                a[y, x] = (*rgb, 255)
            else:
                a[y, x, :3] = a[y, x, :3] * (1 - k) + np.array(rgb) * k
    return Image.fromarray(a.round().astype(np.uint8)).copy()


def show(im, path, k=10, bg=(214, 196, 172, 255)):
    b = Image.new('RGBA', im.size, bg); b.alpha_composite(im); up(b, k).save(path)
