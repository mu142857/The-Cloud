"""碎瓦坡 后二：只重出这一张。先画（标杆光.back2），再换逆光（照 件换光.py 的数），最后挂旗：垂着的，两道皱，亮边在左上。  后二旗.py [--交]"""
import sys; import 标杆光 as BB; import 标杆 as B0; from 新土 import backlit, KG; from pathlib import Path; import numpy as np; from PIL import Image
CL = Path(__file__).resolve().parents[3]; NEW = CL / 'art/sand_town/逆光/标杆_碎瓦坡'; got = {}
BB.bsave = lambda im, x0, y0, n: got.update(im=np.array(im), at=(x0, y0)); BB.back2(); a = got['im']; x0, y0 = got['at']
air, base, bn_ = .20, .24, 1.2; b = backlit(np.pad(a, ((22, 0), (0, 0), (0, 0))), foot=a.shape[0] + 22, bounce=bn_, base=base, reach=300)[22:]; m = a[..., 3] > 0; lab = KG.rgb2lab(b[..., :3]); k = np.clip((.80 - lab[..., 0]) / .3, 0, 1); g_ = (lab[..., 1] < .012) & (k > 0); lab[..., 1] = np.where(g_, lab[..., 1] * .4 + .010, lab[..., 1]); c = KG.lab2rgb(lab).astype(float) * (1 - air) + np.array(KG.AIR).reshape(3) * air; b[..., :3] = np.round(c); b[..., 3] = a[..., 3]; b[~m] = 0
P = KG.ramp([(.50, .070, 26), (.58, .082, 30), (.66, .090, 34), (.76, .085, 46), (.90, .060, 72)], 9)
Y, X = np.mgrid[y0:y0 + a.shape[0], x0:x0 + a.shape[1]].astype(float); PO = [(2968, 135.5), (2973, 137), (2978.5, 140.5), (2982.5, 146), (2983.5, 152), (2981.5, 158.5), (2982.5, 162.5), (2978.6, 161), (2976, 163.5), (2974, 157.5), (2970.5, 155.5), (2967, 151)]
q = np.zeros(X.shape, bool); px, py = X + .5, Y + .5
for (ax, ay), (bx, by) in zip(PO, PO[1:] + PO[:1]): q ^= ((ay > py) != (by > py)) & (px < (bx - ax) * (py - ay) / (by - ay + 1e-9) + ax)
an = np.degrees(np.arctan2(py - 133.5, px - 2966.5)); up = q & ~np.roll(q, 1, 0); v = np.select([an < 34, an < 45, an < 58, an < 65, an < 80], [.66, .20, .56, .10, .42], .26) - .008 * (py - 140); v = np.where(up & (px > 2969), .97, v); idx = np.clip(np.round(v * (len(P) - 1)), 0, len(P) - 1).astype(int); b[q, :3] = np.array(P)[idx[q]][:, :3]; b[q, 3] = 255
# 窑右边塌下来的断口：换光以后只有每级台阶的平面亮，斜着看是一串飘着的白点。改成沿着断口连成一条线，立面也带一点，越往下越淡（12-25）
nub = m & (X >= 2867) & (X <= 2872) & (Y >= 176) & (Y <= 181); m = m & ~nub; b[nub] = 0      # 单独伸出去的那块砖拿掉
em = np.pad(~m, ((1, 0), (0, 1))); hi_ = em[:-1, :-1]; ri = em[1:, 1:]; ed = m & (hi_ | ri) & (X >= 2838) & (X <= 2889) & (Y > 130) & (Y < 206); wt = np.interp(X, [2838, 2889], [.78, .22]) * np.where(hi_, 1, .72); wt = np.round(wt * 6) / 6
inn = np.roll(np.roll(b[..., :3].astype(float), -3, 0), 3, 1); im_ = np.roll(np.roll(m, -3, 0), 3, 1); inn[~im_] = b[..., :3][~im_]; b[ed, :3] = np.round(inn[ed] * (1 - wt[ed, None]) + np.array([252, 226, 184.]) * wt[ed, None])
if '--交' in sys.argv:
    Image.fromarray(a).save(CL / 'art/sand_town/标杆_碎瓦坡/_层/后二.png'); [Image.fromarray(b).save(d / '后二.png') for d in (NEW, NEW / '_层')]
