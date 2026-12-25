"""找「整面土、没东西」的屏：16×16 一格，格里亮暗差不到 .085、颜色是土色的算空；挨着的空格并起来，按最大那一片占屏几成排。只报数，好不好看还得自己看。
量的只是夹子里拍到的屏：镜头表没站过的地方（大台阶、楼台）量不到，先跑 漏拍.py 补拍再量。
整面土.py 拍好的夹子 [输出.png]"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
from 埋石 import lab_
class B_: pass
R = []; 限 = float(__import__('os').environ.get('限', '.085'))      # 只有几条淡纹的整面土 .085 会漏一半，补量时用 .11
for f in sorted(Path(sys.argv[1]).glob('*.png')):
    im = Image.open(f).convert('RGBA'); b = B_(); b.a = np.array(im).astype(float)
    if im.size != (480, 270): continue
    L = lab_(b); g = L[:256, :, :].reshape(16, 16, 30, 16, 3).transpose(0, 2, 1, 3, 4).reshape(16, 30, 256, 3); l = np.sort(g[..., 0], -1); 差 = l[..., 238] - l[..., 17]; 中 = np.median(g, 2)
    空 = (差 < 限) & (中[..., 1] > .018) & (中[..., 0] > .20) & (中[..., 0] < .60); 标 = np.zeros(空.shape, int); 大 = []
    for i, j in zip(*np.nonzero(空)):
        if 标[i, j]: continue
        k = len(大) + 1; 栈 = [(i, j)]; 标[i, j] = k; n = 0
        while 栈:
            y, x = 栈.pop(); n += 1
            for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= v < 16 and 0 <= u < 30 and 空[v, u] and not 标[v, u]: 标[v, u] = k; 栈.append((v, u))
        大.append(n)
    if 大: k = int(np.argmax(大)) + 1; R.append((max(大) / 480., 空.mean(), f.stem, 标 == k))
R.sort(key=lambda t: -t[0])
for s, t, n, _ in R[:45]: print(f'{n} 最大一片 {s:.0%} 总共 {t:.0%}', end='；')
if len(sys.argv) > 2:
    W = Image.new('RGB', (5 * 386, 6 * 218))
    for i, (_, _, n, m) in enumerate(R[int(sys.argv[3]) if len(sys.argv) > 3 else 0:][:30]):
        j = Image.open(Path(sys.argv[1]) / f'{n}.png').convert('RGB').resize((384, 216), Image.LANCZOS); d = ImageDraw.Draw(j); [d.point((x * 12.8 + 6, y * 12.8 + 6), fill=(255, 255, 255)) for y, x in zip(*np.nonzero(m))]; d.rectangle((0, 0, 44, 11), fill=(0, 0, 0)); d.text((2, 0), n.translate(str.maketrans('镇赶渠沟集', 'ZGQAJ')), fill=(255, 255, 255)); W.paste(j, (i % 5 * 386, i // 5 * 218))
    W.save(sys.argv[2])
