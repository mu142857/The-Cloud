"""保安的动作放回真街上看：图是 art/oscar/shops/保安.png，走多快、停多久、第几格和 guards.gd 里一样。
python3 -B oscar_shops/step3.py [走|跑|起疑|抓人|分步]，出到 docs/奥斯卡商业城/店铺/第三步/。主角的触手是游戏里现算的，这里只有大衣那张图。"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageChops
from oscar_shops import scene as SC, ui, book
P = Path(__file__).resolve().parents[2]; OUT = P.parent / "docs/奥斯卡商业城/店铺/第三步"
D = json.loads((P / "data/oscar_mall_shops.json").read_text()); B = D["cast"]["guard"]; SHEET = Image.open(P / "art/oscar/shops/保安.png").convert("RGBA"); L = json.loads((P / "data/oscar_mall_life.json").read_text())["people"]["lamps"]
W, H = B["cell"]; POSTS = [tuple(q) for q in D["rules"]["guards"]]
def side(x, y):
    a = b = 0
    for lx, ly in L:
        if ly > y or ly < y - 150: continue
        g = lx - x; n = 1 / (1 + (g / 90) ** 2); a += n * g / (abs(g) + 24); b += n
    return math.floor(min(1, max(0, .5 + a / b * 1.6)) * 4 + .5) * .25 if b else 0
def cell(act, i, face, x, y):
    s = side(x, y); s = 1 - s if face < 0 else s; r = B["acts"][act][0]; q = [SHEET.crop((i * W, (r + k * B["rows"]) * H, i * W + W, (r + k * B["rows"]) * H + H)) for k in (0, 1)]; a = q[0].getchannel("A"); im = Image.blend(q[0], q[1], s); im.putalpha(a.point(lambda v: 255 if v > 127 else 0)); return im if face > 0 else im.transpose(0)
def item(n): a = Image.open(P / f"art/oscar/bag/{n}.png").convert("RGBA"); return a.crop(a.getbbox())
BOWL = {0: (58, 48), 1: (58, 48), 2: (58, 49), 10: (62, 48), 11: (67, 47)}
def hero(c, face, held=None, at=None):
    im = SC.HERO.crop((c[0] * 80, c[1] * 76, c[0] * 80 + 80, c[1] * 76 + 76))
    if c == (6, 11): im.alpha_composite(SC.HERO.crop((0, 12 * 76, 80, 13 * 76)))
    if held: a = item(held); x, y = at or (BOWL[c[0]][0] + .5, BOWL[c[0]][1] + 4); im.alpha_composite(a, (max(0, int(x - a.width / 2)), max(0, int(y - a.height))))
    return im if face > 0 else im.transpose(0)
def shot(h, men, cam=None, t=0.0, props=(), drop=(), up=0):
    """h = (x, 脚, 格, 朝哪, 手里, 东西在哪)；men = [(动作, 第几格, x, 脚, 朝哪)]"""
    g = SC.G = SC.G or SC.Mall(); g.cast(list(POSTS) + list(drop)); g.main = g.main0.copy()
    for a, x, y in props: g.main.alpha_composite(a, (x, y))
    for act, i, x, y, f in men: g.main.alpha_composite(cell(act, i, f, x, y), (round(x) - W // 2, y + 1 - H))
    g.hero = hero(h[2], h[3], *h[4:6]); c = cam or g.cam(round(h[0]), h[1]); return g.view(c[0], c[1], (round(h[0]), h[1]), t, True), c
def crop(im, cam, x, y, w=320, h=180): a = min(max(round(x) - cam[0] - w // 2, 0), 480 - w); b = min(max(y - cam[1] - h + 40, 0), 270 - h); return im.crop((a, b, a + w, b + h))
def gif(ims, name, ms=50):
    OUT.mkdir(parents=True, exist_ok=True); q = Image.new("RGB", (ims[0].width, ims[0].height * 6)); [q.paste(ims[i * (len(ims) - 1) // 5], (0, i * ims[0].height)) for i in range(6)]; q = q.quantize(255, dither=0)
    z = [i.quantize(palette=q, dither=0).resize((i.width * 2, i.height * 2), 0) for i in ims]; z[0].save(OUT / f"{name}.gif", save_all=True, append_images=z[1:], duration=ms, loop=0, disposal=1); return len(ims)
STEP = B["step"]; DT = .05
walk = lambda left: (B["stand"] - math.ceil(left / STEP["走"])) % 12
breath = lambda t: int((t * .3 % 1) * 8)
ONE = {"疑": (4, 4, .1, .2), "喊": (2, 2, .1, .15), "丢": (2, 4, .12, .2)}
def loop(act, t): a, b, q, s = ONE[act]; return int(t / q + 1e-6) if t < a * q - 1e-6 else a + int((t - a * q) / s + 1e-6) % b
def carry(t): return (int(t / .1) % 3 if int(t / .1) % 4 < 3 else 1, 10)
def say(im, cam, x, y, row, t, wd=200): n = int(t * 34); s = row[0]; n > 0 and ui.bubble(im, round(x) - cam[0], y - cam[1] - 72, s[:n] if n < len(s) else s, wd)
def go_walk():
    O = []; y = 1380; cam = (780, y - 203); x = 852.0; f = 1; hold = 0
    for i in range(204):
        t = i * DT; end = 984 if f > 0 else 852
        if hold > 0: hold -= DT; act = ("转", 0) if hold < .12 else ("站", breath(t)); f = -f if hold <= 0 else f
        else: x += 34 * DT * f; x = min(x, end) if f > 0 else max(x, end); act = ("走", walk(abs(end - x))) if x != end else ("站", breath(t)); hold = 1.3 if x == end else 0
        im, _ = shot((400, 1750, (0, 0), 1), [(*act, x, y, f)], cam, t); O.append(crop(im, cam, 920, y))
    return O
def go_run():
    O = []; y = 1380; hx = 1010.0; x = 960.0; v = 0; ran = 0
    for i in range(72):
        t = i * DT; hx += 150 * DT; v = min(122, v + 190 * DT); x += v * DT; ran += v * DT
        im, cam = shot((hx, y, carry(t), 1, "man_jar"), [("跑", int(ran / STEP["跑"]) % 10, x, y, 1)], None, t); O.append(crop(im, cam, hx - 62, y))
    return O
def go_doubt():
    """他站着，主角抱着罐子从他眼前走过去"""
    O = []; y = 1750; gx = 640; cam = (430, y - 203); hx = 560.0; f = -1; st = "站"; T = 0
    for i in range(80):
        t = i * DT; T += DT
        if t > .6: hx -= 60 * DT if t < 2.4 else 150 * DT
        if st == "站" and t > .5: st, T = "疑", 0
        if st == "疑" and T > 1.3: st, T = "喊", 0
        if st == "喊" and T > 1.7: break
        im, _ = shot((hx, y, carry(t), -1, "man_jar"), [(st, breath(t) if st == "站" else loop(st, T), gx, y, f)], (max(330, cam[0] - 60), cam[1]), t); c = (max(330, cam[0] - 60), cam[1]); im = crop(im, c, 580, y); st == "喊" and say(im, (580 - 160, y - 140), gx, y, book.GUARD["see"], T); O.append(im)
    return O
def go_catch():
    O = []; y = 1380; hx = 1120.0; x = 1010.0; v = 122.0; ran = 0; T = None; hand = None
    for i in range(70):
        t = i * DT
        if T is None:
            v = 122; x += v * DT; ran += v * DT; men = ("跑", int(ran / STEP["跑"]) % 10, x, y, 1)
            if hx - x < 40: T = 0
        else: T += DT; men = ("抓", min(4, int(T / .1)), x, y, 1)
        got = T is not None and T > .35; cam = (900, y - 203); im, _ = shot((hx, y, carry(t), -1 if T is not None else 1, None if got else "man_jar"), [men], cam, t)
        if got: a = item("man_jar"); to = (x + 17, y - 23); hand = hand or (hx - 18, y - 24); k = 1 - math.exp(-DT * 9); hand = (hand[0] + (to[0] - hand[0]) * k, hand[1] + (to[1] - hand[1]) * k); im = im.convert("RGBA"); im.alpha_composite(a, (round(hand[0] - a.width / 2) - cam[0], round(hand[1] - a.height) - cam[1])); im = im.convert("RGB")
        im = crop(im, cam, 1100, y); T is not None and say(im, (1100 - 160, y - 140), x, y, book.GUARD["caught"], T); O.append(im)
    return O
def steps():
    """从被看见到甩掉，八格"""
    y = 1380; w = "gold_watch"; keeper = SC.PE.sprite("长颈", 0, -1, "l", .5).crop((0, 0, 96, 100)); K = [(keeper, 1808 - 48, y - 98)]; O = []; R = lambda n: int(n * 10) % 10
    A = [((1770, (0, 10), w, None), ("站", 2, 1692, -1), None, 1730, "俱乐部得手。表还抱在手上"),
         ((1618, (1, 10), w, None), ("疑", 5, 1692, -1), None, 1656, "从他眼前过。他停下来，手搭起来看"),
         ((1560, (1, 10), w, None), ("喊", 3, 1692, -1), "see", 1630, "看清了，喊"),
         ((1476, (2, 10), w, None), ("跑", 5, 1590, -1), None, 1536, "追上来。块头大，比你慢一点"),
         ((1404, (6, 11), w, (60, 61)), ("抓", 0, 1486, -1), None, 1446, "站进人堆，别动。表顺手放进大衣"),
         ((1404, (0, 0), None, None), ("丢", 3, 1450, 1), "lost", 1440, "三秒，他认不出来了"),
         ((1404, (0, 0), None, None), ("走", 5, 1530, 1), None, 1470, "自己走回岗位"),
         ((1628, (0, 0), None, None), ("站", 2, 1692, -1), None, 1656, "东西在大衣里，再从他眼前过，他不理")]
    for (hx, c, held, at), (a, i, gx, f), row, mid, words in A:
        cam = (mid - 240, y - 203); im, _ = shot((hx, y, c, -1, held, at), [(a, i, gx, y, f)], cam, 3.0, K if mid > 1600 else (), [(1808, y)]); im = crop(im, cam, mid, y)
        if row: say(im, (mid - 160, y - 140), gx, y, book.GUARD[row], 9, 176)
        O.append((im.resize((640, 360), 0), words))
    G, T = 20, 52; o = Image.new("RGB", (4 * 640 + 5 * G, 2 * (360 + T) + G * 2), "#0f1522")
    for i, (a, q) in enumerate(O):
        x, v = G + i % 4 * (640 + G), G + i // 4 * (360 + T); o.paste(a, (x, v)); t = Image.new("RGBA", (320, 24)); ui.text(t, 2, 17, f"{i + 1}", "#e2b069"); ui.text(t, 22, 17, q, "#ffe6b8"); t = t.resize((640, 48), 0); o.paste(t, (x, v + 360), t)
    OUT.mkdir(parents=True, exist_ok=True); o.save(OUT / "从被看见到甩掉.png")
CLIPS = {"走": ("保安_走", go_walk), "跑": ("保安_跑", go_run), "起疑": ("保安_起疑", go_doubt), "抓人": ("保安_抓人", go_catch)}
if __name__ == "__main__":
    for n in sys.argv[1:] or [*CLIPS, "分步"]:
        n == "分步" and steps()
        if n in CLIPS: ims = CLIPS[n][1](); print(n, gif(ims, CLIPS[n][0]))
