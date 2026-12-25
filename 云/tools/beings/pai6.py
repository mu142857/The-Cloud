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
if __name__ == '__main__':
    if _A[1] == '看': P.look6(_A[3], _A[2], *(int(q) for q in _A[4:]))
    if _A[1] == '查': [P.check6(n) for n in _A[2:] or NM6]
