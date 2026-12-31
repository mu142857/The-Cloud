"""手伸进去走哪条路：照 steal_game.gd 的 _trace 一步步算（撞到边和隔层弹开，最多三次）。查六样东西是不是都够得着、难度怎么分。"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_shops import book, things
A = (92, 84, 388, 264); R = 3.0
def trace(k, a, gone=(), only=None):
    q = book.SHOPS[k]["steal"]; w = q["straps"]; x, y = 240 + math.cos(a) * 14, 258 + math.sin(a) * 14; dx, dy = math.cos(a), math.sin(a); P = [(240, 258), (x, y)]; L = b = 0
    its = [(n, x0, y0, min(9, max(6, max(things_size(n)) * .25))) for n, (x0, y0) in zip(q["things"], q["spots"]) if n not in gone]
    bad = lambda u, v: any(s[0] - R < u < s[0] + s[2] + R and s[1] - R < v < s[1] + s[3] + R for s in w)
    while L < 560:
        nx, ny = x + dx * 1.5, y + dy * 1.5; L += 1.5; t = False
        if not A[0] + R < nx < A[2] - R or bad(nx, y): dx = -dx; t = True
        if ny < A[1] + R or (ny > A[3] - R and dy > 0) or bad(x, ny): dy = -dy; t = True
        if t:
            P.append((x, y)); b += 1
            if b > 3: break
            continue
        x, y = nx, ny
        for n, x0, y0, r in its:
            if math.hypot(x - x0, y - y0) <= r + R: return P + [(x, y)], n, b
    return P + [(x, y)], None, b
_s = {}
def things_size(n):
    if n not in _s: _s[n] = things.icon(n).size
    return _s[n]
def scan(k, gone=()):
    o = {}
    for i in range(int((172 - 8) / .25)): d = -172 + i * .25; p, n, b = trace(k, math.radians(d), gone); n and o.setdefault(n, []).append((b, d))
    return o
if __name__ == "__main__":
    for k in ("antique", "hats", "club"):
        o = scan(k); print(k)
        for n in book.SHOPS[k]["steal"]["things"]: v = o.get(n) or []; g = scan(k, [m for m in book.SHOPS[k]["steal"]["things"] if m != n]).get(n, []); print(f"  {n:13} 一开始 {len(v) * .25:5.1f}° 最少弹 {min((b for b, _ in v), default='-')}   别的拿走以后 {len(g) * .25:5.1f}° 最少弹 {min((b for b, _ in g), default='-')}")
