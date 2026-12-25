"""集市和赶集路东段最后面那道平顶山（高台），墙面原来只有几道很淡的竖影，看着是一整块。这里照它自己的颜色加出厚度：
墙分成一个个往外突的垛子，朝太阳的半边亮、背的半边暗，垛子中间是沟；横的岩层断断续续；墙脚一堆堆的落石坡。太阳缺口在图里 x 330。
**别再跑**：平顶山 2026-12-25 加宽到 960，背景/高台加宽.py 从这儿出的三张接着做。天/ 里现在是接宽以后的，拿它再跑会叠两遍，还会冲掉 远景层次/ 的底。
python3 -B 高台加.py 出 [晚] → art/sand_town/远景层次/高台_高台.png、高台_高台_傍晚.png"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; 云 = H.parents[2]; sys.path.insert(0, str(H.parent / '凉沟')); from 铺 import rgb2lab, lab2rgb
晚 = '晚' in sys.argv; A = np.asarray(Image.open(云 / 'art/sand_town/背景/天' / ('傍晚' if 晚 else '') / '高台_高台.png').convert('RGBA')).copy(); h, w = A.shape[:2]; P = rgb2lab(A[..., :3].reshape(-1, 3)).reshape(h, w, 3); Y, X = np.mgrid[0:h, 0:w].astype(float); 顶 = (A[..., 3] > 0).argmax(0).astype(float)
def 噪(格, sd, n=w): r = np.random.default_rng(sd); k = np.r_[-格, np.cumsum(r.uniform(.4, 1.6, int(n / 格 * 3) + 9) * 格)]; return np.interp(np.arange(n), k, r.uniform(-1, 1, len(k)))
r = np.random.default_rng(12); 墙 = (顶 < 152) & (np.abs(np.arange(w) - 330) > 88); 脚 = 151 + 2.5 * 噪(22, 1) + 1.2 * 噪(6, 2); t = np.zeros((h, w)); d = Y - 顶[None]
棱 = np.cumsum(r.choice((9, 17, 34, 58, 88), 90, p=(.14, .22, .28, .22, .14)) * r.uniform(.8, 1.25, 90)) - 15; 棱 = 棱[(棱 < w + 40) & (棱 > 330)]; 棱 = np.r_[-20, 14, 71, 84, 163, 199, 棱]      # 左边那座的沟一条条定的：两条挨着，别的隔很开
弯 = 1.4 * 噪(9, 3, h)[:, None] + (d - 20) * .05 * np.sign(330 - X); i = np.clip(np.searchsorted(棱, X + 弯) - 1, 0, len(棱) - 2); 宽 = (棱[i + 1] - 棱[i]); u = (X + 弯 - 棱[i]) / 宽; u = np.where(X < 330, u, 1 - u)      # u 大的那半边朝着太阳
暗宽 = np.minimum(宽 * r.uniform(.16, .42, 90)[i], 17) * (1 - .35 * np.clip(d / 48, 0, 1)); 重 = r.choice((.35, .7, 1, 1.2), 90)[i]; 面 = np.where(u * 宽 < 暗宽, -.034, .004) * 重; 面 = np.where((u * 宽 < 暗宽 * .35) & (d < 12 + 30 * r.uniform(0, 1, 90)[i]), -.052 * 重, 面); 面 = np.where((u * 宽 > 宽 - 3) & (重 > .6), .022, 面); 沟 = (面 < -.012); 墙面 = 墙[None] & (d > 2 + 3 * (重 < .6)) & (Y < 脚[None]); t = np.where(墙面, 面, t)
for a, b, g, sd in ((13, 1.5, 23, 5), (31, 1.2, 17, 7)): n = a + 2.2 * 噪(g, sd) ; t = np.where(墙面 & (np.abs(d - n[None]) < b / 1.6) & (噪(g * .8, sd + 9)[None] > .10), t - .018, t)
t = np.where(墙[None] & (d >= 0) & (d < 1) & (噪(7, 21)[None] > -.3), t + .030, t)
for k in range(26):                                      # 落石坡：一个个扇面，从沟口泻下来，朝太阳的一半亮
    x = 棱[r.integers(0, len(棱) - 1)] + r.uniform(-3, 3); xi = int(np.clip(x, 0, w - 1))
    if not 墙[xi]: continue
    高, 半 = r.uniform(9, 21), r.uniform(7, 17); y0 = 脚[xi] - r.uniform(0, 6); q = (Y - y0) / 高; m = 墙[None] & (q > 0) & (q < 1) & (np.abs(X - x) < 半 * q + .8); 亮侧 = (X > x) == (x < 330); t = np.where(m, np.where(亮侧, .013, -.024) * (1 - .55 * q.round(1)), t)
P[..., 0] += t * (1.25 if 晚 else 1.); A[..., :3] = np.where((np.abs(t) > 1e-6)[..., None], np.asarray(lab2rgb(P.reshape(-1, 3))).reshape(h, w, 3), A[..., :3]); Image.fromarray(A).save(云 / 'art/sand_town/远景层次' / f'高台_高台{"_傍晚" if 晚 else ""}.png', optimize=True)
# 赶集路上那道山是隔着沙墙看见的影子（沙影.png，往下减色，一档 7、两档 13、三档 19）：同一套垛子，暗面深一档、亮面浅一档，跟沙散了以后露出来的山对得上
if not 晚:
    import json; 左多 = json.loads((云 / '../cloud_steam/data/sky.json').read_text())['沙影']['左多']; S = np.asarray(Image.open(云 / 'art/sand_town/背景/天/沙影.png').convert('RGBA')).copy(); 档 = np.array([(0, 0, 0, 0), (7, 10, 9, 255), (13, 18, 17, 255), (19, 26, 25, 255), (25, 34, 33, 255)], np.uint8); n = np.searchsorted([1, 10, 16], S[..., 0], 'right'); G_ = np.zeros(S.shape[:2], bool); G_[:h, 左多:左多 + w] = (沟 & 墙面)[:S.shape[0], :S.shape[1] - 左多]
    k = n + np.where(G_, 1, 0); 改 = (n > 0) & (k != n); S[改] = 档[np.clip(k, 1, 4)][改]; Image.fromarray(S).save(云 / 'art/sand_town/远景层次/沙影.png', optimize=True)
