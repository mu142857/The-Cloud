"""整个陶瓦镇共用的坐标和线。坐标 = 「槐树下」那一套（左上角 0,0），世界坐标减 (1960,460)。噪声都按坐标取，所以和「槐树下」接缝两边是同一块土。"""
from 浮雕 import *
T2 = json.loads((CLOUD / 'docs' / '砂岩星球' / '陶瓦镇其余部分.json').read_text()); OX, OY = T2['huaishu_offset']
TOWN = CLOUD / 'art' / 'sand_town' / '陶瓦镇'; TP = TOWN / '_preview'; LY = TP / '_层'; AREAS = CLOUD.parent / 'cloud_steam' / 'art' / 'areas'
N2 = {k: (v[0] - OX, v[1] - OY) for k, v in T2['nodes'].items()}
def pth(a, b): return [(x - OX, y - OY) for x, y in next(p['points'] for p in T2['paths'] if p['a'] == a and p['b'] == b)]
def joinp(*k): return [q for a, b in k for q in pth(a, b)]
WEST = joinp(('西边', '飞船'), ('飞船', '车马店口'), ('车马店口', '桥西头'), ('桥西头', '沟里'), ('沟里', '绳梯脚'), ('绳梯脚', '沟东脚'), ('沟东脚', '桥东头'), ('桥东头', '下街西口'))
EAST = joinp(('下街东口', '窑口'), ('窑口', '通风井口'), ('通风井口', '坡顶'), ('坡顶', '坑西沿'), ('坑西沿', '坑里洞口'), ('坑里洞口', '坑底'), ('坑底', '坑东沿'), ('坑东沿', '瓜棚梯脚'), ('瓜棚梯脚', '瓜地口'), ('瓜地口', '东边'))
SURF = [(-2100, WEST[0][1])] + WEST + [tuple(p) for p in STREET[1:-1]] + EAST + [(4200, EAST[-1][1])]
CAVE_W = pth('沟东脚', '水洞口'); CAVE_E = joinp(('旧土洞口', '老窑井脚'), ('老窑井脚', '旧土洞东'), ('旧土洞东', '坑里洞口')); CAVE_ALL = CAVE_W + [tuple(p) for p in CAVE[1:-1]] + CAVE_E
STEPS = [((-120, 555), (-10, 402), 18)] + [(a, b, round(abs(b[1] - a[1]) / 9)) for a, b in zip(EAST, EAST[1:]) if a[0] >= 3119 and b[0] <= 3763 and abs(b[1] - a[1]) > 60]      # 踩着台阶走的几段：左右两头、几级
SHAI = pth('晒场口', '坡顶'); STAIR = pth('上街东口', '窑口')      # 晒场的坡顶；街尾土坡 (1600,180)→(1778,392)
KILN = (1822, 2448); DUMP = (2592, 3062); DOME = (1912, 2098, 490); VENT = 2030
RECT = dict(sand_zhenxi=(-1960, 0, 1960, 680), sand_yaopo=(1440, -270, 1660, 950), sand_tukeng=(3100, 220, 940, 560), sand_tu_xi=(-1960, 680, 1960, 100), sand_tu_zhong=(0, 540, 1440, 240), sand_tu_dong=(1440, 680, 1660, 100), sand_lan_xi=(-2060, 0, 100, 780), sand_lan_dong=(4040, 220, 100, 560))
def surf(x): return line_at(SURF, x)
SHIP = (round(N2['飞船'][0]) - 92, round(N2['飞船'][1]) + 4 - 54)      # 飞船左上角：舱门正中（图里第 92 列）对着落点
def ground(xs):                                         # 每一列脚下是第几行：台阶那几段是一级一级的，别处顺着线走
    g = np.round(surf(xs))
    for (x0, y0), (x1, y1), n in STEPS: i = np.floor((xs - x0) / (x1 - x0) * n); q = (xs >= x0) & (xs < x1); g = np.where(q, np.round(y0 + (y1 - y0) * (i + .5) / n), g)
    return g
def cavef(x): return line_at(CAVE_ALL, x)
def cavetop(x): return cavef(x) - 68 + 4.2 * wave(x, 63, 201) + 2.6 * wave(x, 21, 202) + 1.5 * wave(x, 8, 203) + .8 * wave(x, 3, 204) - 4 * bumpx(x, 600, 1160, 40)
def domey(x): t = np.clip((x - DOME[0] - 93) / 93, -1, 1); return DOME[2] + 60 * (1 - np.sqrt(1 - t * t))
def dip(x): return 7 * wave(x, 310, 3) + 3 * wave(x, 97, 4) + 1.3 * wave(x, 23, 5) + .7 * wave(x, 7, 6)      # 台地的土层起伏，和 崖.py 一样
def hollow(X, Y, G):                                    # 剖面上挖空的地方：西口、旧土洞、老窑、通风井
    R, F = cavetop(X), np.round(cavef(X)); h = np.zeros(X.shape, bool); U = np.where((X > 3236) | (X < 0), np.maximum(G + 11, surf(X) + 8), surf(X) + 13)
    h |= (X > -114) & (X < 3298) & (Y > np.maximum(R, U)) & (Y < F)      # 「槐树下」那一段也算空的，不然两头的影子会多出一道竖边
    h |= (X > DOME[0]) & (X < DOME[1]) & (Y > domey(X)) & (Y < F); h |= (np.abs(X - VENT) < 11) & (Y > G + 5) & (Y < 512); return h
def save_layer(im, x0, y0, name): im = im if isinstance(im, Image.Image) else Image.fromarray(im); LY.mkdir(parents=True, exist_ok=True); im.save(LY / f'{name}.png'); (LY / f'{name}.json').write_text(json.dumps([x0, y0]))
def load_layer(name): return Image.open(LY / f'{name}.png').convert('RGBA'), json.loads((LY / f'{name}.json').read_text())
def chunked(fn, x0, x1, y0, y1, pad=44):                # 多算一圈再裁掉，切口两边的影子才接得上
    S = Relief(x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad, base=400); a = fn(S); return a[pad:-pad, pad:-pad]
