"""土坑湿印子洞口那层水（sand-things）：从洞顶的石头沿漫下来，薄薄一层，后头看得出是空的。
  python3 -B 洞口水.py 底图夹 看|交      底图 = town_map.py 屏 3320 420 拍的 坑_noon.png、坑_evening.png
→ art/sand_town/会动/洞口水.png（8 格循环）、洞口水_退.png（6 格）、洞口水.json。放在镇坐标，跟 冰砖.json 一样写"""
from 动 import *; from 余 import 染
夹 = Path(sys.argv[1]); 存 = CLOUD / 'art/sand_town/会动'; 角 = (3526, 522); 宽, 高 = 72, 74; 洞左, 洞右, 板y, 板底 = 3540 - 角[0], 3581 - 角[0], 561 - 角[1], 566 - 角[1]; 板左, 板右 = 3533 - 角[0], 3589 - 角[0]
亮, 中, 薄, 湿 = (240, 212, 172), (190, 154, 122), (126, 94, 80), (44, 20, 18)
滴列 = (板左 + 6, 板左 + 21, 板左 + 34, 板右 - 6)
def 洞顶():      # 每一列洞口从哪行开始：看底图里那块暗的
    a = np.asarray(Image.open(夹 / '坑_noon.png').convert('RGB')).astype(int); x0, y0 = 角[0] - 3320, 角[1] - 420; q = a[y0:y0 + 高, x0:x0 + 宽].sum(-1) < 84; return [next((y for y in range(4, 板y) if q[y, x] and q[min(y + 2, 板y - 1), x]), None) for x in range(宽)]
def 图(f, 退=0.):
    """f 第几格，退 0～1：1 = 只剩边上滴的几滴"""
    顶 = 洞顶(); a = np.zeros((高, 宽, 4), float); r = np.random.default_rng(11); 粗 = noise(宽, 3, 9, 2, 5)[1]; 细 = noise(宽, 3, 2.4, 2, 8)[1]; 粗 = (粗 - 粗.min()) / np.ptp(粗); 细 = (细 - 细.min()) / np.ptp(细); 相 = r.integers(0, 24, 宽)
    def 点(x, y, c, k):
        if 0 <= x < 宽 and 0 <= y < 高: o = a[y, x]; n = k + o[3] * (1 - k); o[:3] = (np.array(c) * k + o[:3] * o[3] * (1 - k)) / max(n, 1e-6); o[3] = n
    for x in range(板左 + 4, 板右 - 3):      # 板子底下的岩壁湿了一条，往下越来越窄
        长 = 板底 + 4 + 7 * 细[x // 3 * 3] + 20 * max(0, 1 - min(abs(x - q) for q in 滴列) / 5) ** .7; [点(x, y, 湿, .42 if y < 长 - 5 else .22) for y in range(板底, min(int(长) + 1, 高))]
    for x in range(洞左, 洞右 + 1):
        if 顶[x] is None: continue
        密 = .55 * 粗[x] + .45 * 细[x]; 有 = 密 > .16 + .95 * 退; t0 = 顶[x]
        for y in range(t0 - 6 + int(3 * 细[x]), t0): 点(x, y, 湿, .42)      # 石头沿上先湿了一圈
        if 有 and 密 > .5: [点(x, y, 中, .42) for y in range(t0 - 3, t0)]
        if not 有: continue
        for y in range(t0, 板y):
            v = (y - f * 3 - 相[x] - int(4 * 粗[x])) % 24; 往下 = (y - t0) / (板y - t0); 点(x, y, 薄, (.46 + .22 * 密) * (1 - .18 * 往下) + .14 * (y < t0 + 2))      # 一层薄的，后头的黑透得过来
            if v < 5 + 10 * 密 and 密 > .26: 点(x, y, 中, .34 if 1 < v < 4 + 8 * 密 else .18)
            if 2 <= v < 3 + 4 * 密 and 密 > .56 and (x + 相[x]) % 3: 点(x, y, 亮, .62)
    水 = [x for x in range(洞左, 洞右 + 1) if .55 * 粗[x] + .45 * 细[x] > .16 + .95 * 退]
    for x in range(板左 + 2, 板右 - 2):      # 落到板上：一道碎白，溅几点
        near = min((abs(x - q) for q in 水), default=99)
        if near < 3 and (x * 7 + f * 5) % 11 < 6: 点(x, 板y, 亮, .8)
        elif near < 8: 点(x, 板y, 中, .45)
    for k in range(9):
        x0 = 洞左 + 2 + (k * 17) % (洞右 - 洞左 - 3); p = ((f + k * 3) % 8) / 8
        if p < .62 and 水 and min(abs(x0 - q) for q in 水) < 2: q = p / .62; 点(round(x0 + (k % 3 - 1) * 4 * q), round(板y - 1 - (3 + k % 3) * 4 * q * (1 - q)), 亮, .9)
    for k, x in enumerate(滴列):      # 板边往下滴，两格攒着，六格落
        p = (f + k * 3) % 8; 1 <= p < 2 and 点(x, 板底, 亮, .8)
        if p >= 2: y = 板底 + 1 + int(.62 * (p - 1) ** 2); [点(x, y + j, 亮 if j else 中, .85) for j in range(2 if p < 5 else 3)]
    a[..., 3] *= 255; return Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8), 'RGBA')
def 漫(im, f):
    """水没退的时候不停在板上：贴着石头漫过去，一路淌下来，那条台沿藏在水和湿石头后头，看着就不是站人的地方（没抬开闸板也真的踩不到，sand_locks.json 的 洞口台）"""
    a = np.asarray(im).astype(float).copy(); r = np.random.default_rng(11); 粗 = noise(宽, 3, 9, 2, 5)[1]; 细 = noise(宽, 3, 2.4, 2, 8)[1]; 粗 = (粗 - 粗.min()) / np.ptp(粗); 细 = (细 - 细.min()) / np.ptp(细); 相 = r.integers(0, 24, 宽)      # 和 图() 同一套，水丝上下接得上
    块 = noise(宽, 高, 7, 4, 3); 块 = (块 - 块.min()) / np.ptp(块); 石 = [(52, 21, 20), (66, 28, 25), (82, 36, 29)]; 右石 = [(88, 38, 31), (104, 49, 37), (110, 54, 41)]; 边 = np.random.default_rng(5).integers(0, 3, 宽)
    a[板y, :] = 0
    for x in range(板左 - 1, 板右 + 3):
        for y in range(板y - (x < 洞左 or x > 洞右), 板底 + 1 + 边[x // 3]):
            if 0 <= x < 宽: a[y, x] = (*(石 if x <= 洞右 else 右石)[0 if 块[y, x] < .4 else 1 if 块[y, x] < .72 else 2], 255)
    for x in range(洞左, 洞右 + 1):
        密 = .55 * 粗[x] + .45 * 细[x]
        if 密 <= .16: continue
        底 = 板底 + 2 + int(26 * 密)
        for y in range(板y, min(底, 高)):
            v = (y - f * 3 - 相[x] - int(4 * 粗[x])) % 24; 剩 = min(1, (底 - y) / 12)
            L = [(薄, (.40 + .2 * 密) * 剩)]
            if v < 5 + 10 * 密 and 密 > .26: L.append((中, (.34 if 1 < v < 4 + 8 * 密 else .18) * 剩))
            if 2 <= v < 3 + 4 * 密 and 密 > .56 and (x + 相[x]) % 3: L.append((亮, .62 * 剩))
            for c, k in L: o = a[y, x]; n = k + o[3] / 255 * (1 - k); o[:3] = (np.array(c) * k + o[:3] * o[3] / 255 * (1 - k)) / n; o[3] = 255 * n
    return Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8), 'RGBA')
def 场(时, q, 水=True):
    a = Image.open(夹 / f'坑_{时}.png').convert('RGBA'); 水 and a.alpha_composite(Image.fromarray(染(q)) if 时 == 'evening' else q, (角[0] - 3320, 角[1] - 420)); return a.convert('RGB')
退格 = lambda i: 图(i % 8, (i + 1) / 6 * .86)
if __name__ == '__main__':
    if sys.argv[2] == '补':      # 没有底图夹也行：在 第 1 个参数（没漫过的那张）上只补台沿这一截
        q = Image.open(sys.argv[1]).convert('RGBA'); o = Image.new('RGBA', q.size); [o.paste(漫(q.crop((宽 * i, 0, 宽 * i + 宽, 高)), i), (宽 * i, 0)) for i in range(8)]; o.save(存 / '洞口水.png')
    if sys.argv[2] == '看':
        o = Image.new('RGB', (1560, 1240)); 裁 = lambda q: q.crop((190, 90, 294, 172)).resize((520, 410), 0)
        for i, q in enumerate((场('noon', 图(0)), 场('noon', 图(3)), 场('evening', 图(5)), 场('noon', 退格(1)), 场('noon', 退格(3)), 场('noon', 退格(5)))): o.paste(裁(q), (520 * (i % 3), 412 * (i // 3)))
        o.paste(场('noon', 图(0)).resize((720, 405), 0), (0, 830)); o.paste(场('noon', 图(0)).convert('L').resize((720, 405), 0).convert('RGB'), (740, 830)); o.save(试 / 'q.png')
    if sys.argv[2] == '交':
        L = [漫(图(i), i) for i in range(8)]; o = Image.new('RGBA', (宽 * 8, 高)); [o.paste(q, (宽 * i, 0)) for i, q in enumerate(L)]; o.save(存 / '洞口水.png'); T = [退格(i) for i in range(6)]; o = Image.new('RGBA', (宽 * 6, 高)); [o.paste(q, (宽 * i, 0)) for i, q in enumerate(T)]; o.save(存 / '洞口水_退.png')
        (存 / '洞口水.json').write_text(json.dumps([dict(layer='洞口水', pic='洞口水.png', at=list(角), size=[宽, 高], over=['cliff', 1], cells=8, look='new', sway=list(range(8)))], ensure_ascii=False, indent=1))
        F = [场('noon', q).crop((160, 70, 320, 180)).resize((800, 550), 0) for q in L * 2 + T + [T[-1]] * 2]; pal = F[0].quantize(255, dither=0); F = [q.quantize(palette=pal, dither=0) for q in F]; F[0].save(存 / '洞口水_动图.gif', save_all=True, append_images=F[1:], duration=100, loop=0)
