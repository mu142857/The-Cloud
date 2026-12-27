"""开摊收摊：把现成的摊子图裁成小块，把每一块第几秒在哪算好，给 scripts/stall_shift.gd 照着放。
  python3 -B tools/shift_bake.py      出 art/newlook/shift/零件.png 和 data/shift.json
坐标都是陶瓦镇的（槐树下那块左上角是 0,0），和 data/maps/sand_jing.json 的 at 一样。摊子的图重画过、挪过，就再跑一遍，不画新东西。
一场戏 = {"len", "bits": [{"on": 挂在哪层, "z": 先后, "keys": [[第几拍, 第几格, x, y, 露几行（0 = 全露）], …]}], "people", "sfx"}。一拍 0.05 秒。"""
import json, math, sys
import feet_check
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import swing
ROOT = Path(__file__).resolve().parent.parent
JI = ROOT / "art/jing/新/集"; PROP = ROOT / "art/newlook/areas"
WIDE = {w["pic"].split("/")[-1][:-4]: w for w in json.loads((ROOT / "data/maps/sand_jing.json").read_text())["wide"] if "/新/集/" in w["pic"]}
BEAT = .05
pic = lambda p: Image.open(p).convert("RGBA")
def still(n):
    """没风时的样子，左上角就是 at"""
    w = WIDE[n]; t = pic(JI / (n + ".png")); return swing.pose(t, w["size"], w["hang"], None, w["at"][0]) if "hang" in w else t
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(max(u, 0), 1))

# ---------------------------------------------------------------- 图
CELLS, SEEN = [], {}
def cell(im):
    k = (im.size, im.tobytes())
    if k not in SEEN: SEEN[k] = len(CELLS); CELLS.append(im)
    return SEEN[k]
def pack():
    order = sorted(range(len(CELLS)), key=lambda i: -CELLS[i].height); W = 512; x = y = h = 0; at = {}
    for i in order:
        c = CELLS[i]
        if x + c.width + 1 > W: x, y, h = 0, y + h + 1, 0
        at[i] = [x, y, c.width, c.height]; x += c.width + 1; h = max(h, c.height)
    out = Image.new("RGBA", (W, y + h))
    for i, r in at.items(): out.paste(CELLS[i], r[:2])
    return out, [at[i] for i in range(len(CELLS))]

# ---------------------------------------------------------------- 一块东西
class Bit:
    def __init__(s, z, on="over"): s.z, s.on, s.p, s.like = z, on, {}, ""
    def put(s, t, c, x, y, rows=0): s.p[round(t / BEAT)] = (c, round(x, 1), round(y, 1), int(rows))
    def off(s, t): s.p[round(t / BEAT)] = (-1, 0, 0, 0)
    def go(s, t0, t1, f):
        """f(0～1) → (格, x, y[, 行])"""
        a, b = round(t0 / BEAT), round(t1 / BEAT)
        for k in range(a, b + 1): v = f((k - a) / max(b - a, 1)); s.p[k] = (v[0], round(v[1], 1), round(v[2], 1), int(v[3]) if len(v) > 3 else 0)
class Show:
    def __init__(s): s.bits, s.people, s.sfx, s.len = [], [], [], 0
    def bit(s, z=0, on="over", like=""): b = Bit(z, on); b.like = like; s.bits.append(b); return b
    def ding(s, t, n, pitch=1., db=-10): s.sfx.append([round(t, 2), n, round(pitch, 2), db])
    def back(s, keep=()):
        """倒着放一遍"""
        o = Show(); L = round(s.len / BEAT); o.len = s.len
        for b in s.bits:
            if b in keep: continue
            q = o.bit(b.z, b.on, b.like); now = (-1, 0, 0, 0); full = []
            for k in range(L + 1): now = b.p.get(k, now); full.append(now)
            if full[0][0] < 0: full[0] = full[1]                    # 头一拍才摆出来的，倒过来就是一直留到完
            for k in range(L + 1):
                v = full[L - k]
                if k == 0 or v != full[L - k + 1]: q.p[k] = v
        return o
    def out(s):
        bits = []
        for b in s.bits:
            keys, now = [], None
            for k in sorted(b.p):
                if b.p[k] == now and k + 1 in b.p and b.p[k + 1] == now: continue      # 停着的只记头尾
                keys.append([k, *b.p[k]]); now = b.p[k]
            while keys and keys[0][1] < 0: keys.pop(0)
            if keys: bits.append({"on": b.on, "z": b.z, "keys": keys} | ({"like": b.like} if b.like else {}))
        return {"len": round(s.len, 2), "bits": bits, "people": s.people, "sfx": sorted(s.sfx)}

def arc(a, b, up):
    """从 a 扔到 b，拱起 up"""
    return lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 4 * up * u * (1 - u))

# ================================================================ 罐子摊
G0 = WIDE["摊_卖罐子的_货"]["at"]; GOODS = still("摊_卖罐子的_货")
lit = lambda c: c[3] > 0 and (c[0] >= 84 or c[1] >= 40)
def cut(x0, y0, x1, y1, taken=()):
    """框里不是黑底的都算它的"""
    o = Image.new("RGBA", (x1 - x0, y1 - y0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = GOODS.getpixel((x, y))
            if lit(c) and not any(a <= x < c_ and b <= y < d for a, b, c_, d in taken): o.putpixel((x - x0, y - y0), c)
    return o
def grown(src, w, h, dark=1.):
    """拿整只的罐子撑成 w×h，给被挡住一半的那几只补全"""
    t = src.resize((w, h), 0); return Image.merge("RGBA", [q.point(lambda v: int(v * dark)) if i < 3 else q for i, q in enumerate(t.split())])
UP = [(2, 30, 12, 43), (13, 26, 22, 43), (21, 27, 32, 43), (32, 28, 40, 43), (41, 24, 52, 44), (53, 27, 60, 44), (62, 33, 70, 44), (70, 30, 81, 44)]
UPS = [cut(*b, taken=[(20, 34, 22, 43)] if i == 1 else []) for i, b in enumerate(UP)]
FRONT = {"摞一": (9, 56, 17, 77), "带箍": (16, 54, 31, 77), "橄榄": (33, 62, 46, 77), "摞二": (45, 65, 57, 77), "大的": (55, 50, 75, 77), "灰的": (74, 64, 85, 77)}
OVER_ = {"摞一": [], "带箍": [(9, 56, 16, 77), (16, 56, 20, 62)], "橄榄": [], "摞二": [(55, 50, 59, 71)], "大的": [(45, 71, 57, 77), (55, 73, 57, 77)], "灰的": [(55, 50, 75, 64)]}
FR = {k: cut(*b, taken=OVER_[k]) for k, b in FRONT.items()}
for _y in range(27):                                                       # 大的那只：肩膀外头是邻居的边，不要
    a, b = {**dict.fromkeys(range(5), (5, 16)), 5: (4, 17), 6: (2, 17), 7: (2, 18), 8: (1, 18)}.get(_y, (0, 20) if _y < 24 else (4, 15))
    for x in range(20):
        if not a <= x < b: FR["大的"].putpixel((x, _y), (0, 0, 0, 0))
FR["摞一"] = Image.new("RGBA", (11, 21)); _p = cut(9, 56, 20, 77)
for _y in range(21):                                                        # 一摞碗给罐子挡住的右头补齐
    _r = [_p.getpixel((x, _y)) for x in range(8)]
    for x in range(11): FR["摞一"].putpixel((x, _y), _p.getpixel((x, _y)) if x < 8 else _r[7] if _r[7][3] and x < 10 else (0, 0, 0, 0))
BACK = [((1, 51), grown(UPS[7], 12, 14, .82)), ((25, 48), grown(UPS[7], 12, 17, .88)), ((36, 53), grown(UPS[5], 8, 12, 1.15)), ((42, 53), grown(UPS[3], 7, 12)), ((49, 49), grown(UPS[7], 11, 16, .8)), ((73, 52), grown(UPS[6], 9, 13))]
UNDER = [(30, 91, 42, 100), (47, 91, 59, 99), (62, 93, 75, 99)]
UND = [cut(*b) for b in UNDER]
def bare(board=True, top=True):
    """货都拿走以后：黑里子、下头一块矮隔板、桌面和桌围。上面那块隔板另画"""
    o = GOODS.copy()
    for y in range(24, 102):
        for x in range(90):
            c = o.getpixel((x, y))
            if not c[3] or 77 <= y < 91 and x > 7 or y >= 91 and any(k <= x < l for k, l in ((12, 28), (56, 72))) and y < 95 and c[1] > 55 and not (30 <= x < 42): continue
            if y >= 91: o.putpixel((x, y), (34, 15, 16, 255) if lit(c) or x >= 28 else c); continue
            up = GOODS.getpixel((x, 22)) if x < 82 else (24, 8, 7, 255); k = max(0., 1 - (y - 23) / 34)                       # 里子：上头透进来一点光，越往下越黑，中间比两边亮一线
            k *= .8 if (x // 9) % 3 == 1 else 1.; o.putpixel((x, y), tuple(round(d + (max(u, d) - d) * (round(k * 5) / 5)) for u, d in zip(up[:3], (24, 8, 7))) + (255,))
    return o
SHELF = bare(); PLANK = GOODS.crop((0, 44, 82, 46)); JAR0 = [6878, 272]; MOUTH = (6891, 273)
HAND = (6940, 288); CLOTH = [min(WIDE[k]["at"][i] for k in ("摊_卖罐子的_布", "摊_卖罐子的_布_动")) for i in (0, 1)]
def tilt(d):
    o = Image.new("RGBA", (82, 2 + 6))
    for x in range(82): o.paste(PLANK.crop((x, 0, x + 1, 2)), (x, round(d * (1 - x / 81))))
    return cell(o)
def awning():
    o = Image.new("RGBA", (117, 42))
    for k in ("摊_卖罐子的_布", "摊_卖罐子的_布_动"):
        t = still(k); a = WIDE[k]["at"]; o.alpha_composite(t.crop((0, 0, min(t.width, 117 - a[0] + CLOTH[0]), min(t.height, 42 - a[1] + CLOTH[1]))), (a[0] - CLOTH[0], a[1] - CLOTH[1]))
    return o
AWN = awning(); TIED = pic(JI / "收摊_条纹棚.png"); T0 = WIDE["收摊_条纹棚"]["at"]
def gather(k):
    """布顺着横杆往左拢到原来的 k 成宽，拢得越紧褶越深"""
    x0, x1 = AWN.getbbox()[0], AWN.getbbox()[2]; w = max(round((x1 - x0) * k), 1); o = Image.new("RGBA", (117, 42))
    for x in range(w):
        s = x0 + int((x + .5) / k); c = AWN.crop((min(s, x1 - 1), 0, min(s, x1 - 1) + 1, 42)); d = 1 - .3 * (1 - k) * (.5 + .5 * math.cos(x * 2 * math.pi / 5))
        o.paste(Image.merge("RGBA", [q.point(lambda v: int(v * d)) if i < 3 else q for i, q in enumerate(c.split())]), (x0 + round((6892 - CLOTH[0] - x0) * (1 - k) / .8) + x, 0))
    return cell(o)
BUNCH = TIED.crop((0, 0, 30, 99)); LEAN = TIED.copy(); LEAN.paste((0, 0, 0, 0), (0, 0, 40, 99))
def lean(half):
    """靠着的那捆板子，先到一块、再到一块"""
    o = LEAN.copy()
    if half:
        for y in range(o.height):
            r = [x for x in range(o.width) if o.getpixel((x, y))[3]]
            for x in r[:len(r) // 2]: o.putpixel((x, y), (0, 0, 0, 0))
    return cell(o)
def turning(u, long):
    """一块板子从平放着转到靠起来。脚在右下角"""
    a = math.radians(180 - 104 * u); n = long + (56 - long) * u; o = Image.new("RGBA", (96, 64)); col = [(94, 54, 44, 255), (74, 42, 36, 255), (56, 30, 27, 255)]
    steps = int(n * 1.5)
    for i in range(steps + 1):
        x, y = 88 + math.cos(a) * n * i / steps, 60 - math.sin(a) * n * i / steps
        for j in range(3):
            X, Y = (round(x), round(y) - 2 + j) if u < .5 else (round(x) - 1 + j, round(y))
            if 0 <= X < 96 and 0 <= Y < 64: o.putpixel((X, Y), col[j])
    return cell(o)

def jars(open_=False):
    """傍晚：隔板一歪，上头的一只只滚进大缸；桌上的他一样样往背后扔；最大的那只卡在缸口，拍两下才进去；拆板子，拢布"""
    s = Show(); T = .05; g = lambda x, y: (G0[0] + x, G0[1] + y)
    shelf, plank = s.bit(0), s.bit(1); c0 = cell(SHELF); shelf.put(T, c0, *G0)
    small = s.bit(9); hangs = still("摊_卖罐子的_货_动"); ha = WIDE["摊_卖罐子的_货_动"]["at"]
    aw = s.bit(12); aw.put(T, gather(1), *CLOTH)
    if open_: s.bits.remove(small)
    else: small.put(T, cell(hangs), *ha)
    into = lambda b, c, h, t, x, y, vy=0.: b.go(t, t + .3, lambda u: (c, x, y + (MOUTH[1] - y) * u * u, max(MOUTH[1] - round(y + (MOUTH[1] - y) * u * u), 0) if y + (MOUTH[1] - y) * u * u + h > MOUTH[1] else 0))
    # --- 上头一排
    t = T + .3
    ups = list(zip(UP, UPS))
    if not open_:
        for i in range(5): plank.put(T + .3 + i * .05, tilt([0, 2, 5, 7, 6][i]), *g(0, 44))
        s.ding(T + .4, "wood_knock", 1.2); plank.put(T, tilt(0), *g(0, 44)); t = T + .5
        for k, (b, im) in enumerate(ups):
            c = cell(im); w, h = im.size; q = s.bit(3 + k / 10); q.put(T, c, *g(b[0], b[1])); foot = 44 - b[3]
            for i in range(5): q.put(T + .3 + i * .05, c, *g(b[0], b[1] + [0, 2, 5, 7, 6][i] * (1 - (b[0] + w / 2) / 81)))
            go = t + k * .1; far = b[0] + w / 2; sec = .35 + far / 82 * 1.15
            q.go(go, go + sec, lambda u: (c, *g(b[0] - far * u * u, b[1] + 6 * (1 - max(far - far * u * u, 0) / 81))))
            x, y = g(-w / 2, b[1] + 6); e = go + sec
            into(q, c, h, e, x, y); q.off(e + .35); s.ding(e + .25, "cup_clink", .8 + .07 * k, -13); last = e + .35
        plank.go(last, last + .3, lambda u: (tilt(6 * (1 - ease(u))), *g(0, 44)))
        t = last + .1
    else:
        plank.put(T, tilt(0), *g(0, 44)); t = T
    # --- 挂着的三只：绳子一松，直着掉进去
    if not open_:
        small.go(t, t + .3, lambda u: (cell(hangs), ha[0] + 6 * u, ha[1] + 40 * u * u, max(MOUTH[1] - round(ha[1] + 40 * u * u), 1))); small.off(t + .35); s.ding(t + .3, "tools_clink", 1.1, -13)
        t += .4
    # --- 桌上的：近的先扔，后头的往左顺
    names = ["摞一", "带箍", "橄榄", "摞二", "灰的", "大的"]
    row = [(FRONT[n][0], FRONT[n][1], FR[n], 6) for n in names] + [(a[0], a[1], im, 4) for a, im in BACK] + [(b[0], b[1], im, 5) for b, im in zip(UNDER, UND)]
    big = row.pop(5); order = sorted(range(len(row)), key=lambda i: (row[i][3] != 6, abs(row[i][0] - 34))); step = .42; throws = []
    bits = {}
    for i in range(len(row)): bits[i] = s.bit(row[i][3] + i / 100); bits[i].put(T, cell(row[i][2]), *g(row[i][0], row[i][1]))
    q = s.bit(7); cb = cell(big[2]); q.put(T, cb, *g(*big[:2])); hold = {i: float(row[i][0]) for i in range(len(row))}
    for n, i in enumerate(order):
        x, y, im, z = row[i]; c = cell(im); w, h = im.size; b = bits[i]; near = 48 - w / 2
        b.go(t, t + .15, lambda u: (c, *g(hold[i] + (near - hold[i]) * ease(u), y - 3 * u)))      # 顺到他手边
        a = g(near, y - 3); throws.append(t + .1); f = arc(a, (MOUTH[0] - w / 2, MOUTH[1] - h / 2), max(a[1] - 232, 20))
        def fly(u, f=f, c=c, h=h):
            X, Y = f(u); return (c, X, Y, max(MOUTH[1] - round(Y), 1) if u > .6 and Y + h > MOUTH[1] else 0)
        b.go(t + .15, t + .6, fly); b.go(t + .6, t + .7, lambda u: (c, MOUTH[0] - w / 2, MOUTH[1] - h / 2 + h / 2 * u, max(round(h / 2 * (1 - u)), 1))); b.off(t + .75)
        s.ding(t + .65, "cup_clink" if n % 3 else "lid_clink", .85 + .05 * (n % 5), -14); t += step; step = max(step - .02, .22)
    t += .45
    # --- 最大的那只
    s.busy = [round(t - .8, 2), 0.]; w, h = big[2].size; f = arc(g(*big[:2]), (MOUTH[0] - w / 2, MOUTH[1] + 1 - h), 26); throws.append(t - .05)
    q.go(t, t + .6, lambda u: (cb, *f(u))); y = MOUTH[1] + 1 - h; X = MOUTH[0] - w / 2; s.ding(t + .6, "jar_thump", 1.1, -10)
    for i, d in enumerate([2, 0, 1, 0]): q.put(t + .65 + i * .05, cb, X, y + d, h - d)
    q.put(t + 1.5, cb, X, y, h); t += 1.5; down = 0
    for n, d in enumerate((7, 7, h)):
        throws.append(t); a = down; down = min(down + d, h)
        q.go(t + .1, t + (.2 if n < 2 else .35), lambda u: (cb if u < 1 or down < h else -1, X, y + a + (down - a) * u * (2 - u), max(h - round(a + (down - a) * u * (2 - u)), 1)))
        s.ding(t + .15, "pat" if n < 2 else "jar_thump", 1. - .1 * n, -8); t += .5
    s.throws = throws; t += .3; s.busy[1] = round(t, 2)      # 这几秒缸口卡着，顶罐子的先别往里倒
    # --- 拆：桌围滑下去，两块板靠到右边，黑里子卷上去
    s.strike = t; apron = GOODS.crop((7, 77, 90, 95)); a_ = s.bit(2); foot = 102
    back = SHELF.copy()
    for yy in range(77, 102):
        for x in range(7, 90): back.putpixel((x, yy), (34, 15, 16, 255) if x < 82 and SHELF.getpixel((min(x, 84), yy))[3] else (0, 0, 0, 0))
    cbk = cell(back); shelf.put(t, cbk, *G0); ap = [cell(apron.resize((83, max(round(18 - 14 * v / 5), 3)), 0)) for v in range(6)]
    a_.go(t, t + .35, lambda u: (ap[min(int(u * 5.99), 5)], *g(7, 77 + 20 * u * u))); a_.go(t + .4, t + .7, lambda u: (ap[5], *g(7 - 22 * ease(u), 97))); a_.off(t + .75)      # 他把桌围拽到身后
    s.ding(t + .1, "basket_rub", 1., -14)
    b1, b2 = s.bit(8), s.bit(8.1); foot = (T0[0] + 62, 308); fr = [turning(v / 7, 82) for v in range(8)]
    b1.go(t, t + .55, lambda u: (fr[round(7 * ease(u))], foot[0] - 88 + 32 * (1 - ease(u)), foot[1] - 60 - 21 * (1 - ease(u)))); b1.put(t + .6, lean(True), *T0); s.ding(t + .55, "wood_knock", .9)
    plank.put(t + .7, tilt(0), *g(0, 44)); plank.off(t + .75)
    b2.go(t + .75, t + 1.3, lambda u: (fr[round(7 * ease(u))], foot[0] - 88 + 24 * (1 - ease(u)), foot[1] - 60 - 54 * (1 - ease(u)))); b2.put(t + 1.35, lean(False), *T0); b1.off(t + 1.35); s.ding(t + 1.3, "wood_knock", .8)
    t += 1.45; H = back.height; roll = {}
    def rolled(u):
        k = round(H - (H - 30) * ease(u)); r = 4 + round(3 * u); o = Image.new("RGBA", (90, k + r)); o.paste(back.crop((0, 0, 90, k)), (0, 0))
        for j in range(r): o.paste(((74, 34, 28, 255), (58, 26, 23, 255), (40, 17, 16, 255))[min(j * 3 // r, 2)], (0, k + j, 83, k + j + 1))
        return cell(o)
    shelf.go(t, t + .7, lambda u: (rolled(u), *G0)); s.ding(t + .1, "basket_rub", .8, -14); shelf.off(t + .75); t += .85      # 卷到头，藏在布棚后面
    # --- 拢布
    aw.go(t, t + .9, lambda u: (gather(1 - .8 * ease(u)), *CLOTH)); s.ding(t + .1, "lift_rope", 1.3, -16); t += .95; bu = s.bit(13); aw.off(t)
    cu = cell(BUNCH); H = BUNCH.getbbox()[3]
    bu.go(t, t + .3, lambda u: (cu, *T0, round(34 + (H - 34) * u * u))); bu.put(t + .35, cu, *T0, H - 3); bu.put(t + .4, cu, *T0, H - 1); bu.put(t + .45, cu, *T0, 0); s.ding(t + .3, "pat", .8, -14)
    s.len = t + .7; return s
def reach(ts, face, L):
    """卖罐子的：每扔一下胳膊往前一够，中间歪着头打盹似的歇着"""
    out = []
    for i, t in enumerate(ts): out.append([round(t - .1, 2), "startle", face, [11, 12, 14, 12]])
    return out

# ================================================================ 布摊
def cloth():
    """傍晚：大布从底下一截一截卷上去，卷好的那卷落到布堆上，换一块小的挂上过夜。早上倒过来"""
    s = Show(); T = .05; im = still("摊_卖布的_动"); at = WIDE["摊_卖布的_动"]["at"]; x0, _, x1, H = im.getbbox(); W = x1 - x0
    mid = [im.getpixel((x, H // 3)) for x in range(im.width)]; mul = lambda c, d: tuple(min(int(v * d), 255) for v in c[:3]) + (255,)
    def tube(o, y, r, a=0, b=None):
        for x in range(x0 + a, x1 if b is None else b):
            if not mid[x][3]: continue
            for j in range(r): o.putpixel((x, y + j), mul(mid[x], 1.1 if j == 0 else .97 if j < r * .5 else .82 if j < r - 1 else .66))
    def up(k):
        r = 3 + round(4 * (1 - k / H)); o = Image.new("RGBA", (im.width, H + 8)); o.paste(im.crop((0, 0, im.width, k)), (0, 0)); tube(o, k, r); return cell(o)
    big = s.bit(3); big.put(T, cell(im), *at); t = T + .1; k0 = H
    for n, k1 in enumerate((48, 31, 15, 0)):                                        # 四下，每下拽完往下坠一点
        big.go(t, t + .45, lambda u: (up(round(k0 + (k1 - k0) * ease(u))), *at)); big.put(t + .5, up(k1 + (2 if k1 else 0)), *at); big.put(t + .55, up(k1 + (1 if k1 else 0)), *at); big.put(t + .6, up(k1), *at)
        s.ding(t + .1, "basket_rub", 1.1 - .06 * n, -15); k0 = k1; t += .75
    # 卷：一头先松，转过来，落到堆上
    P = pic(JI / "摊_卖布的.png"); pa = WIDE["摊_卖布的"]["at"]; coil = P.crop((74, 74, 86, 85)); fr = []
    for w in (W, 62, 38, 22, 14):
        o = Image.new("RGBA", (w, 11))
        for x in range(w):
            c = mid[x0 + min(int(x * W / w), W - 1)]
            for j in range(7 + (W - w) // 20): o.putpixel((x, j), mul(c if c[3] else mid[x0 + W // 2], 1.1 if j == 0 else .97 if j < 4 else .82 if j < 6 else .66))
        fr.append(cell(o))
    z = (pa[0] + 68, pa[1] + 69); fr.append(cell(coil)); a = (at[0] + x0, at[1])
    def fall(u):
        i = min(int(u * 6), 5); w = CELLS[fr[i]].width; cx = (a[0] + W / 2) * (1 - u) + (z[0] + 6) * u; return fr[i], cx - w / 2, a[1] + (z[1] - a[1]) * u * u
    big.go(t, t + .55, fall); land = t + .55; big.put(land + .05, fr[5], z[0], z[1] - 2); big.put(land + .1, fr[5], z[0], z[1] - 2); big.put(land + .15, fr[5], *z); s.ding(land, "pat", .9, -10); t = land + .5
    pole, sm = s.bit(1), s.bit(2); q = still("收摊_晾布架"); qa = WIDE["收摊_晾布架"]["at"]; m = still("收摊_晾布架_动"); ma = WIDE["收摊_晾布架_动"]["at"]; pole.put(t, cell(q), *qa); h = m.getbbox()[3]; cm = cell(m)
    sm.go(t, t + .35, lambda u: (cm, *ma, max(round(h * u * u), 2)))
    for i, d in enumerate((4, 5, 3, 1)): sm.put(t + .4 + i * .05, cm, *ma, h - d)
    sm.put(t + .6, cm, *ma); s.ding(t + .3, "pat", 1.2, -14); s.len = t + 1.2
    o = s.back(); o.sfx = [[round(max(s.len - v - .2, 0), 2), n, p, d] for v, n, p, d in s.sfx]
    return s, o

# ================================================================ 灯笼棚
SPARK = [(255, 236, 170, 255), (255, 176, 84, 255), (214, 98, 48, 255)]
def dot(w, h, a, b):
    o = Image.new("RGBA", (w, h), b); o.putpixel((0, 0), a); return cell(o)
STREET = [(8420, 282), (8604, 288), (8780, 294), (8795, 295), (8944, 301)]
LIT18 = json.loads((ROOT / "art/patrol/sand_crowd_18/sand_crowd_18.json").read_text())      # 点灯的
FLICK = LIT18["anims"].get("spark")                                                        # 专门弹火星的那段：tip = 弹出去那一格爪尖在哪（那一格里的像素）。还没画好就借讨价还价的
def lamps(way):
    """傍晚：戴帽子的穿山甲沿街走来，一口一粒火星，把七只灯笼一只只吹亮。way 朝哪边走"""
    s = Show(); at = WIDE["摊_灯笼_动"]["at"]; H = WIDE["摊_灯笼_动"]["hang"]["bits"]
    pos = [(at[0] + b["at"][0] + b["cell"][2] / 2, at[1] + b["at"][1] + b["cell"][3] - 5) for b in H]; order = sorted(range(7), key=lambda i: pos[i][0] * way)
    if way < 0: i, j = order.index(3), order.index(1); order[i], order[j] = 1, 3                    # 最大那只的零件边上带着一条小灯：先点小的，不然露一道亮缝
    groups = [order[0:2], order[2:4], order[4:5], order[5:7]]; home = 8769; g = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(STREET, STREET[1:]) if a[0] <= x <= b[0])
    x = pos[order[0]][0] - way * 24; steps, lit = [], []; t = 0.; first = x
    for n, q in enumerate(groups):
        to = pos[q[0]][0] - way * 21; sec = abs(to - x) / 16
        gait = [feet_check.foot("sand_crowd_18", "walk", 8, k * .1) for k in range(8)]; sec = feet_check.stride("sand_crowd_18", "walk", 8, sec)      # 并着脚起步，并着脚到站
        steps.append([round(t, 2), "walk", way, gait, {"loop": 1, "x": [round(x - home, 1), round(to - home, 1)], "sec": round(sec, 2)}]); t += sec; x = to
        for i in q:
            hand, up = ([FLICK["tip"][j] - LIT18["anchor"][j] for j in (0, 1)], FLICK["frames"].index(FLICK["out"])) if FLICK else ((16, -32), 3.5)
            steps.append([round(t, 2), "spark" if FLICK else "haggle", way, list(range(len(FLICK["frames"]) if FLICK else 9))]); b = s.bit(5, "town"); a = (x + way * hand[0], g(x) + hand[1]); e = pos[i]; t0 = math.ceil((t + up * .1) / BEAT - 1e-6) * BEAT
            f = lambda u: (a[0] + (e[0] - a[0]) * u + 1.5 * math.sin(u * 7), a[1] + (e[1] - a[1]) * (1 - (1 - u) ** 1.7))
            b.go(t0, t0 + .5, lambda u: (dot(2, 2, SPARK[0], SPARK[1]), *f(u))); b.off(t0 + .55); tail = s.bit(4, "town"); tail.go(t0 + .1, t0 + .5, lambda u: (dot(1, 1, SPARK[2], SPARK[2]), *[v + d for v, d in zip(f(max(u * .8, 0)), (0, 3))])); tail.off(t0 + .55)
            lit.append([round(t0 + .5, 2), i]); s.ding(t0 + .5, "lamp_near", 1.1 + .05 * len(lit), -20)
            for k, vx in enumerate((-9, 4, 11)):                                       # 亮的那一下掉几点火星，落不到地就灭了
                d = s.bit(5, "town"); d.go(t0 + .5, t0 + .85 + .05 * k, lambda u, vx=vx, k=k: (dot(1, 1, SPARK[int(u * 2.9)], SPARK[int(u * 2.9)]), e[0] + vx * u * .4, e[1] + 4 + (16 + 5 * k) * u * u)); d.off(t0 + .9 + .05 * k)
            t += 1.0
    s.len = t + .3; s.people = [{"name": "点灯的", "who": "sand_crowd_18", "area": "sand_ji_s4", "at": home - 8780, "y": 586, "facing": way, "part": "evening", "new": 1, "when": ["evening"], "steps": steps}]
    return s.out() | {"lit": lit, "enter": round(first - home, 1), "way": way}

# ================================================================ 面铺
def noodle():
    """傍晚：蒸姨从窗里伸出漏勺，勾起一张凳子翻扣在桌上，收走碗和罐，再把二坑屁股底下那张也勾走了。二坑接着吃"""
    s = Show(); D = PROP / "sand_huaishu/props"; tab, done, st = pic(D / "面铺桌子.png"), pic(D / "面铺桌子_收.png"), pic(D / "大坑的凳子.png"); st2 = pic(D / "二坑的凳子.png")
    bit = lambda z: s.bit(z, "town", "sand_huaishu/面铺桌子"); T = 0.; A = (292, 371); flat = done.copy(); flat.paste((0, 0, 0, 0), (0, 0, 36, 15))
    top = tab.copy(); top.paste((0, 0, 0, 0), (0, 0, 36, 5)); desk = bit(0); desk.put(T, cell(top), A[0], A[1] + 10); desk.put(1.3, cell(top), A[0], A[1] + 10); desk.put(1.35, cell(flat), *A); bowl, jar, s1, s2 = bit(3), bit(3.1), bit(4), bit(5); cb, cj = cell(tab.crop((6, 0, 15, 5))), cell(tab.crop((22, 0, 29, 5)))
    bowl.put(T, cb, 298, 381); jar.put(T, cj, 314, 381); SILL = 377
    def stool(b, im, frm, end, t, up, sec=.55):
        side = im.transpose(Image.ROTATE_90); c = [cell(im), cell(side), cell(end[0])]; b.put(T, c[0], *frm); fx, fy = frm[0] + 6, frm[1] + 5; e = end[0]; ex, ey = end[1] + e.width / 2, end[2] + e.height / 2; f = arc((fx, fy), (ex, ey), up)
        b.put(t - .1, c[0], *frm); b.put(t - .05, c[0], frm[0], frm[1] - 1)
        def fly(u): i = 0 if u < .3 else 1 if u < .62 else 2; w, h = CELLS[c[i]].size; X, Y = f(u); return c[i], X - w / 2, Y - h / 2
        t += sec; b.go(t - sec, t, fly); b.put(t + .05, c[2], end[1], end[2] - 2); b.put(t + .1, c[2], end[1], end[2] - 1); b.put(t + .15, c[2], end[1], end[2]); s.ding(t, "wood_knock", 1.15, -8)
    e1, e2 = done.crop((3, 3, 15, 15)), done.crop((17, 3, 31, 15))
    stool(s1, st, (270, 391), (e1, A[0] + 3, A[1] + 3), .75, 20)
    for b, c, x, t in ((bowl, cb, 298, 1.9), (jar, cj, 314, 2.25)):
        f = arc((x, 381), (x - 8, 372), 12)
        b.go(t, t + .4, lambda u: (c, *f(u), max(SILL - round(f(u)[1]), 1) if u > .5 and f(u)[1] + 5 > SILL else 0)); b.go(t + .4, t + .5, lambda u: (c, x - 8, 372 + 4 * u, max(round(5 * (1 - u)), 1))); b.off(t + .55); s.ding(t + .45, "cup_set" if c == cb else "bowl_set", 1.05, -12)
    stool(s2, st2, (338, 390), (e2, A[0] + 17, A[1] + 3), 4.15, 32, .75)
    sc = lambda t, f: [t, "scoop", f, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]]; s.len = 6.2
    s.people = [{"name": "蒸姨", "area": "sand_huaishu", "part": "afternoon", "back": 1, "steps": [sc(.35, -1), sc(1.6, -1), [3.2, "idle", 1, [0, 1, 2, 3]], sc(3.75, 1), [5.4, "idle", -1, [0, 1, 2, 3]]]},
                {"name": "二坑", "area": "sand_huaishu", "part": "afternoon", "steps": [[3.4, "eat", -1, list(range(21))]], "hop": [[4.15, 0], [4.2, 2], [4.25, 4], [4.3, 5], [4.35, 4], [4.4, 2], [4.45, 0], [4.5, 1], [4.55, 0]]}]
    s.ding(4.5, "step_土1", .8, -8); return s.out()

# ================================================================ 大缸小缸
def lids():
    """早上：缸婆够得着小缸的盖，够不着大缸的，就拿小盖子把大盖子磕下来"""
    s = Show(); D = PROP / "sand_huaishu/props"; bit = lambda z, n: s.bit(z, "town", "sand_huaishu/" + n)
    def lid(n, dx, dy):
        a, b = pic(D / (n + "_收.png")), pic(D / (n + ".png")); o = Image.new("RGBA", a.size)
        for y in range(a.height):
            for x in range(a.width):
                c = a.getpixel((x, y)); u, v = x - dx, y - dy
                if c[3] and (not (0 <= u < b.width and 0 <= v < b.height) or sum(abs(p - q) for p, q in zip(b.getpixel((u, v)), c)) > 24) and y < 12: o.putpixel((x, y), c)
        return o.crop((0, 0, a.width, 12))
    L1, L2 = lid("大缸", 2, 5), lid("小缸", 2, 4); b1, b2 = L1.getbbox(), L2.getbbox(); L1, L2 = L1.crop(b1), L2.crop(b2); p1, p2 = (105 + b1[0], 360 + b1[1]), (137 + b2[0], 369 + b2[1])
    rot = lambda im, a: cell((lambda r: r.crop(r.getbbox()))(im.rotate(a, Image.NEAREST, True))); q1, q2 = bit(4, "大缸"), bit(5, "小缸"); q1.put(0, cell(L1), *p1); q2.put(0, cell(L2), *p2)
    mid = lambda p, im: (p[0] + im.width / 2, p[1] + im.height / 2); t = 1.0
    def spin(b, im, a, z, up, t0, sec, turn):
        f = arc(a, z, up); b.go(t0, t0 + sec, lambda u: (lambda c: (c, f(u)[0] - CELLS[c].width / 2, f(u)[1] - CELLS[c].height / 2))(rot(im, turn[0] + round((turn[1] - turn[0]) * u / 15) * 15)))
    q2.go(t - .15, t, lambda u: (rot(L2, -12 * u // 6 * 6), p2[0], p2[1] - 3 * u)); s.ding(t - .1, "lid_clink", 1.2, -10)
    hit = (p1[0] + L1.width - 2, p1[1] - 1); spin(q2, L2, mid((p2[0], p2[1] - 3), L2), hit, 14, t, .4, (0, 180)); s.ding(t + .4, "cap_bump", .9, -6)
    G = 401; end2 = (139, G - 3); spin(q2, L2, hit, end2, 10, t + .4, .5, (180, 360)); w = L2.width
    c2 = rot(L2, 0); fl = [CELLS[c2].width, CELLS[c2].height]; s.ding(t + .9, "cap_settle", 1.1, -10)
    for i, d in enumerate((3, 1, 2, 0)): q2.put(t + .95 + i * .05, rot(L2, (6, -6, 3, 0)[i]), end2[0] - w / 2, G - fl[1] - d)
    m1 = mid(p1, L1); q1.go(t + .4, t + .65, lambda u: (rot(L1, round(24 * u / 6) * 6), *(lambda c: (m1[0] - 5 * u - CELLS[c].width / 2, m1[1] - CELLS[c].height / 2))(rot(L1, round(24 * u / 6) * 6))))
    a = (m1[0] - 5, m1[1]); z = (103, G - 13); f = arc(a, z, 5); q1.go(t + .65, t + 1.1, lambda u: (lambda c: (c, f(u * u ** .3)[0] - CELLS[c].width / 2, f(u * u ** .3)[1] - CELLS[c].height / 2))(rot(L1, 24 + round(48 * u / 12) * 12))); s.ding(t + 1.1, "lid_clink", .8, -6)
    ce = rot(L1, 72); w, h = CELLS[ce].size
    for i, d in enumerate((2, 3, 1, 0)): q1.put(t + 1.15 + i * .05, ce, z[0] - w / 2, G - h - d)
    s.len = 3.0; s.people = [{"name": "缸婆", "area": "sand_huaishu", "part": "morning", "steps": [[.2, "reach", -1, [0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 11, 11, 12, 16, 17, 18]]]}]; return s.out()

def seam(s, names, end):
    """接上的那一瞬不许跳：后排被挡住的那半只是补画的，和正式的图差一点。差的那几格盖一层正式的，六拍里淡掉（收），或者最后六拍淡进来（开）"""
    x0, y0, W, H = 6870, 200, 130, 115; L = round(s.len / BEAT); now = Image.new("RGBA", (W, H)); real = now.copy(); d = now.copy(); lay = lambda im, c, x, y: (lambda l: (l.paste(c, (round(x) - x0, round(y) - y0)), Image.alpha_composite(im, l))[1])(Image.new("RGBA", (W, H)))
    for b in sorted(s.bits, key=lambda b: b.z):
        ks = sorted(b.p); v = b.p[ks[-1]] if end else b.p[ks[0]] if ks and ks[0] <= 1 else (-1,)
        if v[0] >= 0: now = lay(now, CELLS[v[0]], v[1], v[2])
    for n in names: real = lay(real, still(n), *WIDE[n]["at"])
    for y in range(H):
        for x in range(W):
            if now.getpixel((x, y)) != real.getpixel((x, y)): d.putpixel((x, y), real.getpixel((x, y)))
    b = s.bit(20); fade = lambda k: cell(Image.merge("RGBA", [q.point(lambda v: v * k // 6) if i == 3 else q for i, q in enumerate(d.split())]))
    for k in range(6): b.p[L - 5 + k if end else 1 + k] = (fade(k + 1 if end else 6 - k), x0, y0, 0)
    if not end: b.p[7] = (-1, 0, 0, 0)

SHOWS = {}
if __name__ == "__main__":
    a = jars(); me = {"name": "卖罐子的", "area": "sand_ji_s2", "steps": [[.1, "startle", 1, list(range(8))]] + reach(a.throws, 1, a.len) + [[round(a.strike + .1, 2), "startle", 1, [11, 12, 13, 14, 14, 12]], [round(a.strike + .8, 2), "startle", 1, [11, 12, 14, 14, 12]], [round(a.len - 1.7, 2), "startle", -1, [11, 12, 13, 14, 15, 16, 14, 12]], [round(a.len - .5, 2), "idle", 1, [0]]]}
    goods = ["摊_卖罐子的_货", "摊_卖罐子的_货_动", "摊_卖罐子的_布", "摊_卖罐子的_布_动"]; seam(a, goods, False); a.people = [me]; SHOWS["罐子摊"] = {"收": a.out() | {"busy": a.busy}}
    b = jars(True); o = b.back(); o.len = b.len; L = b.len
    # 上头一排：从缸里一只只抛上去，落在隔板上磕一下
    first = L - .8; o.sfx = [[round(max(L - t, 0), 2), n, p, d] for t, n, p, d in b.sfx]; t = first - .3
    ups = []
    for k in (3, 4, 2, 5, 1, 6, 0, 7):
        bx, im = UP[k], UPS[k]; c = cell(im); w, h = im.size; q = o.bit(3 + k / 10); a0 = (MOUTH[0] - w / 2, MOUTH[1] - h / 2); z = (G0[0] + bx[0], G0[1] + bx[1]); f = arc(a0, z, 22)
        q.go(t, t + .5, lambda u: (c, *f(u), max(MOUTH[1] - round(f(u)[1]), 1) if u < .2 and f(u)[1] + h > MOUTH[1] else 0)); q.put(t + .55, c, z[0], z[1] - 1); q.put(t + .6, c, *z); ups.append(t); o.ding(t + .5, "cup_clink", .8 + .06 * k, -13); t += .3
    q = o.bit(9); hangs = still("摊_卖罐子的_货_动"); ha = WIDE["摊_卖罐子的_货_动"]["at"]; q.go(t + .3, t + .6, lambda u: (cell(hangs), ha[0], ha[1] + 30 * (1 - ease(u)), max(MOUTH[1] - round(ha[1] + 30 * (1 - ease(u))), 1))); q.put(t + .65, cell(hangs), *ha)
    o.len = t + 1.2; thr = sorted([L - v - .55 for v in b.throws] + [v - .1 for v in ups])
    o.people = [{"name": "卖罐子的", "area": "sand_ji_s2", "steps": [[.2, "startle", 1, [11, 12, 13, 14, 14, 12]], [1.4, "startle", 1, [11, 12, 14, 14, 12]]] + reach([v for v in thr if v > 2.4], -1, o.len) + [[round(o.len - .5, 2), "idle", 1, [0]]]}]
    seam(o, goods, True); SHOWS["罐子摊"]["开"] = o.out()
    c, o = cloth()
    who = {"name": "卖布的", "area": "sand_ji_s2"}; sh = lambda t, a="shake": [t, a, -1, list(range(16))]
    c.people = [who | {"steps": [sh(.05), sh(1.7), sh(3.75, "raise")]}]; o.people = [who | {"steps": [sh(.3), sh(1.9, "raise"), sh(3.5)]}]
    SHOWS["布摊"] = {"收": c.out(), "开": o.out()}
    SHOWS["灯笼棚"] = {"收左": lamps(1), "收右": lamps(-1)}
    SHOWS["面铺"] = {"收": noodle()}; SHOWS["大缸"] = {"开": lids()}
    sheet, rects = pack(); d = ROOT / "art/newlook/shift"; d.mkdir(exist_ok=True); sheet.save(d / "零件.png", optimize=True)
    (ROOT / "data/shift.json").write_text(json.dumps({"_comment": "tools/shift_bake.py 生成，别手改。写法看它开头和 scripts/stall_shift.gd", "beat": BEAT, "cells": rects, "shows": SHOWS}, ensure_ascii=False, separators=(",", ":")))
    print(sheet.size, len(CELLS), {k: {q: (v["len"], len(v["bits"])) for q, v in s.items()} for k, s in SHOWS.items()}, (ROOT / "data/shift.json").stat().st_size)
