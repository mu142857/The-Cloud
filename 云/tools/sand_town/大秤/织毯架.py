"""桥洞中段的中景（sand-things）：立在木廊上的大织毯架。经线透着天光，毯子织了一半，左边比右边织得高。
  python3 -B 织毯架.py 看|交      放在镇坐标 x 7392～7506，廊面 y 638；八格一圈，挂着的线团和垂着的线头在晃"""
from 动 import *; from 底 import _blur; from 余 import 染
存 = CLOUD / 'art/sand_town/桥洞/织毯架'; CX, 地y = 120, 200; 框 = (56, 106, 184, 204); 放 = (7448 - 64, 638 - 94)      # 格 128×98，脚底正中在格里 (64,94)
毯色 = dict(红=(100, 52, 45), 深红=(76, 40, 37), 赭=(150, 102, 62), 米=(182, 146, 106), 褐=(64, 43, 37), 橄=(86, 80, 57))
左x, 右x = CX - 38, CX + 34; 顶线, 底线 = 地y - 78, 地y - 13
织到 = lambda x: 地y - 52 + (0 if x < CX - 8 else 2 if x < CX + 6 else 6 if x < CX + 18 else 9)      # 坐在左边织的，右边落后几行
def 架():
    s = 板(301); y0 = 地y
    s.tube([(CX - 45, y0 + 1), (CX - 44, y0 - 40), (CX - 45.6, y0 - 86)], 7.4, 6.2, 木, 10, .02, rough=.12); s.tube([(CX - 45.4, y0 - 80), (CX - 50, y0 - 88)], 4, 2.6, 木, 9, .02, rough=.1)      # 左边那根是带杈的树干
    s.plank(CX + 40.4, y0 + 1, CX + 41.4, y0 - 85, 7, 木, 10, .05); s.tube([(CX + 36.6, y0 - 20), (CX + 41, y0 - 18.6), (CX + 45.4, y0 - 20)], 2.2, None, 绳, 18, .08, twist=3); s.tube([(CX + 36.6, y0 - 17), (CX + 41, y0 - 15.6), (CX + 45.4, y0 - 17)], 2.2, None, 绳, 18, .04, twist=3); s.plank(CX + 45, y0 + 1, CX + 44.4, y0 - 30, 4, 木, 8, -.03)      # 右边那根接过，旁边绑了一条夹板
    s.tube([(CX - 52, y0 - 80.6), (CX, y0 - 79.4), (CX + 49, y0 - 81)], 7, 6.6, 木, 16, .06, rough=.08); [s.tube([(x, y0 - 84.4), (x + 1.4, y0 - 80), (x, y0 - 76.4)], 1.9, None, 绳, 21, .08, twist=3) for x in (CX - 46, CX - 43, CX + 39, CX + 42)]
    m = s.tube([(CX - 40, y0 - 9), (CX + 36, y0 - 9)], 10, None, 布米, 15, -.16); s.tube([(CX - 51, y0 - 9), (CX - 40, y0 - 9)], 5, None, 木, 16, -.06); s.tube([(CX + 36, y0 - 9), (CX + 48, y0 - 9)], 5, None, 木, 16, -.06); s.plank(CX + 47, y0 - 16, CX + 50, y0 - 2, 2.8, 木, 20, .10)      # 底下的轴：织好的卷在上头，别着一根棍子不让它松
    for d in (-47, 41): s.plank(CX + d - 9, y0 - .6, CX + d + 9, y0 - .6, 3.6, 木, 13, .02)
    return 照(s, 边=1.)
def 卷(a):      # 底下那卷毯子露在外头的花边
    m = np.zeros((H, W), bool); m[地y - 13:地y - 4, 左x - 1:右x + 2] = True; l = a[..., :3].astype(float).mean(-1)
    for y in range(地y - 13, 地y - 4):
        k = [('深红', 1.0), ('赭', 1.0), ('红', 1.0), ('红', .95), ('米', .8), ('深红', .95), ('红', .8), ('褐', .9), ('褐', .8)][y - 地y + 13]
        for x in range(左x - 1, 右x + 2): c = np.array(毯色['赭'] if k[0] == '红' and (x + y) % 8 < 2 else 毯色[k[0]]) * k[1] * .74; a[y, x] = (*c.astype(int), 255)
罐 = """..#####..
...###...
..#####..
.#######.
#########
##o#o#o##
#########
.#######.
..#####..
..#####..""".split()
蜥 = """...##....##.......
....#.....#......#
.###########....#.
#o###########..##.
.##############...
....#.....#.......
...##....##.......""".split()
云 = """.....###.....
...#######...
.###########.
#############""".split()
def 毯(a):
    """从下往上：一排罐子、两只趴着的蜥蜴、一排云，再起一排罐子，才织了个底。都是织得出来的样子：一格一格的台阶，没有斜线。顶上几行往一边错了一格。"""
    r = np.random.default_rng(5); 排 = ((3, 罐, 15, 5, '红', '米', '赭'), (16, 蜥, 31, 7, '褐', '赭', '米'), (26, 云, 16, 1, '橄', '米', '米'), (33, 罐, 15, 12, '红', '米', '赭'))      # 从第几行起、花样、隔多宽、起头、底、花、点
    for x in range(左x, 右x + 1):
        for y in range(织到(x), 地y - 13):
            v = 地y - 14 - y; e = min(x - 左x, 右x - x); c = '深红'
            if e < 2: c = '褐'
            elif e < 5: c = '赭' if (v // 2 + (e > 3)) % 3 == 0 else '深红'
            elif v in (0, 1, 14, 24, 31): c = '赭'
            else:
                for v0, 花, 隔, 起, 底_, 色_, 点 in 排:
                    if not v0 - 1 <= v < v0 + len(花) + 1: continue
                    i = x - 左x - 5 - 起 + (v > 19); 只 = i // 隔; i %= 隔; k = len(花) - 1 - (v - v0); c = 底_
                    if 0 <= k < len(花) and i < len(花[0]) and 0 <= 只 * 隔 + len(花[0]) + 起 <= 63: t = 花[k][len(花[0]) - 1 - i if 只 % 2 and 花 is 蜥 else i]; c = 底_ if t == '.' else 点 if t == 'o' else 色_
            q = np.array(毯色[c], float) * (1.0 + .05 * ((x + y) % 2) + .10 * (y <= 织到(x) + 1) - .10 * (v < 3)); q = q * (.92 if r.random() < .07 else 1); a[y, x] = (*np.clip(q, 0, 255).astype(int), 255)
def 经线(a, t):
    """一根隔两格。背后是太阳，线是亮的，粗细看得见；几根松了，风一过先动。"""
    for n, x in enumerate(range(左x, 右x + 1, 3)):
        松 = n % 7 == 3
        for y in range(顶线, 织到(x)):
            p = (y - 顶线) / (织到(x) - 顶线); dx = round(1.5 * math.sin(math.pi * p) * math.sin(2 * math.pi * t + n)) if 松 else 0; c = np.array((214, 176, 126) if (y + n * 5) % 9 else (242, 214, 166)) * (.80 if y < 顶线 + 4 else 1.); a[y, x + dx] = (*c.astype(int), 255)
    y = 地y - 66; s = 板(303); s.tube([(CX - 43, y + .6), (CX + 39, y - .6)], 2.8, None, 木, 24, .08); s.tube([(CX - 40, y + 8), (CX + 36, y + 7)], 1.8, None, 木, 23, .02); b = 照(s, 边=.8); m = b[..., 3] > 0; a[m] = b[m]      # 提线的杆和一根分线的细棍
    for n, x in enumerate(range(左x, 右x + 1, 6)): [a.__setitem__((y + k, x + (k in (2, 3))), (226, 186, 134, 255)) for k in range(-2, 7) if n % 5 != 4 or k < 3]
def 零碎(a, t):
    """右边杆上挂着四绞染好的线，颜色跟桥东头晾着的是一家。矮凳空着，坐的人另放。筐里几团线。"""
    s = 板(305); 摆 = lambda i, L: L * .11 * math.sin(2 * math.pi * t + i * .9)
    for i, (x, l, c) in enumerate(((CX + 51, 22, 席), (CX + 59, 31, 锈铁), (CX - 52, 19, 席))):
        y = 地y - 78 if x > CX else 地y - 80; d = 摆(i, l); s.tube([(x, y), (x + d * .3, y + 6)], 1.3, None, 绳, 12, .06); s.tube([(x + d * .3 - 1.5, y + 6), (x + d * .7 - 2.6, y + l * .6), (x + d - 1.2, y + l)], 3, 2.6, c, 13, .06, twist=2.4); s.tube([(x + d * .3 + 1.3, y + 6), (x + d * .7 + 2.4, y + l * .6), (x + d + 1.2, y + l)], 3, 2.6, c, 14, .12, twist=2.4); s.tube([(x + d * .3 - 2.4, y + 7.4), (x + d * .3 + 2.4, y + 7.4)], 1.8, None, 绳, 18, .10)
    s.tube([(CX + 41, 地y - 80), (CX + 61, 地y - 79)], 3.2, 2.4, 木, 11, .04); s.plank(CX - 32, 地y - 9.4, CX - 8, 地y - 9.8, 3.6, 席, 40, .16); [s.plank(CX + x, 地y - 8, CX + x + d, 地y + 1, 2.8, 席, 38, -.02) for x, d in ((-28, -1.4), (-12, 1.4))]
    s.pot(CX + 19, 地y - 11, [(0, 7.6), (4, 7.2), (8, 6.2), (11, 5.4)], 席, 40, .04, 1.2, dark=False); [s.stone(CX + 19 + x, 地y - 11.6 + y, q, q, 3, c, 39 + z, .08, 2, .05) for x, y, q, c, z in ((-4, -1, 3.8, 酒, 0), (3.4, -1.6, 4.2, 锈铁, 1), (-.4, -4.4, 3.6, 席, 2))]; b = 照(s, 边=.9); m = b[..., 3] > 0; a[m] = b[m]
    for k, (x, l) in enumerate(((CX + 9, 9), (CX - 6, 6))):      # 织到一半甩出来的线头
        for j in range(l): a[织到(x) + 2 + j, x + round(摆(k + 4, j * 1.4))] = (*毯色['米' if k else '赭'], 255)
@lru_cache(None)
def 图(i):
    t = i / 8; 木_ = 架(); a = np.zeros((H, W, 4), np.uint8); 经线(a, t); 毯(a); m = 木_[..., 3] > 0; a[m] = 木_[m]; 卷(a); 零碎(a, t); return Image.fromarray(a).crop(框)
坐 = 7428, 638 - 11
def 路人(号, 格):
    n = f'sand_crowd_{号:02d}'; c = json.loads((STEAM / f'art/patrol/{n}/{n}.json').read_text())['cols']; return Image.open(STEAM / f'art/patrol/{n}/{n}.png').convert('RGBA').crop((格 % c * 80, 格 // c * 68, 格 % c * 80 + 80, 格 // c * 68 + 68))
def 场(时, 镜=(7200, 433), i=0, 人=7430, 燕=True):
    a = Image.open(试 / f'桥_{时}.png').convert('RGBA'); q = 图(i); a.alpha_composite(Image.fromarray(染(q)) if 时 == 'evening' else q, (放[0] - 镜[0], 放[1] - 镜[1]))
    for 号, 格, x, y in ((7, (5, 5, 6, 7, 7, 8, 8, 6)[i % 8], *坐), (18, 0, 7528, 638)): q = 路人(号, 格); a.alpha_composite(Image.fromarray(染(q)) if 时 == 'evening' else q, (x - 36 - 镜[0], y - 63 - 镜[1]))
    if 人: sys.path.insert(0, str(CLOUD / 'art/sand_town/主角/_design')); import hide_sim as HS; h = HS.Hero(lambda x, y: y >= 638, 人, 637, 1); [h.step(1 / 60) for _ in range(30)]; b = Image.fromarray(染(h.paint(.1)) if 时 == 'evening' else h.paint(.1)); a.alpha_composite(b, (round(人) - 92 - 镜[0], 637 - 100 - 镜[1]))
    return a.convert('RGB')
if __name__ == '__main__':
    if sys.argv[1] == '看':
        o = Image.new('RGB', (1920, 1080 + 588), (236, 196, 160)); [o.paste(场(t, 人=p).resize((960, 540), 0), (960 * i, 540 * j)) for i, (t, p, j) in ((0, ('noon', None, 0)), (1, ('noon', 7506, 0)), (0, ('evening', None, 1)), (1, ('noon', 7420, 1)))]; g = 图(0).resize((768, 588), 0); o.paste(g, (0, 1080), g); g = 图(3).resize((768, 588), 0); o.paste(g, (900, 1080), g); o.save(试 / 'q.png')
    if sys.argv[1] == '交':
        存.mkdir(parents=True, exist_ok=True); L = [图(i) for i in range(8)]; o = Image.new('RGBA', (128 * 8, 98)); [o.paste(q, (128 * i, 0)) for i, q in enumerate(L)]; o.save(存 / '织毯架.png')
        (存 / '织毯架.json').write_text(json.dumps(dict(_说明='织毯架.py 交 生成。镇坐标；八格一圈，每格 0.18 秒。在她后头，跟茶棚同一层', at=list(放), size=[128, 98], cells=8, 每格秒=.18, 脚底=[7448, 638], 占廊面=[7396, 7500], 织的人=dict(谁='sand_crowd_07', 脚=list(坐), 朝=1, 动作='haggle', 层='在架子前头'), 拿掉='木廊的麻袋', 不站人=[7370, 7502]), ensure_ascii=False, indent=1))
        o = Image.new('RGB', (1920, 1080 + 392), (24, 18, 18)); [o.paste(场(t, 人=p).resize((960, 540), 0), (960 * i, 540 * j)) for i, t, p, j in ((0, 'noon', None, 0), (1, 'noon', 7516, 0), (0, 'evening', None, 1), (1, 'evening', 7430, 1))]; g = 场('noon', 人=None).convert('L').resize((120, 68), Image.BOX).resize((692, 392), 0); o.paste(g.convert('RGB'), (0, 1080)); o.paste(场('noon', 人=None).crop((172, 100, 332, 230)).resize((480, 390), 0).convert('RGB'), (720, 1080)); o.paste(场('noon', 人=None).crop((180, 108, 300, 206)).resize((480, 392), 0), (1220, 1080)); o.save(存 / '拼_中午傍晚_去色.png')
        F = [场('noon', i=i % 8, 人=None).crop((90, 60, 330, 210)) for i in range(8)]; pal = F[0].quantize(255, dither=0); F = [q.resize((960, 600), 0).quantize(palette=pal, dither=0) for q in F]; F[0].save(存 / '晃.gif', save_all=True, append_images=F[1:], duration=180, loop=0)
