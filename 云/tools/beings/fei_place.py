"""飞碟来了，街上六个人各自的反应（bow / unbow，鼾叔尺叔是 cower / uncower），放进画面里看。不开 Godot：python3 -B fei_place.py 脆 | 鼾 | 尺 | 顶 | 糖 | 盖 | 合"""
import sys; WH = sys.argv[1]; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd
from tou_place import *
W0 = J(游 / 'data/world.json')['planets']['sand']; BL = {b['id']: b['at'] for b in J(游 / 'data/maps/sand.json')['blocks']}
WHO = {'脆': ('cui', 'sand_greens', 'afternoon', '脆哥'), '鼾': ('han', 'sand_potseller', 'afternoon', '鼾叔'), '尺': ('chi', 'sand_clothseller', 'afternoon', '尺叔'), '顶': ('ding', 'sand_crowd_08', 'afternoon', '顶姐'), '糖': ('tang', 'sand_candy', 'afternoon', '糖嫂'), '盖': ('gai', 'sand_gaigai', 'afternoon', '盖盖')}
def one(k):
    key, who, part, name = WHO[k]; r = next(x for x in W0['residents'] if x['who'] == who and part in x['when']); X0, Y0 = BL[r['area']][0]+r['at'], BL[r['area']][1]+round(r['y']); cam = [X0-240, Y0-200]; f = r['facing']
    if key == 'gai': C = crowd.gai_cells(); A = {n: dict(frames=q[0]) for n, q in crowd.KID_A.items()}
    else: C = tou.cells(key); A = tou.NAME[key][2]
    A = {**J(游 / f'art/patrol/{who}/{who}.json')['anims'], **A}
    draw, X, Y = stage(cam, who, (X0+76*f, Y0), part); th = []
    if key == 'chi': st = [tou.stack(n) for n in (3, 2, 1)] if callable(getattr(tou, 'stack', None)) else []; th = [(st[0], X-38-36, Y-64+1)]
    S_ = {}
    def d(i):
        if i not in S_: z = shine(C[i][0], X, Y-1, f < 0, cam, r['area'], 0., None); S_[i] = draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], th+[(z[0], int(z[1]), int(z[2]))])
        return S_[i]
    bx = X-cam[0]; by = Y-cam[1]; box = (bx-85, by-80, bx+85, by+15); print(name, X, Y, f); return name, d, A, box
def B_(A): return ('cower', 'uncower') if 'cower' in A else ('bow', 'unbow')
def play(A, tail=''):
    """平常 1.6 秒 → bow → 停 1.8 秒 → unbow → 平常 1.2 秒"""
    U = B_(A); n = A['idle'+tail]['frames'] if 'idle'+tail in A else A['crouch'+tail]['frames']; i = [n[t//2 % len(n)] for t in range(28)]; b, u = A[U[0]+tail]['frames'], A[U[1]+tail]['frames']; return i[:16]+b+(A['cower_hold']['frames'] if 'cower_hold' in A else [b[-1]]*18)+u+i[:12]
if WH in WHO:
    name, d, A, box = one(WH); P = [('平常', d(A['idle']['frames'][0]))]; seen = []
    for a in (('cower', 'cower_hold', 'uncower') if 'cower_hold' in A else B_(A))+(('bow_bare', 'unbow_bare') if 'bow_bare' in A else ()):
        for i in A[a]['frames']:
            if i not in seen: seen.append(i); P.append((f'{a} {i}'+('　停住' if i == A[a]['frames'][-1] and a.startswith(('bow', 'cower')) and a != 'cower_hold' else ''), d(i)))
    board([(t, q.crop(box)) for t, q in P], D / f'飞碟来了_{name}_4倍.png', cols=4)
    film([d(i).crop(box) for i in play(A)+(play(A, '_bare') if 'bow_bare' in A else [])], D / f'动图_飞碟来了_{name}.gif', sc=4)
    q = [d(A['idle']['frames'][0]), d(A[B_(A)[0]]['frames'][-1]), d(A[B_(A)[1]]['frames'][-1])]; w = I.new('RGB', (1440, 540)); [(w.paste(z, (480*j, 0)), w.paste(z.convert('L').convert('RGB'), (480*j, 270))) for j, z in enumerate(q)]; w.save(D / f'飞碟来了_{name}_原大和去色.png')
if WH == '路':                                                                                      # 路人：街上三屏，平常 / 正在缩 / 停住 / 停住去色。人站哪、谁，和游戏里一样
    import crowd_place as CP
    def cell(i, q, k): return crowd.hush_cell(i-1, k) if k is not None and i in crowd.HU else CP.cellof(CP.旧, f'sand_crowd_{i:02d}', q if k is None else 0)
    def named(part):
        """有名字的人停住的那一格：谁 -> (图, 朝哪)。没有缩的图的照旧"""
        o = {}
        for r in W0['residents']:
            if part not in r.get('when', [part]) or r['who'].startswith('sand_crowd') and r['who'] != 'sand_crowd_08': continue
            j = J(游 / f"art/patrol/{r['who']}/{r['who']}.json")['anims']; b = j.get('cower') or j.get('bow')
            if b: o[r['who']] = (CP.cellof(CP.旧, r['who'], b['frames'][-1]), r.get('facing', 1))
        return o
    P = []
    for t, c, o, part in (CP.VIEW[0], CP.VIEW[1], CP.VIEW[3]):
        cam = CP.SH[c]; q = [CP.shot(cam, part, lambda i, q, k=k: cell(i, q, k), named(part) if k == 1 else None, o) for k in (None, 0, 1)]; print(t, sorted({i for i, *_ in q[2][2]}))
        P += [(t+'　平常', q[0][0]), (t+'　停住', q[2][0]), (t+'　停住，去色', q[2][0].convert('L').convert('RGB'))]
    board(P, D / '飞碟来了_路人_街上.png', cols=3, sc=2)
    T = [(f'{i}　{crowd.WHO[i-1][0]}', [crowd.draw(*crowd.SAMPLE[i-1], crowd.POSE[0]), crowd.hush_cell(i-1, 0), crowd.hush_cell(i-1, 1)]) for i in crowd.HU]; Q = []
    for t, F in T:
        w = I.new('RGB', (234, 68), (176, 122, 96)); [w.paste(I.fromarray(f), (j*78-2, 0), I.fromarray(f)) for j, f in enumerate(F)]; Q.append((t, w))
    board(Q, D / '飞碟来了_路人_4倍.png', cols=2)
