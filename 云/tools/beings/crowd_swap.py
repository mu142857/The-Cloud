"""路人换模样放进集市里看（不开 Godot）：python3 -B crowd_swap.py 。先跑 crowd.py 换 11 12 13 16 17 18。换上新图以后 crowd.gd 的 KIN 要改成下面这个"""
import sys; sys.dont_write_bytecode = True; sys.argv = ['x']
from crowd_place import *
KIN = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 0, 15, 16, 17]; NEW = (11, 12, 13, 16, 17, 18); out = 新 / '换模样'; out.mkdir(exist_ok=True); old = lambda i, q: cellof(旧, f'sand_crowd_{i:02d}', q); fresh_ = lambda i, q: cellof(新 if i in NEW else 旧, f'sand_crowd_{i:02d}', q); import crowd_spots as CS; K0 = CS.KIN; R = []
for part in CS.PARTS: CS.KIN = KIN; P = CS.people(part); print(part, len(P), '一模一样', sum(p['who'] == q['who'] and CS.apart(p, q) < 1 for i, p in enumerate(P) for q in P[:i]), '差不多', sum(KIN[p['who']] == KIN[q['who']] and CS.apart(p, q) < 1 for i, p in enumerate(P) for q in P[:i]))
at = next(b['at'] for b in CS.fresh.blocks(True) if b['id'] == CS.J('data/maps/sand_ji.json')['block']); used = []; CS.KIN = KIN
for part in ('morning', 'afternoon', 'evening'):                                                         # 每段挑新面孔最多的两屏，别和挑过的挨着
    Q = [(at[0]+x, at[1]+y, int(n[-2:])) for p in CS.people(part) for n, _, _, x, y in [CS.now(p, 20.)]]; 
    for _ in range(2):
        sc = max(((len({n for x, y, n in Q if a < x < a+440 and b-200 < y < b+40 and n in NEW}), a, b) for a, b in {(int(x)-60, int(y)) for x, y, _ in Q} if all(abs(a-u)+abs(b-w_) > 420 for u, w_ in used))); used.append(sc[1:]); a, b = sc[1:]; cam = [a, b-205]; print(part, cam, sc[0], '个新的'); o = (a+30, b)
        q = shot(cam, part, old, None, o)[0]; z = shot(cam, part, fresh_, None, o)[0]; z.resize((1920, 1080), 0).save(out / f'{part}_{a}_{b}_4倍.png'); R.append((part, q, z))
w = I.new('RGB', (1930, 3*550), (34, 22, 24)); [w.paste(z.resize((960, 540), 0), (k % 2*970, 550*(k//2))) for k, (t, a, z) in enumerate(R)]; w.save(out / '换上新的_六屏.png')
