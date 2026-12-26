"""河09 右边（下街河床，楼梯脚那一堆），只减不加：船骨整条往天色退三成；木箱、铁桶、靠着的船板收成一块，少亮边；楼梯不动，只去掉楼梯脚外头飘着的一截黑桩头。
读游戏里 sand_ji_x4 的图，原样先存一份在 云/art/sand_town/河09/原/，以后都从原样算起，重跑不会越退越淡。出 云/art/sand_town/河09/ 同名同尺寸 + 位置.json（换图的写法和 最不像壁纸 一样）。在项目根跑"""
import json, shutil; from pathlib import Path; import numpy as np; from PIL import Image
源 = Path('cloud_steam/art/newlook/areas/sand_ji_x4'); 出 = Path('云/art/sand_town/河09'); 原 = 出 / '原'; 原.mkdir(parents=True, exist_ok=True)
船色 = [(149, 105, 78), (136, 94, 70), (187, 142, 102), (142, 99, 74), (155, 111, 82), (117, 77, 59), (130, 88, 66), (210, 168, 123), (123, 82, 63), (162, 117, 86), (181, 135, 98), (205, 161, 118), (193, 148, 107), (111, 71, 55), (105, 66, 51)]
def 读(n): (原 / n).exists() or shutil.copy(源 / ('props/' + n if n[0] in '拆摊' else n), 原 / n); return np.array(Image.open(原 / n).convert('RGBA'))
def 存(n, a): Image.fromarray(a).save(出 / n); return dict(图=n, 换掉='art/newlook/areas/sand_ji_x4/' + ('props/' + n if n[0] in '拆摊' else n))
def 是(a, 色): return (a[..., :3] == 色).all(-1) & (a[..., 3] > 0)
def 船骨():
    a = 读('cliff.png'); o = a.copy(); Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]; m = np.zeros(X.shape, bool)
    for c in 船色: m |= 是(a, c)
    m &= (X > 195) & (X < 530) & (Y > 390) & (Y < 535); f = a[..., :3].astype(float); 中 = np.array([152, 109, 82.]); f = 中 + (f - 中) * .70      # 先把自己的明暗收拢，再往后头的天和沙退
    天 = np.where((Y < 470)[..., None], [226, 176, 146], [206, 152, 126]); g = f * .68 + 天 * .32; o[m, :3] = g[m].astype(np.uint8); return 存('cliff.png', o), int(m.sum())
def 去桩(n):
    a = 读(n); o = a.copy(); s = (slice(540, 552), slice(296, 318)); q = o[s]; 桩 = (a[s][..., 0] < 100) & (a[s][..., 3] > 0)
    if n == 'lower.png': q[桩] = 0
    else:
        for y, x in zip(*np.nonzero(桩)): k = next(k for k in range(1, 20) if x - k >= 0 and not 桩[y, x - k]) if x else 1; q[y, x] = a[s][y, x - k]      # 拿左边同一行的地色补
    return 存(n, o), int(桩.sum())
档 = np.array([(78, 46, 39), (90, 55, 46), (100, 63, 52), (110, 72, 59)])
def 收(n, 左=0, 表=((70, 0), (92, 1), (118, 2), (999, 3))):
    a = 读(n); o = a.copy(); X = np.mgrid[0:a.shape[0], 0:a.shape[1]][1]; m = (a[..., 3] > 0) & (X >= 左); L = a[..., :3] @ [.4, .4, .2]; k = np.zeros(X.shape, int)
    for 上, j in reversed(表): k[L < 上] = j
    暗 = m & (L < 32); o[m, :3] = 档[k][m]; o[暗, :3] = (52, 28, 25); return 存(n, o), int(m.sum())
if __name__ == '__main__':
    L = [船骨(), 去桩('lower.png'), 去桩('main.png'), 收('拆下来的木箱.png', 表=((42, 0), (72, 1), (999, 2))), 收('拆下来的铁桶.png', 表=((48, 0), (76, 1), (999, 2))), 收('摊_船上拆的_收.png', 134 - 34, 表=((60, 0), (78, 1), (999, 2))), 收('摊_船上拆的.png', 131 - 30, 表=((52, 0), (62, 1), (999, 2)))]
    [print(q['图'], n) for q, n in L]; (出 / '位置.json').write_text(json.dumps(dict(_说明='同名同尺寸换掉，位置和踩的高度都不动', 换图=[q for q, _ in L]), ensure_ascii=False, indent=1))
