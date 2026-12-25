"""槐树下，拉坯铺屋顶到上街那把木梯：走过来，爬上去，中间停一下，翻上街面走开。python3 -B 爬梯子.py"""
from stage import *; from hero_sim import *
OUT = Path(__file__).resolve().parents[1]; low, top = floors("sand_huaishu", [15, 16]), floors("sand_huaishu", [42, 45, 8, 7, 46]); RUNGS = [180, 192, 200, 209, 217, 226, 234, 241, 249, 256, 265, 274]; LX = 886
up = [False]; g = lambda x: (top if up[0] else low).get(int(x)); solid = lambda x, y: (lambda q: q is not None and y >= q)(g(math.floor(x)))
h = Hero(solid, 838, low[838] - 1); h.rungs = RUNGS; T = Stage(600, 60, ["sand_huaishu", "sand_yaopo", "sand_shaichang"]); big, near = [], []; y = 0.; cy = None
for f in range(330):
    if h.mode == "ground":
        if not up[0] and h.x >= LX - 1.5 and f > 20: y = h.y; h.climb(1 / 60, h.x, y)
        else: h.dir = 1 if (f > 20 and not up[0]) or (up[0] and h.x < 940) else 0; h.step(1 / 60)
    else:
        v = 0 if 130 <= f < 175 else -72 * min(1, (f - 40) / 10 if f < 130 else (f - 175) / 10); y += v / 60
        if y <= top[LX] - 1:                                          # 翻上街面：抱着街沿的两条原地变成站着的
            up[0] = True; h.mode = "ground"; h.y = top[LX] - 1; h.base = h.y; h.off = 0.; h.incl = 0.; h.place()
            for l in h.legs: q = top.get(int(l.tip.real), 180) - 1; l.frm = l.tip; l.goal = l.probe = V(h.x + l.root.real * 2.4, q); l.st = REACH; l.t = 0.; l.dur = .16
        else: h.climb(1 / 60, lerp(h.x, LX, .2), y)
    cy = h.py if cy is None else lerp(cy, h.py, .12)
    if f % 3 == 2:
        h.last = h.paint(3 / 60); m = T.shot(h, g if h.mode == "ground" else lambda x: None, cam=(h.px - 240, rnd(cy) - 160)); big.append(m); a, b = h.px - T.at[0], h.py - T.at[1]; near.append(m.crop((a - 75, b - 85, a + 75, b + 55)))
gif(big, OUT / "爬梯子_原大.gif"); gif(near, OUT / "爬梯子_4倍.gif", k=4); print(len(big))
if len(sys.argv) > 1:
    n = near[int(sys.argv[2]):int(sys.argv[3])]; o = Image.new("RGB", (450 * 5, 420 * -(-len(n) // 5)))
    for i, m in enumerate(n): o.paste(m.resize((450, 420), 0), (i % 5 * 450, i // 5 * 420))
    o.save(sys.argv[1]); big[30].save(sys.argv[1] + "_big.png")
