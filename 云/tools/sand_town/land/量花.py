"""量哪里花：一块地方里上下相邻像素的平均亮度差（sand-key 的量法：定稿地下 3.2，地下要 4 左右，崖面先到 7）。看的是草稿区里的图。"""
import sys, importlib.util; from pathlib import Path; sys.argv = sys.argv[:1]; H = Path(__file__).resolve().parent
sys.path.pop(0); sp = importlib.util.spec_from_file_location('看屏', H / '看.py'); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V); np = V.np
for n, x, y, o, R in (('08 大槐树', 510, 399, '露天', {'树后崖': (125, 0, 310, 120), '树右崖': (240, 0, 300, 60)}), ('23 旧土洞', 2300, 619, '地下', {'头顶实土': (0, 0, 480, 100), '走道后墙': (75, 140, 240, 190), '脚下实土': (0, 235, 480, 270), '整屏': (0, 0, 480, 270)}),
        ('24 土坑底', 3500, 743, '露天', {'坑壁': (60, 0, 320, 150), '东边实土': (330, 120, 480, 270), '整屏': (0, 0, 480, 270)}), ('11 通铺', 1470, 398, '露天', {'上半崖': (0, 0, 330, 85)}), ('024 洞东头', 3170, 630, '地下', {'右坑壁': (320, 20, 480, 190), '光落地': (180, 205, 270, 220)})):
    a = np.asarray(V.K.shot(x, y, o, 14)[0])[..., :3] @ [.299, .587, .114]
    for k, (x0, y0, x1, y1) in R.items(): q = a[y0:y1, x0:x1]; print(f'{n} {k}: 上下差 {np.abs(np.diff(q, axis=0)).mean():.1f} 亮度中 {np.median(q):.0f} 最亮 {q.max():.0f}')
