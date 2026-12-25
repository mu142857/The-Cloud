"""傍晚地底下竖着的色差从哪来：不看画了什么，只看 town_map.py 的 world()（和 air.gdshader 一样）往每个地方乘什么颜色。
拿深、中、亮三种平土铺满全镇各乘一遍，左右一格就跳开、上下又连成一条的，就是换色自己弄出来的竖界线；再问一句站得到的镜头里露不露得出来。
竖界.py              量现在的 air_new.json
竖界.py x,y x,y …    换一条「地下」的线再量"""
import sys, types, numpy as np; from pathlib import Path; from PIL import Image
sys.dont_write_bytecode = True; 参 = sys.argv[1:]; H = Path(__file__).resolve().parents[1] / '把关'; sys.path.insert(0, str(H)); sys.argv = ['x']; import 打磨 as M
V, _, G = M.book(); G = dict(G); G.setdefault('veil', {'rect': [0, -9e9, 0, 0], 'free': [-9e9, -9e9]}); 镜 = set()
for b in M.fresh.blocks(True):
    if 'lg' in b['id']: continue
    for p in M.fresh.walk(b['id'], True)['paths']:
        for (x0, y0), (x1, y1) in zip(p['points'], p['points'][1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) // 12))
            for i in range(n + 1): 镜.add(tuple(M.cam(V, G, x0 + (x1 - x0) * i / n + b['at'][0], y0 + (y1 - y0) * i / n + b['at'][1])))
镜 = np.array(sorted(镜)); t = M.R / 'tools/town_map.py'
def 开图(x, y): sys.argv = ['town_map.py', '屏', str(x), str(y), 'x.png', '--newlook', '--时段', 'evening']; m = types.ModuleType('镇图'); m.__file__ = str(t); exec(compile(t.read_text(), str(t), 'exec'), m.__dict__); return m
def 露(x, y0, y1): return int(((镜[:, 0] + 4 < x) & (镜[:, 0] + 476 > x) & (镜[:, 1] < y1 - 8) & (镜[:, 1] + 270 > y0 + 8)).sum())
for 名, (x0, y0, x1, y1), 站 in (('地上和集市', (-2100, 100, 11200, 1500), (0, 200)), ('暗渠', (640, -1960, 5500, -840), (2000, -1200))):
    m = 开图(*站); 出 = []
    if 参 and 名[0] == '地': m.AIR['地下'] = [[float(v) for v in q.split(',')] for q in 参]
    for 土, 色 in (('深', (52, 28, 20)), ('中', (120, 72, 52)), ('亮', (205, 150, 104))):
        im = Image.new('RGBA', (x1 - x0, y1 - y0), 色 + (255,)); w = np.array(m.world(im, x0, y0)).astype(float)[..., :3] / np.array(色); 跳 = np.abs(w[:, 6:] - w[:, :-6]).sum(-1) > .16      # 六格里就变了这么多
        陡 = 跳 & (np.abs(np.roll(w, -6, 0) - w)[:, :-6].sum(-1) < .16)                                           # 上下没变，左右变 = 竖的
        for x in range(0, 陡.shape[1], 6):
            c = np.nonzero(陡[:, x:x + 6].any(1))[0]
            if len(c) > 12: 出.append((土, x + x0 + 3, int(c[0]) + y0, int(c[-1]) + y0))
    并 = []
    for q in 出:
        if 并 and 并[-1][0] == q[0] and q[1] - 并[-1][2] <= 12: 并[-1] = [q[0], 并[-1][1], q[1], min(并[-1][3], q[2]), max(并[-1][4], q[3])]
        else: 并.append([q[0], q[1], q[1], q[2], q[3]])
    print(名, len(并), '道')
    for 土, a, b, c, d in 并: print(f'  {土}土 x {a}～{b}  y {c}～{d}  {露((a + b) / 2, c, d)} 个镜头看得到')
