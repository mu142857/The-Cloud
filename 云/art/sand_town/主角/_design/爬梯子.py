"""槐树下，拉坯铺屋顶到上街那把木梯：走过来，爬上去，中间停一下，翻上街面走开。python3 -B 爬梯子.py"""
from stage import *; from climb_sim import *
OUT = Path(__file__).resolve().parents[1]; low, top = floors("sand_huaishu", [15, 16]), floors("sand_huaishu", [42, 45, 8, 7, 46]); RUNGS = [182, 192, 200, 208, 217, 225, 233, 241, 249, 257, 264, 273]; LX = 886
up = [False]; g = lambda x: (top if up[0] else low).get(int(x)); solid = lambda x, y: (lambda q: q is not None and y >= q)(g(math.floor(x)))
h = Climber(solid, 838, low[838] - 1); h.rungs = RUNGS; h.lx = LX; T = Stage(600, 60, ["sand_huaishu", "sand_yaopo", "sand_shaichang"]); big, near = [], []; y = 0.; cy = None
# ---- 梯子：从主层里认出来（木头比土墙黄），按 cloud_steam/scripts/hang.gd 的木梯动：抓住的那档沉 1 格；抓上去、每爬三档，梯子头离墙一点再磕回去
K = json.loads((C / "data/hang.json").read_text())["木梯"]; Y0, Y1, XA = 183, 274, 876; sink = {r: [0., 0.] for r in RUNGS}; tilt = [0., 0.]; st = {"n": 0, "on": False}; seen = {}
def spring(s, to, fr, damp, dt): w = fr * math.tau; s[1] += (-(s[0] - to) * w * w - 2 * damp * w * s[1]) * dt; s[0] += s[1] * dt
def shake(dt):
    for r in RUNGS: spring(sink[r], K["press"] if h.mode == "climb" and h.pull.get(r, 0) > .1 else 0., K["freq"], K["damp"], dt)
    held = tuple(q.goal.imag for q in h.hands) if h.mode == "climb" else ()
    if held and not st["on"] and all(q.hold for q in h.hands): st["on"] = True; tilt[1] += K["grab"] * K["knock"] * math.tau
    if held != st.get("held"): st["held"] = held; st["n"] += 1; tilt[1] += K["step"] * K["knock"] * math.tau * (st["n"] % 3 == 0 and st["on"])
    spring(tilt, 0., K["knock"], K["knock_damp"], dt)
    if tilt[0] < 0: tilt[:] = [0., -tilt[1] * .45]
lean = lambda y: rnd(max(tilt[0], 0) * clamp((Y1 - y) / (Y1 - Y0), 0, 1.1))
def ladder(big):
    X, Y = XA - T.T.X0, Y0 - T.T.Y0; a = np.array(big.crop((X, Y, X + 22, Y + Y1 - Y0 + 1))); c = a[..., :3].astype(float); m = c[..., 1] / np.maximum(c[..., 2], 1) > 1.4; m[:, :2] = m[:, 18:] = False; b = a.copy()
    for i in range(len(a)):                                       # 梯子后头的土墙：用同一行旁边的颜色填上
        free = np.nonzero(~m[i])[0]; b[i, m[i]] = a[i, free[abs(np.nonzero(m[i])[0][:, None] - free).argmin(-1)]]
    out = b.copy(); mask = np.zeros(m.shape, bool)
    for i in range(len(a)):
        w = Y0 + i; r = next((q for q in RUNGS if -1 <= w - q <= 2), None); d = int(clamp(rnd(sink[r][0]), 0, 1)) if r else 0; src = i - d
        for j in range(22):
            inner = 5 <= j <= 13; s2 = src if inner else i; k = j + lean(w)
            if s2 >= 0 and m[s2, j] and k < 22: out[i, k] = a[s2, j]; mask[i, k] = True
    big.paste(Image.fromarray(out), (X, Y)); seen["m"] = mask
def mask_for():
    o = np.zeros((CH, CW), bool); x, y = XA - h.px + CO[0], Y0 - h.py + CO[1]; m = seen["m"]
    for i in range(len(m)):
        if 0 <= y + i < CH: o[y + i, x:x + 22] = m[i]
    return o
h.ladder = mask_for; flat = T.T.wides
def wides(im, slots, open_):
    if slots == [["main", 2]]: ladder(im); h.last = h.paint(3 / 60)
    flat(im, slots, open_)
T.T.wides = wides
side = lambda k: LX - OFF * k
for f in range(330):
    shake(1 / 60)
    if h.mode == "ground":
        if not up[0] and h.x >= LX - OFF - 1 and f > 20: y = h.y; up0 = f; h.climb(1 / 60, h.x, y)
        else: h.dir = 1 if (f > 20 and not up[0]) or (up[0] and h.x < 940) else 0; h.step(1 / 60)
    else:
        n = f - up0; v = 0 if n < 14 or 46 <= n < 100 else -72 * min(1, ((n - 14) if n < 46 else (n - 100)) / 10); y += v / 60
        if y <= top[LX] + 14:                                          # 翻上街面：身子从梯子边上挪正，触手一条条搭到地上
            up[0] = True; h.mode = "ground"; h.off = y - top[LX] + 1; h.base = top[LX] - 1; h.y = y; h.incl = 0.; h.sit_v = 40; h.over = True; h.place()
            for l in h.legs: q = top.get(int(l.nodes[-1].real), 180) - 1; l.nodes = [l.nodes[round(i * (M - 1) / (N - 1))] for i in range(N)]; l.tip = l.frm = l.nodes[-1]; l.goal = l.probe = V(h.x + l.root.real * 2.4, q); l.st = REACH; l.t = 0.; l.dur = .16 + .03 * (h.legs.index(l) % 3)
        else: h.climb(1 / 60, lerp(h.x, side(1 if y > top[LX] + 26 else .5), .2), y)
    cy = h.py if cy is None else lerp(cy, h.py, .12)
    if f % 3 == 2:
        h.last = np.zeros((CH, CW, 4), np.uint8); m = T.shot(h, g if h.mode == "ground" else lambda x: None, cam=(h.px - 240, rnd(cy) - 160)); big.append(m); a, b = h.px - T.at[0], h.py - T.at[1]; near.append(m.crop((a - 75, b - 85, a + 75, b + 55)))
gif(big, OUT / "爬梯子_原大.gif"); gif(near, OUT / "爬梯子_4倍.gif", k=4); print(len(big))
if len(sys.argv) > 1:
    n = near[int(sys.argv[2]):int(sys.argv[3])]; o = Image.new("RGB", (450 * 5, 420 * -(-len(n) // 5)))
    for i, m in enumerate(n): o.paste(m.resize((450, 420), 0), (i % 5 * 450, i // 5 * 420))
    o.save(sys.argv[1])
