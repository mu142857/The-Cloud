"""凉沟最远那层亮缝（凉沟/远景/1_亮缝、凉沟/傍晚/1_亮缝）：上下两截原来在图里 740 行硬拼，底边一刀平。
上半截一绺绺的亮条往下垂，长短不一、越往下越尖；当中那片光一层层收窄，收进底下那条细缝。白天、傍晚两张同一套形状。别处不动。从 地面_新/打磨前/亮缝底/ 的原样重画。"""
import numpy as np, shutil, sys; from PIL import Image; from pathlib import Path
from 埋物 import *
CL = Path(__file__).resolve().parents[4]; G = CL / '云/art/sand_town/凉沟'; S = CL / '云/art/sand_town/地面_新/打磨前/亮缝底'; 线 = 740
def 画():
    for k in ('远景', '傍晚'):
        f, o = G / k / '1_亮缝.png', S / k / '1_亮缝.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(float); b = a.copy(); 心 = np.interp(Y, [700, 860, 1031], [383, 380, 381])
        def 绺(宽, 长, sd):
            u = X - .16 * (X - 心) * (Y - 线) / 110. + 3 * wave(Y, 31, sd); 边 = [0.]; r = np.random.default_rng(sd)
            while 边[-1] < w + 40: 边.append(边[-1] + 宽 * r.uniform(.5, 1.7))
            边 = np.array(边); i = np.clip(np.searchsorted(边, u.ravel() + 10).reshape(u.shape) - 1, 0, len(边) - 2); t = (u + 10 - 边[i]) / (边[i + 1] - 边[i]); L = 长 * r.uniform(.12, 1., len(边))[i]; return L * (1 - np.abs(2 * t - 1) ** 1.6), i
        d = Y - 线; 近心 = np.exp(-((X - 心) / 85.) ** 2); l1, i1 = 绺(15, 70, 7701); l2, i2 = 绺(33, 105, 7702); l3, i3 = 绺(8, 30, 7704); 垂 = np.maximum(np.maximum(l1 * (.75 + .5 * 近心), l2 * (.6 + .65 * 近心)), l3)
        垂 = np.where((X > 286) & (X < 326), np.minimum(垂, l3), 垂); q = (d >= 0) & (d < 垂); 缩 = 1 + 1.6 * np.clip(d / 120., 0, 1) * 近心; sx = np.clip(心 + (X - 心) * 缩, 0, w - 1).astype(int); sy = np.clip(线 - 2 - d * .22, 0, h - 1).astype(int); 上 = a[sy, sx]
        亮 = lambda c: c[..., :3].astype(float) @ np.array([.3, .59, .11]); 缝 = np.abs(X - 心) < 13; q &= ~(缝 & (亮(a) > 亮(上)))
        q &= ~((X > 270) & (X < 330) & (亮(上) > 亮(a) + 18) & (亮(上) > 60))      # 左边那绺亮的原来就收尖了，别接
        b[q] = 上[q]
        assert (b[..., 3] == a[..., 3]).all(); Image.fromarray(b).save(f); print(k, int((a != b).any(-1).sum()))
if __name__ == '__main__': 画()
