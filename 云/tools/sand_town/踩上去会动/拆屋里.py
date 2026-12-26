"""屋里上二楼的木梯，全星球 11 架：从 沙漠房子/成品/<屋>/室内.png 里抠掉，各画各的样子，由 cloud_steam/scripts/hang.gd 画，踩上去会磕墙、横档会沉
  python3 -B 拆屋里.py （要 scipy，AI Oscar 那个 venv 里没有）     出 art/sand_town/踩上去会动/屋里/：图.png、件.json、抠好的/（凉沟三间的在 凉沟/踩上去会动/抠好的/，lianggou_make.py 从那儿拿）
还有屋里吊着的东西（吊着.py 里那张单子）：抠下来，她走过去带一下，自己荡着停。六样是 sand-houses 单独画的（沙漠房子/待审/屋里/东西/），杆子由这里画回墙上，不用再当小物件摆。
  待审/屋里/<屋>/室内.png 还没拷进 成品/ 的，那间吊着的先不拆，念一声。看样子用 看吊着.py。
  重跑完接着跑 ../街影/瓦匠家的灶.py（瓦匠家屋里那口灶画在拆过的图上）。
坐标 = 镇上大图（「槐树下」那块的左上角是 0,0）。哪栋房子重画过，这个也要重跑一遍。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
H_ = Path(__file__).resolve().parent; sys.path[:0] = [str(H_)]
from 件具 import *
import 真墙
sys.path.insert(0, str(CLOUD_.parent / 'cloud_steam/tools')); import fresh
角 = {b['id']: b['at'] for b in fresh.blocks()}; T, 件, 抠 = 图集(), [], {}
# 块、屋、样子（'' 圆木绑绳的，'齐' 方木卯榫的，'竹' 竹子的）、随机数、比原来亮多少（原来和墙几乎一个颜色）
屋 = [('sand_huaishu', 'pi', '', 61, .075), ('sand_huaishu', 'yan', '竹', 62, .045), ('sand_huaishu', 'piao', '竹', 63, .055), ('sand_huaishu', 'bank', '齐', 64, .055), ('sand_zhenxi', 'che', '', 65, .045),
     ('sand_ji_s2', 'bu', '齐', 66, .07), ('sand_ji_s3', 'gu', '', 67, .06), ('sand_ji_s3', 'zhan', '竹', 68, .055), ('sand_ji_s4', 'liang2', '', 69, .055), ('sand_ji_x4', 'cha', '竹', 70, .055), ('sand_qu_x2', 'tao', '', 71, .045)]
for b, h, 样, sd, 亮 in 屋:
    w = fresh.walk(b, True); ax, ay = next(q['at'] for q in w['houses'] if q['id'] == h); p = f'沙漠房子/成品/{fresh.FOLDER.get((b, h), h)}/室内.png'; a = 读(ART_ / p)
    (x, y0), (_, y1) = min((q['points'] for q in w['paths'] if q['kind'] == 'ladder' and q.get('house') == h), key=lambda q: q[0][1]); x = round(x); c = a[..., :3].astype(int).sum(2); X = x - ax; m = np.zeros(a.shape[:2], bool)
    边 = (c[:, X - 5] > c[:, X - 4]) & (c[:, X + 5] > c[:, X + 6]) | (c[:, X - 5] == c[:, X - 4]) & (np.ptp(c[:, X - 5:X + 6], axis=1) == 0)      # 两根杆：左亮右暗；到横档那行是一条亮的
    t = round(y0) - ay
    while t > 0 and 边[t - 1] and round(y0) - ay - t < 13: t -= 1
    底 = min(round(y1) - ay, len(a))
    while 底 < len(a) and 边[底] and a[底, X, 3]: 底 += 1
    横们 = []
    for r in range(t, 底):
        m[r, [X - 5, X - 4, X + 5, X + 6]] = True; 横 = np.abs(a[r, X - 4:X + 5, :3].astype(int) - a[r, X - 5, :3]).max(1) <= (2 if h == 'pi' else 6)
        if 横.sum() >= 6 and r + 1 < 底 and (not 横们 or r > 横们[-1] + 3): m[r:r + 2, X - 4:X + 5] = True; 横们.append(r)                                       # 横档：上一行和左边那根杆一个亮色，下一行暗
    真 = 真墙.梯后(f'{b}/{h}', a, X) if f'{b}/{h}' in 真墙.梯表 else None
    if 真:
        新横 = [r for r in 真[2] if t <= r < 底 and r + 1 < 底 and not any(abs(r - v) < 3 for v in 横们)]; 横们 = sorted(横们 + 新横)
        for r in 新横: m[r:r + 2, X - 4:X + 5] = True
        print('   多认出横档', 新横)
    m &= a[..., 3] > 0; 全 = m.copy(); q = np.s_[t:底, X - 30 if X > 30 else 0:X + 31]; 原, mm = a[q].copy(), m[q]; W, R = 木色(rgb(lab(原[mm][:, :3]) + [0, -.004, .006]), 亮 * .45)
    dx, dy = 角[b][0], 角[b][1]; 顶 = t + ay
    d = N.做梯(f'屋里梯_{h}', x + dx, round(y0) + dy, 底 + ay + dy, '木', sd, W, R, T, 1 if sd % 2 else -1, 高=round(y0) - 顶 - 3, 宽=6, 样=样); d['layer'] = f'in@{b}/{h}'
    for r in 横们: a[r, X - 4:X + 5] = a[r - 1, X - 4:X + 5]; a[r + 1, X - 4:X + 5] = a[min(r + 2, len(a) - 1), X - 4:X + 5] if a[min(r + 2, len(a) - 1), X, 3] else a[r - 1, X - 4:X + 5]; m[r:r + 2, X - 4:X + 5] = False      # 横档照上下一行填，杆照左右填
    if 真:
        mm = mm.copy(); 信 = 全 & 真[1]; a[信] = 真[0][信]; m &= ~信      # 梯子背后真正的墙，不猜；窗后来换过的地方才照左右填
    if m.any(): 补(a, m)
    跟光(T, d, 原, mm, 顶 + dy, .09); 件.append(d); 抠[p] = a
    print(h, f'横档 {len(d["rungs"])}，抠掉 {int(m.sum())} 像素，从 {顶} 到 {round(y1)}')
import 吊着; 沟 = 吊着.拆(T, 件, 抠, 角)
import 墙上吊着; 墙上吊着.拆(T, 件, 抠, 角)      # 房子正面的灯笼、门帘、窗帘……洞补好了的才拆
交('屋里', T, 件, 抠, [0, 0], list(dict.fromkeys(d['layer'] for d in 件)), '拆屋里.py', '镇上大图（「槐树下」那块的左上角是 0,0）')
for p, a in 沟.items(): Image.fromarray(a).save(ART_ / '凉沟/踩上去会动/抠好的' / p, optimize=True)
