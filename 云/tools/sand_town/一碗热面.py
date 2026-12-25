"""一碗热面：碗、热气、端着走的样子。不开 Godot。
python3 -B 一碗热面.py → art/sand_town/热面/ 碗.png（平时、热汤晃到左、晃到右、空碗，四格 18×12，碗底正中 (9, 11)）、动图_端着碗走.gif、动图_热气三档.gif
热气（wisp）：碗口往上一股，每一点按它离开碗的时候碗在哪来算，所以人一走它往后拖，人一停它追上来。heat 秒数 → 粗细，和 做法_一碗热面.md 一样：0～90 越来越细（75 起断断续续），90～140 一丝，再往后没有。
端碗的身子是拿推缸那套零件临时搭的，等 octo-anim 的。"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "art/sand_town/热面"; sys.path.insert(0, str(ROOT / "art/sand_town/主角/_design"))
P = {"r": "f4dcb0", "R": "d9a878", "n": "f6d58a", "N": "dba352", "m": "b8773a", "g": "7f8a4a", "a": "b06a4c", "b": "8d4a38", "c": "66302a", "d": "45201f", "s": "7a3d28", "h": "c98a66"}
BOWL = [["..................", ".....nnNnn........", "...nnNnngnNnn.....", "..RnNnnNnnNgnnNR..", ".rNnnmNnnNnnmNnnr.", ".hrRRRnRRRRRnRRrb.", ".haaaanaaabbnbbbc.", "..haaanaabbbNbbc..", "..haaaNaabbbbbcc..", "...haaaabbbbbcc...", "....daabbbbccd....", ".....ddccccdd....."],
        ["..................", "..................", "..................", "..RssssssssssssR..", ".rsddddddddddddsr.", ".hrRRRRRRRRRRRRrb.", ".haaaaaaaabbbbbbc.", "..haaaaaabbbbbbc..", "..haaaaaabbbbbcc..", "...haaaabbbbbcc...", "....daabbbbccd....", ".....ddccccdd....."]]
def pic(rows):
    im = Image.new("RGBA", (18, 12))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".": im.putpixel((x, y), tuple(int(P[c][i:i + 2], 16) for i in (0, 2, 4)) + (255,))
    return im
FULL, EMPTY = pic(BOWL[0]), pic(BOWL[1])

RISE = 26.                                                                   # 热气一秒往上走多少
DRAG = .11                                                                   # 人走开时，气有几成留在原地。多了就成了横在脸上的一道
STEAM = (255, 240, 214)
def noise(v, seed=0.):
    """平滑的起伏，-1～1"""
    return math.sin(v * 1.0 + seed) * .55 + math.sin(v * 2.3 + seed * 1.7 + 1.3) * .3 + math.sin(v * 4.1 + seed * .6 + 4.) * .15
def body(sec):
    """端了几秒 → [(从碗口哪儿起, 多高, 多粗, 断几成)]，一缕一项。先少旁边两缕，再细当中那缕"""
    if sec < 90:
        k = sec / 90; gap = max(0., (sec - 75) / 15)
        return [(x, h * (1 - .3 * k), w * (1 - .55 * k), gap) for x, h, w, end in ((-4, 27, 1.9, .55), (4, 32, 2.1, .8), (0, 42, 2.7, 9.)) if k < end]
    if sec < 140: k = (sec - 90) / 50; return [(0, 25 - 8 * k, .5, 0.)]
    return []
def wisp(im, trail, t, sec):
    """trail(秒前) → 那时候碗口正中在图上哪儿。每一缕：离开碗早的飘得高，绕着弯，中段粗、两头细"""
    x0, y0 = trail(0); al = np.zeros((im.height, im.width))
    for n, (off, tall, wide, gap) in enumerate(body(sec)):
        for h in range(int(tall)):
            u = h / tall; bx, _ = trail(h / RISE); born = t - h / RISE
            on = min((noise(born * 4.6, 3.) + .8 - .75 * gap) / .3, 1.) if gap else 1.       # 断断续续：一口有、一口没有，长短不一样，断口两头收尖
            if on <= 0: continue
            x = x0 + off * (1 - .5 * u) + (bx - x0) * DRAG + noise(born * 3.4, n * 2.1 + 1.) * (.6 + 4.6 * u)
            w = max(wide * math.sin(math.pi * min(.18 + u * .82, 1.)) ** .7 * (1 + .4 * noise(born * 5.3, n + 7.)) * on, .3); y = round(y0 - 1 - h); v = (.74 if u < .5 else .56 if u < .78 else .36)
            for q in range(round(x - w), round(x + w) + 1):
                if 0 <= q < im.width and 0 <= y < im.height: al[y, q] = max(al[y, q], v * (1 if abs(q - x) <= w * .55 or w < 1 else .55))
    lay = np.zeros((im.height, im.width, 4), np.uint8); lay[..., :3] = STEAM; lay[..., 3] = (al * 255).round(); im.alpha_composite(Image.fromarray(lay))

def carry(n):
    """身子 80×72：两手捧着碗。n = 0 站着，1、2 走着一沉一抬"""
    from push_sim import blank, parts, torso, skirt, lay, tube, bez, glove, lone, clean, up, level, M, PIV, tilt
    from tug_sim import PRESS
    dy = [0, 0, 1][n]; o = blank(); h, f, c = parts(); b = blank(); skirt(b, .12, .5, top=43, L=11); lay(b, torso()); bx, by = BX, BY + dy
    far = blank(); tube(far, bez((46, 38), (52, 44), (57, 47), (bx + 4, by - 2)), 2.7, 2.2, M.FAR_); lay(o, b); lay(o, f); lay(o, c); lay(o, h); lay(o, far)
    v = np.array(FULL); at = (bx - 9, by - 11); z = blank(); z[at[1]:at[1] + 12, at[0]:at[0] + 18] = v; lay(o, z)
    tube(o, bez((31, 38.5), (27, 47), (36, 55), (bx - 6, by + 1)), 2.9, 2.2, M.NEAR); glove(o, PRESS, bx - 7, by - 3); return o
BX, BY = 58, 48                                                              # 碗底正中在格子里哪儿

def walk():
    import stage as ST, hero_sim as HS
    from hero_sim import Hero, CO, rnd
    x0 = 215; G = ST.floors("sand_huaishu", [0, 28, 29, 1, 30, 35, 2])      # 街面，从面铺门口往东
    g = lambda x: G.get(int(x)); solid = lambda x, y: y >= G.get(math.floor(x), 1e9)
    T = ST.Stage(100, 199, ["sand_huaishu", "sand_yaopo", "sand_zhenxi", "sand_shaichang"]); h = Hero(solid, x0, G[x0] - 1); ims = []; past = []; pose = [carry(0), carry(1), carry(2)]
    def coat(im, fr):
        k = 0 if abs(h.vel) < 8 else 1 + int(h.walked / 14) % 2; out = pose[k] if h.facing > 0 else pose[k][:, ::-1]; HS_x = CO[0] + (-(80 - 1 - HS.FOOT[0]) if h.facing < 0 else -HS.FOOT[0]); y = CO[1] - HS.FOOT[1] + rnd(h.bob); m = out[..., 3] > 127
        H = min(72, im.shape[0] - y); im[y:y + H, HS_x:HS_x + 80][m[:H]] = out[:H][m[:H]]; h.kk = k
    h.coat = coat; h.kk = 0; real = ST.lit
    for f in range(330):
        h.dir = 0 if f < 40 or f >= 240 else 1; h.step(1 / 60)
        if f % 3 != 2: continue
        h.last = h.paint(3 / 60); past.append((h.px + h.facing * (BX - HS.FOOT[0]), h.py - HS.FOOT[1] + BY + [0, 0, 1][h.kk] + rnd(h.bob) - 7))
        def trail(ago):
            k = ago * 20; i = max(len(past) - 1 - int(k), 0); j = max(i - 1, 0); r = k % 1; return past[i][0] * (1 - r) + past[j][0] * r - h.px + CO[0], past[i][1] - h.py + CO[1]
        def lit(*a, **k): m = Image.fromarray(real(*a, **k)); wisp(m, trail, len(past) / 20, 8.); return np.array(m)      # 热气和她在同一层：她走到柱子后面，气也在后面
        ST.lit = lit; ims.append(T.shot(h, g).crop((150, 60, 420, 210)))
    ST.gif(ims, OUT / "动图_端着碗走.gif", k=2); return ims
def tiers():
    """热气三档，再加凉了：上排暗墙，下排亮天"""
    ims = []; secs = (3, 45, 82, 115, 150)
    for f in range(100):
        t = f / 20; W = Image.new("RGBA", (5 * 48, 136), (112, 66, 50, 255)); W.paste((236, 170, 128, 255), (0, 68, 240, 136))
        for r in (0, 1):
            for i, sec in enumerate(secs): x = 24 + i * 48; y = 64 + r * 68; W.alpha_composite(FULL, (x - 9, y - 12)); wisp(W, lambda ago: (x, y - 7), t + i * 3, sec)
        ims.append(W.convert("RGB").resize((960, 544), 0))
    pal = ims[0].quantize(200, dither=0); q = [m.quantize(palette=pal, dither=0) for m in ims]; q[0].save(OUT / "动图_热气三档.gif", save_all=True, append_images=q[1:], duration=50, loop=0); return ims
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); W = Image.new("RGBA", (36, 12)); W.paste(FULL, (0, 0)); W.paste(EMPTY, (18, 0)); W.save(OUT / "碗.png")
    b = tiers(); a = walk() if "只热气" not in sys.argv else []
    S = Image.new("RGB", (1640, 1240)); S.paste(b[10], (0, 0)); S.paste(b[52].resize((675, 382), 0), (965, 0))
    for k, i in enumerate((8, 14, 26, 40, 78, 100)):
        if a: S.paste(a[i].resize((540, 300), 0), (k % 3 * 547, 600 + k // 3 * 305))
    S.save(sys.argv[1])
