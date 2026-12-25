"""坡顶：跑起来跳过那两只罐子，落地，停下；再原地跳一下。python3 -B 跳.py"""
from stage import *; from hero_sim import *
OUT = Path(__file__).resolve().parents[1]; G = floors("sand_yaopo", [2, 16, 3]); g = lambda x: G.get(int(x)); solid = lambda x, y: y >= G.get(math.floor(x), 1e9)
h = Hero(solid, 2405, G[2405] - 1); T = Stage(2360, 60, ["sand_yaopo", "sand_huaishu", "sand_tukeng"]); big, near = [], []; X0 = h.x; st = 0; wind = 0; vy = 0.; x = y = 0.
for f in range(330):
    t = f / 60
    if h.mode == "ground" and wind <= 0:
        h.dir = 1 if 20 < f and h.x < 2606 and st < 2 else 0
        if st == 0 and h.x > 2489 or st == 1 and f > 215: wind = 6; st += 1
    if wind > 0:
        wind -= 1
        if h.vel > 1: h.x += h.vel / 60; h.height(1 / 60); h.place()
        h.crouch(1 / 60)
        if wind == 0: vy = -310.; x, y = h.x, h.y; vx = h.vel if st == 1 else 0.; vx = 150. if st == 1 else 0.; h.fly(1 / 60, x, y, vy)
    elif h.mode == "air":
        vy = min(vy + 980 / 60, 460); x += vx / 60; y += vy / 60; q = g(x) - 1
        if vy > 0 and y >= q: h.fly(1 / 60, x, q, vy); h.land(vy); h.vel = vx * .75
        else: h.fly(1 / 60, x, y, vy)
    else: h.step(1 / 60)
    if f % 3 == 2:
        h.last = h.paint(3 / 60); m = T.shot(h, g, cam=(h.px - 240, int(G[min(max(h.px, 2400), 3090)]) - 160)); big.append(m); a, b = h.px - T.at[0], int(g(h.px)) - T.at[1]; near.append(m.crop((a - 75, b - 120, a + 75, b + 20)))
gif(big, OUT / "跳_原大.gif"); gif(near, OUT / "跳_4倍.gif", k=4); print(len(big))
if len(sys.argv) > 1:
    n = near[int(sys.argv[2]):int(sys.argv[3])]; o = Image.new("RGB", (450 * 5, 420 * -(-len(n) // 5)))
    for i, m in enumerate(n): o.paste(m.resize((450, 420), 0), (i % 5 * 450, i // 5 * 420))
    o.save(sys.argv[1])
