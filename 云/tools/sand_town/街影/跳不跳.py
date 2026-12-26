"""人站着不动，天从早上走到天黑，有没有哪一下是跳的。每趟 60 秒，隔 4 秒拍一张，连成一条；挑出一小块地方在哪 4 秒里变得太多，再细拍那 4 秒，看它几秒走完。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/跳不跳.py 夹 屏 [趟]     出 夹/屏.png（每行一趟的一半，红框 = 最猛的几处）和 夹/屏.json。拍过的存在 夹/屏_趟.npz，再跑不重拍
颜色、影子、灯的快慢都照 一天走完.py。人和摊子一屏里不换，没拍；火苗一格格跳、烟、风都停住"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True; A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np; from PIL import Image, ImageDraw, ImageFont; import 一天走完 as D
D.屏.update({'街上': (1000, 400), '集市': (7900, 276), '崖上': (2300, 200), '暗渠口': (1700, -1127), '凉沟': ('沟', 7760, -2429), '屋里_大缸茶铺': ('屋', 'sand_ji_x4/cha')})
步, 块 = 4, 15; 时 = ('早上→中午', '中午→下午', '下午→傍晚'); 缓 = D.Z.缓
几 = [json.loads(Path('data/day.json').read_text())['光'][p]['几成'] for p in D.段]
新 = "const YOUNG" in Path("scripts/morning.gd").read_text()      # 这个工程里窗和圆灯是淡进来的、火苗从小长起
def 涨(点, 趟, 秒, 长=1.2):
    """火苗着了，照出来的那圈光 1.2 秒涨满（morning.gd 的 SWELL），窗 1.6 秒（FADE）。这一刻涨到几成"""
    a, b = 几[趟], 几[趟 + 1]; 有 = [s for s in np.arange(max(秒 - 长 - .1, 0), 秒 + .01, .05) if a + (b - a) * 缓(min(s / 60, 1)) >= 点]; return 1. if a >= 点 else min((秒 - 有[0]) / 长, 1.) if 有 else 0.
def 小时候(e, 过):
    """火苗、圆灯刚着：换成「_起」那张的第几格。过 = 0～1，1 = 长好了。照 morning.gd 的 YOUNG"""
    原 = e.setdefault('原', (e['图'], e['格'], e['起'])); n = 9 if 原[0] == '圆灯' else 5; e['图'], e['格'], e['起'] = (原[0] + '_起', n, int(过 * n + 1e-6)) if 过 < 1 else 原
def 格(T, 趟, 秒):
    if T.v[0] == '屋':
        import 屋里三段 as R
        for e in R.灯件:
            e['露'] = 涨(e['晚'], 趟, 秒) if e.get('时') == '晚' and e['加'] else 1.
            if 新 and e['图'][:2] in ('火苗', '灶火', '圆灯'): 小时候(e, 涨(e['晚'], 趟, 秒, 1.17 if e['图'][:2] == '圆灯' else .5))
    elif T.v[0] != '沟':
        if '涨灯(' not in T.源: a = 'l = Image.new("RGB", im.size); l.paste(c.convert("RGB"), at)'; assert T.源.count(a) == 1; T.源 = T.源.replace(a, 'c = dim(c, [涨灯(q)] * 3); ' + a)
        if '淡灯(' not in T.源: a = 'if not q["加"]: put(im, c, *at); continue'; assert T.源.count(a) == 1; T.源 = T.源.replace(a, 'if not q["加"]: c.putalpha(c.getchannel("A").point(lambda v, k=淡灯(q): round(v * k))); put(im, c, *at); continue')
        import builtins; 窗 = lambda q: 新 and q['图'][0] == '窗'; builtins.涨灯 = lambda q: 涨(q['晚'], 趟, 秒, 1.6 if 窗(q) else 1.2) if q.get('时') == '晚' else 1.; builtins.淡灯 = lambda q: 涨(q['晚'], 趟, 秒, 1.6) if 窗(q) and q.get('时') == '晚' else 1.
    return 拍(T, 趟, 秒)
def 拍(T, 趟, 秒): return np.asarray(T.格(趟, min(秒 / 60, 1.)))[..., :3].astype(np.uint8)
def 块差(a, b):
    d = np.abs(a.astype(int) - b).max(-1); h, w = d.shape[0] // 块 * 块, d.shape[1] // 块 * 块; return d[:h, :w].reshape(h // 块, 块, w // 块, 块).mean((1, 3))
if __name__ == '__main__':
    夹, 名 = Path(A[0]), A[1]; 夹.mkdir(parents=True, exist_ok=True); 趟们 = [int(A[2])] if len(A) > 2 else [0, 1, 2]; T = D.台(名)
    for 趟 in 趟们:
        p = 夹 / f'{名}_{趟}.npz'
        if p.exists(): continue
        F = np.stack([格(T, 趟, s) for s in range(0, 61, 步)]); 差 = np.stack([块差(a, b) for a, b in zip(F, F[1:])]); 全 = 差.sum(0); 该 = np.array([缓((i + 1) / 15) - 缓(i / 15) for i in range(15)])
        超 = 差 - 全 * 该[:, None, None] * 1.7; 挑 = []                     # 比照天光该走的多出多少
        for _ in range(8):
            i, r, c = np.unravel_index(超.argmax(), 超.shape)
            if 超[i, r, c] < 6: break
            挑.append([int(i), int(c * 块), int(r * 块), round(float(差[i, r, c]), 1), round(float(全[r, c]), 1)]); 超[max(i - 1, 0):i + 2, max(r - 2, 0):r + 3, max(c - 2, 0):c + 3] = 0
        细 = {}
        for i in sorted({q[0] for q in 挑})[:4]: 细[i] = np.stack([格(T, 趟, i * 步 + j * .25) for j in range(17)])
        for q in 挑:
            if q[0] in 细: v = [块差(a, b)[q[2] // 块, q[1] // 块] for a, b in zip(细[q[0]], 细[q[0]][1:])]; q += [round(float(max(v)), 1), int(np.argmax(v)) * .25 + q[0] * 步]
        np.savez_compressed(p, F=F, 挑=json.dumps(挑)); 平 = 差.mean((1, 2)); print(名, 时[趟], '相邻两张整屏平均差', [round(float(v), 1) for v in 平], flush=True)
        for q in 挑: print('   ', f'屏上({q[1]},{q[2]}) 第 {q[0] * 步}～{q[0] * 步 + 步} 秒：这 4 秒变 {q[3]}，一趟一共 {q[4]}' + (f'；最猛的四分之一秒变 {q[5]}，在第 {q[6]} 秒' if len(q) > 5 else ''), flush=True)
    全有 = [夹 / f'{名}_{t}.npz' for t in range(3)]
    if all(p.exists() for p in 全有):
        字 = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 13); Q = [np.load(p) for p in 全有]; h, w = Q[0]['F'].shape[1:3]; k = .5 if w > 400 else 240 / w; u, v = round(w * k), round(h * k); W = Image.new('RGB', (8 * (u + 3), 6 * (v + 19)), (22, 17, 15)); d = ImageDraw.Draw(W)
        for t, q in enumerate(Q):
            for i, f in enumerate(q['F']):
                x, y = i % 8 * (u + 3), (t * 2 + i // 8) * (v + 19); W.paste(Image.fromarray(f).resize((u, v), Image.LANCZOS), (x, y + 17)); d.text((x + 2, y + 1), f'{时[t]} {i * 步} 秒', (235, 215, 180), 字)
                for z in json.loads(str(q['挑']))[:4]:
                    if z[0] + 1 == i: d.rectangle([x + (z[1] - 6) * k, y + 17 + (z[2] - 6) * k, x + (z[1] + 块 + 6) * k, y + 17 + (z[2] + 块 + 6) * k], outline=(255, 60, 40))
        W.save(夹 / f'{名}.png'); print('图', 夹 / f'{名}.png')
