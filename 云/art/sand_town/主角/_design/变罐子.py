"""坡顶：走过来，缩成一团，变成旁边那只裂了的大罐；探眼睛看一看，再变回来。python3 -B 变罐子.py"""
from hide_sim import *
OUT = Path(__file__).resolve().parents[1]; G = floors("sand_yaopo", [2, 16, 3]); g = lambda x: G.get(int(x)); solid = lambda x, y: y >= G.get(math.floor(x), 1e9)
h = Hero(solid, 2420, G[2420] - 1); T = Stage(2360, 60, ["sand_yaopo", "sand_huaishu", "sand_tukeng"]); big, near_ = [], []
jar = np.array(Image.open(C / "art/newlook/areas/sand_yaopo/props/坡顶裂了的大罐.png").convert("RGBA")); a = box(jar[..., 3] > 127); jar = jar[a[1]:a[3], a[0]:a[2]]; print("罐子", jar.shape); goal = on(jar)
def snap(raw=False): m = T.shot(h, g, raw=raw); big.append(m); x, y = h.px - T.at[0], int(g(h.px)) - T.at[1]; near_.append(m.crop((x - 65, y - 90, x + 85, y + 30)))
def lay(im, k=1.):                                                   # 变形画布 → 主角画布，一列一列跟着坡走
    o = np.zeros((CH, CW, 4), np.uint8)
    for x in range(MW):
        X = x - FX + CO[0]; d = rnd(lerp(curl.dy[X], base, k)) + curl.gy; cut = curl.dy[X] + curl.gy + CO[1] + 1      # k：直到几成。硬东西不跟着坡斜，站直了，高的那边底下埋进坡里
        for y in np.nonzero(im[:, x, 3])[0]:
            if y - FY + CO[1] + d <= cut: o[y - FY + CO[1] + d, X] = im[y, x]
    return o
for f in range(200):
    h.dir = 1 if 12 <= f and h.x < 2487 else 0; h.step(1 / 60)
    if f % 3 == 2: h.last = h.paint(3 / 60); snap()
curl = Curl(h, g); b0 = box(goal[MH - 9:, :, 3] > 127); base = max(curl.dy[x - FX + CO[0]] for x in range(b0[0], b0[2]))
for i in range(1, 14): h.last = curl.paint(min(1, i * .05 / .62)); snap()
ball = np.zeros((MH, MW, 4), np.uint8); at = T.sun(*T.at); L = lit(h.last, (h.px, h.py), at, HERO, eyes=EYE)
for x in range(MW): X = x - FX + CO[0]; c = np.roll(L[:, X], -curl.dy[X] - curl.gy, 0); ball[:, x] = c[CO[1] - FY:CO[1] - FY + MH]
steps = morph(ball, goal, h.px); br = breathe(goal)
K = [0, .25, .5, .8, 1]
for k, m in zip(K, steps):
    for _ in range(2): h.last = lay(m, k); snap(True)
eye = SHEET[21:23, 34:47]; dark = ramp(goal)[0]; b = box(goal[..., 3] > 127); ex, ey = (b[0] + b[2]) // 2 - 6, b[1] + int((b[3] - b[1]) * .42)
for i in range(70):
    t = i * .05; low = t % 1.6 > 1; m = (br if low else goal).copy(); e = 0 if not .8 < t < 2.9 else 1 if t < .95 or t > 2.75 or 1.8 < t < 1.9 else 2; look = 0 if t < 1.4 else 1 if t < 2 else -1
    if e:
        for x in [*range(4), *range(9, 13)]:
            for y in range(3):
                c = dark if y == 0 else eye[y - 1, x, :3] if lum(eye[y - 1, x, :3].astype(float)) > 115 else dark
                if e == 2 or y == 2: m[ey + y + low, ex + x + look] = (*(c if e == 2 else dark), 255)
    h.last = lay(m); snap(True)
for k, m in zip(K[::-1], steps[::-1]):
    for _ in range(2): h.last = lay(m, k); snap(True)
for i in range(9, -1, -1): h.last = curl.paint(i / 10); snap()
for f in range(60):
    h.step(1 / 60)
    if f % 3 == 2: h.last = h.paint(3 / 60); snap()
gif(big, OUT / "变罐子_原大.gif"); gif(near_, OUT / "变罐子_4倍.gif", k=4); print(len(big))
if len(sys.argv) > 1:
    n = near_[int(sys.argv[2]):int(sys.argv[3])]; o = Image.new("RGB", (450 * 5, 360 * -(-len(n) // 5)))
    for i, m in enumerate(n): o.paste(m.resize((450, 360), 0), (i % 5 * 450, i // 5 * 360))
    o.save(sys.argv[1])
