"""门推开、磕上那一下，旁边吊着的动不动、门槛扬不扬土，看样子。街、光、她进出门都是 沙漠房子/进门六步.py 算的，吊着的跑 cloud_steam/tools/hang_sim.py 的 Dangle，推一下和扬土照抄 door.gd 的 _stir、hang.gd 的 gust、underfoot.gd 的 sill。
python3 -B 看门动静.py 出哪儿 块/屋[#n]      出 门_<屋>.gif（上 = 现在，下 = 改后，每秒 10 格，3 倍）和 门_<屋>_磕上.png（磕上前后六格，6 倍，只有改后）"""
import sys, os, json, math, random, re; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve().parent; 出 = Path(sys.argv[1]).resolve(); 出.mkdir(parents=True, exist_ok=True); 哪 = sys.argv[2]; import tempfile; 废 = tempfile.mkdtemp()
os.chdir(H.parent / '沙漠房子'); sys.path[:0] = [str(H.parent / '沙漠房子')]; sys.argv = ['x', 废, 哪]
import 进门六步 as M, numpy as np, hang_sim as HS; from PIL import Image; from gd2py import V2
S = M.S; HR = M.HR; k, n = (哪.split('#') + ['0'])[:2]; h = S.house(k, int(n)); F = S.F; R = Path(S.R)
gd = {f: (R / f'scripts/{f}.gd').read_text() for f in ('door', 'hang')}
表 = lambda 名: {a: json.loads(b) for a, b in re.findall(r'"(木|帘)": (\[[^\]]*\])', re.search(r'const ' + 名 + r' := (\{.*\})', gd['door']).group(1))}
SUCK, SLAM = 表('SUCK'), 表('SLAM'); 种 = h['d']['kind']
class 走(S.Go):
    """出来站直了就往旁边走开 90 格（door.gd：离门 16 格，门就开始合）"""
    x = None; 出 = 0.
    def step(s, on):
        if not on:
            s.出 += F
            if s.出 > S.FREE + S.LEAVE and s.x is None: s.x = s.at[0]
            if s.x is not None and abs(s.x - s.at[0]) > 16: s.act = None
        S.Go.step(s, on)
    def her(s, *a):
        if s.x is None: return S.Go.her(s, *a)
        动 = abs(s.x - s.at[0]) < 90; s.x += 向 * 2.5 * 动; s.b.facing = 向; s.b.tuck = 0.; s.b.narrow = 1.; s.b.grab = V2.INF; g = s.b.floor_at(s.x)
        s.b.walk(F, V2(s.x, (g if g < 1e9 else h['y']) - 1), 向 * 150. * 动, 向 * 动, False); s.anim += F; s.i = 0; s.touch = False
    def keep(s, t): S.Go.keep(s, t); s.fr[round(t, 3)].update(推=s.push, 钟=s.t)
向 = -1 if h['d']['hole'][0] > 90 else 1
go = 走(h, wait=1.3, out=3.6); 钟 = [(-9., i) for i in range(4)] + [(round((i + 1) * F, 3), 0) for i in range(int(1.3 / F))] + [(round(-(i + 1) * F, 3), 0) for i in range(int(3.6 / F))]
# 吊着的：这一家前墙上的
书 = M.书('屋里'); 角 = 书[1]['corner']; 件 = [d for d in 书[1]['things'] if d['type'] == 'dangle' and d['layer'] == f'front@{k}']; 洞 = [h['hole'][0] + 角[0], h['hole'][1] + 角[1], h['hole'][2] + 角[0], h['hole'][3] + 角[1]]; 图 = np.array(书[2])
def 风(t, 重):
    k_ = t.gust(洞, 重)
    if 重 > 0: 推着.update(k_)
推着 = set(); 料 = json.loads((R / 'data/underfoot.json').read_text())['paths']; 地册 = json.loads((R / 'data/ground_new.json').read_text())['paths']
def 门口(x):
    """离门槛最近的那条路在这一列：(哪一行, 什么料子, 颜色)"""
    best = None
    for i, p in enumerate(h['w']['paths']):
        if p['kind'] == 'ladder' or p.get('house'): continue
        q = np.array(p['points'], float); o = np.argsort(q[:, 0], kind='stable'); u = x - h['o'][0]
        if not q[:, 0].min() <= u <= q[:, 0].max(): continue
        uid = f"{h['b']}#{p.get('no', i)}"; y = float(np.interp(u, q[o, 0], q[o, 1])) + h['o'][1]
        if abs(y - h['hole'][3]) > 9 or best and abs(y - h['hole'][3]) >= abs(best[0] - h['hole'][3]): continue
        t = 地册.get(uid, {}); j = int(u - t.get('x', 0)); c = t['c'][j >> 3] if t and 0 <= j >> 3 < len(t['c']) else ''
        best = (S.E.rt(y) + (t['d'][j] if t and 0 <= j < len(t['d']) else 0), 料.get(uid, ''), np.array([int(c[z:z + 2], 16) for z in (0, 2, 4)], float) if c else np.array((204, 158, 117.)))
    return best
rng = random.Random(5)
def 跑(改):
    host = HS.Host(); host.me.update(x=-1e6, y=0., vx=0., vy=0.) if isinstance(host.me, dict) else None; 们 = [HS.Dangle(d, host) for d in 件]; 粒 = []; f0 = 0; 重 = 1.; 推0 = False; 出们 = []
    for z, (t, _) in enumerate(钟):
        q = go.fr[t]; f = q['f']; 推 = q['推']
        if 改 and t != -9.:
            if 推0 and not 推: 重 = min(f0 / S.BACK[种][0][1], 1)
            事 = SUCK[种] if 推 else SLAM[种]
            if f != f0 and f == 事[0] and (f0 < f if 推 else q['钟'] < .74):
                力 = 事[1] * (1 if 推 else 重); [风(d, 力) for d in 们]; m = math.ceil(事[2] * abs(力)) if 力 > 0 else 事[2]
                for i in range(m):
                    边 = 1 if i % 2 == 0 else -1; x = (h['hole'][0] + h['hole'][2]) / 2 + 边 * (h['hole'][2] - h['hole'][0]) * rng.uniform(.15, .55); g = 门口(round(x))
                    if not g or g[1] not in ('土', '沙'): continue
                    快 = 12 + 16 * abs(力); 雾 = np.array((.96, .86, .72)) * 255; c = g[2] + (雾 - g[2]) * .35; 粒.append([x, min(g[0], h['hole'][3]) - 1., 边 * 快 * rng.uniform(.3, 1), -快 * rng.uniform(.6, 1.4), rng.uniform(.28, .55) / .3 ** .5, 1 if i % 3 else 2, c + (雾 - c) * rng.uniform(.15, .45), g[0]]); 扬过.append(t)
        推0 = 推; f0 = f; [d.step(F) for d in 们]
        for g in 粒: g[4] -= F; g[3] += 420 * .3 * F; g[2] -= g[2] * 2.5 * F; g[0] += g[2] * F; g[1] += g[3] * F
        粒 = [g for g in 粒 if g[4] > 0 and g[1] <= g[7]]; 出们.append((t, [[list(o) for o in d.off] for d in 们], [list(g) for g in 粒]))
    return 出们
扬过 = []; 
老层 = M.一层; 现 = [None]
def 一层(l, x0, y0):
    if l != f'front@{k}': return 老层(l, x0, y0)
    o = Image.new('RGBA', (480, 270)); a = np.array(o)
    for d, off in zip(件, 现[0]):
        for g, 行 in zip(d['bits'], off):
            u, v, w, hh = g['cell']; c = 图[v:v + hh, u:u + w]
            for j in range(hh):
                y = g['at'][1] - 角[1] - y0 + j; x = g['at'][0] - 角[0] - x0 + (行[j] if g['kind'] != '叶' else 0)
                if 0 <= y < 270 and x >= 0 and x + w <= 480: m = c[j, :, 3] > 0; a[y, x:x + w][m] = c[j][m]
    return Image.fromarray(a)
M.一层 = 一层; M.现[0] = h; m = S.town(h['y'] - 190 < -700 and h['x'] < 5700); M.接(m)
两 = [跑(False), 跑(True)]; 取 = list(range(0, len(钟), 6)); 段 = [[], []]
磕 = next((i for i, (t, _) in enumerate(钟) if t < 0 and t != -9. and not go.fr[t]['推'] and go.fr[t]['f'] == SLAM[种][0])); 取 = [i for i in 取 if i < 4 + 40 or i > 4 + 78 + 20]
for i in 取:
    for a in (0, 1):
        t, off, 粒 = 两[a][i]; 现[0] = off
        if a and off == 两[0][i][1]: im = 上.copy()
        else: M.此刻[0] = S.at(go, t); im, cam = S.moment(h, M.此刻[0])
        上 = im.copy() if not a else 上
        if a:
            p = im.load()
            for g in 粒:
                for dx in range(g[5]):
                    for dy in range(g[5]):
                        x, y = S.E.rt(g[0]) - int(cam[0]) + dx, S.E.rt(g[1]) - g[5] - int(cam[1]) + dy
                        if 0 <= x < 480 and 0 <= y < 270: p[x, y] = tuple(int(v) for v in g[6])
        cx, cy = (h['hole'][0] + h['hole'][2]) // 2 - int(cam[0]), h['hole'][3] - int(cam[1]); 段[a].append(im.crop((cx - 90, cy - 105, cx + 90, cy + 15)))
W, Hh = 段[0][0].size; 帧 = []
for a, b in zip(*段): o = Image.new('RGB', (W, Hh * 2 + 3), (20, 14, 12)); o.paste(a, (0, 0)); o.paste(b, (0, Hh + 3)); 帧.append(o.resize((o.width * 3, o.height * 3), 0))
pal = Image.fromarray(np.concatenate([np.array(f)[::6, ::6] for f in 帧[::4]])).quantize(255); 名 = h['name'] + (n if n != '0' else ''); g = [f.quantize(palette=pal, dither=0) for f in 帧]; g[0].save(出 / f'门_{名}.gif', save_all=True, append_images=g[1:], duration=100, loop=0)
起 = next(j for j, i in enumerate(取) if i >= 磕) - 1; 格 = [s.resize((W * 3, Hh * 3), 0) for s in 段[1][起:起 + 6]]; o = Image.new('RGB', (3 * (W * 3 + 6), 2 * (Hh * 3 + 6))); [o.paste(s, (j % 3 * (W * 3 + 6), j // 3 * (Hh * 3 + 6))) for j, s in enumerate(格)]; o.save(出 / f'门_{名}_磕上.png')
import shutil; shutil.rmtree(废); 差 = [int((np.array(a) != np.array(b)).any(-1).sum()) for a, b in zip(*段)]
print(名, 种, '磕', 钟[磕][0], '帧', len(帧), '推着', sorted(推着), '扬土', len(扬过), sorted(set(扬过)), '每件最多挪几格（现在, 改后）', {(d['name'], i): tuple(max(abs(v) for f in 两[a] for v in f[1][j][i]) for a in (0, 1)) for j, d in enumerate(件) for i in range(len(d['bits'])) if (d['name'], i) in {z[:2] for z in 推着}}); print('每帧和现在差几个像素', 差)
