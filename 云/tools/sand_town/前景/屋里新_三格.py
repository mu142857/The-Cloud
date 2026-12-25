"""nice -n 15 python3 -W ignore -B 屋里新_三格.py 中午|早上|傍晚 起 止 → 前景/屋里新/看/第2轮_三格_…png。每间三格：进到一半、停稳、出到一半。画面全用 沙漠房子/进出门.py（和游戏同一套先后）
nice -n 15 python3 -W ignore -B 屋里新_三格.py 早上 起 止 单 → 每间只要停稳那一张
nice -n 15 python3 -W ignore -B 屋里新_三格.py 量 → 她从屋子左头走到右头、滑进滑出每一步，前景压没压进屋子（她、门、梯子口、屋里能拿的都在那一块里）"""
import sys, json; from pathlib import Path; 令三 = sys.argv[1:]; H三 = Path(__file__).resolve().parent; 夹三 = H三.parents[2] / 'art/sand_town/前景/屋里新'; 件三 = json.loads((夹三 / '位置.json').read_text())['件']
if 令三[0] == '量':
    sys.argv = ['x']; import 看屋里 as K, numpy as np; from PIL import Image
    for q in 件三:
        g = np.array(Image.open(夹三 / q['图']))[..., 3] > 127; b = q['框']; h = K.屋[q['屋']]; 最 = (0, 0, 0, 0)
        for f in np.linspace(0, 1, 13):
            _, x, y, cx, cy, 正 = K.站位(f"{q['屋']}@{f or .001}"); X = round(q['at'][0] - cx - (cx - 正) * .25); Y = q['at'][1] - cy; l, t, r, d = [round(v) for v in (h['框'][0] - cx, h['框'][1] - cy, h['框'][2] - cx, h['框'][3] - cy)]
            for s in np.linspace(0, 1, 11):
                u = X + round({'右': max(480 - X - b[0], 0), '左': min(-X - b[2], 0)}.get(q['从'], 0) * (1 - s)); v = Y + round((min(-Y - b[3], 0) if q['从'] == '上' else 0) * (1 - s)); A = np.zeros((270, 480), bool); x0, y0, x1, y1 = max(u, 0), max(v, 0), min(u + g.shape[1], 480), min(v + g.shape[0], 270)
                if x0 < x1 and y0 < y1: A[y0:y1, x0:x1] = g[y0 - v:y1 - v, x0 - u:x1 - u]
                里 = A[max(t, 0):max(d, 0), max(l, 0):max(r, 0)]; n = int(里.sum())
                if n > 最[0]: 列 = np.nonzero(里.any(0))[0] + max(l, 0); 最 = (n, round(float(f), 2), round(float(s), 1), (int(列[0]) - l, int(列[-1]) - l, r - l))
        print(q['屋'], q['图'], '压进屋里最多', 最[0], '格' if not 最[0] else f'格；她站在 {最[1]:.0%} 处，滑到 {最[2]:.0%}；屋里横位 {最[3][0]}～{最[3][1]}（屋宽 {最[3][2]}）')
else:
    段, a, b = 令三[0], int(令三[1]), int(令三[2]); 单 = '单' in 令三; 做过 = {'缸婆家', '粮行', '面铺', '药铺'} if 段 == '中午' else set(); 列表 = [q for q in 件三 if q['屋'] not in 做过][a:b]
    sys.path.insert(0, str(H三.parent / '沙漠房子')); sys.argv = ['x', str(夹三 / '看'), '--前景'] + ([f'--{段}'] if 段 != '中午' else []); import 进出门 as M; from PIL import Image, ImageDraw, ImageFont
    W = Image.new('RGB', (3 * 484, (-(-len(列表) // 3) if 单 else len(列表)) * 290), (24, 20, 18)); d = ImageDraw.Draw(W); 字 = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 13)
    for i, q in enumerate(列表):
        h = M.L.house(q['house']); go = M.L.Go(h, wait=1.6, out=1.4)
        for j, (名, t) in enumerate((('进到一半', .565), ('停稳', -.01), ('出到一半', -.215))):
            if 单 and j != 1: continue
            c, k = (i % 3, i // 3) if 单 else (j, i); s = M.L.at(go, t); im, _ = M.格(h, s); W.paste(im.convert('RGB'), (c * 484, k * 290 + 18)); d.text((c * 484 + 3, k * 290 + 2), f"{q['屋']}  {段}  {名}（滑进来 {M.滑几成(s):.0%}）", font=字, fill='white')
        print(q['屋'], '好', flush=True)
    W.save(夹三 / f'看/第3轮_{"停稳" if 单 else "三格"}_{段}_{a // (10 if 单 else 5) + 1}.png')
