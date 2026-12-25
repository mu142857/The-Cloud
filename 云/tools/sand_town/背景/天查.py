"""给 天.py 的 查() 用：每张图的颜色都得是暖的（色相 15～112），透明只有全有全无。"""
import numpy as np; from pathlib import Path; from PIL import Image; from 新天 import rgb2lab
def 色查(D):
    坏 = []
    for f in sorted(Path(D).rglob('*.png')):
        if any(k in f.name for k in ('次序', '沙光', '沙影', '改前', '一路')): continue
        a = np.array(Image.open(f).convert('RGBA'))
        if set(np.unique(a[..., 3])) - {0, 255}: 坏.append(('半透明', f.name))
        u, n = np.unique(a[a[..., 3] > 0][:, :3], axis=0, return_counts=True); l = rgb2lab(u); C = np.hypot(l[:, 1], l[:, 2]); h = np.degrees(np.arctan2(l[:, 2], l[:, 1])) % 360; z = (C > .02) & (l[:, 0] > .24) & ((h < 15) | (h > 112))
        if n[z].sum() > 3: 坏.append(('冷色', f.name, int(n[z].sum()), u[z][:2].tolist()))
    return 坏
