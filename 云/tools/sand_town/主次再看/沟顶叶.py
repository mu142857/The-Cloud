"""凉沟最顶上那根绳的右头：走了两屏多没有一件前景，从右上角垂下一丛长条叶子（被风撕过口子的），根在镜头永远看不见的高处，交给 vines.gd 晃。
沟绳.py 之后跑，往 云/art/sand_town/主次再看/沟/前藤.png、前藤.json 里加一根「沟顶长叶」；跑几遍都一样。python3 -B 沟顶叶.py"""
import json; from pathlib import Path; import numpy as np; from PIL import Image; from scipy import ndimage as N
from 沟绳 import 藤
出 = Path(__file__).resolve().parents[4] / '云/art/sand_town/主次再看/沟'; W, H, 角 = 196, 206, (1962, 150)
色 = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in ('10160a', '18210c', '202c0f', '2a3813', '364618', '45551f', '5c6a2c', '84894a')])
def 长叶(o, P, 宽, seed, 深=0.):
    """P = 叶脉走的线（根到尖）；两边的肉宽窄不一，撕开几道口子，朝下那半边暗"""
    r = np.random.default_rng(seed); P = np.array(P, float); u = np.linspace(0, 1, 260); B = lambda t: ((1 - t) ** 3)[:, None] * P[0] + (3 * t * (1 - t) ** 2)[:, None] * P[1] + (3 * t * t * (1 - t))[:, None] * P[2] + (t ** 3)[:, None] * P[3]
    p = B(u); d = np.gradient(p, axis=0); l = np.hypot(*d.T); 长 = l.sum(); n = np.stack([-d[:, 1], d[:, 0]], 1) / l[:, None]; n *= np.where(n[:, 1:] > 0, -1, 1)      # n 朝上 = 受光那半边
    Y, X = np.mgrid[:o.shape[0], :o.shape[1]]; q = np.stack([X, Y], -1).reshape(-1, 2) + .5; D = ((q[:, None] - p[None]) ** 2).sum(-1); i = D.argmin(1); t = ((q - p[i]) * n[i]).sum(1); s = u[i]; 远 = np.sqrt(D.min(1))
    胖 = 宽 * np.clip(np.sin(np.pi * np.clip(s * .93 + .05, 0, 1) ** .72), 0, 1) ** .62 * (1 + .07 * np.sin(s * 23 + seed)); 上 = t > 0; 内 = (远 <= 胖) & (i > 0) & (i < 259)
    斜 = s * 长 - np.abs(t) * .75                                   # 侧脉往尖上斜
    for k in range(5):                                             # 撕口：从边往里，顺着侧脉
        在, 边, 深_ = r.uniform(.22, .9) * 长, r.random() < .5, r.uniform(.35, .72); 内 &= ~((上 == 边) & (np.abs(斜 - 在) < 2.6 * (np.abs(t) / np.maximum(胖, 1) - 深_)) & (np.abs(t) > 胖 * 深_))
    槽 = (斜 % 7.5) / 7.5; 级 = 3.3 + np.where(上, .9, -.8) + np.where(槽 < .22, -1.2, np.where(槽 > .8, .7, 0)) - .9 * (np.abs(t) / np.maximum(胖, 1)) + .5 * np.sin(s * 9 + seed) - 深
    脉 = np.abs(t) < 1.0; 级[脉] = 5.2 - 深; 级[(t < -1) & (t > -2.2)] = 1.2; 边亮 = 内 & 上 & (胖 - 远 < 1.1) & (np.sin(s * 31 + seed * 2) > .1); 级[边亮] = 6.6 - 深 * 1.5
    c = 色[np.clip(np.round(级), 0, 7).astype(int)]; m = 内.reshape(o.shape[:2]); o[m] = np.dstack([c.reshape(*m.shape, 3), np.full(m.shape, 255)])[m]
if __name__ == '__main__':
    o = np.zeros((H, W, 4), np.uint8); 藤(o, [(158, 0), (150, 30), (138, 62)], 7, 6, 4)
    for P, 宽, k, 深 in ((((136, 54), (150, 96), (152, 130), (141, 163)), 15, 7, 1.1), (((140, 50), (176, 70), (192, 110), (186, 148)), 14, 3, .7), (((134, 54), (92, 78), (56, 110), (50, 158)), 14, 5, .9), (((138, 56), (128, 100), (112, 150), (97, 193)), 19, 11, 0.), (((132, 50), (78, 48), (30, 72), (8, 128)), 16, 2, 0.)): 长叶(o, P, 宽, k, 深)
    l, n = N.label(o[..., 3] > 0, np.ones((3, 3))); 数 = np.bincount(l.ravel()); o[数[l] < 30] = 0
    d = json.loads((出 / '前藤.json').read_text()); z = np.array(Image.open(出 / '前藤.png').convert('RGBA')); 旧 = [v for v in d['vines'] if v['name'] == '沟顶长叶']; d['vines'] = [v for v in d['vines'] if v['name'] != '沟顶长叶']
    x, y = 旧[0]['cell'][:2] if 旧 else (420, z.shape[0] - H - 4); assert 旧 or not z[y:y + H, x:x + W, 3].any(); z[y:y + H, x:x + W] = o; mid, half = [], []
    for yy in range(2, H, 24):
        c = np.flatnonzero(o[max(yy - 3, 0):yy + 4, :, 3].any(0)); c = c if len(c) else np.array([mid[-1] - 角[0]] * 2); mid.append(int(角[0] + (c[0] + c[-1]) // 2)); half.append(int((c[-1] - c[0]) // 2 + 1))
    d['vines'].append({'name': '沟顶长叶', 'layer': '近', 'cell': [int(x), int(y), W, H], 'at': list(角), 'hold': 角[1] + 2, 'mid': mid, 'half': half, 'most': 5, 'blow': 1.2})
    Image.fromarray(z).save(出 / '前藤.png', optimize=True); (出 / '前藤.json').write_text(json.dumps(d, ensure_ascii=False)); print('加好了', d['vines'][-1])
