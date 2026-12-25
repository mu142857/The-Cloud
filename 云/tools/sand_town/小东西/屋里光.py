"""新房子屋里的小物件换光（缸婆家、面铺、拉坯铺）。原图不动，存到 art/sand_town/逆光/小物件/：
  <名>.png      平常的：屋里的散光，没有光柱。章鱼变成它、补上瓦以后，都用这张
  <名>_光.png   站在原位、光柱（或灶火）开着时用的：照到的地方亮。一样大，整张换
  屋里光.py [看 图.png]      出图；看 = 三间屋拼出来放大
光柱照 沙漠房子/细_下街一.py 的数：从口子往下，每下 1 格往右 .52。"""
import sys, json; from pathlib import Path; 我_ = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
sys.path[:0] = [str(我_.parent / '定调一屏')]; from 光 import *
from PIL import Image
ROOT = 我_.parents[2]; OUT = ROOT / 'art/sand_town/逆光/小物件'; AR = ROOT.parent / 'cloud_steam/art/areas/sand_huaishu'
# 屋 → 光柱 [(口子 x, y, 到哪儿, 宽, [挡住的几道])]，灶火 [(x, y, 半径)]
XM = 765 + 61 * .52
LIGHT = dict(gang=([(54, 340, 400, 13, ())], []), mian=([(343, 325, 400, 14, ())], [(262, 393, 62)]), pi=([(765, 275, 335, 17, ()), (XM, 341, 400, 17, ((-9, -7), (-4, -1.5), (2, 5.5)))], []))
MINE = [p for p in json.loads((AR / 'walk.json').read_text())['props'] if p.get('house') in LIGHT]
rd = lambda p: np.array(Image.open(p).convert('RGBA'))
def src(n): f = ROOT / f'art/sand_town/小物件/{n}.png'; g = AR / f'props/{n}.png'; a = rd(g); return rd(f) if f.exists() and Image.open(f).size == a.shape[1::-1] else a
def base(a, n=''):
    """屋里的散光：原图左上亮右下暗的样子留着，整件压暗，颜色收到和墙上架子里的东西一样。"""
    m = a[..., 3] > 127; l = rgb2lab(a[..., :3]); L, A_, B_ = l[..., 0], l[..., 1], l[..., 2]; C = np.hypot(A_, B_); h = np.degrees(np.arctan2(B_, A_)); med = np.median(L[m])
    pale = m & (((C < .034) & (L > .62)) if n != '面缸' else (C < .05)); pot = m & ~pale & (h > 5) & (h < 56) & (C > .050); wood = m & ~pot & ~pale; o = L.copy()
    o[m] = .390 + (L[m] - med) * .70; o[pot] += .022; o[pale] = np.clip(.455 + (L[pale] - .76) * .85, .30, .60)
    y = np.arange(a.shape[0])[:, None] / a.shape[0]; o = o - .035 * y; top = m & ~shift(m, 0, 1, False); o[top] += .055                       # 朝天的边亮一点，不勾白
    C2 = np.where(pot, np.clip(C * .95, .060, .085), np.where(pale, .040, np.clip(C, .046, .058))); h2 = np.where(pot, np.clip(h, 30, 42), np.where(pale, np.interp(o, [.32, .48], [38, 58]), np.where((h > -40) & (h < 125), np.clip(h, 36, 48), h))); w = np.clip((.30 - o) / .12, 0, 1); h2 = np.where((h2 > 0) & (h2 < 110), h2 - (h2 - 26) * w * .6, h2)
    o = np.clip(o, .20, .62); r = np.zeros_like(a); r[m, :3] = lab2rgb(np.dstack([o, C2 * np.cos(np.radians(h2)), C2 * np.sin(np.radians(h2))]))[m]; r[m, 3] = 255; return r
def lit(b, p):
    """站在原位：光柱扫到的那几格亮起来，朝天的边最亮；没扫到的，离光近的那一侧沾一点光。灶火照亮朝火的一侧。"""
    beams, fires = LIGHT[p['house']]; h, w = b.shape[:2]; m = b[..., 3] > 0; Y, X = np.mgrid[:h, :w]; X = X + p['at'][0] + .5; Y = Y + p['at'][1] + .5; l = rgb2lab(b[..., :3]); d = np.zeros((h, w)); hot = np.zeros((h, w)); top = m & ~shift(m, 0, 1, False); up = l[..., 0] - np.roll(l[..., 0], 1, 0) > .05
    for bx, by, y1, bw, bars in beams:
        c = bx + (Y - by) * .52; z = m & (np.abs(X - c) <= bw / 2) & (Y >= by) & (Y <= y1 + 3)
        for u, v in bars: z &= ~((X - c >= u) & (X - c < v))
        core = z & (np.abs(X - c + bw * .12) <= bw * .22); d = np.where(z, np.maximum(d, .15 + .05 * core), d); d = np.where(z & (top | (up & core)), .36, d)
        g = np.exp(-np.maximum(np.abs(X - c) - bw / 2, 0) / 9) * (Y >= by - 4) * (Y <= y1 + 3) * .075; right = m & ~shift(m, -1, 0, False); left = m & ~shift(m, 1, 0, False); side = np.where(X < c, right, left); d = np.where(m & ~z, np.maximum(d, np.floor((g + g * 1.1 * side) * 40) / 40), d)
    for fx, fy, R in fires:
        q = np.clip(1 - np.hypot(X - fx, Y - fy) / R, 0, 1); face = m & ~shift(m, 1, 0, False); u = np.clip(1 - (X - X[0, 0]) / (w * .55), 0, 1); k = np.floor((q * (.05 + .20 * u) + .10 * q * face) * 30) / 30; hot = np.maximum(hot, k * m)
    t = d + hot; l[..., 0] = np.minimum(l[..., 0] + t, .93); k = np.clip(t / .20, 0, 1); hi = np.clip((l[..., 0] - .72) / .2, 0, 1); C = .070 * (1 - hi * .45); a_, b_ = C * np.cos(np.radians(62)), C * np.sin(np.radians(62)); f = np.clip(hot / .14, 0, 1)
    l[..., 1] = l[..., 1] * (1 - .55 * k) + a_ * .55 * k + .034 * f; l[..., 2] = l[..., 2] * (1 - .55 * k) + b_ * .55 * k + .036 * f; o = b.copy(); q = m & (t > 0); o[q, :3] = lab2rgb(l)[q]; return o
def run():
    R = {}
    for p in MINE:
        a = src(p['id']); b = base(a, p['id']); o = lit(b, p); assert ((b[..., 3] > 0) == (a[..., 3] > 127)).all() and b.shape == a.shape; Image.fromarray(b).save(OUT / f"{p['id']}.png"); f = OUT / f"{p['id']}_光.png"; ch = int((b != o).any(-1).sum())
        if ch > 6: Image.fromarray(o).save(f)
        else: f.unlink(missing_ok=True); o = b
        R[p['id']] = (p, b, o, ch)
    return R
def look(R, out):
    sys.path[:0] = [str(我_.parent / '把关')]; import 拼屏 as K
    V = [('gang', 142, 400, (30, 330, 170, 404)), ('mian', 262, 400, (222, 316, 436, 404)), ('pi', 702, 400, (620, 268, 864, 404))]; T = []
    for hs, px, py, (x0, y0, x1, y1) in V:
        K.INN = hs; a, m, _ = K.shot(px, py, '露天', 14); cx, cy = K.S.cx, K.S.cy; n = [i + 1 for i, k in enumerate(K.S.names) if k[0] == '章鱼']; me = np.isin(K.S.ids, n); im = Image.fromarray(a).convert('RGBA')
        for p, b, o, ch in R.values():
            if p['house'] == hs: t = Image.fromarray(o); im.paste(t, (p['at'][0] - cx, p['at'][1] - cy), t)
        c = np.array(im)[..., :3]; c[me] = a[me]; print(hs, K.room(c)); Image.fromarray(c).save(Path(out).parent / f'屋_{hs}.png'); c = Image.fromarray(c[y0 - cy:y1 - cy, max(0, x0 - cx):x1 - cx]); T.append(c.resize((c.width * 5, c.height * 5), 0))
    W = Image.new('RGB', (max(t.width for t in T), sum(t.height + 8 for t in T)), (20, 16, 18)); y = 0
    for t in T: W.paste(t, (0, y)); y += t.height + 8
    W.save(out)
if __name__ == '__main__':
    R = run(); print({n: q[3] for n, q in R.items()}); len(sys.argv) > 2 and look(R, sys.argv[2])
