"""拧大秤的水嘴：身子和手，80×72 的格子，hero.png 第 13 行（cloud_steam/tools/hero_make.py 装进去）。手套全用现成的。
水嘴的方头杆在她脚心往前 17 格、往上 19 格，就是这张格子里的 (55, 47)。远处那只手扶着水嘴的铜管。
0 伸手 1 握住 2、3 使劲拧 4 手打滑，眼睛睁圆 5 往后一趔趄 6 站回来，手举到眼前 7、8 看手，指头张开、攥一下
9～11 拧得动：把手从近的这头推着转过去 12 松手，直起身
python3 -B twist_sim.py 图.png"""
import sys
from carry_sim import *
from tug_sim import strain
from climb_sim import OPEN, FIST
STEM = (55, 47)
def on_it(n, near=None, far=(59, 51), elbow=0):
    """近处的手握杆（near = 手套左上角），远处的手扶铜管"""
    nx, ny = near or (STEM[0]-3, STEM[1]-2); fx, fy = far
    a = ((53, 46), (fx-4, fy+3), (fx, fy+1)); b = ((27-elbow, 48), (36, 55), (nx+1, ny+2))
    def hands(o, w): glove(o, PRESS, fx-1, fy-1, 1) if w else glove(o, PRESS, nx, ny)
    return (a, b), hands
def twist(n):
    g = lambda f: gaze(f, 1)
    if n == 0:
        a, h = on_it(n, (47, 46), (54, 50)); return lean(.07, 0, g, (.05, 0, 0), a, ph=.12, hands=h, nod=1)
    if n == 1: a, h = on_it(n); return lean(.12, 1, g, (.07, 0, 0), a, ph=.15, hands=h, nod=1)
    if n == 2: a, h = on_it(n, elbow=3); return lean(.17, 2, strain, (.10, 0, 0), a, ph=.2, spread=.5, hands=h, nod=2)
    if n == 3: a, h = on_it(n, (51, 46), elbow=5); return lean(.20, 3, strain, (.13, 0, 1), a, ph=.3, spread=.55, hands=h, nod=2, hx=1)
    if n == 4:
        def h(o, w): glove(o, OPEN, 55, 38, 1) if w else glove(o, OPEN, 50, 35)
        return lean(-.06, 2, wide, (-.10, 0, -2), (((54, 47), (59, 48), (57, 42)), ((27, 47), (43, 51), (51, 39))), ph=.35, spread=.6, hands=h)
    if n == 5:
        def h(o, w): glove(o, OPEN, 58, 32, 1) if w else glove(o, OPEN, 13, 36, 0, True)
        return lean(-.18, 3, wide, (-.20, -1, -2), (((53, 46), (62, 46), (60, 37)), ((26, 47), (15, 50), (16, 40))), ph=.6, spread=.75, hands=h, hx=-1, nod=1)
    if n == 6:
        def h(o, w): glove(o, PRESS, 52, 47, 1) if w else glove(o, OPEN, 47, 37)
        return lean(-.04, 1, g, (.06, 0, 0), (((53, 43), (56, 49), (54, 49)), ((25, 49), (39, 55), (49, 42))), ph=.3, hands=h, nod=1)
    if n in (7, 8):
        def h(o, w): glove(o, PRESS, 52, 48, 1) if w else glove(o, OPEN if n == 7 else FIST, 48, 33 if n == 7 else 34)
        return lean(.03, n-7, g, (.06, 0, 0), (((53, 43), (56, 50), (54, 50)), ((25, 49), (41, 54), (50, 39))), ph=.1, hands=h, nod=1)
    if n < 12:
        k = n-9; nx = [44, 47, 52][k]; ny = [43, 44, 43][k]
        a, h = on_it(n, (nx, ny), elbow=[4, 2, 0][k]); return lean([.10, .15, .19][k], [1, 2, 1][k], [strain, strain, g][k], [(.06, 0, 0), (.10, 0, 0), (.12, 0, 1)][k], a, ph=[.15, .2, .3][k], hands=h, nod=1)
    def h(o, w): glove(o, PRESS, 51, 50, 1) if w else glove(o, OPEN, 45, 45)
    return lean(.02, 0, lambda f: gaze(f, 1, 0), (.02, 0, 0), (((53, 43), (56, 51), (53, 52)), ((26, 48), (37, 55), (46, 49))), ph=.12, hands=h)
def tag(a, hat):
    """帽子掀起来的时候，帽檐上挂的小牌子跟着上去，不留在半空"""
    m = a[..., 3] > 127; seen = np.zeros_like(m); st = [tuple(np.argwhere(m[40:44])[0]+(40, 0))]; seen[st[0]] = True
    while st:
        y, x = st.pop()
        for j in (-1, 0, 1):
            for i in (-1, 0, 1):
                p = (y+j, x+i)
                if 0 <= p[0] < 72 and 0 <= p[1] < 80 and m[p] and not seen[p]: seen[p] = True; st.append(p)
    off = [(y, x) for y, x in np.argwhere(m & ~seen) if x > 40 and y < 32]
    if not off: return a, hat
    k = 0
    while k < 8 and not any(seen[y-k-1, x] or seen[y-k-1, x-1] for y, x in off): k += 1
    q = [a[p].copy() for p in off]
    for p in off: a[p] = 0
    for (y, x), c in zip(off, q): a[y-k, x] = c
    return a, hat & (a[..., 3] > 127)
def cells(): return [tag(*twist(n)) for n in range(13)]
if __name__ == "__main__":
    from PIL import Image
    tap = np.array(Image.open(sys.argv[2]).convert("RGBA")); Z = 4; o = Image.new("RGB", (7*66*Z, 2*66*Z), (150, 110, 90))
    for i, (a, _) in enumerate(cells()):
        q = Image.new("RGBA", (80, 72), (150, 110, 90, 255)); j = [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4][i]
        q.alpha_composite(Image.fromarray(tap[:, j*38:j*38+38]), (STEM[0]-28, STEM[1]-11)); a = a.copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0); q.alpha_composite(Image.fromarray(a.astype(np.uint8)))
        o.paste(q.crop((8, 4, 74, 70)).convert("RGB").resize((66*Z, 66*Z), 0), (i % 7*66*Z, i//7*66*Z))
    o.save(sys.argv[1])
