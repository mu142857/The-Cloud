"""同一屏里同一秒亮的窗错开两秒左右；火苗也各错开一点；火苗、圆灯刚着时从一小点长起的那几格，客栈铺盖摊到一半的几格。跑几遍都一样。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/错开.py 数 [哪个工程]   改那个工程的 data/sun/taowa.json 和 art/newlook/lamps/件.json（不写 = 当前目录）。灯跟火.py 跑过以后再跑它
              python3 -B ../云/tools/sand_town/街影/错开.py 图 夹           出 火苗_起.png、灶火_起.png（5 格）、圆灯_起.png（9 格）、铺盖_摊到一半.png（6 格）
表里的数是天黑到几成，写死的。都在 0.36 以后，下午停住的样子不变"""
import json, math, re, sys; from pathlib import Path; import numpy as np; from PIL import Image
# 屋 → {第几扇窗: 几成}。从街上看：银行 18.4、19.9 秒，粮水铺 21.7，银行 23.8，拉坯铺 25.8，赶鸟人家 27.8，拉坯铺 29.8，驼叔家 31.8
窗 = {'sand_huaishu/bank': {2: .525}, 'sand_huaishu/pi': {1: .613, 0: .677}, 'sand_huaishu/shu': {0: .645}, 'sand_huaishu/tuo': {0: .709}}
让 = {'sand_ji_s3/zhan': {0: [.88, 1]}}      # 客栈二楼那扇另有人画亮窗（inn_window.gd，能睡的晚上才亮）：玻璃不画，窗外的光晚点来，别盖住它
# 每朵火苗几成时着：同一刻的几朵（都不在一间屋）一朵比一朵早 0.004，不一齐蹿；拉坯铺那盏跟着它的窗晚一点。键 = 件.json 里的「在」
灯 = {}
for 几, 们 in {.3: ((126, 358), (975, 352), (946, 132), (2119, -1600), (7790, 220), (9057, 264), (9152, 656)), .35: ((282, 74), (1203, 135), (2050, -1614), (6924, 446)), .4: ((355, 335), (268, 136), (-819, 362), (3176, -1594), (7918, 248), (7937, 542)),
              .45: ((421, 339), (490, 127), (-724, 284), (8512, 898)), .5: ((752, 352), (507, 80), (2687, -1244), (8578, 240), (9104, 546)), .55: ((772, 118), (1542, 352), (7045, 206), (8880, 229), (9009, 630)), .6: ((938, 290), (1710, -36), (7016, 260), (9051, 194)), .613: ((755, 301),)}.items():
    for i, p in enumerate(们): 灯[p] = round(几 - .004 * i, 3)
# 客栈二楼原来没有光柱，天往下走屋里看不出来。晌午、早上力道 0，和原画一样；太阳低下去，一道斜光从拱窗里伸出来，滑过铺盖右头，落到箱子的粉布上。底图由 屋里的光柱.py 出
束 = {'sand_ji_s3/zhan': ({'noon': [[92, 96, 124, 138, 12, 12, 0, 0]], 'morning': [[92, 96, 124, 138, 12, 12, 0, 0]], 'evening': [[92, 96, 158, 136, 12, 17, .8, 0]]}, [[121, 151, 121, 1], [116, 121, 120.5, -.7], [118, 121, 120.5, -.4], [120, 121, 120.5, -.15]])}      # 后三条：箱子左沿外头半明半暗，光窄下去先暗掉，不剩一根尖的
def 数(出):
    甲, 乙 = 出 / 'data/sun/taowa.json', 出 / 'art/newlook/lamps/件.json'; 字 = 甲.read_text(); 本 = json.loads(字); 原件 = 乙.read_text(); 件 = json.loads(原件)
    火 = [q for q in 件 if q.get('时') == '晚' and q['图'] in ('火苗', '灶火', '圆灯')]; 光 = [q for q in 件 if q.get('时') == '晚' and q['图'] in ('光', '光_贴地')]
    跟 = [(q, min(火, key=lambda v: abs(v['在'][0] - q['在'][0] - 13) + abs(v['在'][1] - q['在'][1] - 11))) for q in 光]
    for q in 火:
        if tuple(q['在']) in 灯: q['晚'] = 灯[tuple(q['在'])]
    for q, f in 跟: q['晚'] = f['晚']
    离 = lambda q, x, y: math.hypot(q['在'][0] + 4 - x, q['在'][1] + 7 - y); 改了 = 0
    for 名, h in 本['屋'].items():
        旧 = json.dumps(h); ox, oy = h['在']; 本屋 = [q for q in 火 if any(离(q, ox + e[0], oy + e[1]) < 6 for e in h.get('晚灯', []))]      # 和 灯跟火.py 一样：一盏灯照两处的，两处一起亮
        if h.get('点'): h['点'] = [min(本屋, key=lambda q: 离(q, ox + e[0], oy + e[1]))['晚'] for e in h['晚灯']]
        for i, v in 窗.get(名, {}).items(): h['亮窗'][i][2] = v
        for i, v in 让.get(名, {}).items(): h['亮窗'][i][2:] = v
        if 名 in 束: h['束'], h['断'] = 束[名]
        if json.dumps(h) == 旧: continue
        行 = f'  "{名}": ' + json.dumps(h, ensure_ascii=False); 字, c = re.subn(r'(?m)^  "' + re.escape(名) + r'": \{.*\}(?=,?$)', lambda m: 行, 字); assert c == 1, 名; 改了 += 1
    早 = [(名, w, h['点']) for 名, h in 本['屋'].items() if h.get('点') for w in h.get('亮窗', []) if w[2] < min(h['点']) - .001]; print('改了', 改了, '间；窗比自家灯早的（要是空的）', 早)
    assert json.loads(字) == 本; 甲.write_text(字); 乙.write_text('[\n' + ',\n'.join(json.dumps(q, ensure_ascii=False) for q in 件) + '\n]' + ('\n' if 原件.endswith('\n') else ''))
def 苗(W, H, 舌, f, 大):                                     # 和 屋里的灯.py 的 苗() 一样，多一个 大 = 长到几成
    w = 2 * math.pi * f / 12; a = np.zeros((H, W, 4)); y, x = np.mgrid[0:H, 0:W]
    for cx, h, m, p, g0 in 舌:
        hh = max(h * (.88 + .12 * math.sin(w * m + p)) * 大, 1.6); v = np.clip((H - 1 - y) / hh, 0, 1.2); c = cx + 1.0 * math.sin(w * m + p * 1.7) * v * v; g = g0 * (.45 + .55 * 大) * np.where(v < .22, .62 + v * 1.7, np.clip(1 - (v - .22) / .8, 0, 1) ** .8)
        for s, q in ((1, (222, 92, 32)), (.66, (252, 170, 64)), (.34, (255, 238, 178))): a[(abs(x + .5 - c) < g * s) & (v < .62 + .38 * s)] = (*q, 255)
    return a.astype(np.uint8)
def 图(夹):
    夹.mkdir(parents=True, exist_ok=True); 长 = (.12, .36, .62, 1.06, .9)      # 冒一点、窜起来、过一点头、落回来
    for 名, W, H, 舌, 迟 in (('火苗', 9, 10, [(4.5, 8.6, 1, .4, 2.5)], [0]), ('灶火', 13, 14, [(3.4, 5, 1, 0, 1.9), (6.3, 8, 2, 1.1, 2.3), (9.2, 6, 3, 2.2, 1.9)], [1, 0, 2])):
        o = []
        for f, 大 in enumerate(长):
            a = np.zeros((H, W, 4), np.uint8)
            for t, d in zip(舌, 迟):                         # 灶火三条火舌一条带一条着
                k = 长[f - d] if f - d >= 0 else 0
                if k == 长[0]: c = int(t[0]); a[H - 1, c - 1:c + 2] = (222, 92, 32, 255); a[H - 2:, c] = (252, 170, 64, 255)      # 先是暗红的一小点
                elif k: b = 苗(W, H, [t], f, k); m = b[..., 3] > 0; a[m] = b[m]
            o.append(a)
        Image.fromarray(np.hstack(o)).save(夹 / f'{名}_起.png')
    y, x = np.mgrid[:13, :13]; d = np.hypot(x - 6, y - 6); e = np.hypot(x - 5, y - 7); o = []; 全 = np.zeros((13, 13, 4), np.uint8); 全[d < 5.6] = (214, 120, 58, 255); 全[(d < 5.6) & (e < 4.4)] = (246, 176, 92, 255); 全[(d < 5.6) & (e < 2.6)] = (255, 226, 158, 255)
    for r in (.8, 1.5, 2.4, 3.6, 4.9, 5.9, 7., 8.2, 9.4):       # 灯芯先红一点，再一圈一圈透到纸边上：每圈先暗红、再橙、再到它平常的颜色
        a = np.zeros((13, 13, 4), np.uint8); 热 = r - e; a[(d < 5.6) & (热 > 0)] = (118, 44, 28, 255); m = (d < 5.6) & (热 > 1.1); a[m] = (184, 84, 42, 255); m = (d < 5.6) & (热 > 2.1); a[m] = 全[m]; o.append(a)
    Image.fromarray(np.hstack(o)).save(夹 / '圆灯_起.png')
    卷, 摊 = [np.array(Image.open(f'art/newlook/inn/铺盖_{n}.png').convert('RGBA')) for n in ('卷着', '摊开')]; W, H = 72, 37; o = []      # 左上角在镇上 (8570, 190)
    def 贴(a, b, x, y): m = b[..., 3] > 127; a[y:y + b.shape[0], x:x + b.shape[1]][m] = b[m]
    def 卷头(径):                                           # 卷着的那头朝外，看得见一圈圈的
        r0 = 径 / 2; y, x = np.mgrid[:径, :径]; dx, dy = x - r0 + .5, y - r0 + .5; r = np.hypot(dx, dy); 圈 = (r - (np.arctan2(dy, dx) / (2 * np.pi)) * 3.4) % 3.4 < 1.7; b = np.zeros((径, 径, 4), np.uint8)
        b[r < r0] = 深; b[(r < r0) & 圈] = 浅; b[(r < r0) & (r > r0 - 1.3)] = 边; b[(r < r0) & (r > r0 - 1.3) & (dx + dy < -r0 * .5)] = 沿; return b
    深, 浅, 边, 沿 = (143, 82, 82, 255), (184, 158, 132, 255), (112, 58, 62, 255), (196, 142, 122, 255)
    for i in range(6):
        a = np.zeros((H, W, 4), np.uint8)
        if i == 0:                                         # 往右歪
            for k in range(33): 贴(a, 卷[k:k + 1], 4 + round((32 - k) * .28), 2 + k)
        else:                                              # 躺下来，卷头朝外，滚到哪摊到哪，越滚越小
            径 = (19, 17, 13, 9, 5)[i - 1]; 心 = (15, 26, 40, 54, 0)[i - 1]; 到 = 58 if i == 5 else 心 - 8 if i > 1 else 0
            if 到 > 0: 贴(a, 摊[:, :到], 8, 20)
            if i < 5: 贴(a, 卷头(径), 心 - 径 // 2, 35 - 径)
        o.append(a)
    Image.fromarray(np.hstack(o)).save(夹 / '铺盖_摊到一半.png')
if __name__ == '__main__': 数(Path(sys.argv[2] if len(sys.argv) > 2 else '.')) if sys.argv[1] == '数' else 图(Path(sys.argv[2]))
