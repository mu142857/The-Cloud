"""凉沟屋里傍晚点了灯，箱子另有一张照亮的图盖在上头（sand_lg_dusk.json 的 lamps，带 prop）。碰的时候那张也得跟着动，不然什么都看不见。
照平常那条格子出一条灯下的：没动的像素拿照亮的那张，动过的按「同色的在灯下变成多亮」算。出 碰/<名>_灯.png。碰一下.py 里 import。"""
import json; from pathlib import Path; import numpy as np; from PIL import Image
def 出灯(游, 表, 碰):
    out = []
    for g in json.loads((游 / 'data/maps/sand_lg_dusk.json').read_text())['lamps']:
        k = g.get('prop', '')
        if k not in 表: continue
        b, n = k.split('/'); q = 表[k]; w, h = q['cell']; l, t = q['off']; rd = lambda p: np.asarray(Image.open(p).convert('RGBA')).astype(float)
        a, e, s = rd(游 / f'art/newlook/areas/{b}/props/{n}.png'), rd(游 / g['pic'].replace('res://planets/', '')), rd(碰 / f'{n}.png'); o = s.copy(); m = a[..., 3] > 127; A, E = a[m][:, :3], e[m][:, :3]; 平 = E.mean(0) / A.mean(0)
        for i in range(s.shape[1] // w):
            for y, x in zip(*np.nonzero(s[:, i * w:i * w + w, 3] > 127)):
                c = s[y, i * w + x, :3]; X, Y = x - l, y - t
                if 0 <= X < a.shape[1] and 0 <= Y < a.shape[0] and m[Y, X] and (a[Y, X, :3] == c).all(): o[y, i * w + x, :3] = e[Y, X, :3]; continue
                d = np.abs(A - c).sum(1); 近 = d <= max(6, d.min()); r = E[近].mean(0) / np.maximum(A[近].mean(0), 1) if d.min() < 40 else 平; o[y, i * w + x, :3] = np.clip(c * r, 0, 255)
        Image.fromarray(np.round(o).astype('uint8')).save(碰 / f'{n}_灯.png'); out.append(n)
    return out
