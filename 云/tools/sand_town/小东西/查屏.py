"""每条能走的路上，一段一段量：最近能变的有多远、最长连着多少像素变不了、有几种。查屏.py [新]，加「新」就把 清单.json 里的也算上"""
import sys; from 屏 import *
def things(new):
    a = [dict(n=p['id'], x0=p['bx'] + p['at'][0], w=pic(str(p['f']) + '.png').width, foot=p['by'] + p['at'][1] + pic(str(p['f']) + '.png').height, house=p.get('house', '')) for p in oldprops() if p.get('mimic', True)]
    return a + [dict(n=p['名'], x0=B[p['块']]['x'] + p['at'][0], w=p['宽'], foot=B[p['块']]['y'] + p['at'][1] + p['高'], house=p.get('house', ''), new=1) for p in (newlist() if new else [])]
LINES = {'镇西路': (-1952, -480, 408), '桥上': (-480, -10, 396), '沟里': (-360, -120, 553), '下街': (0, 1778, 400), '上街': (-170, 1600, 180), '晒场': (964, 2120, 10), '窑坡台阶': (1834, 2520, 340), '碎瓦坡': (2520, 3040, 270), '坑上的桥': (3040, 3768, 400), '瓜地': (3768, 4032, 408), '水洞和泥窖': (0, 1440, 510), '旧土洞': (1440, 3300, 615), '坑底': (3414, 3530, 743), '竹架和屋顶': (600, 1428, 280)}
def line_y(x, y, tol=170): v = [f for f in floors(x) if abs(f - y) < tol]; return min(v, key=lambda f: abs(f - y)) if v else None
def table(new):
    T = things(new); out = []
    for n, (a, b, y) in LINES.items():
        tol = 170 if n in ('窑坡台阶', '碎瓦坡') else 60; on = [t for t in T if a - 60 <= t['x0'] + t['w'] / 2 <= b + 60 and not t['house'] and (g := line_y(t['x0'] + t['w'] / 2, y, tol)) is not None and abs(t['foot'] - g) <= 8]
        on.sort(key=lambda t: t['x0']); e = [a] + [v for t in on for v in (t['x0'], t['x0'] + t['w'])] + [b]; gaps = sorted(((max(0, e[i + 1] - e[i]), round(e[i]), round(e[i + 1])) for i in range(0, len(e), 2)), reverse=True); far = sum(1 for x in range(a, b) if min([max(0, t['x0'] - x, x - t['x0'] - t['w']) for t in on] or [999]) > 56) / (b - a)
        out.append((n, b - a, on, gaps, far))
    return out
if __name__ == '__main__':
    for n, L, on, g, far in table('新' in sys.argv): print(f"{n}  长{L}  {len(on)}件  变不了的路 {far:.0%}  最长空当 {[(round(q[0]), q[1], q[2]) for q in g[:3]]}\n    " + ' '.join(('*' if t.get('new') else '') + t['n'] for t in on))
