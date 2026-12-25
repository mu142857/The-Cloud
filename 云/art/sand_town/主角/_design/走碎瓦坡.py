"""走碎瓦坡：从坡顶走下去、停一下、再走回来。出 原大 + 4 倍（跟着人裁）两条动图。python3 -B 走碎瓦坡.py"""
from stage import *; from hero_sim import *
OUT = Path(__file__).resolve().parents[1]; G = floors("sand_yaopo", [14, 3]); g = lambda x: G.get(int(x)); solid = lambda x, y: y >= G.get(math.floor(x), 1e9)
h = Hero(solid, 2592, G[2592] - 1); T = Stage(2560, 60, ["sand_yaopo", "sand_huaishu", "sand_tukeng"]); T.front = pots(); big, near, bad = [], [], []; wide = []; held, slip = {}, 0.
for f in range(560):
    h.dir = 0 if f < 30 or 200 <= f < 320 or f >= 500 else 1 if f < 200 else -1; h.step(1 / 60)
    for i, l in enumerate(h.legs):
        if l.st == 0: slip = max(slip, abs(l.tip - held.setdefault(i, l.tip)))      # 扒住以后滑了多少
        else: held.pop(i, None)
    if f % 3 == 2:
        h.last = h.paint(3 / 60); c = check(h, g); wide.append((f // 3, max(q[0] for q in legs(h)), min((q[2] for q in legs(h) if q[1] > 22), default=1))); bad.append((*c, f)); m = T.shot(h, g); big.append(m); x, y = h.px - T.at[0], h.py - T.at[1]; near.append(m.crop((x - 75, y - 80, x + 75, y + 40)))
print("帧", len(big), "扒住的尖儿离坡面最远", max(b[0] for b in bad), "插进坡里最多", max(b[1] for b in bad), "格，扒着的最少", min(b[2] for b in bad), [b for b in bad if b[1] > 6][:8])
print("扒住以后最多滑", round(slip, 2), "格；离身子正中最远", round(max(w[1] for w in wide), 1), "格；最直的一条弯了直线长的", round(min(w[2] for w in wide), 3), "太阳", T.open); print("太直的帧", [w[0] for w in wide if w[2] < .08])
gif(big, OUT / "走碎瓦坡_原大.gif"); gif(near, OUT / "走碎瓦坡_4倍.gif", k=4)
if len(sys.argv) > 1:
    n = near[int(sys.argv[2]):int(sys.argv[3])]; o = Image.new("RGB", (450 * 5, 360 * -(-len(n) // 5)))
    for i, m in enumerate(n): o.paste(m.resize((450, 360), 0), (i % 5 * 450, i // 5 * 360))
    o.save(sys.argv[1]); big[45].save(sys.argv[1] + "_big.png"); big[150].save(sys.argv[1] + "_up.png")
    g2 = Image.new("RGB", (240 * 4, 135 * 2)); 
    for i, k in enumerate((12, 30, 40, 52, 80, 118, 135, 160)): g2.paste(big[k].convert("L").resize((240, 135), Image.BOX).convert("RGB"), (i % 4 * 240, i // 4 * 135))
    g2.resize((1920, 540), 0).save(sys.argv[1] + "_gray.png")
