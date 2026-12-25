"""两屏交图：前后对照（4 倍，上 = 改之前，下 = 现在）、带视差的平移动图、左右半屏、检查。出图.py"""
from 镇里库 import *
def gif(st, cx, cy, name, new=True, step=4):
    F = [view(st, c, cy, new).convert('RGB').resize((960, 540), 0) for c in [*range(cx - 240, cx + 241, step)]]; big = Image.new('RGB', (960, 540 * 4)); [big.paste(F[i], (0, 540 * k)) for k, i in enumerate((0, len(F) // 3, 2 * len(F) // 3, len(F) - 1))]; u, n = np.unique(np.array(big).reshape(-1, 3), axis=0, return_counts=True); u = np.repeat(u, np.clip(np.round(n ** .35), 1, 60).astype(int), 0); w_ = 256; u = np.vstack([u, np.repeat(u[-1:], -len(u) % w_, 0)]); pal = Image.fromarray(u.reshape(-1, w_, 3).astype(np.uint8)).quantize(255, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=0); Q = [f.quantize(palette=pal, dither=0) for f in F]; Q[0].save(MP / f'{name}.gif', save_all=True, append_images=Q[1:], duration=[700] + [60] * (len(Q) - 2) + [900], loop=0, optimize=False)
def check():
    for f in sorted(ML.glob('*.png')) + sorted(MI.glob('*.png')): a = np.array(Image.open(f).convert('RGBA'))[..., 3]; v = np.unique(a); print(f.stem, a.shape[::-1], '只有全透明/不透明' if set(v) <= {0, 255} else f'半透明档 {[int(i) for i in v if 0 < i < 255]}')
if __name__ == '__main__':
    a, b = strip(False, octo=OC), strip(True, octo=OC); check()
    for n, (cx, cy) in VW.items():
        o, w = view(a, cx, cy, False), view(b, cx, cy); w.save(MP / f'{n}.png'); up4(w, MP / f'{n}_4倍.png'); im = Image.new('RGB', (1920, 2180), (24, 20, 22)); im.paste(o.convert('RGB').resize((1920, 1080), 0), (0, 0)); im.paste(w.convert('RGB').resize((1920, 1080), 0), (0, 1100)); im.save(MP / f'{n}_前后对照_4倍.png'); [up4(view(b, cx + d, cy), MP / f'{n}_{t}半屏_4倍.png') for d, t in ((-240, '左'), (240, '右'))]; gif(b, cx, cy, f'{n}_平移')
    im = Image.new('RGB', (1930, 1640)); [im.paste(view(b, c, y).convert('RGB').resize((960, 540), 0), (970 * (i % 2), 550 * (i // 2))) for i, (c, y) in enumerate(((760, 0), (930, 0), (330, 80), (330, 120), (0, 197), (830, 197)))]; im.save(Path(sys.argv[1]) if len(sys.argv) > 1 else MP / '别处.png')
