"""凉沟葡萄桥底下两根老藤吊着大叶子、鸟窝：怎么荡。图是 sand-air 连好的（沟/前藤.png，一整条），这里只改表里几个数：fan（越往下荡得越开）、梢上最多荡几格、风里几格。
python3 -B 老藤.py 出.json     读 沟/前藤.json，改好两条写到 出.json（VINES=某个夹 就看那边的 前藤.png、前藤.json）；再念她走过、跑过各荡多少，多久停。配 vines.gd 的新 _show()"""
import sys, json, math; from pathlib import Path; sys.dont_write_bytecode = True
import os, numpy as np; from PIL import Image
夹 = Path(os.environ.get('VINES') or Path(__file__).resolve().parents[3] / 'art/sand_town/主次再看/沟'); d = json.loads((夹 / '前藤.json').read_text()); S = np.array(Image.open(夹 / '前藤.png').convert('RGBA'))
两 = {'大叶子一丛': (14, 1.1), '鸟窝': (11, 1.)}                  # 梢上最多荡几格、风里几格。鸟窝沉，少一点
for v in d['vines']:
    if v['name'] in 两: assert v['cell'][3] > 900, '还没连成一条'; v.update(most=两[v['name']][0], blow=两[v['name']][1], fan=1)
    if 'fan' in v and v['hold'] + 24 * (len(v['mid']) - 1) < v['at'][1] + v['cell'][3]:      # 最后一节要到底：窝底正好擦着她的帽子，少一节就碰不着
        u, t, w, h = v['cell']; c = np.nonzero(S[t + h - 24:t + h, u:u + w, 3].any(0))[0]; v['mid'].append(int((c[0] + c[-1]) // 2 + v['at'][0])); v['half'].append(int((c[-1] - c[0]) // 2 + 1))
class 条:
    """vines.gd 的 _step、_rows 照抄"""
    def __init__(s, v): s.d = v; n = len(v['mid']); s.x = np.zeros(n); s.v = np.zeros(n); s.n = n
    def step(s, dt, at, vx):
        n = s.n
        if abs(vx) > 15:
            for i in range(1, n):
                y = s.d['hold'] + i * 24
                if at[1] - s.d.get('tall', 36) < y < at[1] - 2 and abs(at[0] - s.d['mid'][i] - s.x[i]) < s.d['half'][i] + 8: s.v[i] += (vx - s.v[i]) * min(12.8 * dt, 1)
        h = dt / math.ceil(dt * 120 - 1e-9)
        for _ in range(math.ceil(dt * 120 - 1e-9)):
            for i in range(1, n):
                p = (n - i) * (s.x[i - 1] - s.x[i]) - ((n - 1 - i) * (s.x[i] - s.x[i + 1]) if i < n - 1 else 0); s.v[i] += (1500 / 24 * p - 1.5 * s.v[i]) * h
            s.x[1:] += s.v[1:] * h
    def show(s):
        i = np.arange(s.n); m = s.d['most'] * ((i / (s.n - 1)) if s.d.get('fan') else np.ones(s.n)); m = np.maximum(m, .01); return m * np.tanh(s.x / m)
if __name__ == '__main__':
    Path(sys.argv[1]).write_text(json.dumps(d, ensure_ascii=False))
    for v in (v for v in d['vines'] if 'fan' in v):
        for 名, 快 in (('走', 150), ('跑', 225)):
            for 哪, 脚 in (('上桥', 818), ('茶棚', 1250), ('姥姥家', 1758)):
                c = 条(v); i = min(max(int((脚 - 14 - v['hold']) / 24), 1), c.n - 1); x0 = v['mid'][i] - 260; 多 = 0; 停 = 0; 样 = c.show()
                for k in range(60 * 14):
                    x = x0 + min(k / 60 * 快, 520); c.step(1 / 60, (x, 脚), 快 if x < x0 + 520 else 0); q = c.show()
                    if abs(q).max() > 多: 多 = abs(q).max(); 样 = q.copy()
                    if abs(q).max() > .5: 停 = k / 60
                if 多 > .5: print(v['name'], 名, 哪, '梢', round(多, 1), '根到梢', [round(float(样[int(f * (c.n - 1))]), 1) for f in (0, .25, .5, .75, 1)], '停', round(停 - 520 / 快, 1), '秒')
