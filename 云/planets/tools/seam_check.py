"""找拼缝：两块颜色几乎一样的面挨在一起，明暗和纹理到边上突然断掉，留下一条直缝。
作者 12-30：「我的 sharp edge 的意思就是两个素材拼接起来，乍一看颜色一样，但是实际上看就像有一条缝」。
用法：python seam_check.py 图.png [标红.png] [--box x0,y0,x1,y1] [--scale n]（图是放大过的就写放大了几倍）
只找得到直的、差一点点的缝。真的转角、檐口也可能被标出来，要自己放大看；没标出来也不等于没有。"""
import sys, numpy as np
from PIL import Image
NEAR, FAR, LONG = .006, .085, 10          # 两边差多少算「几乎一样」（OKLab），多长算一条缝


def lab(a):
    c = a / 255.0
    c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    m = np.cbrt(c @ np.array([[.4122, .2119, .0883], [.5363, .6807, .2817], [.0514, .1074, .6300]]))
    return m @ np.array([[.2105, 1.9780, .0259], [.7936, -2.4286, .7828], [-.0041, .4506, -.8087]])


def seams(o, solid):
    """竖缝：(x, y0, y1)，缝在 x-1 和 x 之间。缝两边各三格都是平的，只有中间跳一下，所以画出来的灰缝、亮边不算"""
    d = lambda p, q: np.sqrt(((p - q) ** 2).sum(-1))
    h, w = o.shape[:2]; out = []
    for x in range(3, w - 3):
        l, r = o[:, x - 1], o[:, x]; j = d(l, r)
        flat = np.maximum(d(o[:, x - 3], l), d(o[:, x + 2], r)) < j * .6
        hit = (j > NEAR) & (j < FAR) & flat & solid[:, x - 3:x + 3].all(1)
        up = np.sign(r[:, 0] - l[:, 0])
        y = 0
        while y < h:
            if not hit[y]:
                y += 1; continue
            e = y; miss = 0; n = 0; k = y
            while k < h and miss < 3:                                  # 中间断一两格还算同一条
                if hit[k] and up[k] == up[y]: n += 1; e = k; miss = 0
                else: miss += 1
                k += 1
            if n >= LONG and n >= (e - y + 1) * .75: out.append((x, y, e + 1))
            y = max(e, y) + 1
    return out


def main():
    args = sys.argv[1:]; opt = {}
    for k in ("--box", "--scale"):
        if k in args: i = args.index(k); opt[k] = args[i + 1]; del args[i:i + 2]
    im = Image.open(args[0]).convert("RGBA"); n = int(opt.get("--scale", 1)); ox = oy = 0
    if n > 1: im = im.resize((im.width // n, im.height // n), 0)
    if "--box" in opt: b = [int(v) for v in opt["--box"].split(",")]; ox, oy = b[:2]; im = im.crop(b)
    a = np.array(im); o = lab(a[..., :3].astype(float)); s = a[..., 3] > 0
    found = [("竖", x, y0, x, y1) for x, y0, y1 in seams(o, s)] + [("横", y0, x, y1, x) for x, y0, y1 in seams(o.swapaxes(0, 1), s.T)]
    found.sort(key=lambda f: -(f[3] - f[1] + f[4] - f[2]))
    print(f"{len(found)} 条可疑的缝，长的在前")
    for f in found[:60]: print(f"{f[0]} ({f[1] + ox}, {f[2] + oy}) 到 ({f[3] + ox}, {f[4] + oy})，长 {f[3] - f[1] + f[4] - f[2]}")
    if len(args) > 1:
        z = 4 if a.shape[1] * 4 <= 8000 else 2; p = np.array(im.convert("RGB").resize((im.width * z, im.height * z), 0))
        for k, x0, y0, x1, y1 in found:
            if k == "竖": p[y0 * z:y1 * z, x0 * z - 1:x0 * z + 1] = (255, 50, 50)
            else: p[y0 * z - 1:y0 * z + 1, x0 * z:x1 * z] = (255, 50, 50)
        Image.fromarray(p).save(args[1])


main()
