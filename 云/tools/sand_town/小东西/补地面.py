"""打磨第二轮：地面图上两处小毛病（sand-things 改，图是 sand-land 的）。
  python3 -B 补地面.py          从 补前_原图 重新改一遍，写回 逆光/
镇15 碎瓦坡第三只埋着的罐：口沿的亮边冲出罐身七格，悬在空中像划痕，收回来，罐口合拢。
渠09、10 吊杆：杆头石坠子的影子单独一团落在沙上，坠子在画面顶上，看着没主人，拿掉；杆脚下那截影子留着。
重跑 磨土.py、渠切.py 会盖掉它，跑完再跑一次这个就行（认得出图被重出过）。"""
import hashlib, shutil, sys; from pathlib import Path; import numpy as np; from PIL import Image
N = Path(__file__).resolve().parents[3] / 'art/sand_town/逆光'; 原 = N / '补前_原图'; 指纹 = lambda f: hashlib.md5(f.read_bytes()).hexdigest()
def 罐(a):
    沿 = tuple(a[565 - 1, 1437]); 身 = tuple(a[565, 1440]); 暗 = tuple(a[566, 1449])
    a[560:569, 1443:1453] = 0                                      # 悬空的那截
    for x, y in ((1441, 564), (1442, 564), (1443, 565), (1444, 566), (1445, 567), (1445, 568)): a[y, x] = 沿
    for x, y in ((1443, 566), (1443, 567), (1444, 567), (1444, 568)): a[y, x] = 身
    a[568, 1443] = 暗; m = (a[564:576, 1436:1454, :3].astype(int).sum(-1) > 690) & (a[564:576, 1436:1454, 3] > 0); a[564:576, 1436:1454][m] = 沿; return a
def 影(a):                                                        # 从那团最黑的地方长出去，连着的都拿掉，到杆脚为止
    m = a[..., 3] > 0; g = np.zeros_like(m); g[426:447, 885:952] = m[426:447, 885:952]; s = np.zeros_like(m); s[437, 900] = g[437, 900]; assert s.any()
    while True:
        p = np.pad(s, 1); n = g & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2])
        if (n == s).all(): break
        s = n
    print('拿掉影子', s.sum()); a[s] = 0; return a
for f, 改 in (('陶瓦镇/sand_yaopo/main.png', 罐), ('暗渠/sand_qu_s3/影.png', 影)):
    p = 原 / f; now = N / f; 上次 = p.with_suffix('.上次')
    if not p.exists() or not 上次.exists() or 上次.read_text() != 指纹(now): p.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(now, p)
    a = np.array(Image.open(p).convert('RGBA')); b = 改(a.copy()); Image.fromarray(b).save(now); 上次.write_text(指纹(now)); print(f, '改了', int((a != b).any(-1).sum()), '格')
