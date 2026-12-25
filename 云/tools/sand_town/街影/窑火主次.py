"""傍晚龙窑五只火眼原来一样大一样亮，她走在中间反而最不显。火正烧到中间那道窑门：窑门一格不动，火眼离它越远，光晕越小越淡、火心越暗。大小、位置、格数不变。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/窑火主次.py  → 云/art/sand_town/主次再看/火/龙窑火眼N_晚.png（换 art/jing/新/火/ 同名；老图从 原样/ 里读，重跑几遍都一样）"""
import shutil, numpy as np; from pathlib import Path; from PIL import Image
G = Path.cwd(); 出 = Path('../云/art/sand_town/主次再看'); (出 / '火').mkdir(parents=True, exist_ok=True); (出 / '原样').mkdir(exist_ok=True)
重 = {1: (.42, .86), 2: (.62, 1.), 3: (.50, .92), 4: (.26, .78), 5: (.16, .70)}      # 光晕留几成、火心留几成
for n, (晕, 心) in 重.items():
    f = f'龙窑火眼{n}_晚.png'; o = 出 / '原样' / f
    if not o.exists(): shutil.copy(G / 'art/jing/新/火' / f, o)
    a = np.array(Image.open(o).convert('RGBA')).astype(float); H, W = a.shape[0], a.shape[1] // 12; Y, X = np.mgrid[:H, :a.shape[1]]; 芯 = a[..., 3].reshape(H, 12, W).mean(1); ys, xs = np.nonzero(芯 >= 芯.max() * .97); cy, cx = ys.mean(), xs.mean()
    r = np.hypot(X % W - cx, Y - cy); k = np.clip((r - 4) / 5, 0, 1); a[..., 3] = np.floor(a[..., 3] * (1 - k + k * 晕) / 8 + .5) * 8 * (a[..., 3] > 0); a[..., :3] = a[..., :3] * (心 + (1 - 心) * k)[..., None]; a[..., 3] = np.minimum(a[..., 3], 255)
    Image.fromarray(a.astype(np.uint8)).save(出 / '火' / f, optimize=True); print(f, (W, H), '火心', round(cx), round(cy), '最浓', a[..., 3].max())
