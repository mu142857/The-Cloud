"""窑坡的公用东西：能走的线、颜色、几种窑墙。坐标 = 整个镇子的坐标（y 往下）。画法借 land/浮雕.py（先堆高低，再统一打光），没有改它。"""
import sys; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'land')]
from 浮雕 import *; from 浮雕 import Relief as R0
OUTY = CLOUD / 'art' / 'sand_town' / '窑坡'; T_ = json.loads((CLOUD / 'docs' / '砂岩星球' / '陶瓦镇其余部分.json').read_text()); LN = {q['id']: q['points'] for q in T_['lines']}
BX, BY, BW, BH = 3400, 190, 1660, 950
GP = [*LN['下街东口~窑口'], *LN['窑口~通风井口'][1:], *LN['通风井口~坡顶'][1:], *LN['坡顶~坑西沿'][1:]]; G = lambda x: line_at(GP, x)
KP = LN['窑背脚~窑背顶']; SL = (KP[0][1] - KP[1][1]) / (KP[1][0] - KP[0][0]); KB = lambda x: KP[0][1] - (np.asarray(x, float) - KP[0][0]) * SL; KT = lambda x: line_at(KP, x); PATH = lambda x: line_at(LN['晒场口~坡顶'], x)
# ---- 颜色
MUD = Mat(.605, .060, 52, .5, (17, 9)); MUD2 = Mat(.655, .054, 60, .4, (13, 8)); BRK = Mat(.575, .076, 42, .3, (9, 6)); STN = Mat(.565, .056, 48, .4, (9, 7)); SAG = Mat(.60, .066, 48, .3); SAG2 = Mat(.635, .058, 56, .3); SAG3 = Mat(.555, .056, 38, .3)
REAR = Mat(.555, .062, 40, .5, (17, 9)); REAR2 = Mat(.60, .056, 48, .4, (13, 8)); IRON = Mat(.46, .022, 40, .3); HOLE = Mat(.285, .026, 20, 0); CHIM = Mat(.60, .066, 42, .4, (9, 7)); WOODK = Mat(.52, .045, 52, .4, (4, 9)); SANDK = Mat(.60, .046, 66, .5, (11, 4))
sk = lambda f, g=G: (lambda u, v, s: f(u, g(u) + v, s))      # 顺着坡走的花纹：v = 离坡面多高
def t_mud(u, v, s):                                     # 窑泥：一把一把抹上去的手印弧，干裂的细缝，雨水冲出来的浅沟；大块深浅慢慢变
    d = 1.1 * bnoise(u, v, 27, 13, s) + .8 * bump(u, v, s + 3, 15, 8, .8); a = np.sin((u * .9 + v * 1.7 + 6 * wave(u, 17, s + 1)) / 3.4); d = d + .55 * (a > .72) * (bnoise(u, v, 21, 11, s + 5) > .1) - .55 * (a < -.8) * (bnoise(u, v, 21, 11, s + 5) > .1)
    return d - .8 * ((wave(u, 2.6, s + 6) > .7) & (v < 30 + 14 * wave(u, 9, s + 7)) & (v > 8))
def t_kbrick(u, v, s, bw=11, bh=5, A=Mat(.545, .050, 28, 0), B=Mat(.62, .066, 54, 0)):                     # 窑砖：深浅不一，火烧过的发紫；缝只零星露出来
    j = np.floor((v + .5 * wave(u, 31, s)) / bh); x = u + (j % 2) * bw / 2 + 2 * cellrand(j, 1, s); i = np.floor(x / bw); r, r2 = cellrand(i, j, s), cellrand(i, j, s + 1); f, g = v - j * bh, x - i * bw; seam = ((f < 1) & (r2 > .35)) | ((g < 1) & (r2 > .5))
    k = (r - .5) * 1.9 - .8 * seam + .6 * ((f > bh - 1.1) & (r > .55)); return k, [(r2 < .13, A, k), (r2 > .90, B, k)]
def t_krub(u, v, s): r, r2, e, x, y = _vor(u, v, 13, 9, s); g = e < .8; return np.where(g, -1., (r - .5) * 1.5 + .8 * ((y - x) > 3.8) - .7 * ((x - y) > 4.6)), [((r2 > .80) & ~g, Mat(.575, .060, 44, 0), (r - .5) * 1.4)]
def _vor(u, v, cu, cv, s): from 房库 import vor; return vor(u, v, cu, cv, s)
MUD.tex, MUD2.tex, REAR.tex, REAR2.tex = (sk(t_mud),) * 4; BRK.tex = sk(t_kbrick); STN.tex = sk(t_krub)
class Relief(R0):
    def ell(s, cx, cy, rx, ry, p=2.): return (np.abs((s.X - cx) / rx) ** p + np.abs((s.Y - cy) / ry) ** p) < 1
    def soot(s, cx, y0, y1, w, k=2.2, seed=0):          # 烟黑：从孔口往上，越往上越宽越淡，边上一缕一缕
        t = np.clip((y0 - s.Y) / max(1, y0 - y1), 0, 1.2); q = np.abs(s.X - cx - 1.6 * wave(s.Y, 9, seed)) / (w * (.55 + .75 * t) * (1 + .25 * wave(s.X, 3, seed + 1))); m = np.clip(1.25 - q * q, 0, 1) * np.clip((y0 + 2 - s.Y) / 3, 0, 1) * np.clip(1.25 - .75 * t, 0, 1); s.K -= np.where(s.I >= 0, k * m, 0)
def glow(img, x0, y0, cx, cy, w, h, hot=1., seed=0, halo=2.2):      # 孔里的火：芯子亮黄，往外橙、红；孔边的砖映上两圈暖色
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + x0 + .5, yy + y0 + .5; q = np.maximum(np.abs(X - cx) / (w / 2), np.abs(Y - cy) / (h / 2)); f = np.hypot((X - cx) / (w / 2), (Y - cy - h * .12) / (h / 2)) + .22 * wave(X * 1.7 + Y, 2.3, seed); a = img[..., 3] == 255
    c = lambda L, C, h_: np.array(from_lch(L, C, h_)[:3]); d = np.hypot((X - cx) / w, (Y - cy) / h)
    for lim, amt in ((halo, .16), (halo * .66, .20)): m = a & (d < lim * .5 + .5 + .12 * wave(X + Y, 5, seed + 2)) & (q > 1); img[m, :3] = np.round(img[m, :3] * (1 - amt * hot) + c(.68, .15, 46) * amt * hot)
    for lim, col in ((9, c(.44, .11, 32)), (1.12, c(.58, .16, 40)), (.82, c(.70, .165, 54)), (.50 * hot + .08, c(.84, .13, 80))): m = a & (q <= 1) & (f < lim); img[m, :3] = col
def save(a, n): p = OUTY / f'{n}.png'; p.parent.mkdir(parents=True, exist_ok=True); (a if isinstance(a, Image.Image) else Image.fromarray(a)).save(p); return p
