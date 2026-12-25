"""一碗热面：碗、热气、端着走的样子。不开 Godot。
python3 -B 一碗热面.py 预览.png [只热气] → art/sand_town/热面/ 碗.png（满、空两格，每格 22×18，碗底正中 (9, 17)）、动图_端着碗走.gif、动图_热气三档.gif
热气（wisp）：碗口往上一口一口的气，每一口按它离开碗的时候碗在哪来算：人一走它从碗口就往后弯，弯到肩膀后头散开；人一停又直着上去。整层画在她后面，脸和帽子盖得住它。
端了几秒 → 粗细，和 做法_一碗热面.md 一样：0～90 越来越细（75 起断断续续），90～140 一丝，再往后没有。
端碗的身子是拿推缸那套零件临时搭的，等 octo-anim 的。"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "art/sand_town/热面"; sys.path.insert(0, str(ROOT / "art/sand_town/主角/_design"))
P = {"r": "f4dcb0", "R": "d9a878", "a": "b06a4c", "b": "8d4a38", "c": "66302a", "d": "45201f", "s": "7a3d28", "h": "c98a66"}
CW, CH, AX, AY = 22, 18, 9, 17                                               # 碗一格多大，碗底正中在哪
CUP = ["..RrrrrrrrrrrrR..", ".rsddddddddddddsr.", ".hrRRRRRRRRRRRRrb.", ".haaaaaaaabbbbbbc.", "..haaaaaabbbbbbc..", "..haaaaaabbbbbcc..", "...haaaabbbbbcc...", "....daabbbbccd....", ".....ddccccdd....."]
hexa = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def cup():
    im = Image.new("RGBA", (CW, CH))
    for y, r in enumerate(CUP):
        for x, c in enumerate(r):
            if c != ".": im.putpixel((x, y + CH - len(CUP)), hexa(P[c]))
    return im
P |= {"n": "fff0c0", "N": "edc06c", "m": "a3642f", "1": "a86044", "2": "6e362a"}
NOODLE = ["..................1...", "................11..2.", "..............11..22..", "......nnnnnn11..22....", "....nnNNNNNNNN22......", "...nNNmmmmmmmNNN......", "..nNmmnnnnnmmmmNN.....", "..nNmnNNNNNNnnnmNN....",
          ".nNmnNmmmmmnNNNNmN....", ".nNmnNmnnnnmmmmNNN....", ".rnNnNmNNNNNNnNmsr....", "....nNR...............", "....nN................", "....nNc...............", ".....nNd..............", ".....NN..............."]
def full():
    """三大圈面套着堆起来，每一根两格粗：上头一条亮、底下一条暗，隔一道影子。碗沿外头挂一根，插一双筷子"""
    im = cup()
    for y, r in enumerate(NOODLE):
        for x, c in enumerate(r):
            if c != ".": im.putpixel((x, y), hexa(P[c]))
    return im
FULL, EMPTY = full(), cup()

RISE = 26.                                                                   # 热气一秒往上走多少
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
    """trail(秒前) → 那时候碗口正中在图上哪儿。每一口气看它离开碗那一刻她走没走：站着的往上绕成一缕一缕，走着的是一小截一小截，留在后头慢慢升、越来越大、淡掉"""
    x0, y0 = trail(0); al = np.zeros((im.height, im.width)); yy, xx = np.mgrid[0:im.height, 0:im.width]
    pace = lambda ago: min(abs(trail(ago)[0] - trail(ago + .12)[0]) / 13, 1.)
    def left(ago): gone = x0 - trail(ago)[0]; return BACK * (1 - math.exp(-abs(gone) * .5 / BACK)) * (1 if gone > 0 else -1)
    def dot(x, y, r, v):
        d = np.hypot(xx - round(x), yy - round(y)); np.maximum(al, np.where(d <= max(r * .6, .4), v, np.where(d <= r, v * .55, 0)), out=al)
    for n, (off, tall, wide, gap) in enumerate(body(sec)):
        for i in range(int(tall * 2)):
            u = i / int(tall * 2); ago = u * tall / RISE; born = t - ago
            on = min((noise(born * 4.6 + n * 1.9, 3.) + .8 - .75 * gap) / .3, 1.) if gap and u > .1 else 1.       # 一口有、一口没有，长短不一样，断口两头收尖
            on = min(on, 1 - 1.4 * pace(ago), 1 - abs(left(ago)) / 14)
            if on <= 0: continue
            x = x0 + off * (1 - .5 * u) - left(ago) + noise(born * 3.4, n * 2.1 + 1.) * (.6 + 4.6 * u)
            dot(x, y0 - 1 - tall * u, max(wide * math.sin(math.pi * min(.18 + u * .82, 1.)) ** .7 * (1 + .4 * noise(born * 5.3, n + 7.)) * on, .3), .74 if u < .5 else .56 if u < .78 else .36)
    much = sum(w for _, _, w, _ in body(sec)) / 6.7; life = 1.1 + .5 * much
    for k in range(int((t - life) / PUFF) - 1, int(t / PUFF) + 1) if much > 0 else ():
        r_ = lambda n: noise(k * 7.7 + n * 3.1, n)
        mid = t - (k + .25 * r_(1)) * PUFF; long = .1 + .025 * r_(5)                       # 一截：从碗口出来那一小会儿的气，中间粗两头尖
        if pace(max(mid, 0)) < .4 or r_(2) < body(sec)[0][3] - .7: continue
        for i in range(-8, 9):
            ago = mid + long * i / 8; u = ago / life
            if not 0 <= u < 1: continue
            fat = 1 - (i / 9) ** 2; y = y0 - 1 - 30 * u ** 1.25 - (3 * r_(3) + 2.2 * math.sin(i * .45 + r_(6) * 3)) * min(u * 2, 1)
            dot(x0 - left(ago), y, max((1.3 + 2.2 * math.sin(math.pi * min(.15 + u * .75, 1)) + .5 * r_(4)) * fat * (.35 + .65 * much), .4), .7 * (1 - u) ** .6)
    lay = np.zeros((im.height, im.width, 4), np.uint8); lay[..., :3] = STEAM; lay[..., 3] = (al * 255).round(); im.alpha_composite(Image.fromarray(lay))
PUFF = .3                                                                    # 走着的时候隔多久冒一口
BACK = 100.                                                                   # 走起来最多往后拖多远

def carry(n):
    """身子 80×72：两手捧着碗。n = 0 站着，1、2 走着一沉一抬"""
    from push_sim import blank, parts, torso, skirt, lay, tube, bez, glove, lone, clean, up, level, M, PIV, tilt
    from tug_sim import PRESS
    dy = [0, 0, 1][n]; o = blank(); h, f, c = parts(); b = blank(); skirt(b, .12, .5, top=43, L=11); lay(b, torso()); bx, by = BX, BY + dy
    far = blank(); tube(far, bez((46, 38), (52, 44), (57, 47), (bx + 4, by - 2)), 2.7, 2.2, M.FAR_); lay(o, b); lay(o, f); lay(o, c); lay(o, h); lay(o, far)
    v = np.array(FULL); at = (bx - AX, by - AY); z = blank(); z[at[1]:at[1] + CH, at[0]:at[0] + CW] = v[:, :80 - at[0]]; lay(o, z)
    tube(o, bez((31, 38.5), (27, 47), (36, 55), (bx - 6, by + 1)), 2.9, 2.2, M.NEAR); glove(o, PRESS, bx - 7, by - 3); return o
BX, BY = 58, 48                                                              # 碗底正中在格子里哪儿

def walk():
    import stage as ST, hero_sim as HS
    from hero_sim import Hero, CO, rnd
    x0 = 245; G = ST.floors("sand_huaishu", [0, 28, 29, 1, 30, 35, 2])      # 街面，从面铺门口往东
    g = lambda x: G.get(int(x)); solid = lambda x, y: y >= G.get(math.floor(x), 1e9)
    T = ST.Stage(100, 199, ["sand_huaishu", "sand_yaopo", "sand_zhenxi", "sand_shaichang"]); h = Hero(solid, x0, G[x0] - 1); ims = []; past = []; pose = [carry(0), carry(1), carry(2)]
    def coat(im, fr):
        k = 0 if abs(h.vel) < 8 else 1 + int(h.walked / 14) % 2; out = pose[k] if h.facing > 0 else pose[k][:, ::-1]; HS_x = CO[0] + (-(80 - 1 - HS.FOOT[0]) if h.facing < 0 else -HS.FOOT[0]); y = CO[1] - HS.FOOT[1] + rnd(h.bob); m = out[..., 3] > 127
        H = min(72, im.shape[0] - y); im[y:y + H, HS_x:HS_x + 80][m[:H]] = out[:H][m[:H]]; h.kk = k
    h.coat = coat; h.kk = 0; real = ST.lit
    for f in range(330):
        h.dir = 0 if f < 40 or f >= 240 else 1; h.step(1 / 60)
        if f % 3 != 2: continue
        h.last = h.paint(3 / 60); past.append((h.px + h.facing * (BX - HS.FOOT[0]), h.py - HS.FOOT[1] + BY + [0, 0, 1][h.kk] + rnd(h.bob) - 9))
        def trail(ago):
            k = ago * 20; i = max(len(past) - 1 - int(k), 0); j = max(i - 1, 0); r = k % 1; return past[i][0] * (1 - r) + past[j][0] * r - h.px + CO[0], past[i][1] - h.py + CO[1]
        def lit(*a, **k): her = Image.fromarray(real(*a, **k)); m = Image.new("RGBA", her.size); wisp(m, trail, len(past) / 20, 8.); m.alpha_composite(her); return np.array(m)      # 热气垫在她底下：脸、帽子盖住它。她走到柱子后面，气也在后面
        ST.lit = lit; ims.append(T.shot(h, g).crop((150, 60, 420, 210)))
    ST.gif(ims, OUT / "动图_端着碗走.gif", k=2); return ims
def tiers():
    """热气三档，再加凉了：上排暗墙，下排亮天"""
    ims = []; secs = (3, 45, 82, 115, 150)
    for f in range(100):
        t = f / 20; W = Image.new("RGBA", (5 * 48, 136), (112, 66, 50, 255)); W.paste((236, 170, 128, 255), (0, 68, 240, 136))
        for r in (0, 1):
            for i, sec in enumerate(secs): x = 24 + i * 48; y = 64 + r * 68; wisp(W, lambda ago: (x, y - 9), t + i * 3, sec); W.alpha_composite(FULL, (x - AX, y - CH))
        ims.append(W.convert("RGB").resize((960, 544), 0))
    pal = ims[0].quantize(200, dither=0); q = [m.quantize(palette=pal, dither=0) for m in ims]; q[0].save(OUT / "动图_热气三档.gif", save_all=True, append_images=q[1:], duration=50, loop=0); return ims
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); W = Image.new("RGBA", (CW * 2, CH)); W.paste(FULL, (0, 0)); W.paste(EMPTY, (CW, 0)); W.save(OUT / "碗.png")
    b = tiers(); a = walk() if "只热气" not in sys.argv else []
    S = Image.new("RGB", (1640, 1240)); S.paste(b[10], (0, 0)); S.paste(b[52].resize((675, 382), 0), (965, 0))
    for k, i in enumerate((8, 14, 26, 40, 78, 100)):
        if a: S.paste(a[i].resize((540, 300), 0), (k % 3 * 547, 600 + k // 3 * 305))
    S.save(sys.argv[1])
