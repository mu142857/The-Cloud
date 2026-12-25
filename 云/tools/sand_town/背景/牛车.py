"""赶集路上的牛车队：只有剪影，不画人。→ 背景/牛车一|二|三.png（各 4 帧横排，脸朝左）和 件.json"""
from 画 import *
OX = ['h..h...............', '.hh................', 'mmmm...llllllll....', 'mmmmmlllmmmmmmmml..', 'mdmmmmmmmmmmmmmmmm.', '.mmdmmmmmmmmmmmmmmt', '...ddmmmmmmmmmmmdmt', '.....dmmmmmmmmmdd.t', '.....ddddddddddd...']
LEG = [((5, 0), (8, 1), (13, 1), (16, 0)), ((6, 0), (7, 0), (14, 0), (15, 0)), ((7, 1), (6, 0), (15, 0), (14, 1)), ((6, 0), (8, 0), (13, 0), (15, 0))]      # 每条腿 (第几列, 抬没抬)
P = dict(h=(.44, .03, 40), l=(.60, .045, 48), m=(.47, .045, 36), d=(.38, .04, 28), t=(.42, .04, 30), w=(.50, .035, 50), W=(.62, .04, 60), j=(.58, .095, 38), J=(.68, .08, 46), s=(.79, .02, 80), S=(.88, .015, 84), c=(.72, .045, 66), C=(.82, .04, 76))
FW, FH = 52, 24
def frame(kind, f):
    im = np.zeros((FH, FW, 4), np.uint8); px = lambda x, y, k: im.__setitem__((int(y), int(x)), (*from_lch(*P[k])[:3], 255)) if 0 <= x < FW and 0 <= y < FH else None; g = FH - 1; b = [0, 0, 0, 1][f]
    for j, row in enumerate(OX): [px(i, g - 12 + j + (b if i > 4 or j > 1 else 0) * 0 + (1 if f in (1, 2) and i < 5 else 0), k) for i, k in enumerate(row) if k != '.']
    for i, (x, up) in enumerate(LEG[f]): [px(x, g - 3 + q, 'd' if i % 2 else 'm') for q in range(4 - up)]
    [px(x, g - 6, 'w') for x in range(17, 29)]                                    # 车辕
    x0, x1, by = 26, 49, g - 7; [px(x, by, 'W') for x in range(x0, x1)]; [px(x, by + 1, 'w') for x in range(x0, x1)]; cx, cy, r = 38, g - 4.5, 4.6
    for y in range(FH):
        for x in range(FW):
            d = math.hypot(x - cx, y - cy)
            if r - 1.1 < d <= r: px(x, y, 'd')
            elif d < 1.2: px(x, y, 'W')
            elif d <= r - 1.1 and abs(math.sin(2 * (math.atan2(y - cy, x - cx) + f * math.pi / 8))) < .30: px(x, y, 'w')
    if kind == 0:                                       # 罐子，用绳子拢着
        for jx, w, h in ((29, 3, 6), (35, 3.4, 8), (41, 3, 6), (46, 2.4, 5)):
            for y in range(h):
                q = w * (.62 if y == h - 1 else .5 if y == h - 2 else 1 if 1 <= y <= h - 3 else .75); [px(x, by - 1 - y, 'J' if x < jx - q * .2 else 'j') for x in range(round(jx - q), round(jx + q) + 1)]
    if kind == 1:                                       # 盐袋
        for jx, y0 in ((30, 0), (36, 0), (42, 0), (33, 3), (39, 3), (45, 0), (36, 6)):
            for y in range(4): [px(x, by - 1 - y0 - y, 'S' if y > 1 and x < jx + 1 else 's') for x in range(jx - (3 if 0 < y < 3 else 2), jx + (4 if 0 < y < 3 else 3))]
    if kind == 2:                                       # 圆布篷
        for x in range(x0 + 1, x1 - 1): t = (x - 37.5) / 11.5; h = round(12 * math.sqrt(max(0, 1 - t * t)) ** .7); [px(x, by - 1 - y, 'C' if y > h * (.45 + .03 * (x - 30)) and x < 43 else 's' if (x - 31) % 6 == 0 and y > 1 else 'c') for y in range(h)]
    return im
def main():
    t = .27; J = []
    for i, n in enumerate(('牛车一', '牛车二', '牛车三')): save(haze(np.concatenate([frame(i, f) for f in range(4)], 1), t), n)
    (BGD / '件.json').write_text(json.dumps({'说明': '放在那一层图的后面一点点（同一层速度）。x、y 是这一层图里的坐标，y 是脚底；沿着路走，路的高低查 路.json。脸朝左，往右走要翻过来。', '件': [{'名': n, '层': '中景', '帧宽': FW, '帧高': FH, '帧数': 4, '毫秒': 240, '像素每秒': 5, '例x': x, '翻': fl} for n, x, fl in (('牛车一', 296, 0), ('牛车三', 356, 0), ('牛车二', 420, 0), ('牛车三', 2150, 1), ('牛车一', 2290, 1))]}, ensure_ascii=False, indent=1))
if __name__ == '__main__': main()
