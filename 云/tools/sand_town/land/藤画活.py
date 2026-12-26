"""凉沟葡萄吊桥：从顶上直通下来的光藤杆画活。留下来的三根（架子前两根、近处二根、右边两根）上半截打弯、有粗有细，长小叶、卷须，缠一根细藤，根根不一样；挡桥的三根从表里拿掉。
她在桥上走，头在 y 775 上下，746～834 照原来空着，只留一两根卷须。
/opt/homebrew/opt/python@3.14/bin/python3.14 -W ignore -B 藤画活.py  → 云/art/sand_town/吊桥藤_第2版/前藤.png、前藤.json。在项目根跑。从 sand-touch 那份接着画（原样留在 原/）"""
import sys, json, math, shutil; from pathlib import Path; sys.dont_write_bytecode = True
import numpy as np; from PIL import Image
根 = Path(__file__).resolve().parents[4]; 出 = 根 / '云/art/sand_town/吊桥藤_第2版'; 源 = Path('/Users/jiamulin/Library/Application Support/Claude/side-session-notes/local_e2123053-0936-4f50-b802-08eaf3c0a34e/副本_老藤和鸟')      # 第 23 趟要装的那份：老藤连到顶、鸟窝抬过 40、沟顶长叶。鸟窝别再往上提，量过，提 56 会在上一层挡脸
叶色 = dict(远=[(30, 34, 14), (44, 48, 20), (58, 62, 27), (74, 76, 34), (100, 98, 48)], 近=[(24, 26, 12), (34, 37, 16), (46, 49, 21), (60, 62, 28), (84, 82, 42)])
杆色 = dict(远=[(40, 26, 18), (62, 42, 28), (96, 74, 46)], 近=[(28, 17, 13), (46, 30, 22), (78, 58, 38)])
def 点(a, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x] = (*c, 255)
def 叶(a, x, y, r, 向, c, 种):
    """掌形小叶：五个浅裂，柄那头凹进去；向 = 叶尖朝哪（度，90 是往下）。迎光的半边亮一档，中脉一道细的，叶尖压暗"""
    x, y = round(x), round(y); g = np.random.default_rng(种); t = math.radians(向); R = int(r * 1.5) + 2; 扁 = g.uniform(.72, .95)
    for j in range(-R, R + 1):
        for i in range(-R, R + 1):
            u, v = i * math.cos(t) + j * math.sin(t), (-i * math.sin(t) + j * math.cos(t)) / 扁; th = math.atan2(v, u); d = math.hypot(u, v)
            边 = r * (.93 + .15 * math.cos(5 * th) * (abs(th) < 2.5) + .12 * math.cos(th)) * (1 if abs(th) < 2.85 else .55)
            if d > 边: continue
            k = 2 + (v * (1 if math.cos(t) >= 0 else -1) < 0) - (d > 边 * .8 and j > 0) - (u < -r * .3)
            if abs(v) < .55 and u < r * .75 and r > 5: k = 4 if d < r * .5 else 3
            点(a, x + i, y + j, c[int(np.clip(k, 0, 4))])
def 柄叶(a, x, y, dx, dy, r, c, 杆, 种):
    """从杆上 (x, y) 伸一根弯的细柄，挑着一片叶子"""
    n = max(4, int(math.hypot(dx, dy) * 1.5))
    for k in range(n + 1): s = k / n; 点(a, x + dx * s, y + dy * s - 2.2 * math.sin(math.pi * s), 杆[1] if s < .5 else c[2])
    叶(a, x + dx + r * .35 * np.sign(dx), y + dy + r * .4, r, 68 if dx > 0 else 112, c, 种)
def 卷(a, x, y, d, 大, c):
    """卷须：先伸出去，再往回勾，不合拢"""
    for s in np.linspace(0, 1, 60):
        if s < .5: p = (x + d * 大 * 1.5 * s * 2, y + 大 * .9 * (s * 2) ** 2)
        else: th = (s - .5) * 2 * math.pi * 1.35; q = 大 * .5 * (1 - (s - .5) * .7); p = (x + d * (大 * 1.5 + q * math.sin(th) * .8), y + 大 * .9 + q * (1 - math.cos(th)))
        点(a, *p, c)
def 杆位(a, y, 哪):
    """第 y 行上第几根杆的左右边"""
    x = np.nonzero(a[y, :, 3])[0]; 段 = np.split(x, np.nonzero(np.diff(x) > 3)[0] + 1); s = 段[min(哪, len(段) - 1)]; return s[0], s[-1]
def 缠(a, 原, 哪, y0, y1, 周, c, 起):
    """一根细藤绕着老杆往下，转到背后就看不见"""
    for y in range(y0, y1):
        l, r = 杆位(原, y, 哪); f = 2 * math.pi * (y - y0) / 周 + 起; 中, 宽 = (l + r) / 2, (r - l) / 2 + 1.6
        if math.cos(f) > -.25: p = 中 + 宽 * math.sin(f); 点(a, p, y, c[3] if math.sin(f) > .2 else c[2]); 点(a, p - 1, y, c[1])
# 名字: [[(弯在哪一行, 往哪边几格, 弯多长)] 每根一串]。粗: [[(哪一行, 粗几格, 多长)] 每根一串]。720 往下不动，跟底下的叶子接着
弯 = {'架子前两根': [[(604, -11, 17), (664, 10, 18)], [(634, 9, 30)]], '近处二根': [[(616, 10, 21), (676, -6, 14)]], '右边两根': [[(596, -8, 15), (648, 13, 19)], [(622, 13, 17), (680, -7, 13)]]}
粗 = {'架子前两根': [[(570, 1.2, 14), (650, 1, 8), (690, 1, 7)], [(596, -2, 12), (668, 1.6, 8)]], '近处二根': [[(566, 2, 14), (616, -1.4, 13), (650, 2.4, 6), (694, 1.4, 9)]], '右边两根': [[(577, 2, 10), (625, -1.4, 12), (690, 1.6, 9)], [(566, 1, 9), (600, 1.4, 6), (652, -1, 12)]]}
加宽 = {'架子前两根': 14, '近处二根': 26, '右边两根': 16}
# 名字: [(第几根杆, y, 横, 竖, 叶大)], [(第几根, y, 朝, 大)], [(第几根, y0, y1, 周, 起)]。叶子每根三到五片，长在弯的外头那边
画 = {'架子前两根': ([(0, 598, -9, 4, 7.5), (0, 605, -5, 14, 5), (0, 660, 8, 4, 6), (0, 686, -8, 5, 5), (1, 618, 9, 3, 6), (1, 634, 10, 5, 8), (1, 642, 7, 16, 5)], [(0, 640, -1, 7), (1, 694, 1, 6), (1, 772, 1, 5)], [(1, 658, 708, 27, 3.1)]),
      '近处二根': ([(0, 604, 11, 3, 8), (0, 616, 12, 7, 10.5), (0, 626, 6, 19, 6), (0, 672, -10, 4, 8), (0, 682, -7, 14, 5.5)], [(0, 588, -1, 8), (0, 652, 1, 9)], [(0, 640, 714, 34, 3.1)]),
      '右边两根': ([(0, 592, -8, 3, 7), (0, 600, -5, 13, 5), (0, 650, 7, 5, 6.5), (1, 612, 9, 3, 6), (1, 621, 10, 9, 8.5), (1, 632, 5, 17, 5)], [(0, 676, -1, 7), (1, 684, 1, 6)], [(0, 556, 640, 29, 2.)])}
def 鼓(L, y): return sum(k * math.exp(-((y - c) / s) ** 2 / 2) for c, k, s in L)
def 打弯(a, 名, top):
    """720 往上每一行：把那根杆挪开、改粗细。左右最外一列（暗边、亮边）留着，只加减中间的"""
    b = a.copy()
    for y in range(0, 722 - top):
        x = np.nonzero(a[y, :, 3])[0]
        if not len(x): continue
        段 = np.split(x, np.nonzero(np.diff(x) > 3)[0] + 1); b[y] = 0; Y = y + top; 收 = min(1, max(0, (720 - Y) / 14)) * min(1, (Y - 552) / 10)
        for i, s in enumerate(段):
            q = i if len(弯[名]) > 1 and len(段) > 1 else (0 if len(弯[名]) == 1 or s[0] < a.shape[1] // 2 else 1); q = min(q, len(弯[名]) - 1)
            行 = a[y, s[0]:s[-1] + 1]; w = len(行); n = max(2, round(w + 鼓(粗[名][q], Y) * 收)); k = np.clip(np.round(np.linspace(0, w - 1, n)), 0, w - 1).astype(int); x0 = round(s[0] - (n - w) / 2 + 鼓(弯[名][q], Y) * 收); b[y, x0:x0 + n] = 行[k]
    return b
拿掉 = ('近处一根', '近处右边两根', '远|986,1350')
def 量(a, d, k):
    y0 = d['hold'] + 24 * k - 12 - d['at'][1]; r = a[max(0, y0):max(1, y0 + 24), :, 3].any(0); x = np.nonzero(r)[0]; return (int((x[0] + x[-1]) // 2 + d['at'][0]), int((x[-1] - x[0]) // 2 + 1)) if len(x) else None
def main():
    出.mkdir(parents=True, exist_ok=True); (出 / '原').mkdir(exist_ok=True)
    for n in ('前藤.png', '前藤.json'): (出 / '原' / n).exists() or shutil.copy(源 / n, 出 / '原' / n)
    b = json.loads((出 / '原/前藤.json').read_text()); A = np.array(Image.open(出 / '原/前藤.png').convert('RGBA')); 种 = 40
    for d in b['vines']:
        if d['name'] not in 画: continue
        u, t, w, h = d['cell']; 宽 = 加宽[d['name']]; a = np.zeros((h, w + 2 * 宽, 4), A.dtype); a[:, 宽:宽 + w] = A[t:t + h, u:u + w]; A[t:t + h, u:u + w] = 0; d['at'][0] -= 宽; 旧 = a.copy(); a = 打弯(a, d['name'], d['at'][1]); 原 = a.copy(); c, 杆 = 叶色[d['layer']], 杆色[d['layer']]; 叶们, 须们, 缠们 = 画[d['name']]; Y = lambda y: y - d['at'][1]
        for i, y0, y1, 周, 起 in 缠们: 缠(a, 原, i, Y(y0), Y(y1), 周, c, 起)
        for i, y, 朝, 大 in 须们: l, r = 杆位(原, Y(y), i); 卷(a, r if 朝 > 0 else l, Y(y), 朝, 大, c[3])
        for i, y, dx, dy, r_ in 叶们:
            l, r = 杆位(原, Y(y), i); x = r if dx > 0 else l; 种 += 1; 柄叶(a, x, Y(y), dx, dy, r_, c, 杆, 种)
            for q in range(-1, 2): 点(a, x + (dx > 0) - (dx < 0), Y(y) + q, 杆[1 + (q < 0)])      # 长叶子的那一节鼓出来一点
        动 = (a != 旧).any(-1); assert not 动[:, 0].any() and not 动[:, -1].any(), ('叶子切边了', d['name'])
        for k in range(len(d['mid'])):
            if 动[max(0, d['hold'] + 24 * k - 12 - d['at'][1]):d['hold'] + 24 * k + 12 - d['at'][1]].any(): d['mid'][k], d['half'][k] = 量(a, d, k)
        d['cell'] = [A.shape[1], 0, a.shape[1], h]; 新 = np.zeros((A.shape[0], a.shape[1], 4), A.dtype); 新[:h] = a; A = np.concatenate([A, 新], 1)      # 加宽了，图上原来的地方放不下，接在右边
    b['vines'] = [d for d in b['vines'] if d['name'] not in 拿掉 and f"{d['layer']}|{d['at'][0]},{d['at'][1]}" not in 拿掉]
    Image.fromarray(A).save(出 / '前藤.png'); (出 / '前藤.json').write_text(json.dumps(b, ensure_ascii=False)); print(len(b['vines']), '根')
if __name__ == '__main__': main()
