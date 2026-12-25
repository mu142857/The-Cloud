"""大耳朵的第二种收场：水滴在铃上一直响，它爬下来，把铃一口含住，不撒嘴了。铃在它耳朵里当、当、当，别的什么也听不见。
  python3 -B 大耳朵_铃.py 看 秒 秒 …  → 草稿    |  交  → art/sand_town/大耳朵/大耳朵_含住铃.gif
头一格接 爬下来 的最后一格。最后 12 格是一圈，1.2 秒一滴，一直放着。铃和绳子在游戏里另外画，这里的零件只有它自己。"""
import 大耳朵_动 as 动; from 大耳朵_动 import *
铃x, 绳顶, 铃y = 1166, 1908, 1962      # 绳子拴在崖沿底下，铃 11×13，左上角 (1161,1962)
圈起 = 44
def 含们(秒=5.6):
    """0 凑到铃边上 → .5 缩一下，歪着听 → 1.3 从底下一口含上去 → 2 铃在里头响，一哆嗦 → 3.2 又响，它趴稳了 → 4.4 起是循环"""
    O = []
    for i in range(int(秒 * 10)):
        t = i / 10; K = lambda *q: 键_(t, [(-1, q[0][1]), *q, (99, q[-1][1])]); u = (t - 圈起 / 10) % 1.2 if t >= 圈起 / 10 else 9.
        朝 = K((.1, 90), (.35, 78), (.8, 196), (1.15, 186), (1.4, 276), (1.55, 266), (1.7, 270)); 根 = np.array((K((.1, 1170), (.4, 1194), (.8, 1190), (1.15, 1194), (1.4, 1166), (99, 1166)), K((.1, 1947), (.4, 1950), (.8, 1990), (1.15, 1996), (1.4, 1986), (1.55, 1992), (2.4, 1992), (3.4, 1995))))
        响 = max([math.exp(-(t - a) * 5) for a in (2.0, 3.2) if t >= a] + [0.]) if t < 圈起 / 10 else math.exp(-u * 5); 晃 = 响 * (1 if i % 2 else -1); 根 = 根 + np.array((1.1 * 晃, .8 * 响))
        瘫 = K((2.4, 0), (3.4, 1)); 张 = K((0, 1), (.4, .75), (1.1, .7), (1.3, 1), (1.5, 0)) + .22 * 响 * (t > 1.6); 气 = math.sin(2 * math.pi * u / 1.2) if u < 2 else 0.
        l = np.linspace(0, 1, 90); 线 = np.stack([头末x + l * (118 + 4 * 瘫), np.full(90, 台)], 1); 壳心 = np.array((1250. + 1.6 * 晃 * (t < 3.7), 台 - 35 + .5 * 响))
        O.append(dict(线=线, 贴梯=[False] * 90, 壳心=壳心, 滚=6 * 响 * (t < 3.7) + 1.2 * 响, 根=根, 朝=朝 + 2.5 * 晃, 扁=K((1.1, .44), (1.5, .50)), 张=张, 抖=.02 + .03 * 响, 相=t * 2.2 if t < 圈起 / 10 else round(圈起 * .22) + u / 1.2 * 2, 直=0., 换=0, 原=(1100, 1876), 垂脖=8 * 瘫, 顺=0.))
    return O
铃图_ = Image.open(STEAM / 'art/newlook/junk/铜铃.png').convert('RGBA')
def 画铃(o, y, 口=None, 晃=0):
    """口：绳子到哪儿为止（含住以后铃看不见了）"""
    a = np.array(o); 止 = 铃y if 口 is None else 口
    for yy in range(绳顶, 止):
        if 0 <= yy - y < 270: a[yy - y, 铃x - 1000, :3] = (214, 178, 118) if yy % 4 else (142, 100, 62)
    o = Image.fromarray(a); 口 is None and 贴(o, np.array(铃图_), 铃x - 5 + 晃 - 1000, 铃y - y); return o
def 画含(t, q):
    y = 1827; o = 景(y).copy(); v, 原 = 藤图(藤线(0, 0, 1950), 3); 贴(o, v, 原[0] - 1000, 原[1] - y); 含 = t >= 1.35; o = o if 含 else 画铃(o, y, None, int(t * 10) % 2); a, 原 = 体(**q); 贴(o, a, 原[0] - 1000, 原[1] - y); o = 画铃(o, y, 1950) if 含 else o; 章(o, 60, 2030 - y, int(t * 5) % 6); return o.convert('RGB')
if __name__ == '__main__':
    A = 含们(); c = sys.argv[1]
    if c == '看': T = [float(x) for x in sys.argv[2:]]; o = Image.new('RGB', (1448, 408 * math.ceil(len(T) / 3))); [o.paste(画含(t, A[int(round(t * 10))]).crop((90, 0, 390, 270)).resize((480, 432), 0).crop((0, 12, 480, 416)), (j % 3 * 484, j // 3 * 408)) for j, t in enumerate(T)]; o.save(试 / '耳动_铃.png')
    if c == '交': L = [画含(i / 10, q) for i, q in enumerate(A)]; L += L[圈起:] * 2; P = Image.new('RGB', (480, 1080)); [P.paste(L[j], (0, 270 * i)) for i, j in enumerate((0, 9, 14, 50))]; E_.补色(P); P = P.quantize(255, dither=0); G = [q.resize((960, 540), 0).quantize(palette=P, dither=0) for q in L]; G[0].save(存 / '大耳朵_含住铃.gif', save_all=True, append_images=G[1:], duration=100, loop=0, disposal=1)
