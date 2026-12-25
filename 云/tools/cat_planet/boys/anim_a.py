"""职员的待机 8 帧（200 毫秒一帧），和蛇女的待机同倍数并排出一张动图。
呼吸：腰以上每 8 帧沉一格再回来；长发发梢和尾巴尖慢半拍地摆；第 6 帧眨眼。
用法：python3 anim_a.py 蛇女图 输出.gif"""
import sys, math
from kit import *
from a import A, PAL_A, glass

HAIR = [PAL_A[k] for k in 'HJj']


def frame(i):
    rows = [list(r) for r in A]
    if i == 6:                                   # 眨眼：睫毛落到下一行
        for x0 in (14, 21):
            for x in range(x0, x0 + 3):
                rows[10][x] = 'S'
            rows[11][x0], rows[11][x0 + 1] = 'E', 'E'
    im = grid([''.join(r) for r in rows], PAL_A)
    a = np.array(im)
    # 长发分束：束的边界顺着一条波浪往下走，发梢跟着帧摆
    for y in range(16, 34):
        sway = (y - 24) / 9 * math.sin(i / 8 * 2 * math.pi - .8) if y > 24 else 0
        for x in range(0, 13):
            if a[y, x, 3] and tuple(a[y, x, :3]) in HAIR:
                u = x + 1.4 * math.sin(y / 3.2) + sway
                k = int(math.floor(u)) % 3
                a[y, x, :3] = HAIR[(0, 1, 1)[k]] if (x + y) % 7 else HAIR[2]
    im = Image.fromarray(a)
    im = glass(im, (20, 9, 24, 12), PAL_A['G'], .42).copy()
    px = im.load(); px[25, 10] = (*PAL_A['c'], 255); px[25, 11] = (*PAL_A['Z'], 255)
    # 拆成三块再拼：腰以上（呼吸）、尾巴（摆）、其余
    W, H = im.size
    a = np.array(im)
    tail = np.zeros((H, W), bool); tail[34:, :10] = True
    upper = np.zeros((H, W), bool); upper[:29] = True
    out = Image.new('RGBA', (W + 2, H), (0, 0, 0, 0))
    def part(m):
        b = a.copy(); b[~m] = 0; return Image.fromarray(b)
    dy = 1 if i in (3, 4, 5) else 0
    t = math.sin(i / 8 * 2 * math.pi)
    tl = np.array(part(tail)); tl2 = np.zeros_like(tl)
    for y in range(34, H):                       # 越靠尾巴尖摆得越多
        dx = max(-1, min(1, int(round(t * max(0, (40 - y)) / 3.5))))
        tl2[y] = np.roll(tl[y], dx, 0) if dx <= 0 else np.roll(tl[y], dx, 0)
    canvas = Image.new('RGBA', (W + 2, H), (0, 0, 0, 0))
    canvas.alpha_composite(Image.fromarray(np.pad(tl2, ((0, 0), (1, 1), (0, 0)))), (0, 0))
    rest = part(~tail & ~upper); canvas.alpha_composite(rest, (1, 0))
    canvas.alpha_composite(part(upper), (1, dy))
    return canvas


if __name__ == '__main__':
    sn = Image.open(sys.argv[1]).convert('RGBA'); n = sn.width // 31
    K = 8; BG = (176, 196, 190, 255); out = []
    for i in range(8):
        f = frame(i); s = sn.crop((31 * (i % n), 0, 31 * (i % n) + 31, 50))
        c = Image.new('RGBA', (90, 60), BG)
        c.alpha_composite(f, (6, 56 - f.height)); c.alpha_composite(s, (52, 56 - 48))
        out.append(up(c, K).convert('P', palette=Image.ADAPTIVE, colors=128))
    out[0].save(sys.argv[2], save_all=True, append_images=out[1:], duration=200, loop=0)
