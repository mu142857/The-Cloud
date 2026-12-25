"""给 sand-touch 的一份：一样一张静止图 + 摆放.json（坐标 = sand_yaopo 块内）。图左上角 = (x - 宽/2, y - 高)。"""
from 标杆件 import *
TD = TOWN / 'sand_yaopo' / 'touch'; RX, RY = RECT['sand_yaopo'][:2]; PUT = []
def trim(a): ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())
def save(n, a): Image.fromarray(a.astype(np.uint8)).save(TD / f'{n}.png')
def put_at(n, left, top, w, h, layer, **k): PUT.append(dict(pic=n, x=left - RX + w / 2, y=top - RY + h, layer=layer, flip=False, **k))
JARS = dict(会晃的罐=([(0, 5), (2, 5), (3.6, 4.2), (7.56, 8.5), (12.6, 8), (18, 5.1)], Mat(.60, .078, 36, .5, (5, 4)), 2.), 矮罐=([(0, 5.4), (2, 5.4), (3.6, 4.54), (5.46, 7.5), (9.1, 7.05), (13, 4.5)], Mat(.55, .042, 104, .5, (5, 4)), 2.), 坡顶的小罐=([(0, 3.4), (2, 3.4), (3.6, 2.86), (5.88, 5.6), (9.8, 5.26), (14, 3.36)], Mat(.58, .070, 34, .5, (5, 4)), 1.8))
def roll(n):                                             # 朝右滚一圈，8 格；光不跟着转；每格最低点都贴着最下一行
    pr, M, rim = JARS[n]; H = pr[-1][0]; fr = []
    for i in range(8):
        a = math.radians(45 * i); S = Relief(0, 0, 40, 40, base=400); jar(S, 20 + math.sin(a) * H / 2, 20 - math.cos(a) * H / 2, pr, M, 45 * i, 4, None, None, 1, .5, rim); fr.append(rend(S))
    w = 0
    for f in fr: xs = np.nonzero(f[..., 3].any(0))[0]; ys = np.nonzero(f[..., 3].any(1))[0]; w = max(w, 2 * max(20 - xs.min(), xs.max() + 1 - 20), ys.max() + 1 - ys.min())
    out = []
    for f in fr: b = np.nonzero(f[..., 3].any(1))[0].max() + 1; out.append(f[b - w:b, 20 - w // 2:20 - w // 2 + w])
    save(n + '_滚', np.concatenate(out, 1)); return w
def broken(n):                                           # 碎了以后留在地上的底
    pr, M, rim = JARS[n]; H = pr[-1][0]; S = Relief(0, 0, 40, 40, base=400); v_, u, v, ok = jar(S, 20, 10, pr, M, 0, 4, lambda u, v: v < H * .62 + 2.2 * wave(u, 2.7, len(n)) - .10 * np.abs(u), None, 1, .5, 0); f = rend(S); q = ok & (v < H * .62 + 2.2 * wave(u, 2.7, len(n)) - .10 * np.abs(u) + 1.1); y0, x0 = v_.y0, v_.x0; sub = f[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]; sub[q] = (*from_lch(M.L + .10, M.C * .8, M.h + 10)[:3], 255); save(n + '_碎底', trim(f)[0])
def pix(rows, pal): return np.array([[(*pal[c], 255) if c in pal else (0, 0, 0, 0) for c in r] for r in rows], np.uint8)
def hexs(**k): return {a: tuple(int(b[i:i + 2], 16) for i in (0, 2, 4)) for a, b in k.items()}
def beasts():
    P = hexs(b='5b3a36', d='7a4b3f', l='a4705a'); body = ['..ldd..', '.lddbb.', '.dddbbb']; legs = ['b.b.b..', '.b.b.b.', 'b..b.b.', '.b.bb..']
    save('小虫_停', np.concatenate([pix(['.......'] + body + ['b.b.b..'], P), pix(['......b'] + body + ['b.b.b..'], P)], 1)); save('小虫_跑', np.concatenate([pix(['......b' if i % 2 else '.......'] + body + [g], P) for i, g in enumerate(legs)], 1))
    P = hexs(a='c9ab84', b='a5805f', c='74564a', w='e3cfa8', e='3a2828', k='8f6a3c', r='b5674a')
    st = ['..............', '..............', '........aab...', '.......aaeakk.', '.......raab...', '...bbbaaaab...', '.cbbccbaawa...', 'cc.cbbbaww....', '.....bwww.....', '......k.k.....', '......k.k.....']; st2 = st[:1] + ['........aab...', '.......aaeakk.', '.......raab...', '......aaaab...'] + st[5:]
    pk = ['..............'] * 3 + ['..............', 'cc............', '.ccbbba.......', '...bccbaaab...', '....cbbaaaea..', '.....bwwraakk.', '......k.k.....', '......k.k.....']; pk2 = pk[:4] + ['c.............', 'cccbbba.......', '...bccbaaa....', '....cbbaaaab..', '.....bwwraea..', '......k.k.akk.', '......k.k.....']
    fl = [['..cb..........', '..ccbb........', '...ccbb.......', '....cbba.aab..', '...bbaaaaaeakk', '.cbbaaawraab..', 'cc...wwww.....', '..............', '..............', '..............', '..............'], ['..............', '..............', '.cccbb........', '..cccbba.aab..', '...bbaaaaaeakk', '.cbbaaawraab..', 'cc...wwww.....', '..............', '..............', '..............', '..............'], ['..............', '..............', '.........aab..', '...bbaaaaaeakk', '.cbbbbaaraab..', 'cc.ccbbaww....', '...ccbb.......', '..ccb.........', '..c...........', '..............', '..............'], ['..............', '..............', '..............', '.........aab..', '...bbaaaaaeakk', '.cbcbbaaraab..', 'cccccbwww.....', '..............', '..............', '..............', '..............']]
    for n, F in (('鸟_停', (st, st2)), ('鸟_啄', (pk, pk2)), ('鸟_飞', fl)): assert all(len(r) == 14 for f in F for r in f) and all(len(f) == 11 for f in F); save(n, np.concatenate([pix(f, P) for f in F], 1))
if __name__ == '__main__':
    TD.mkdir(exist_ok=True); [f.unlink() for f in TD.glob('*.png')]; J = json.loads((BG / '件.json').read_text())['件']; LB = dict(后='back', 前='front', 后一='后一')
    for d in J:
        if d['种类'] == '绳': continue
        a = np.array(Image.open(OUTP / f"{d['名']}.png")); k = d['静止格']; a, dx, dy = trim(a[:, k * d['宽']:(k + 1) * d['宽']]); save(d['名'], a); put_at(d['名'], d['x'] + dx, d['y'] + dy, a.shape[1], a.shape[0], LB[d['层']], kind=d['种类'], pivot=[d['转轴'][0] - dx, d['转轴'][1] - dy], **({'roll': d['名'] + '_滚', 'base': d['名'] + '_碎底'} if d['名'] in JARS else {}))
    a = np.array(Image.open(OUTP / '碎片.png')); [save(f'碎片{i + 1}', trim(a[:, 9 * i:9 * i + 9])[0]) for i in range(8)]; W = {n: roll(n) for n in JARS}; [broken(n) for n in JARS]; beasts()
    ax, ay, bx, by = 2944, sf(2941) - 46, 2993, sf(2997) - 43
    for n, x, l, y in (('小虫', 2782, 'front', None), ('小虫', 2915, 'front', None), ('小虫', 2540, 'front', None), ('鸟', 2762, 'back', None), ('鸟', 2884, 'back', None)): PUT.append(dict(pic=n, x=x - RX, y=round(sf(x)) - RY, layer=l, flip=n == '鸟' and x > 2800, kind='小活物'))
    (TD / '摆放.json').write_text(json.dumps(PUT, ensure_ascii=False, indent=0)); (TD / '绳和滚.json').write_text(json.dumps(dict(绳=[dict(名='晾绳', a=[ax - RX, round(ay - RY, 1)], b=[bx - RX, round(by - RY, 1)], 垂=5, 颜色='#%02x%02x%02x' % tuple(color(HEMP, 2, 0)[:3]), 粗=1, layer='back')], 滚一格的边长={k: int(v) for k, v in W.items()}), ensure_ascii=False, indent=1))
    fs = sorted(TD.glob('*.png')); print(len(fs), '张', W); SH_ = Image.new('RGB', (1500, 900), (176, 128, 106)); x = y = 6; hm = 0      # 看图
    for f in fs:
        im = Image.open(f); im = im.resize((im.width * 4, im.height * 4), 0)
        if x + im.width > 1494: x, y, hm = 6, y + hm + 8, 0
        SH_.paste(im, (x, y), im); x += im.width + 10; hm = max(hm, im.height)
    SH_.save('/private/tmp/claude-501/s/078176767025/scratchpad/t.png')
