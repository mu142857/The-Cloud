"""房子正面吊着的，看样子：她从门口走过去、跑回来，再进一次屋（墙连着上头的东西一起淡掉）。python3 -B 看墙上吊着.py 出哪儿 [屋 …]
用 cloud_steam/tools/hang_sim.py 的 Dangle 和主角。后头只有房子和一条地，没有街。洞没补的，洞里露的是天色。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[4] / 'cloud_steam/tools')]
import numpy as np, hang_sim as H, fresh, 墙上吊着 as W
from 件具 import 图集, ART_, 读
from PIL import Image
import json
门图 = 读(ART_.parents[2] / 'cloud_steam/art/newlook/doors.png'); 门册 = json.loads((ART_.parents[2] / 'cloud_steam/data/doors.json').read_text())['houses']
PUSH = [[.06, 0], [.1, 1], [.17, 2], [.23, 3]]; BACK = [[0, 3], [.12, 4], [.22, 5], [.36, 6], [.54, 7], [.72, 6], [.86, 0]]      # 照 door.gd 抄的，帘子那行
class 帘:
    """door.gd 的 _swing + _brush：路过掀起来"""
    def __init__(s, d, x, y): s.d, s.f, s.t, s.p, s.x, s.y = d, 0, 9., False, x + (d['hole'][0] + d['hole'][2]) / 2, y + d['hole'][3]
    def step(s, her, vx, dt):
        p = abs(vx) > 15 and -14 < (her.x - s.x) * (1 if vx > 0 else -1) < 28 and abs(her.y - s.y) < 14; T = PUSH if p else BACK
        if p != s.p:
            s.p, s.t = p, 0.
            if p and s.f > 0: s.t = T[1][0]
            for q in T:
                if q[1] == s.f and s.f > 0: s.t = q[0]; break
            if not p and s.f in (1, 2): s.t = .54
        s.t += dt
        for q in T:
            if s.t >= q[0]: s.f = q[1]
    def 图(s): x, y, w, h = s.d['cell']; return 门图[y:y + h, x + w * s.f:x + w * s.f + w]
出 = Path(sys.argv[1]); 出.mkdir(parents=True, exist_ok=True); 要 = sys.argv[2:]; T, 件, 抠, 角 = 图集(), [], {}, {b['id']: b['at'] for b in fresh.blocks(True)}; W.拆(T, 件, 抠, 角, 试=True); H.ATLAS = T.图()
def 片(b, h):
    屋 = fresh.FOLDER.get((b, h), h); w = next(q for q in fresh.walk(b, True)['houses'] if q['id'] == h); X, Y = 角[b][0] + w['at'][0], 角[b][1] + w['at'][1]; 夹 = ART_ / f'沙漠房子/成品/{屋}'
    身, 墙, 屋里 = (抠.get(f'沙漠房子/成品/{屋}/{n}.png', 读(夹 / f'{n}.png')) for n in ('屋身', '前墙', '室内')); hh, ww = 身.shape[:2]; 地 = Y + max(np.nonzero(墙[..., 3].any(1))[0][-1], 0) - 1; 我 = [d for d in 件 if f'_{屋}_' in d['name'] or 屋 == 'che' and d['name'] == '门口的铃_车马店口']
    路 = [[[X - 200, 地], [X + ww + 200, 地]]]; host = H.Host(); her = H.Her(host, 路, X - 20, (), [('等', .5), ('走', X + ww + 20), ('等', .6), ('跑', X - 20), ('等', .5), ('走', X + ww // 2), ('等', 9)]); 晃 = [(H.MAKE['dangle'](d, host), d) for d in 我]; 起 = next(c / 10 for c in range(300, 700) if abs(H.wave(c / 10 + 5 - (H.TOWN_X + X + ww / 2) / 95 + 50, 1.3)) > .6); [setattr(t, 'clock', 起) for t, _ in 晃]      # 她走过去以后刮一阵风
    门 = [帘(d, X, Y) for d in 门册.get(f'{b}/{h}', {}).get('doors', []) if d.get('kind') == '帘']; c, o = (ART_ / f'门/{n}/{b}_{h}.png' for n in ('成品/前墙', '原墙'))
    if c.exists() and o.exists():      # 门洞照 door_walls.py 贴
        c, o = 读(c), 读(o); m = (c != o).any(2)
        if 屋 == 'che': m[177:237, 235:265] = False; z = 读(ART_ / '门/路口/车马店口_没铃.png'); q = z[..., 3] > 0; c[177:237, 235:265][q] = z[q]; m[177:237, 235:265] |= q      # 铃另画
        if c.shape == 墙.shape: 墙 = 墙.copy(); 墙[m] = c[m]
    W_, H_ = ww + 40, min(hh + 14, 260); 天 = np.array([226, 190, 150]); F = []; 停 = 0; 淡 = 0.
    for i in range(60 * 14):
        旧 = her.x; her.step(1 / 60); [q.step(her, (her.x - 旧) * 60, 1 / 60) for q in 门]; [t.step(1 / 60) for t, _ in 晃]
        if not her.todo or her.todo[0][0] == '等' and len(her.todo) == 1: 停 += 1; 淡 = min(max((停 - 30) / 24, 0), 1) if 停 < 130 else max(1 - (停 - 130) / 24, 0)
        if 停 > 190: break
        if i % 6: continue
        P = H.Paper(X - 20, Y + hh + 6 - H_, W_, H_); P.a[:] = 天; P.ok[:] = True; P.rect(X - 200, 地, W_ + 400, 60, (176, 128, 92)); P.img(屋里, X, Y); P.img(身, X, Y); 底 = P.a.copy()
        P.img(墙, X, Y); [P.img(q.图(), X + q.d['at'][0], Y + q.d['at'][1]) for q in 门]
        for t, d in 晃:
            if '@' in d['layer']: q = H.Ops(); t.paint(q, q); q.play(P)
        P.a[:] = np.round(P.a * (1. - 淡) + 底 * 淡)
        for t, d in 晃:
            if '@' not in d['layer']: q = H.Ops(); t.paint(q, q); q.play(P)
        g, ax, ay = her.frame(); P.img(g, H.rnd(her.x) - ax, H.rnd(her.y) - ay); F.append(Image.fromarray(P.a.astype(np.uint8)).resize((W_ * 2, H_ * 2), 0))
    pal = Image.fromarray(np.concatenate([np.array(m.resize(F[0].size, 0))[::3, ::3] for m in F[::10]])).quantize(255); F = [m.quantize(palette=pal, dither=0) for m in F]; F[0].save(出 / f'{h}.gif', save_all=True, append_images=F[1:], duration=100, loop=0); print(h, len(F), '格', F[0].size)
for k in [*W.单, *(k for k, v in 门册.items() if any(d.get('kind') == '帘' for d in v['doors']) and k not in W.单)]:
    if not 要 or k.split('/')[1] in 要: 片(*k.split('/'))
