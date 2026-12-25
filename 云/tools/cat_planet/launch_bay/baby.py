"""胶囊和里面的猫耳宝宝。一只胶囊 22×36，拆成三张：

    back   玻璃后壁的颜色（半透明）
    baby   宝宝（襁褓 + 脸 + 耳朵），可以单独拿出来做「装进去」的动画
    front  玻璃前壁的反光、哈气、上下盖子、封签和吊牌

宝宝是一格一格摆的，不是形状堆出来的。十个宝宝每个的毛色、耳朵怎么被压、
表情、襁褓都不一样。胶囊小一号：头把玻璃筒撑满，两边脸贴平，耳朵被盖子压折。
"""
import numpy as np
from kit import ramp, oklch

CW, CH = 22, 36

SKIN = ramp((.66, .085, 32), (.77, .07, 45), (.86, .055, 58), (.92, .04, 68), (.955, .025, 78))
PINK = oklch(.74, .11, 12)
PINKD = oklch(.62, .12, 8)
EYE = oklch(.30, .04, 320)
MOUTH = oklch(.48, .10, 15)
TEAR = oklch(.86, .06, 215)
CAP = ramp((.50, .05, 30), (.62, .06, 60), (.74, .07, 78), (.84, .07, 88), (.92, .05, 95))
CAPY = ramp((.52, .10, 55), (.64, .125, 70), (.76, .14, 84), (.86, .13, 94))
GLASS_L = oklch(.93, .035, 200)
GLASS_R = oklch(.62, .05, 225)
GLINT = oklch(.975, .012, 190)
PAPER = ramp((.66, .04, 55), (.80, .04, 75), (.91, .03, 90))
INK = oklch(.42, .05, 300)


def hair(L0, C, h, dh=0):
    return ramp((L0 - .16, C * .9, h - 18 + dh), (L0, C, h), (L0 + .13, C * .85, h + 10))


BABIES = [
    # 名字, 毛色, 耳朵(左,右), 眼睛, 嘴, 襁褓色相, 花样, 其他
    dict(id='橘', hair=hair(.68, .12, 62), ears=('fold', 'up'), eyes='sleep', mouth='drool', wrap=195, pat='dots', marks='tabby'),
    dict(id='灰', hair=hair(.62, .03, 255), ears=('flat', 'flat'), eyes='sleep', mouth='paci', wrap=350, pat='stripe'),
    dict(id='白', hair=hair(.90, .015, 90), ears=('up', 'fold'), eyes='open', mouth='w', wrap=95, pat='plain', paw=True),
    dict(id='黑', hair=hair(.36, .03, 290), ears=('up', 'flat'), eyes='sleep', mouth='w', wrap=20, pat='dots'),
    dict(id='三花', hair=hair(.90, .02, 85), ears=('flat', 'fold'), eyes='squeeze', mouth='w', wrap=150, pat='plain', marks='calico', lean=-1),
    dict(id='暹罗', hair=hair(.82, .04, 75), ears=('fold', 'fold'), eyes='sleep', mouth='yawn', wrap=260, pat='stripe', marks='points'),
    dict(id='粉', hair=hair(.74, .09, 355), ears=('up', 'up'), eyes='sleep', mouth='blep', wrap=85, pat='dots', flip=True),
    dict(id='虎斑', hair=hair(.55, .06, 55), ears=('fold', 'flat'), eyes='sleep', mouth='w', wrap=225, pat='plain', marks='tabby', furry=True, lean=1),
    dict(id='紫', hair=hair(.66, .07, 305), ears=('flat', 'up'), eyes='peek', mouth='w', wrap=60, pat='stripe'),
    dict(id='金', hair=hair(.84, .09, 92), ears=('up', 'fold'), eyes='cry', mouth='frown', wrap=180, pat='plain'),
]


class Spr:
    def __init__(s, w=CW, h=CH):
        s.a = np.zeros((h, w, 4), np.uint8)

    def px(s, x, y, c, al=255):
        if 0 <= x < s.a.shape[1] and 0 <= y < s.a.shape[0]:
            s.a[y, x] = (*[int(v) for v in c[:3]], al)

    def run(s, y, x0, x1, c, al=255):
        for x in range(x0, x1 + 1):
            s.px(x, y, c, al)

    def box(s, x0, y0, x1, y1, c, al=255):
        for y in range(y0, y1 + 1):
            s.run(y, x0, x1, c, al)

    def has(s, x, y):
        return 0 <= x < s.a.shape[1] and 0 <= y < s.a.shape[0] and s.a[y, x, 3] > 0


EAR_ROWS = {   # 左耳，每行 (y, x0, x1)；右耳照镜子
    'up':   [(11, 2, 7), (10, 2, 7), (9, 2, 6), (8, 3, 5), (7, 3, 5), (6, 3, 4)],
    'fold': [(11, 2, 7), (10, 2, 7), (9, 2, 7), (8, 3, 8), (7, 5, 8)],
    'flat': [(11, 1, 7), (10, 1, 6), (9, 1, 4), (8, 1, 2)],
}
EAR_IN = {
    'up':   [(10, 4, 5), (9, 4, 5), (8, 4, 4)],
    'fold': [(10, 4, 5), (9, 4, 4)],
    'flat': [(10, 3, 4)],
}
HEAD_ROWS = [(12, 4, 17), (13, 2, 19)] + [(y, 1, 20) for y in range(14, 22)] + [(22, 2, 19), (23, 4, 17)]


def make_baby(b):
    s = Spr()
    Hr = b['hair']
    mir = lambda x: CW - 1 - x
    lean = b.get('lean', 0)
    wrapR = ramp((.52, .07, b['wrap'] - 20), (.66, .075, b['wrap'] - 8), (.78, .07, b['wrap']), (.88, .05, b['wrap'] + 8), (.94, .03, b['wrap'] + 14))

    # ---- 襁褓：把玻璃筒下半截塞满
    for y in range(22, 32):
        for x in range(1, 21):
            lv = 2
            if x <= 2:
                lv = 3
            if x >= 18:
                lv = 1
            # 一道斜的褶子，褶子下面那片压在里面，暗一档
            fold = 24 + (x - 1) * 5 // 19
            if y == fold:
                lv = max(0, lv - 1)
            elif y > fold and x > 6:
                lv = max(1, lv - 1) if y - fold < 3 else lv
            if y >= 30:
                lv = max(0, lv - 1)
            s.px(x, y, wrapR[lv])
    # 领口：翻出来的一圈亮边，绕着下巴
    for x in range(3, 19):
        d = abs(x - 10.5)
        y = 24 - int(d // 3.2)
        s.px(x, y, wrapR[4]); s.px(x, y - 1, wrapR[3]) if y - 1 >= 22 else None
    if b['pat'] == 'dots':
        for (x, y) in [(4, 27), (9, 29), (14, 28), (6, 30), (16, 26), (11, 26)]:
            s.px(x, y, wrapR[4])
    elif b['pat'] == 'stripe':
        for x in (4, 8, 12, 16):
            for y in range(26, 32):
                if s.has(x, y) and (y + x) % 5 != 0:
                    s.px(x, y, wrapR[1] if x < 17 else wrapR[0])

    # ---- 耳朵（先画，头盖在上面）
    for side, kind in enumerate(b['ears']):
        dark = b.get('marks') == 'points'
        for (y, x0, x1) in EAR_ROWS[kind]:
            for x in range(x0, x1 + 1):
                xx = x if side == 0 else mir(x)
                lv = 1
                if side == 0 and x == x0:
                    lv = 2
                if side == 1 and x == x0:
                    lv = 0
                s.px(xx, y, (Hr[0] if dark else Hr[lv]))
        for (y, x0, x1) in EAR_IN[kind]:
            for x in range(x0, x1 + 1):
                s.px(x if side == 0 else mir(x), y, PINK if not dark else PINKD)
        if kind == 'fold':   # 折下来的耳尖：一小片背面，暗一档
            for (x, y) in [(6, 7), (7, 7), (8, 7), (7, 8), (8, 8)]:
                s.px(x if side == 0 else mir(x), y, Hr[0])
            s.px(5 if side == 0 else mir(5), 7, Hr[2] if not dark else Hr[1])

    # ---- 头：把筒撑满，两边贴平
    for (y, x0, x1) in HEAD_ROWS:
        for x in range(x0, x1 + 1):
            lv = 2
            if x >= 19:
                lv = 1
            if y >= 22:
                lv = 1
            if x == 1 and 15 <= y <= 20:
                lv = 3                       # 左脸贴着玻璃，压白
            s.px(x, y, SKIN[lv])
    # 脸正中贴在玻璃上的那一片：压平、发白，边是硬的
    press = [(16, 8, 13), (17, 6, 15), (18, 5, 16), (19, 5, 16), (20, 6, 15), (21, 8, 13)]
    for (y, x0, x1) in press:
        for x in range(x0 + lean, x1 + lean + 1):
            s.px(x, y, SKIN[3])
    for (y, x0, x1) in [(18, 8, 13), (19, 8, 13)]:
        for x in range(x0 + lean, x1 + lean + 1):
            s.px(x, y, SKIN[4])
    if b.get('furry'):   # 毛脸的：嘴边一圈白毛
        for (y, x0, x1) in [(18, 6, 15), (19, 5, 16), (20, 6, 15), (21, 7, 14)]:
            for x in range(x0 + lean, x1 + lean + 1):
                s.px(x, y, (246, 240, 228))

    # ---- 头发 / 毛
    for (y, x0, x1) in HEAD_ROWS[:3]:
        for x in range(x0, x1 + 1):
            lv = 1 if x < 17 else 0
            if y == 12 and 6 <= x <= 12:
                lv = 2
            s.px(x, y, Hr[lv])
    bang = {'橘': [1, 2, 4, 5, 8, 9, 13, 14, 15, 19, 20], '灰': [1, 2, 3, 9, 10, 11, 12, 18, 19, 20], '白': [1, 5, 6, 7, 12, 13, 19, 20],
            '黑': [1, 2, 3, 4, 5, 6, 11, 16, 17, 18, 19, 20], '三花': [1, 2, 6, 7, 14, 15, 16, 20], '暹罗': [1, 2, 10, 11, 19, 20],
            '粉': [1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 19, 20], '虎斑': [1, 2, 3, 4, 17, 18, 19, 20],
            '紫': [1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 19, 20], '金': [1, 2, 7, 8, 9, 10, 15, 16, 20]}[b['id']]
    for x in bang:
        s.px(x, 15, Hr[1] if x < 17 else Hr[0])
    for x in (1, 20):                      # 鬓角
        for y in (16, 17):
            s.px(x, y, Hr[1] if x == 1 else Hr[0])
    if b['id'] in ('粉', '紫', '黑'):       # 长一点的刘海
        for x in bang[1:-1:2]:
            s.px(x, 16, Hr[1] if x < 17 else Hr[0])
    mk = b.get('marks')
    if mk == 'tabby':
        for (x, y) in [(8, 12), (8, 13), (10, 13), (10, 14), (11, 13), (11, 14), (13, 12), (13, 13), (3, 14), (18, 14)]:
            s.px(x, y, Hr[0])
    elif mk == 'calico':
        O = hair(.68, .12, 60); K = hair(.36, .03, 290)
        for (y, x0, x1) in [(12, 4, 9), (13, 2, 9), (14, 1, 8), (15, 1, 2)]:
            s.run(y, x0, x1, O[1])
        for (y, x0, x1) in [(12, 13, 17), (13, 14, 19), (14, 16, 20), (15, 19, 20), (16, 20, 20), (17, 20, 20)]:
            s.run(y, x0, x1, K[1])
        for (ey, ex0, ex1) in EAR_ROWS[b['ears'][1]]:
            for x in range(ex0, ex1 + 1):
                s.px(mir(x), ey, K[1])
        for (ey, ex0, ex1) in EAR_IN[b['ears'][1]]:
            for x in range(ex0, ex1 + 1):
                s.px(mir(x), ey, PINKD)
    elif mk == 'points':                    # 暹罗：脸中间一块深色
        D = hair(.50, .04, 50)
        for (y, x0, x1) in [(16, 9, 12), (17, 8, 13), (18, 8, 13)]:
            s.run(y, x0, x1, D[2])

    # ---- 眼睛
    def eye(kind, cx, flipx):
        f = (lambda dx: cx + dx) if not flipx else (lambda dx: cx - dx)
        if kind == 'sleep':
            for dx, dy in [(-1, 0), (0, 1), (1, 1), (2, 0)]:
                s.px(f(dx) if not flipx else cx + 1 - dx, 16 + dy, EYE)
        elif kind == 'happy':
            for dx, dy in [(-1, 1), (0, 0), (1, 0), (2, 1)]:
                s.px(cx + dx, 16 + dy, EYE)
        elif kind == 'squeeze':
            for dx, dy in [(-1, -1), (0, -1), (1, 0), (2, 0), (0, 1), (-1, 1)]:
                s.px(f(dx) + (1 if flipx else 0), 16 + dy, EYE)
        elif kind == 'open':
            s.box(cx, 15, cx + 1, 17, EYE); s.px(cx, 15, (250, 250, 246)); s.px(cx + 1, 17, oklch(.45, .06, 250))
    L, R_ = 5 + lean, 15 + lean
    k = b['eyes']
    if k == 'peek':
        eye('sleep', L, False); eye('open', R_, True)
    elif k == 'cry':
        eye('sleep', L, False); eye('sleep', R_, True)
        s.px(L + 2, 18, TEAR); s.px(L + 2, 19, TEAR); s.px(R_ - 1, 18, TEAR)
    else:
        eye(k, L, False); eye(k, R_, True)

    # ---- 鼻子和嘴（贴在玻璃上，压扁了）
    nx = 10 + lean
    s.run(18, nx - 1, nx + 2, PINK); s.px(nx, 18, PINKD); s.px(nx + 1, 18, PINKD)
    for x in (2, 3, 4, 5):                  # 两团脸蛋压在玻璃上：中间发白，下沿一道粉
        s.px(x + max(lean, 0), 18, SKIN[4]); s.px(mir(x) + min(lean, 0), 18, SKIN[4])
    for x in (2, 3, 4, 5):
        s.px(x + max(lean, 0), 19, PINK); s.px(mir(x) + min(lean, 0), 19, PINK)
    m = b['mouth']
    if m in ('w', 'drool'):
        for dx, dy in [(-1, 0), (0, 1), (1, 1), (2, 0)]:
            s.px(nx + dx, 20 + dy, MOUTH)
        if m == 'drool':
            s.px(nx + 3, 21, TEAR); s.px(nx + 3, 22, TEAR); s.px(nx + 3, 23, TEAR)
    elif m == 'paci':
        Y = CAPY
        s.box(nx - 1, 19, nx + 2, 21, Y[2]); s.run(19, nx - 1, nx + 2, Y[3]); s.px(nx, 20, Y[0]); s.px(nx + 1, 20, Y[0])
        s.px(nx - 2, 20, Y[1]); s.px(nx + 3, 20, Y[1])
    elif m == 'blep':
        s.run(20, nx - 1, nx + 2, MOUTH); s.px(nx, 21, PINK); s.px(nx + 1, 21, PINK); s.px(nx, 22, PINK)
    elif m == 'yawn':
        s.box(nx - 1, 19, nx + 2, 21, MOUTH); s.px(nx - 1, 19, SKIN[3]); s.px(nx + 2, 19, SKIN[3])
        s.run(21, nx, nx + 1, PINK); s.px(nx - 1, 21, SKIN[3]); s.px(nx + 2, 21, SKIN[3])
        s.px(nx - 1, 19, (250, 250, 246)); s.px(nx + 2, 19, (250, 250, 246))   # 两颗小尖牙
    elif m == 'frown':
        for dx, dy in [(-1, 1), (0, 0), (1, 0), (2, 1)]:
            s.px(nx + dx, 20 + dy, MOUTH)
    if b.get('furry'):
        for (x, y) in [(5, 19), (4, 20), (16, 19), (17, 20)]:
            s.px(x + lean, y, Hr[0])

    # ---- 一只按在玻璃上的小手：掌心压白，四颗肉垫
    if b.get('paw'):
        s.box(13, 24, 17, 28, SKIN[3]); s.run(23, 14, 16, SKIN[3]); s.run(29, 14, 16, SKIN[2])
        for (x, y) in [(13, 24), (17, 24)]:
            s.px(x, y, wrapR[3])
        for (x, y) in [(14, 24), (16, 24), (13, 25), (17, 25)]:
            s.px(x, y, PINK)
        s.box(14, 26, 16, 27, PINK); s.px(15, 28, PINK)

    if b.get('flip'):                       # 塞反了：头朝下
        s.a[6:32] = s.a[6:32][::-1].copy()
    return s.a


def make_shell(seal=False, tag=False, fog=None):
    """返回 (back, front)。seal = 盖了爪印封签；tag = 挂了去哪颗星球的吊牌；fog = 哈气的位置。"""
    bk, fr = Spr(), Spr()
    for y in range(5, 32):
        for x in range(1, 21):
            c, al = ((204, 232, 232), 64)
            if x >= 16:
                c, al = ((150, 186, 204), 92)
            if x >= 19:
                c, al = ((118, 152, 182), 120)
            if y <= 6:
                c, al = ((224, 242, 240), 84)
            bk.px(x, y, c, al)
    # 玻璃筒的两条边：左边吃光发亮，右边是一道深青
    for y in range(5, 32):
        fr.px(0, y, GLASS_L); fr.px(21, y, GLASS_R)
    # 反光：一道断开的竖条 + 右上一个小点 + 右下一片淡的
    for y in list(range(8, 15)) + [17, 18]:
        fr.px(2, y, GLINT, 235)
    for y in (8, 9, 10):
        fr.px(3, y, GLINT, 200)
    fr.px(18, 7, GLINT, 230); fr.px(18, 8, GLINT, 150); fr.px(17, 7, GLINT, 150)
    for y in range(24, 31):
        fr.px(19, y, (206, 236, 240), 70); fr.px(20, y, (206, 236, 240), 40)
    for x in range(4, 10):
        fr.px(x, 5, GLINT, 120)
    if fog:
        fx, fy = fog
        for (dy, x0, x1) in [(-1, -2, 1), (0, -3, 2), (1, -3, 2), (2, -2, 1)]:
            for x in range(fx + x0, fx + x1 + 1):
                if 1 <= x <= 20:
                    fr.px(x, fy + dy, (236, 244, 244), 110)
    # 上盖：圆顶
    for (y, x0, x1) in [(0, 8, 13), (1, 5, 16), (2, 2, 19), (3, 0, 21), (4, 0, 21)]:
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            lv = 3 if t < .28 else 2 if t < .62 else 1 if t < .9 else 0
            if y == 0 or (y == 1 and t < .5):
                lv = min(4, lv + 1)
            fr.px(x, y, CAP[lv])
    for x in range(0, 22):                  # 盖子的黄箍
        t = x / 21
        fr.px(x, 4, CAPY[3 if t < .25 else 2 if t < .6 else 1 if t < .9 else 0])
    fr.px(10, 0, CAP[4]); fr.px(4, 2, CAP[4]); fr.px(5, 2, CAP[4])
    # 下盖
    for (y, x0, x1) in [(32, 0, 21), (33, 0, 21), (34, 1, 20), (35, 3, 18)]:
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            lv = 3 if t < .25 else 2 if t < .6 else 1 if t < .9 else 0
            if y >= 34:
                lv = max(0, lv - 1)
            fr.px(x, y, CAPY[lv] if y == 32 else CAP[lv])
    fr.px(15, 34, oklch(.80, .11, 195)); fr.px(16, 34, oklch(.62, .09, 205))      # 一粒青色的小灯
    if seal:                                # 粉色爪印封签，盖歪了一点
        P, Pd = oklch(.70, .14, 8), oklch(.60, .14, 5)
        for (y, x0, x1) in [(25, 15, 19), (26, 14, 19), (27, 14, 19), (28, 14, 19), (29, 14, 19), (30, 15, 19)]:
            for x in range(x0, x1 + 1):
                fr.px(x, y, PAPER[2] if x < 19 else PAPER[1])
        for (x, y) in [(16, 28), (17, 28), (16, 29), (17, 29)]:
            fr.px(x, y, P)
        for (x, y) in [(15, 27), (16, 26), (18, 26), (18, 27)]:
            fr.px(x, y, Pd)
    if tag:                                 # 吊牌：绳子拴在盖子上，纸片垂在外面
        for (x, y) in [(20, 5), (21, 6), (21, 7)]:
            fr.px(x, y, INK)
    return bk.a, fr.a


def make_tag(k=0):
    """吊牌，贴在胶囊右边外侧 (x+21, y+8)。8×11：上面去哪，下面一个勾。"""
    t = Spr(8, 11)
    t.box(1, 0, 6, 10, PAPER[2]); t.run(10, 1, 6, PAPER[1]); t.box(6, 1, 6, 10, PAPER[1])
    t.px(1, 0, (0, 0, 0), 0); t.px(6, 0, (0, 0, 0), 0)
    t.px(3, 1, INK)
    for (y, x0, x1) in [(3, 2, 5), (5, 2, 4 + k % 2), (7, 2, 3 + k % 3)]:
        t.run(y, x0, x1, INK, 200)
    t.px(4, 9, oklch(.60, .14, 5)); t.px(5, 8, oklch(.60, .14, 5)); t.px(3, 8, oklch(.60, .14, 5))
    return t.a


def over(dst, src):
    """把 src 叠到 dst 上（都是 RGBA 小图）。"""
    out = dst.astype(float).copy()
    a = src[..., 3:4] / 255.
    out[..., :3] = dst[..., :3] * (1 - a) + src[..., :3] * a
    out[..., 3:4] = np.maximum(dst[..., 3:4], src[..., 3:4])
    return np.clip(out, 0, 255).round().astype(np.uint8)


for _i in range(8):          # 再凑八个：毛色、表情、襁褓错开来配
    _h, _f = BABIES[(_i * 3 + 1) % 10], BABIES[(_i * 7 + 4) % 10]
    BABIES.append(dict(_f, id=_h['id'], hair=_h['hair'], marks=_h.get('marks'), wrap=(_f['wrap'] + 110 + _i * 37) % 360,
                       ears=_f['ears'][::-1], flip=False, paw=False, pat=('plain', 'dots', 'stripe')[_i % 3]))


def capsule(i=None, seal=False, tag=False):
    """拼好的一整只（i = 第几个宝宝；None = 空胶囊）。"""
    fog = None
    if i is not None:
        b = BABIES[i % len(BABIES)]
        if b['mouth'] in ('yawn', 'w') and b['eyes'] != 'happy':
            fog = (10 + b.get('lean', 0), 22 if not b.get('flip') else 15)
    bk, fr = make_shell(seal, tag, fog)
    out = bk
    if i is not None:
        out = over(out, make_baby(BABIES[i % len(BABIES)]))
    return over(out, fr)


if __name__ == '__main__':
    import sys
    from PIL import Image
    n = 10
    sheet = np.zeros((CH + 8, (CW + 6) * (n + 1) + 6, 3), np.uint8)
    sheet[:] = (148, 150, 168)
    sheet[:, sheet.shape[1] // 2:] = (214, 206, 190)
    for i in range(n + 1):
        c = capsule(i if i < n else None, seal=i % 2 == 0, tag=False)
        x = 6 + i * (CW + 6); a = c[..., 3:4] / 255.
        reg = sheet[4:4 + CH, x:x + CW]
        sheet[4:4 + CH, x:x + CW] = (reg * (1 - a) + c[..., :3] * a).round().astype(np.uint8)
    Image.fromarray(sheet).resize((sheet.shape[1] * 5, sheet.shape[0] * 5), Image.NEAREST).save(sys.argv[1])
