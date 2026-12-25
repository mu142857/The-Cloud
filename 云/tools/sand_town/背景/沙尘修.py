"""把「沙尘」当中那段压低以后，两张图一起重出：背景/逆光/沙尘.png 和 逆光/陶瓦镇/sand_ganji/背景/沙尘_没有小集市.png。只换桥和窑以外、路以上的格子。python3 -B 沙尘修.py"""
import 逆光 as N; from 定稿 import *; A = N.OUT_ / '沙尘.png'; B_ = ROOT / 'art/sand_town/逆光/陶瓦镇/sand_ganji/背景/沙尘_没有小集市.png'
新 = N.shachen()[0].a[111:]
for f in (A, B_):
    a = np.array(Image.open(f).convert('RGBA')); assert a.shape == 新.shape, (a.shape, 新.shape); b = a.copy(); b[:92, 690:1210] = 新[:92, 690:1210]; 边 = [int((b[:92, x] != a[:92, x]).any(-1).sum()) for x in (690, 1209)]; print(f.name, '接头两列换了几格', 边, '别处不同', int((新 != a).any(-1)[:, :690].sum())); Image.fromarray(b).save(f, optimize=True)
