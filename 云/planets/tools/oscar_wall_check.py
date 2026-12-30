"""金融街的墙：数黑边、大块纯色、一模一样的砖和裂纹，出一张标红的图。
python oscar_wall_check.py 图.png [出图.png] [--box x0,y0,x1,y1]
图要的是街那一层（main.png 拼起来的，有透明），不给就自己从 art/oscar/mall/blocks 拼。
数字只当报警：数下去了不等于好看，更不许为了过数去撒噪点。
 黑边：① 贴着透明处的轮廓像素，比往里两三格暗 14 以上；② 一到两格宽、十格以上长的近黑直线，两边都比它亮 12 以上
 黑带：四到十格高、六十格以上长的近黑横条
 纯色块：24×12 的窗里只有一个颜色，数这些窗盖住的面积
 大墙（单独一项，--walls）：96×48 的窗里 97% 以上是石头，中间没有门窗、铺子、灯、洞。这是布局的毛病，该打通或者改窄，不是加质感
 重复：16×12 的石头小图，去掉深浅以后和别处一模一样"""
import sys, json; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__file__).resolve().parent.parent
W3 = np.array([.299, .587, .114]); DARK = 34
def street():
    o = Image.new("RGBA", (4800, 1860))
    for q in json.loads((P / "data/maps/oscar_mall.json").read_text())["blocks"]: o.paste(Image.open(P / "art/oscar/mall/blocks" / q["id"] / "main.png").convert("RGBA"), tuple(q["at"]))
    return o
def runs(a, n, axis):
    """a 里沿 axis 连着至少 n 格的才留下"""
    a = a if axis == 0 else a.T; o = np.zeros_like(a); c = np.zeros(a.shape[1], int)
    for y in range(a.shape[0]): c = np.where(a[y], c + 1, 0); o[y] = c >= n
    c = np.zeros(a.shape[1], int); r = np.zeros_like(a)
    for y in range(a.shape[0] - 1, -1, -1): c = np.where(o[y], n, c - 1); r[y] = c > 0
    return r if axis == 0 else r.T
def cover(ok, h, w):
    """ok[y,x]：左上角在这儿的窗合格。返回被盖住的格子"""
    d = np.zeros((ok.shape[0] + h, ok.shape[1] + w), int); y, x = np.nonzero(ok); np.add.at(d, (y, x), 1); np.add.at(d, (y + h, x), -1); np.add.at(d, (y, x + w), -1); np.add.at(d, (y + h, x + w), 1); return d.cumsum(0).cumsum(1)[:ok.shape[0], :ok.shape[1]] > 0
def same(v, h, w):
    """窗里全是同一个值的左上角"""
    H = np.zeros(v.shape, bool); a = v[:, 1:] == v[:, :-1]; b = v[1:] == v[:-1]; A = np.pad(a.astype(int).cumsum(1), ((0, 0), (1, 0))); B = np.pad(b.astype(int).cumsum(0), ((1, 0), (0, 0)))
    e = np.zeros(v.shape, bool); e[:, :v.shape[1] - w + 1] = (A[:, w - 1:] - A[:, :A.shape[1] - w + 1]) == w - 1; f = np.zeros(v.shape, bool); f[:v.shape[0] - h + 1] = (B[h - 1:] - B[:B.shape[0] - h + 1]) == h - 1
    E = np.pad(e.astype(int).cumsum(0), ((1, 0), (0, 0))); H[:v.shape[0] - h + 1] = (E[h:] - E[:-h]) == h; return H & f
def check(im):
    a = np.array(im.convert("RGBA")).astype(int); m = a[..., 3] > 0; Y = a[..., :3] @ W3; sh = lambda q, dy, dx: np.roll(q, (dy, dx), (0, 1)); edge = np.zeros_like(m)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):                     # 外头在 (-dy,-dx) 那边，往里是 (dy,dx)
        out = ~sh(m, dy, dx); i2, i3 = sh(Y, -2 * dy, -2 * dx), sh(Y, -3 * dy, -3 * dx); ok = sh(m, -2 * dy, -2 * dx) & sh(m, -3 * dy, -3 * dx); edge |= m & out & ok & (np.minimum(i2, i3) - Y > 14)
    edge[[0, -1]] = 0; edge[:, [0, -1]] = 0; line = np.zeros_like(m); k = m & (Y < DARK)
    for ax in (0, 1):
        s = (lambda q, n: np.roll(q, n, 1 - ax))
        for w in (1, 2):
            c = k.copy()
            for i in range(w): c &= s(k, -i)
            c &= s(m, 1) & s(m, -w) & (s(Y, 1) - Y > 12) & (s(Y, -w) - Y > 12); c = runs(c, 10, ax)
            for i in range(w): line |= s(c, i)
    band = runs(k, 4, 0) & ~runs(k, 11, 0); band = runs(band, 60, 1)
    code = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]; code = np.where(m, code, -1 - np.arange(code.size).reshape(code.shape)); flat = cover(same(code, 12, 24), 12, 24)
    st = m & (a[..., 2] > a[..., 0] + 6) & (a[..., 2] >= a[..., 1]); u, inv = np.unique(np.where(st, Y.round().astype(int), -1), return_inverse=True); v = inv.reshape(m.shape).astype(np.int64); h, w = 12, 16; r = np.random.default_rng(1); H_, W_ = v.shape
    d = np.zeros_like(v); d[:, 1:] = v[:, 1:] - v[:, :-1]; e = np.zeros_like(v); e[1:] = v[1:] - v[:-1]; K1, K2 = r.integers(1, 2 ** 40, (h, w)), r.integers(1, 2 ** 40, (h, w)); sig = np.zeros((H_ - h, W_ - w), np.int64); cnt = np.zeros_like(sig); good = np.ones_like(sig, bool)
    for y in range(h):
        for x in range(w):
            q = (slice(y, y + H_ - h), slice(x, x + W_ - w)); good &= st[q]
            if x: sig += d[q] * K1[y, x]
            if y: sig += e[q] * K2[y, x]
            if x and y: cnt += (d[q] != 0) & (e[q] != 0)
    good &= cnt >= 6; g = np.flatnonzero(good.ravel()); _, i, n = np.unique(sig.ravel()[g], return_inverse=True, return_counts=True); p = g[n[i] > 1]; z = np.zeros((H_, W_), bool); z[p // (W_ - w), p % (W_ - w)] = True; dup = cover(z, h, w)
    A = max(1, int(m.sum())); return dict((k, float(v)) for k, v in dict(轮廓黑边=int(edge.sum()), 黑直线=int(line.sum()), 黑横带占比=round(100 * band.sum() / A, 1), 纯色块占比=round(100 * (flat & m).sum() / A, 1), 重复占比=round(100 * (dup & m).sum() / A, 1), 最深一档占比=round(100 * (m & (Y < 28.5)).sum() / A, 1)).items()), (edge | line | band, flat, dup)
def walls(im, w=96, h=48, k=.97):
    """哪些地方是大面积实心墙。返回一张图"""
    a = np.array(im.convert("RGBA")).astype(int); st = (a[..., 3] > 0) & (a[..., 2] >= a[..., 0] + 5) & (a[..., :3].sum(-1) < 330); I = np.pad(st.astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0))); n = I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w]; ok = np.zeros(st.shape, bool); ok[:n.shape[0], :n.shape[1]] = n >= k * w * h; return cover(ok, h, w)
def paint(im, marks):
    a = np.array(im.convert("RGB")).astype(float) * .8 + 14
    for q, c, t in zip(marks[::-1], ((90, 170, 255), (255, 190, 60), (255, 40, 40)), (.3, .35, 1)): a[q] = a[q] * (1 - t) + np.array(c) * t
    return Image.fromarray(a.astype(np.uint8))
if __name__ == "__main__":
    v = sys.argv[1:]; box = None
    if "--box" in v: i = v.index("--box"); box = tuple(map(int, v[i + 1].split(","))); del v[i:i + 2]
    big = "--walls" in v; v = [q for q in v if q != "--walls"]
    im = Image.open(v[0]).convert("RGBA") if v and v[0] != "-" else street(); im = im.crop(box) if box else im
    if big: q = walls(im); print(f"大面积实心墙 {100 * q.mean():.1f}%"); len(v) > 1 and paint(im, (q, q & False, q & False)).save(v[1]); sys.exit()
    r, q = check(im); print("　".join(f"{k} {n:g}{'%' if '占比' in k else ''}" for k, n in r.items()))
    if len(v) > 1: paint(im, q).save(v[1]); print("红 = 黑边和黑带，黄 = 大块纯色，蓝 = 重复的小图")
