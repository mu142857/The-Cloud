"""干活的五位重做动作（12-25，动起来第 2 轮）：焦叔扇扇子、缸婆伸手、老瘪藏零件、小职员吃面、姥姥择菜。
手有快有慢，使劲那一下停半拍，肩膀跟着动。画法还在 pai / mian / ke 里，这里只负责跟装着的那份比、查、出。
  python3 -B gan.py 条 图.png 倍 [谁…] / 动 图.gif 倍 [谁…] / 查 / 出      写到 正式/动起来/<谁>/"""
import sys, json, numpy as np; from PIL import Image, ImageDraw
_V = sys.argv[:]; sys.argv = _V[:1]
import dong as D, dong8 as E8, pai as P, mian as M, ke as KE; from scipy import ndimage as ndi
_b6 = P.bake6; T = M.tou; FIVE = dict(jiao=('sand_jiaoshu', 'fan'), gang=('sand_counter', 'reach'), bie=('sand_junkman', 'stash'), yuan=('sand_zhiyuan', 'eat'), lao=('sand_laolao', 'pick'))
FAN = [11, 11, 12, 13, 13, 14, 21, 11, 12, 13, 13, 14, 21, 12, 13, 22, 15, 16, 16]
REACH = [0, 14, 14, 10, 11, 15, 15, 16, 16, 12, 17, 17, 12, 12, 12, 17, 11, 10, 14, 14]
def cells(n):
    if n in ('jiao', 'gang'): return list(zip(*_b6(n)))
    if n == 'lao': return [tuple(q) for q in KE.cells2('lao')]
    return [tuple(q) for q in T.cells(n)]
def new(n):
    """回来 (装着的 json 改好的, 全部格子, 变了的格子)"""
    w, a = FIVE[n]; j, C = D.load(w); L = [[np.array(x) for x in q] for q in cells(n)]; A = j['anims']
    if n == 'jiao': A['fan'].update(frames=FAN, note='烟囱给飞碟堵着：蹲在窑口拿破蒲扇扇。慢慢举起来，一把扇到底，压住半拍，拖着收回来；三下一下比一下没劲，抹一把眼睛。脚底在地上（第 63 行），不坐床')
    if n == 'gang': A['reach'].update(frames=REACH, note='从裂缝里伸手：指尖先探出来，一把伸出去，勾两下，摊着等，东西落上来手往下一坠，再缩回去。第 9 到 16 拍手心都摊着')
    if n in ('bie', 'yuan'): A[a].update(frames=M.DO[n][2][a]['frames'])
    if n == 'lao': [A[k].update(frames=KE.LAO_A[k]['frames']) for k in ('pick', 'pick_half', 'pick_last')]
    b = len(C); j['count'] = len(L); [j.__setitem__(k, (j[k]+[z]*len(L))[:len(L)]) for k, z in (('eyes', None), ('look', 0)) if k in j]
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in L]
    return w, j, L, [i for i in range(len(L)) if i >= b or not (np.array(C[i]) == L[i][1]).all()]
def check(n):
    w, j, L, G = new(n); o = D.load(w)[0]; bad = 0; a = FIVE[n][1]; mine = {k for z in (('pick', 'pick_half', 'pick_last') if n == 'lao' else (a,)) for k in j['anims'][z]['frames']}
    oth = {k for z, q in j['anims'].items() if z not in ('pick', 'pick_half', 'pick_last', a) for k in q['frames']}
    if set(G) & oth: print(w, '别的动作也用着这几格，变了', sorted(set(G) & oth))
    if len(o['anims'][a]['frames']) != len(j['anims'][a]['frames']): print(w, '拍数变了', len(o['anims'][a]['frames']), len(j['anims'][a]['frames'])); bad += 1
    if mine-set(range(len(L))): bad += 1
    print(w, '没用上的格子', [i for i in range(len(L)) if i not in mine | oth])
    for i in G:
        q = L[i][1]; m = q[..., 3] > 0; ys, xs = np.where(m); r = []; lab, c = ndi.label(m, np.ones((3, 3))); z = sorted(int(k) for k in ndi.sum(m, lab, range(1, c+1)))[:-1]
        if set(np.unique(q[..., 3]))-{0, 255}: r.append('半透明')
        if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: r.append(f'碰边 {xs.min()} {xs.max()} {ys.min()}')
        if ys.max() != 63: r.append(f'脚底 {ys.max()}')
        if z and n not in ('lao', 'gang'): r.append(f'碎块 {z}')
        if ((L[i][0][..., 3] > 0) != m).any(): r.append('素的和带光的轮廓不一样')
        if r: print(w, i, r); bad += 1
    print(w, '变了', G, '毛病', bad); return bad
def out(n):
    w, j, L, _ = new(n); d = E8.OUT/w; d.mkdir(parents=True, exist_ok=True); c = j['cols']
    for k, x in ((1, ''), (0, '_素')): o = Image.new('RGBA', (c*80, 68*-(-len(L)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(L)]; o.save(d/f'{w}{x}.png')
    json.dump(j, open(d/f'{w}.json', 'w'), ensure_ascii=False, indent=1); print(w, len(L))
if __name__ == '__main__':
    W = _V[4 if _V[1] in ('条', '动') else 2:] or list(FIVE)
    if _V[1] in ('查', '出'): b = sum(check(n) for n in W); assert not b
    if _V[1] == '出': [out(n) for n in W]
    if _V[1] == '条':                                       # 一位两行：旧的、新的，一拍一格
        z = int(_V[3]); H = 62*z; o = Image.new('RGB', (12*62*z, H*len(W)), D.BG)
        for r, n in enumerate(W):
            w, j, L, _ = new(n); f = j['anims'][FIVE[n][1]]['frames']; u = [k for i, k in enumerate(f) if not i or f[i-1] != k][:12]
            for i, k in enumerate(u): c = Image.fromarray(L[k][1]).crop((12, 3, 79, 65)).resize((67*z, H), 0); o.paste(c, (i*62*z, r*H), c)
        o.save(_V[2])
    if _V[1] == '动':
        Q = [(n, D.load(FIVE[n][0]), new(n)) for n in W]; D.gif(_V[2], int(_V[3]), [t for n, o, q in Q for t in ((D.name(q[0], q[1])+' 旧', o[0], o[1]), (D.name(q[0], q[1])+' 新', q[1], [Image.fromarray(c[1]) for c in q[2]]))], [FIVE[n][1] for n, *_ in Q for _ in 'ab'])
