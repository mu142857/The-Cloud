"""第 5 轮 顶06：鸽子塔边上清出一圈空（sand-key，12-25）。只减不加，颜色一格没改暗。
  python3 -B 第五轮_鸽塔.py    写 云/art/sand_town/最不像壁纸/第5轮/换图/：sand_huaishu_cliff.png（照 sand-land 整条洞 那张改，不照工程里的）、鸽子房_后.png
去掉三样：塔右上角那个黑洞、台阶边带小棚的壁龛（吊着的那几根绳也去，见 位置.json 的 拿掉）、崖面上一排挂着的滴水架。鸽笼、梯子、台阶都在"""
import numpy as np; from pathlib import Path; from PIL import Image; from scipy import ndimage as ND
CL = Path(__file__).resolve().parents[4]; T = CL / '云/art/sand_town'; 出 = T / '最不像壁纸/第5轮/换图'; 出.mkdir(parents=True, exist_ok=True)
a = np.array(Image.open(T / '整条洞/sand_huaishu__cliff.png').convert('RGBA')); m = np.zeros(a.shape[:2], bool)
for x0, y0, x1, y1 in ((1221, 35, 1347, 47), (1236, 42, 1285, 55), (1278, 44, 1301, 57), (1315, 43, 1329, 60), (1240, 50, 1247, 65), (1252, 50, 1264, 64), (1284, 54, 1291, 74), (1293, 52, 1299, 61)): m[y0:y1, x0:x1] = 1
c = a[25:90, 1200:1365]; k = m[25:90, 1200:1365]
# 土层是横的：照左右最近的那一层接过来，上下隔得远才换层；一格一格错开，不留直边
r = np.random.default_rng(506); 错 = np.round(ND.gaussian_filter(r.normal(size=k.shape), (1.2, 5)) * 9).astype(int); _, (iy, ix) = ND.distance_transform_edt(k, sampling=(1, .42), return_indices=True)
Y, X = np.mgrid[:k.shape[0], :k.shape[1]]
顶 = 36 - 25 + np.round(2.2 * np.sin(X[0] / 6.1) + 1.6 * np.sin(X[0] / 2.7 + 1)).astype(int)                    # 右头那段石头底下只留一窄条影子，再往下都接下头那面墙
for x in range(84, k.shape[1]):
    for y in np.nonzero(k[:, x])[0]:
        if y > 顶[x]: ix[y, x] = np.clip(x + 错[y, x] * 2, 84, k.shape[1] - 1); iy[y, x] = min(np.nonzero(k[:, ix[y, x]])[0].max() + 1 if k[:, ix[y, x]].any() else y, k.shape[0] - 1)
sy = np.clip(iy + np.where(k, 错, 0), 0, k.shape[0] - 1); s = np.where(k[sy, ix], iy, sy); f = c[s, ix].copy()
L = f[..., :3].astype(int).sum(-1); f = np.where((k & ((L > 420) | (L < 130)))[..., None], np.median(c[~k].reshape(-1, 4), 0).astype(np.uint8), f)
# 单颗的点抹平：照旁边三乘三里最多的那个亮度
g = f.copy(); M = ND.median_filter(f[..., :3].astype(int).sum(-1), (3, 5)); 近 = np.abs(f[..., :3].astype(int).sum(-1) - M) > 14
for y, x in zip(*np.nonzero(k & 近)): q = f[max(y - 1, 0):y + 2, max(x - 2, 0):x + 3].reshape(-1, 4); g[y, x] = q[np.abs(q[:, :3].astype(int).sum(-1) - M[y, x]).argmin()]
c[k] = g[k]; Image.fromarray(a).save(出 / 'sand_huaishu_cliff.png')
b = np.array(Image.open(CL / 'cloud_steam/art/jing/新/镇/鸽子房_后.png').convert('RGBA')); l, _ = ND.label(b[..., 3] > 0, np.ones((3, 3)))
for x, y in ((257, 30), (349, 113), (346, 103)):          # 世界 (900,-23) 那一屏里，那一块的左上角
    n = next(i + 1 for i, s in enumerate(ND.find_objects(l)) if (s[1].start, s[0].start) == (x - 126, y - 30)); print('去掉', (l == n).sum()); b[l == n] = 0
Image.fromarray(b).save(出 / '鸽子房_后.png'); print('崖面补', int(m.sum()))
