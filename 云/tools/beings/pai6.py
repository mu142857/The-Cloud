"""全体再排一遍第 6 轮（12-25）：整群查下来最该动的六位。画法各在各的脚本里改，这里只管排开看、查、出图。格数、动作名、脚底、每格停多久都照旧。
  python3 -B pai6.py 看 图.png 名字 [放几倍] [一行几格] [1 带光 0 素]     名字：daz e cui zy bian ke
  python3 -B pai6.py 查 / 出 [名字]                                     写到 art/characters/_新设计/正式/全体再排一遍/<谁>/
大个 daz（tou.py）、鹅 e（pai3.py）是小改；脆哥 cui、鞭叔 bian（tou.py）、蒸姨 zy（formal.py）、小果壳 ke（pai4.py）重画。"""
import sys; _A = sys.argv; sys.argv = ['x', 'no']; sys.dont_write_bytecode = True
import pai4 as P4, pai3 as P3, tou, formal, json; P = P4.P; B4 = P.bake6; O4 = dict(P.ALLN); sys.argv = _A
W6 = dict(daz='sand_sentry', e='sand_goose', cui='sand_greens', zy='sand_zhengyi', bian='sand_bianshu', ke='sand_crowd_14'); NM6 = dict(daz='大个', e='鹅', cui='脆哥', zy='蒸姨', bian='鞭叔', ke='路人14')
def bake(n):
    if n in ('daz', 'cui', 'bian'): C = tou.cells(n); return [q[0] for q in C], [q[1] for q in C]
    if n == 'zy': return formal.frames(W6[n])
    if n == 'e': return P3.bake3('e')
    P.ALLN.update(O4); r = B4('ke'); return r
P.bake6 = bake; P.ALLN.clear(); P.ALLN.update(W6); P.NM.clear(); P.NM.update(NM6); P.MORE.clear(); P.DO.clear(); P.OKAY.clear()
def film(n, J):
    """一段连着的动图：先走三圈（没有走路的跳过），再把每个小动作放一遍。走的时候地在底下往后退，看得出脚滑不滑"""
    I = formal.Image; L = [I.fromarray(q) for q in bake(n)[1]]; A = J['anims']; st = 0; O = []; step = {'daz': 2.6, 'e': 2., 'bian': 1.4, 'ke': 2.2}.get(n, 0); seq = []
    for a in ('walk', 'idle', 'run', 'count', 'scratch', 'crack', 'honk', 'spray', 'scoop', 'haggle', 'turn', 'bow', 'unbow'):
        if a in A: seq += [(k, step if a == 'walk' else 6.4 if a == 'run' else 0) for k in A[a]['frames']*(3 if a in ('walk', 'run') else 1)]
    for k, d in seq:
        st += d; o = I.new('RGB', (80, 74), (185, 143, 115)); g = formal.ImageDraw.Draw(o); g.rectangle([0, 64, 80, 74], fill=(120, 78, 60))
        for x in range(-20, 100, 20): u = int(round(x-st % 20)); g.rectangle([u, 66+(x//20) % 2*3, u+5, 67+(x//20) % 2*3], fill=(98, 62, 50))
        o.paste(L[k], (0, 0), L[k]); O.append(o.resize((320, 296), 0))
    p = I.new('RGB', (320, 296*6)); [p.paste(O[i*len(O)//6], (0, 296*i)) for i in range(6)]; p = p.quantize(255, dither=0); O = [q.quantize(palette=p, dither=0) for q in O]; O[0].save(f'{P.DST}/全体再排一遍/第6轮_连着动_{NM6[n]}.gif', save_all=True, append_images=O[1:], duration=100, loop=0, disposal=1)
if __name__ == '__main__':
    if _A[1] == '看': P.look6(_A[3], _A[2], *(int(q) for q in _A[4:]))
    if _A[1] == '查': [P.check6(n) for n in _A[2:] or NM6]
    if _A[1] == '出':
        for n in _A[2:] or NM6:
            if P.check6(n): continue
            P.out6(n); w = W6[n]; f = f'{P.DST}/全体再排一遍/{w}/{w}.json'; J = json.load(open(f)); src = {'e': 'pai3.py', 'zy': 'formal.py', 'ke': 'pai4.py'}.get(n, 'tou.py'); J['_comment'] = f'tools/beings/{src} 画，pai6.py 出，别手改。'+J['_comment'].split('。', 1)[-1]
            if n in ('cui', 'bian'): J['note'] = tou.NAME[n][1]
            if n == 'zy': J['note'] = formal.CAST[w][3]
            if n == 'ke': J['note'] = '路人：小果壳，孩子，扣着半片裂开的豆荚。不挡路，不抓人'
            json.dump(J, open(f, 'w'), ensure_ascii=False, indent=1); film(n, J)
