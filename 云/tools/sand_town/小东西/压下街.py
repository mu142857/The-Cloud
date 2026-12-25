"""打磨第一轮第 4 件：下街（镇07、08、09、18）的小物件减件、收一半亮边。力度是 沙漠房子/打磨/说明.md 单子的一半，不发灰。
  python3 -B 压下街.py          从 逆光/磨前_小物件/ 的原图做，写回 逆光/ 原来的地方；第一次跑会先存原图，重跑不会越压越灰
换光.py 重出过小物件以后：先删 磨前_小物件/ 里那几张，再跑一次。大小一律不变；轮廓只有落叶和两只陶铃变了（都不能变身）。"""
import sys, shutil; sys.dont_write_bytecode = True
from pathlib import Path; import numpy as np; from PIL import Image as I
T = Path(__file__).resolve().parents[1]; A = T.parents[1] / 'art/sand_town'; sys.path[:0] = [str(T / '定调一屏')]; import 主次压 as Y
光 = A / '逆光'; 前 = 光 / '磨前_小物件'
def 原(p, 从=None):
    q = 前 / p
    if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(从 or 光 / p, q)
    return np.array(I.open(q).convert('RGBA'))
def 收边(a, 到=.70, 留=.5):
    """顶上那圈奶白的边：每一段只留靠左一半，降到暖色的亮；另一半并进底下的颜色"""
    o = a.copy(); m = a[..., 3] > 0; z = Y.lab(a[..., :3]); L = z[..., 0]; mid = np.median(L[m]); e = m & (L > max(mid + .16, .74)); n = z.copy()
    for y in range(a.shape[0]):
        x = 0
        while x < a.shape[1]:
            if not e[y, x]: x += 1; continue
            x1 = x
            while x1 < a.shape[1] and e[y, x1]: x1 += 1
            k = x + int(np.ceil((x1 - x) * 留)) if x1 - x > 2 else x1
            n[y, x:k, 0] = min(到, L[y, x]); n[y, x:k, 1:] = z[y, x:k, 1:] * .6 + np.array([.030, .062]) * .4      # 留下的一半
            for i in range(k, x1):                                              # 收掉的一半：抄底下第一格不是亮边的
                j = next((j for j in range(y + 1, a.shape[0]) if m[j, i] and not e[j, i]), None); n[y, i] = z[j, i] + [.03, 0, 0] if j else [mid + .03, *np.median(z[m][:, 1:], 0)]
            x = x1
    o[m, :3] = Y.rgb(n)[m]; return o
def 实(a, 暗, 中, 亮, 比=(.30, .72), 只=None):
    """12-25 第二轮：退到后头靠颜色，不靠融进墙里。按原图的明暗分成三块平色，右边和底下一圈用暗的收口，轮廓就清楚了。暗、中、亮 = (明度, 彩度, 色相)"""
    o = a.copy(); m = a[..., 3] > 0; m = m if 只 is None else m & 只; L = Y.lab(a[..., :3])[..., 0]; q = np.quantile(L[m], 比); k = (L > q[0]).astype(int) + (L > q[1]); n = np.pad(m, 1); k[~n[1:-1, 2:] | ~n[2:, 1:-1]] = 0
    P = np.array([[l, c * np.cos(np.radians(h)), c * np.sin(np.radians(h))] for l, c, h in (暗, 中, 亮)]); o[m, :3] = Y.rgb(P[k])[m]; o[m, 3] = 255; return o
半 = dict(合=5, 块=2, 拢=.82, 留=.70, 顶=.20, 底=.07, 彩=.96, 杂=.8, 亮=-.03)
东西 = '横过来的瓦 柴垛 等着补的缸 拉坯铺门口的罐 晒干的大罐 屋顶晾坯架 屋顶湿罐 没铺的瓦 软瓦坯 水桶 一堆泥 竹架上的罐一 竹架上的罐二 竹架上的罐三 竹架上的瓦坯 大缸 小缸'.split()
def 做():
    R = {f'小物件/{n}.png': Y.压(收边(原(f'小物件/{n}.png')), **半) for n in 东西}; J = '标杆_镇里/件/'
    for n in ('晾面1', '晾面2'):                                                # 一缕一缕并宽；比墙亮一截、比原来的奶白暗两截
        a = 原(J + n + '.png'); R[J + n + '.png'] = 实(Y.压(a, 合=4, 块=1, 留=.8, 顶=.1, 底=.1, 彩=1, 亮=0), (.50, .055, 58), (.62, .066, 66), (.70, .070, 72))
    R[J + '面铺布幌.png'] = Y.压(原(J + '面铺布幌.png'), 合=5, 块=1, 留=.85, 顶=.16, 底=.08, 彩=.72, 亮=-.045)
    R[J + '秋千.png'] = 实(原(J + '秋千.png'), (.27, .035, 38), (.34, .045, 45), (.50, .062, 58), (.45, .88)); R[J + '水碗.png'] = Y.压(收边(原(J + '水碗.png')), **半)
    a = 原(J + '陶铃二.png'); R[J + '陶铃二.png'] = Y.压(a, 合=5, 块=1, 留=.8, 顶=.08, 底=.08, 彩=.95, 亮=-.09)      # 三只留一只，另外两只掉了，剩一截绳头
    for n, l in (('陶铃一', 7), ('陶铃三', 5)): a = 原(J + n + '.png'); a[l:] = 0; R[J + n + '.png'] = Y.压(a, 合=5, 块=1, 留=.5, 顶=.02, 底=.05, 彩=.9, 亮=-.12)
    a = 原(J + '落叶.png'); m = a[..., 3] > 0; x = np.arange(a.shape[1]); 留 = (x > 78) & (x < 148); a[:, ~留] = 0; a[a[..., 3] == 0] = 0; R[J + '落叶.png'] = Y.压(a, 合=4, 块=1, 留=.6, 顶=.05, 底=.06, 彩=.9, 亮=-.06)      # 拢到树根跟前一小片，右边几片顺手打断地面那条太直的亮边
    a = 原('标杆_镇里/_层/竹架_墙.png', A / '标杆_镇里/_层/竹架_墙.png'); a[:, 165:185] = 0; a[:, 268:292] = 0      # 灯和篮子拿掉，只留两块布
    m = a[..., 3] > 0; y, X = np.mgrid[:a.shape[0], :a.shape[1]]; a = 实(a, (.36, .020, 195), (.44, .024, 190), (.51, .026, 180), (.22, .80), 只=(X < 240) & (y < 60)); R['标杆_镇里/_层/竹架_墙.png'] = 实(a, (.50, .030, 30), (.62, .030, 42), (.69, .032, 55), (.15, .75), 只=(X >= 240) & (y < 60))
    return R
if __name__ == '__main__':
    for p, a in 做().items(): (光 / p).parent.mkdir(parents=True, exist_ok=True); b = 原(p); assert a.shape == b.shape and (not p.startswith('小物件') or (a[..., 3] == b[..., 3]).all()), p; I.fromarray(a).save(光 / p)
    print('写好了')
