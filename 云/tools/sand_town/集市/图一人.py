from 图一 import *; from 房库 import bird
def goods():
    r = np.random.default_rng(5); T = dict(CLAY=CLAY, BISQ=BISQ); g = Mat(.56, .045, 150, .4, (8, 6)); c2 = CLAY.new(L=.63, C=.075, h=48); gl = drip(RAW, .60, 3)
    x = 8856
    for w, h, m, pf, pt in ((5, 11, BISQ, P_JAR, None), (4, 8, c2, P_JUG, gl), (6, 6, c2, P_BOWL, None), (5, 12, c2, P_JUG, None), (4.4, 9, BISQ, P_POT, None), (5.4, 13, GREYW, P_JAR, band(.4, .55, SLATE))): P.spr(jar(w, h, m, pf, pt, seed=int(x)), x + w, 722); x += w * 2 + r.uniform(-.6, 1.4)
    x = 8836
    for w, h, m, pf, pt in ((6, 13, c2, P_JAR, gl), (7, 7, BISQ, P_BOWL, None), (5, 15, GREYW, P_JUG, None), (7, 9, c2, P_POT, band(.6, .7, RAW)), (6, 6, GREYW, P_BOWL, None), (4.6, 11, BISQ, P_JUG, None), (6.4, 12, c2, P_JAR, None)): P.spr(jar(w, h, m, pf, pt, seed=int(x)), x + w, 741); x += w * 2 + r.uniform(-1, .8)
def hung():                                               # 棚下横杆上拴着的小罐、葫芦、一串碗
    s = P.board(); H = ((8853, 13), (8866, 8), (8876, 17), (8899, 10), (8911, 15), (8922, 8)); [s.rod(x, 701, x, 701 + l, 1.2, HEMP, 0, grain=False) for x, l in H]; P.lay(s.finish())
    for n, (x, l) in enumerate(H): P.spr(jar((3.6, 4.6, 3.4)[n % 3], (8, 7, 10)[n % 3], (BISQ, CLAY.new(L=.63), GREYW)[n % 3], (P_JAR, P_POT, P_JUG)[n % 3], seed=n), x, 701 + l + (8, 7, 10)[n % 3] - 1)
RB = [RAW, OCHR, SAGE, DROSE, RUST, SLATE, WASH, GREYW, Mat(.58, .035, 70, 0), Mat(.66, .05, 60, 0)]; HM = [STRAWM, RAW, OCHR, DROSE, SLATE, SAGE, RUST]
def crowd(seed, x0, x1, step, hz, dy=1, skip=(), front=0):     # 一层人：hz 越往后越淡；skip = 空出来的几段
    r = np.random.default_rng(seed); kinds = ['straw', 'turban', 'scarf', 'cap', 'hair', 'straw', 'scarf']; carry = ['head', None, 'sack', 'bolt', None, 'jarhead', 'mat', 'pole', None, 'head', None, 'sack', None]; x = x0; n = seed
    while x < x1:
        k = dict(h=int(r.integers(39, 52)), robe=RB[r.integers(0, len(RB))], skin=int(r.integers(0, 3)), hat=kinds[n % 7], hatm=HM[r.integers(0, len(HM))], carry=carry[n % 13], cm=[TWIG, SAGE, OCHR, RUST, SAFF.new(C=.09)][r.integers(0, 5)] if carry[n % 13] != 'jarhead' else BISQ, step=int(r.integers(1, 4)), fat=r.uniform(.9, 1.3), sash=RAW if n % 4 == 0 else None); f = 1 if r.uniform() < .55 else -1
        if k['hat'] == 'straw': k['hatm'] = STRAWM
        if not any(a < x < b for a, b in skip):
            if front: P.ground(x, D(x), 14)
            P.spr(folk(n + 40, **k), x, D(x) - dy, hz, f)
        x += r.uniform(*step); n += 1
NOP = lambda l, a, b: (l, np.where((a > 0) & (b < 0), a * .3, a), np.where(b < -.005, .012 + 0 * b, b))      # 现成人物里带紫的衣服换成灰的
def shade(x0, x1, y0, y1, sl=0., k=.80):                  # 棚子底下：整块压暗一点，带一点凉；边是斜的
    a = np.array(P.im); Y, X = np.mgrid[0:270, 0:480] + .5; X = X + P.x0; Y = Y + P.y0; m = (X > x0 + sl * (Y - y0)) & (X < x1 + sl * (Y - y0) + 1.5 * wave(Y, 9, 3)) & (Y > y0) & (Y < np.minimum(y1, D(X) + .5)); P.im = Image.fromarray(remap(a, shade_(k, .035, 20, .22), m))
def parasol(x, y, r, mats, seed=0, lean=2):                 # 人堆里撑起来的大布伞：一瓣一瓣的
    s = P.board(); s.rod(x, D(x), x + lean, y, 2.6, POLE, 0); X, Y = s.X - x - lean, s.Y; q = np.clip(1 - (X / r) ** 2, 0, 1); t = y - 2 + (1 - np.sqrt(q)) * r * .42; e = y + r * .40 + 2.4 * np.abs(np.sin(X / r * 9.4)) - 1.2; m = (np.abs(X) < r) & (Y > t) & (Y < e); th = np.arcsin(np.clip(X / r, -1, 1)); i = np.floor((th / math.pi + .5) * 7)
    for n, M in enumerate(mats): s.put(5 + 5 * np.sqrt(q) + 1.4 * np.sin((th / math.pi + .5) * 7 * 2 * math.pi - 1.6), m & (np.mod(i, len(mats)) == n), M)
    s.rod(x + lean, y - 5, x + lean, y, 2, POLE, 8); return s.finish()
WARM = lambda l, a, b: (.60 + (l - .60) * 1.10 + .012, a + .002, b + .009)
def SKY(): a = np.array(P.im).astype(int); return a[..., 2] > a[..., 0] + 6
def fg():
    w = P.who; d = lambda x: D(x)
    P.ground(8965, d(8965), 18); w('sand_zhengyi', 8965, d(8965), face=-1); P.ground(8984, d(8984), 14); P.spr(folk(3, h=48, robe=OCHR, hat='straw', carry='sack', cm=RAW, step=2), 8984, d(8984), face=-1)
    for x, who, n in ((9104, 'empire_xun_nv', 2), (9132, 'empire_xun_nan', 5)): P.ground(x, d(x), 16); w(who, x, d(x), 'walk', n)
    P.ground(9204, d(9204), 18); w('sand_counter', 9204, d(9204), face=-1); P.ground(9252, d(9252), 14); w('sand_porter', 9252, d(9252), 'walk', 2, -1); P.ground(9168, d(9168), 10); P.spr(folk(11, h=31, robe=RUST, hat='hair', step=3), 9168, d(9168), face=-1)
    for x, k, f in ((9232, dict(h=50, robe=RAW, hat='straw', carry='bolt', cm=OCHR), -1), (9290, dict(h=45, robe=OCHR, hat='scarf', hatm=DROSE, carry='sack', cm=RAW), -1)): P.ground(x, d(x), 14); P.spr(folk(x % 50, step=2, **k), x, d(x), toward(.755, .048, 70, .08), f)
    P.ground(9048, d(9048), 36); w('octo', 9048, d(9048))
    for x, f in ((8993, 1),): P.spr(bird(flip=f), x, 630)
    P.spr(bird(flip=-1, peck=1), 9222, 655)
def props():
    s = P.im; Q = CLOUD / 'art/sand_town/小物件'
    P.ground(8852, D(8852), 26); P.spr(jar(13, 36, CLAY.new(L=.60, C=.080), P_JAR, drip(RAW, .58, 4), seed=3, ears=True), 8853, D(8853)); P.ground(8829, D(8829), 18); P.spr(jar(9, 24, BISQ, P_VAT, seed=6), 8829, D(8829))
    P.who('sand_jiaoshu', 8882, D(8882)); P.spr(basket(6, 9, 4), 8900, D(8900))
    P.spr(basket(10, 14, 2, m=TWIG), 9156, D(9156)) if False else None
def flag():
    J = json.loads((CHS / 'empire_flag/empire_flag.json').read_text()); w, h = J['frame']; S = Image.open(CHS / 'empire_flag/empire_flag.png').convert('RGBA').crop((0, 0, w, h)); ax, ay = J.get('anchor', J.get('foot', (w // 2, h - 1))); P.pic(np.array(S), ax, ay, 9266, D(9266))
if __name__ == '__main__':
    back(); rear(); main(); P.im = Image.fromarray(remap(np.array(P.im), WARM, ~SKY())); [P.lay(remap(parasol(*a), toward(.78, .045, 72, .18))) for a in ((9114, 677, 25, (OCHR, RAW), 3, 3), (9262, 700, 21, (DROSE, RAW), 5, 4))]; C = lambda t: toward(.755, .048, 70, t)
    crowd(21, 8814, 9320, (9, 15), C(.52), 2, skip=((8968, 9092),)); crowd(5, 8820, 9316, (11, 20), C(.24), 1, skip=((8928, 8958), (8996, 9046), (9088, 9156)))
    stand(); goods(); hung(); shade(8850, 8933, 698, 775, .0); flag(); props(); fg(); P.save('定调一_主街')
