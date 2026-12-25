"""给 sand-touch 垫底：东西晃开以后，后头得是完整的墙。
大槐树地窖：不带三根细根的底图（和 上下两层_第2轮/根_槐树_地窖里.png 同尺寸同位置），三根细根各裁一张；渠尾井里：盖住旧筐旧绳的一条井壁，筐连绳子裁一张。只裁现成的，不画新东西。
出 云/art/sand_town/会动的底/*.png + 件.json（世界坐标）。在项目根跑：python3 -B 会动的底.py"""
import sys, json
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image
出 = Path('云/art/sand_town/会动的底'); 出.mkdir(parents=True, exist_ok=True); 件 = []
def 写(名, a, x, y, over, 说, 裁=True, **更):
    if 裁: ys, xs = np.nonzero(a[..., 3]); x0, y0 = xs.min(), ys.min(); a = a[y0:ys.max() + 1, x0:xs.max() + 1]; x += x0; y += y0
    Image.fromarray(a).save(出 / f'{名}.png'); 件.append(dict(名=名, at=[int(x), int(y)], size=[a.shape[1], a.shape[0]], over=over, 说=说, **更)); print(名, 件[-1]['at'], 件[-1]['size'], int((a[..., 3] > 0).sum()), '格')
原 = np.array(Image.open('云/art/sand_town/上下两层_第2轮/根_槐树_地窖里.png').convert('RGBA')); x0, y0 = 494, 433; H, W = 原.shape[:2]
实 = 原[..., 3] > 0; 块 = np.zeros((H, W), int); n = 0                      # 连在一起的算一根（斜着挨的也算）
for y, x in zip(*np.nonzero(实)):
    if 块[y, x]: continue
    n += 1; 堆 = [(y, x)]; 块[y, x] = n
    while 堆:
        v, u = 堆.pop()
        for dv in (-1, 0, 1):
            for du in (-1, 0, 1):
                a, b = v + dv, u + du
                if 0 <= a < H and 0 <= b < W and 实[a, b] and not 块[a, b]: 块[a, b] = n; 堆.append((a, b))
X, Y = np.meshgrid(np.arange(W) + x0, np.arange(H) + y0); 底图 = 原.copy()
for 名, l, r, 下, 挂 in (('细根一', 494, 503.5, 484, (498, 436)), ('细根二', 530, 541, 458, (536, 437)), ('细根三', 614, 624, 480, (619, 434))):
    号 = {int(k) for k in np.unique(块[(X >= l) & (X <= r) & (Y <= 下)]) if k}; q = np.isin(块, list(号)) & (X >= l) & (X <= r) & (Y <= 下); 溢 = np.isin(块, list(号)) & ~q; print(名, '同一块里没裁进来的', int(溢.sum()))
    一 = np.zeros_like(原); 一[q] = 原[q]; 底图[q] = 0; 写(名, 一, x0, y0, ['cliff', 3], f'从地窖顶吊下来的细根，挂点 {挂}')
写('根_槐树_地窖里_去细根', 底图, x0, y0, ['cliff', 2], '去掉三根细根，换掉原来那张', 裁=False)
R = Path('cloud_steam/art/newlook/areas'); 读 = lambda n: Image.open(R / f'sand_{n}.png').convert('RGBA')
墙 = Image.new('RGBA', (60, 330)); 筐 = 墙.copy()                          # 镇坐标 1045～1105，-1550～-1220
for 块名, y in (('qu_s1', -1960), ('qu_x1', -1400)):
    for 层, 到 in (('cliff', 墙), ('lower', 筐)): i = 读(f'{块名}/{层}'); t = i.crop((405, max(-1550 - y, 0), 465, min(-1220 - y, 560))); 到.paste(t, (0, max(y, -1550) + 1550))
筐, 墙 = np.array(筐), np.array(墙); q = 筐[..., 3] > 0; 补 = np.zeros_like(墙); 补[q] = 墙[q]; assert (补[q][:, 3] == 255).all()
写('渠尾井_补墙', 补, 1045, -1550, ['main', 0], '盖住 lower 里画死的筐和绳子，露出后头的井壁'); 写('渠尾井_筐和绳', 筐, 1045, -1550, ['main', 1], '原来那只筐连绳子，挂点 (1072.5,-1545)')
(出 / '件.json').write_text(json.dumps(件, ensure_ascii=False, indent=1))
