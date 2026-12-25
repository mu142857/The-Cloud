"""铺全镇的新图交之前的检查：新图盖在旧图上拼一份，跑 检查镇.py 的一到四（尺寸、半透明、漏天、接缝、能走的线），再对新旧两版 main 每条能走的线。
检查铺.py [草稿|逆光]"""
import sys, shutil; from pathlib import Path; import 镇; import numpy as np; from PIL import Image
SC = Path('/private/tmp/claude-501/s/078176767025/scratchpad'); A = sys.argv[1:]; SRC = 镇.CLOUD / 'art/sand_town/逆光' if '逆光' in A else SC / 'new'; M = SC / '_并'
OL, OT = 镇.LAND, 镇.TOWN; shutil.rmtree(M, ignore_errors=True); n = 0; bad = []
for k in 镇.RECT.keys() | {'sand_huaishu'}:
    hs = k == 'sand_huaishu'; o = OL if hs else OT / k; d = M / ('槐树下' if hs else f'陶瓦镇/{k}'); d.mkdir(parents=True)
    for f in o.glob('*.png'): shutil.copy(f, d)
    s = SRC / ('槐树下' if hs else f'陶瓦镇/{k}')
    for f in s.glob('*.png') if s.is_dir() else []:
        a = np.array(Image.open(f)); q = o / f.name; q = q if q.exists() else o / 'main.png'; b = Image.open(q); n += 1
        if a.shape[:2] != (b.height, b.width): bad.append(f'{k}/{f.name} 尺寸 {a.shape[1]}x{a.shape[0]}，旧的 {b.width}x{b.height}')
        if set(np.unique(a[..., 3])) - {0, 255}: bad.append(f'{k}/{f.name} 半透明')
        shutil.copy(f, d)
print('新图', n, '张；尺寸、半透明', bad or '都好'); 镇.LAND, 镇.TOWN = M / '槐树下', M / '陶瓦镇'
exec(compile(Path(__file__).with_name('检查镇.py').read_text().split("print('五、")[0], '检查镇', 'exec'), globals()); print('不过', len(BAD) + len(bad), BAD + bad)
