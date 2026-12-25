"""暗渠的形状：哪里是洞、哪里是土、水在哪儿、光从哪儿来。坐标 = docs/砂岩星球/暗渠.json（4800×1120，左上 0,0）。
能走的线全从 json 里来，不许在这儿改；台阶按线一级一级切。"""
import json; from 铺地 import *; import 新土; 新土.FAULT[:] = []      # 这一段地底下不要错断：横着看是一条直缝
J = json.loads((CLOUD / 'docs/砂岩星球/暗渠.json').read_text()); PW = {(p['a'], p['b']): p['points'] for p in J['paths']}
def chain(a, *bs):                                      # 把几段路接成一条线
    P = []
    for b in bs: q = PW[(a, b)]; P += q if not P else q[1:]; a = b
    return P
MAIN = [(-400, 843.)] + chain('下西口', '渠尾', '短井脚', '接缝1200_831', '旧渠坡脚', '窖水路坡顶', '淘家门口', '深井脚', '接缝2400_819', '水坎西', '水坎东', '歇脚井脚', '岔渠', '水塘西', '接缝3600_780', '水塘东', '塌井坡脚', '渠头', '下东口') + [(5200, 751.)]
OLDF = chain('旧渠西头', '旧渠井', '接缝2400_634', '旧渠东头') + [(2830, 632.)]
S1 = [(1360, 830.), (1560, 664.)]; S2 = PW[('塌井底', '塌井坡脚')]
POND = chain('水塘西', '水塘边左', '接缝3600_877', '水塘中', '水塘边右', '水塘东')
JIAO = [(985, 991.)] + chain('窖水路口', '接缝1200_981', '窖水路中', '窖水路坡脚') + [(1960, 820.)]
CHA = chain('岔渠底左', '岔渠底', '岔渠口') + [(3290, 952.)]
TOP = [(-400, 432.)] + chain('上西口', '短井口', '接缝1200_405', '大缸门口', '缸边梯脚', '深井口', '接缝2400_412', '歇脚屋门口', '歇脚井口', '接缝3600_423', '塌井西沿') ; TOP2 = chain('塌井东沿', '上东口') + [(5200, 429.)]
PIT = chain('塌井西沿', '塌井底', '塌井东沿')
def at(P, x): return np.interp(np.asarray(x, float), [p[0] for p in P], [p[1] for p in P])
# 东西拢成堆，大小拉开（主对话 12-24 要的；json 由 sand-design 改，改好以后这张表就和它一样了）：名字: (x, 宽, 高)，空着的照 json
MOVE = {'渠尾的木盆': (158, 0, 0), '漂来的木箱': (640, 44, 34), '水边的罐一': (670, 14, 18), '水边的泥堆': (1268, 46, 26), '等着拉的泥': (1304, 0, 0), '短井脚的泥筐': (1332, 18, 17), '修渠的石板': (1580, 0, 0), '水边的罐二': (1612, 16, 20), '淘家的木盆': (1926, 0, 0), '淘家的鱼篓': (1956, 20, 22), '洗菜的盆': (2120, 0, 0), '深井脚的桶': (2388, 0, 0), '小渠的石头堆': (2416, 38, 26), '水坎边的罐': (2690, 30, 40), '歇脚井脚的泥筐': (2716, 20, 19), '分水的石头': (3030, 0, 0), '岔渠边的木板': (3060, 0, 0), '洞里的破罐': (3546, 16, 19), '长青苔的石头': (3520, 42, 27), '坡脚的旧筐': (4376, 0, 0), '坡脚的碎土': (4350, 0, 0), '渠头的水罐': (4614, 26, 36),
        '干了的泥一': (330, 0, 0), '干了的泥二': (364, 0, 0), '绳盘': (640, 0, 0), '井边的泥筐': (668, 18, 17), '短井的水罐': (1026, 16, 20), '装泥的麻袋': (1050, 0, 0), '旧木盆': (1988, 0, 0), '泥筐一': (2352, 0, 0), '摇绳的架子': (2330, 0, 0), '歇脚的石头': (2690, 0, 0), '泥筐二': (3100, 18, 18), '坑沿的瓦罐': (4298, 28, 36), '没人要的门板': (4330, 0, 0)}
for p in J['props']:
    if p['id'] in MOVE: x, w, h = MOVE[p['id']]; p['w'], p['h'] = w or p['w'], h or p['h']; p['x'] = x; p['foot'] = round(float(at(MAIN if p['foot'] > 700 else TOP if x < 3900 else TOP2, x)), 1); p['left'], p['top'] = x - p['w'] / 2, p['foot'] - p['h']
def stair(P, x, n, seed):                               # 踩旧了的台阶：宽窄不一，走线从每级正中过
    x = np.asarray(x, float); a, b = P[0][0], P[-1][0]; e = np.linspace(a, b, n + 1); r = np.random.default_rng(seed); e[1:-1] += r.uniform(-.26, .26, n - 1) * abs(b - a) / n; k = np.clip(np.searchsorted(e, x, 'right') - 1, 0, n - 1); return np.round(at(P, (e[k] + e[k + 1]) / 2))
STEP = (2560, 2620, 818, 796, 4)
def F_(x):                                              # 主渠的石沿
    x = np.asarray(x, float); a, b, ya, yb, n = STEP; k = np.clip(np.floor((x - a) / (b - a) * n) + 1, 0, n); return np.round(np.where((x >= a) & (x < b), ya + (yb - ya) * k / n, at(MAIN, x)))
def smooth_F(x): return at([p for p in MAIN if p[0] not in (2560, 2620)] , x)
WELL = {430: ('盖着', .22), 900: ('梯', 1), 1190: ('', .8), 1810: ('', .85), 2300: ('梯', 1), 2800: ('梯', 1), 3390: ('', 1), 4560: ('根', .3)}
VAULT = [(215, 120, 46), (690, 115, 58), (1165, 90, 30), (1960, 60, 14), (2470, 70, 22), (3060, 70, 20), (3420, 170, 74), (3860, 80, 34), (4480, 44, 34), (4660, 70, 16)]      # 渠顶挑高的地方：从前塌过一层，露出上头的硬土
def R_(x):
    x = np.asarray(x, float); hi = np.zeros(x.shape)
    for c, w, h in VAULT: hi = np.maximum(hi, h * np.exp(-(np.abs(x - c) / w) ** 3))
    y = at(MAIN, x) - 95 - hi + 5 * wave(x, 137, 2001) + 3.4 * wave(x, 41, 2002) + 1.6 * wave(x, 13, 2003) + .8 * wave(x, 5, 2004) - 3 * np.floor(hi / 13 + .5 * wave(x, 31, 2005))
    y = np.minimum(y, at(MAIN, x) - 89); on = (x > 1500) & (x < 2850); y = np.where(on, np.maximum(y, at(OLDF, x) + 15 + 2 * wave(x, 23, 2006)), y)
    for w in WELL: y = y - 15 * np.clip(1 - (np.abs(x - w) - 13) / 26, 0, 1) ** 2
    return np.round(y + 13 * np.exp(-((x - 44) / 17) ** 2))
SHAFT = (3087, 3113)                                    # 岔渠的竖井，从水当中穿下去
SPAN = [(-60, 1744), (1984, 3079), (3121, 3290), (4010, 5400)]      # 看得见水的几段；3290～4010 水走在石槽里，1744～1984 从窖水路的台阶底下穿过去
def W_(x): x = np.asarray(x, float); return np.where((x >= 2560) & (x < 2592), 828., np.where((x >= 2592) & (x < 2620), 806., np.round(at(MAIN, x) + 10)))
def wet(x): return np.clip((np.asarray(x, float) - 1700) / 3000, 0, 1)
class Form:
    """一块地方的形状。X、Y 是整张坐标；每一项是和它一样大的真假图或者每列一个数。"""
    def __init__(s, X, Y):
        x = X[0]; s.X, s.Y = X, Y; s.F, s.W, s.R = F_(x)[None], W_(x)[None], R_(x)[None]; s.G = np.round(np.where(x < 3900, at(TOP, x), at(TOP2, x)))[None]
        s.pitF = np.where(x < 3900, stair(PIT[:3], x, 12, 5), stair(PIT[2:], x, 12, 6))[None]; pit = (X >= 3700) & (X < 4100); s.G = np.where(pit[:1], s.pitF, s.G)
        s.tun = (Y >= s.R) & (Y < s.F)
        s.OF = np.round(at(OLDF, x))[None]; s.old = (X >= 1560) & (X < 2826 + 5 * wave(Y, 23, 2010) + 2 * wave(Y, 7, 2011)) & (Y < s.OF) & (Y >= s.OF - 72 + 5 * wave(x, 53, 2012)[None] + 2 * wave(x, 13, 2013)[None] + 34 * np.clip((X - 2790) / 36, 0, 1) ** 2)
        s.s1 = stair(S1, x, 25, 11)[None]; in1 = (X >= 1360) & (X < 1560); s.c1 = (X >= 1346) & (X < 1566) & (Y < np.where(in1, s.s1, 664)) & (Y >= at(S1, x)[None] - 78 + 9 * wave(x, 47, 2014)[None] + 5 * wave(Y, 23, 2034) + 2 * wave(x, 9, 2015)[None]) & (Y < s.F)
        s.s2 = stair(S2, x, 40, 12)[None]; in2 = (X >= 3900) & (X < 4330); T2 = at([(3880, 470), (3960, 430), (4096, 424), (4150, 478), (4215, 540), (4290, 590), (4372, 622), (4440, 664), (4470, 700)], x)[None] + 7 * wave(Y, 41, 2016) + 5 * wave(x, 29, 2017)[None] + 2 * wave(x, 9, 2018)[None]; T2 = np.where(X < 4100, np.maximum(T2, s.G + 3 + np.clip((X - 3904) / 9, 0, 9)), T2); s.c2 = (X >= 3900) & (X < 4470) & (Y >= T2) & (Y < np.where(in2, s.s2, s.F)) & (Y >= s.G)
        s.PF = np.where(x < 3400, stair(POND[:2], x, 17, 29), np.where(x >= 3850, stair(POND[-2:], x, 21, 57), np.round(at(POND, x))))[None]; s.pond = (X >= 3300) & (X < 4000) & (Y >= s.F + 9) & (Y < s.PF)
        s.JF = np.where(x < 1760, np.round(at(JIAO, x)), stair(JIAO[-2:], x, 21, 15))[None]; jr = np.maximum(at(JIAO, x) - 73 + 4 * wave(x, 47, 2019) + 2 * wave(x, 13, 2020), F_(x) + 7)[None]; s.jiao = (X >= 1000 + 6 * wave(Y, 19, 2021)) & (X < 1962) & (Y >= jr) & (Y < s.JF)
        s.CF = np.round(at(CHA, x))[None]; s.cha = (X >= 3052 + 6 * wave(Y, 17, 2022)) & (X < 3276 + 5 * wave(Y, 13, 2023)) & (Y >= s.CF - 69 + 4 * wave(x, 37, 2024)[None] + 1.5 * wave(x, 9, 2025)[None]) & (Y < s.CF)
        s.sh = (X >= SHAFT[0]) & (X < SHAFT[1]) & (Y >= s.F) & (Y < 900)
        s.lamp = (X >= 864 + 3 * wave(Y, 13, 2026)) & (X < 986 + 5 * wave(Y, 17, 2027)) & (Y < 632) & (Y >= 574 + 9 * ((X - 925) / 62) ** 4 + 2 * wave(x, 19, 2028)[None])
        s.well = np.zeros(X.shape, bool)
        for w in WELL: s.well |= (np.abs(X + .5 - w) < 13) & (Y < s.R) & (Y >= s.G)
        s.rooms = s.tun | s.old | s.c1 | s.c2 | s.pond | s.jiao | s.cha | s.sh | s.lamp; s.hole = s.rooms | (s.well & ~s.rooms); s.sky = Y < s.G; s.hole &= ~s.sky; s.solid = ~s.hole & ~s.sky
        # 塌下来的土堆：站在主渠后头，左边（右边）是走的坡，另一边陡
        t1 = np.where(in1, s.s1, np.where(X >= 1360, 0, 9999)); j1 = 1476; t1 = np.where(X > j1, at([(j1, 734), (1494, 760), (1512, 779), (1540, 796), (1566, 806), (1600, 821), (1622, 829)], x)[None] + 4 * wave(x, 23, 2029)[None] + 2 * wave(x, 9, 2030)[None], t1); s.tal1 = s.tun & (X >= 1360) & (X < 1622) & (Y >= t1)
        j2 = 4176; t2 = np.where(in2 & (X >= j2), s.s2, 9999); t2 = np.where((X < j2) & (X > 4036), at([(4036, 771), (4064, 760), (4092, 751), (4122, 728), (4146, 700), (j2, 668)], x)[None] + 4 * wave(x, 23, 2028)[None] + 2 * wave(x, 11, 2031)[None], t2); s.tal2 = (s.tun | s.c2) & (X < 4332) & (Y >= t2)
        # 水
        s.span = np.zeros(X.shape, bool)
        for a, b in SPAN: s.span |= (X >= a) & (X < b)
        s.gut = (X >= 3290) & (X < 4010); fl = at(MAIN, x)[None]; s.N = np.round(fl + 54 + 3 * wave(x, 61, 2080)[None] + 1.4 * wave(x, 17, 2081)[None]); s.N = np.where(s.gut, s.F + 16, s.N); s.wm = (Y >= s.W) & (Y < s.N) & (s.span | s.gut)
        up_ = s.PF - s.F; s.magn = (((X >= 3300) & (X < 3400)) | ((X >= 3850) & (X < 4000))) & (up_ > 3) & (up_ < 30) & (Y >= s.PF) & (Y < s.PF + 9); s.wm = s.wm & ~s.magn      # 石磴：黑水塘两头的台阶，最上头几级从石槽外侧伸出来，水从后头过
        e = np.minimum(X - 3396, 3854 - X); s.PW = np.round(at(J['water']['pond'], x))[None]; s.PN = np.round(938 + 4 * wave(x, 71, 2032) + 2 * wave(x, 19, 2033))[None]; s.pw = (e > 0) & (Y >= s.PW) & (Y < np.minimum(s.PN, s.PW + 3 + e * .8 + 5 * bn(X, Y, 15, 7, 2035) + (e > 40) * 99))
        s.solid &= ~s.wm & ~s.pw & ~s.sh
# 每个来处一条：(x, y, 横着照多远, 竖着照多远, 多强, 色相, 彩度)。画在墙上的只是漫开的那一层，光柱另外出
# 六口井各不一样：900 让歇脚的平台接住，1190 盖着格栅，1810 让旧渠的底接住，2300 照常，2800 只斜着蹭亮一边，3390 最亮
FIRE = [(700, 0, .62), (3160, 0, .62), (3655, 1, .95), (1420, 2, .85)]      # 人留下的小灯：(x, 0 墙上灯龛 1 黑水塘边 2 矮道地上, 多亮)
def fire_y(x, k): return float(at(MAIN, x)) - 47 if k == 0 else float(at(POND if k == 1 else JIAO, x)) - (13 if k == 1 else 5)
LAMP = [(14, 802, 225, 80, 1., 60, .058), (430, 742, 32, 40, .20, 66, .03), (900, 606, 78, 44, 1., 76, .036), (900, 800, 40, 60, .26, 74, .03), (1190, 812, 58, 34, .50, 78, .030), (1810, 622, 128, 58, 1., 74, .034), (1818, 806, 24, 40, .22, 76, .03), (2300, 600, 84, 54, .72, 74, .03), (2300, 770, 70, 84, .85, 76, .034), (2584, 806, 52, 40, .34, 100, .012), (2816, 606, 40, 50, .50, 70, .034), (2846, 764, 52, 60, .60, 70, .036), (3100, 905, 40, 40, .22, 78, .02), (3390, 716, 122, 124, 1., 80, .036), (3410, 870, 90, 44, .34, 90, .02), (4060, 500, 200, 110, .95, 74, .030), (4215, 690, 175, 120, 1., 75, .028), (4560, 668, 32, 50, .30, 72, .03), (4752, 712, 190, 64, .95, 120, .050)] + [(x, fire_y(x, k) - 3, (54, 92, 74)[k], (40, 50, 44)[k], v, 62, .066) for x, k, v in FIRE]
GLINT = [(8, 92, .90, 76, .050), (60, 170, .60, 66, .062), (430, 16, .30, 70, .04), (888, 4, .80, 82, .042), (899, 3, .62, 82, .042), (909, 5, .85, 82, .042), (1166, 5, .72, 80, .042), (1180, 6, .85, 80, .042), (1194, 5, .78, 80, .042), (1209, 6, .80, 80, .042), (1224, 4, .62, 80, .042), (2300, 46, .95, 82, .042), (2566, 26, .62, 120, .022), (2856, 26, .62, 76, .044), (3390, 92, 1.05, 84, .04), (4220, 105, .80, 78, .038), (4560, 14, .34, 80, .035), (4706, 46, .17, 118, .05), (4741, 4, .55, 112, .07), (4762, 10, .62, 112, .075), (4783, 5, .50, 112, .07), (700, 7, .50, 62, .085), (3160, 7, .50, 62, .085)]
def field(X, Y, LP=LAMP):
    L = np.zeros(X.shape); hs = np.zeros(X.shape + (2,)); rough = 1 + .30 * bn(X, Y, 23, 9, 2040) + .20 * bn(X, Y, 9, 6, 2041)      # 顺着墙的凹凸断开：鼓出来的多接一点，凹的少一点
    for x, y, rx, ry, k, h, c in LP: q = k * np.exp(-(((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2) ** .62) * rough; L = 1 - (1 - L) * (1 - np.clip(q, 0, 1)); hs += q[..., None] * np.array([math.cos(math.radians(h)), math.sin(math.radians(h))]) * c
    return L, hs
if __name__ == '__main__':
    Y, X = np.mgrid[380:1120, 0:4800]; s = Form(X, Y); im = np.zeros(X.shape + (3,), np.uint8); im[s.solid] = (120, 60, 45)
    for m, c in ((s.hole, (40, 24, 20)), (s.tal1 | s.tal2, (170, 100, 60)), (s.wm | s.pw, (40, 90, 80)), (s.sky, (240, 220, 190))): im[m] = c
    Image.fromarray(np.concatenate([im[:, :2400], im[:, 2400:]])).save(SC / 'k/渠形.png')
    for p in J['paths']:
        if p['kind'] in ('walk', 'stairs'):
            for x, y in p['points'][:1]:
                i = int(np.clip(x, 0, 4799)); col = s.hole[:, i] & ~(s.tal1 | s.tal2)[:, i] | s.sky[:, i]; j = int(round(y)) - 380; ok = col[j - 5] and not col[j + 5]
                if not ok: print('线和洞对不上', p['a'], p['b'], (x, y))
