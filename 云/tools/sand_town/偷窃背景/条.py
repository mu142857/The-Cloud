"""偷窃界面顶上那条背景（944×152，一个像素按半格画，scripts/steal_game.gd 的 portrait_bg）。照现在的集市画：天用集市真的那两张，太阳在摊主右边靠后；中间一面空墙让给脸；没有人。
  python3 -B 条.py 出            → art/steal/新/portrait_bg.png、portrait_bg_傍晚.png
灯串挂在绳上，四个挂点照 steal_game.gd：格子 (22,4)(118,7)(330,5)(448,2)，图里一串宽 28、线在正中，所以绳子要过 (58,8)(250,14)(674,10)(910,4)。"""
import sys; C = sys.argv[1:]; sys.argv = ['x']; sys.dont_write_bytecode = True; from pathlib import Path; H = Path(__file__).resolve().parent; T = H.parent; 云 = T.parents[1]
sys.path[:0] = [str(T / '赶集路整段'), str(T / '沙漠房子')]
import importlib.util, tempfile, numpy as np; from PIL import Image
_s = importlib.util.spec_from_file_location('街画', T / '集市街上/画.py'); 街画 = importlib.util.module_from_spec(_s); _s.loader.exec_module(街画); 街画.街 = lambda x: 0 * np.asarray(x, float) + 200; 街画.OUT = Path(tempfile.mkdtemp())
import 集市_一屏 as 甲; from 集市_一屏 import 幅, 大布, 图, 歪罐, 棚柱, 草顶, 厚, shift
W, HH = 944, 152; 日 = (722, 84); 甲.日 = 日; 天夹 = 云.parent / 'cloud_steam/art/jing/天'; OUT = 云 / 'art/steal/新'; D = dict
def 张(seed, base=.42): return 厚(0, 0, W, HH + 20, seed, base, .06, 26, 300)
def 贴(底, a, x=0, y=0): 底.alpha_composite(Image.fromarray(np.asarray(a).astype(np.uint8)), (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))
def 天(晚):
    n = '傍晚_' if 晚 else ''; a = np.array(Image.open(天夹 / f'{n}高台_天.png').convert('RGBA')); sx, sy = 331, 196
    x = np.arange(W); u = 日[0] - x; src = np.where(u < 80, sx - u, sx - 80 - (u - 80) * 250 / 635).round().astype(int).clip(0, 719); y = (np.arange(HH) - 日[1] + sy).clip(0, 389); 压 = (1, 1, 1) if 晚 else (.975, .955, .93); a = a.astype(float); a[..., :3] *= 压; a = a.astype(np.uint8)      # 中午的天压一档，不跟脸抢； 左边拉长：天是一道道横的，拉长了还是横的
    o = Image.fromarray(a[y][:, src]); m = np.array(Image.open(天夹 / f'{n}高台_高台.png').convert('RGBA')); ys = np.nonzero(m[..., 3].any(1))[0][0]
    for x0, a0, a1 in ((日[0] - 331 - 300, 420, 720), (日[0] - 331, 0, 720), (日[0] - 331 - 600, 420, 720)): 贴(o, 调(Image.fromarray(m[ys:ys + 110, a0:a1]), 压), x0, 58)
    return o
def 房(组, sd, 镜=True):
    """太阳左边的房子右头受光：在镜子里画好翻过来"""
    B = []
    for b in 组:
        b = dict(b)
        if 镜:
            b['a'], b['b'] = W - b['b'], W - b['a']
            for k in ('窗', '皮', '印', '梁'):
                if k in b: b[k] = [(W - q[0], *q[1:]) for q in b[k]]
            for k in ('棚', '檐'):
                if k in b: b[k] = [(W - q[1], W - q[0], *q[2:]) for q in b[k]]
            if '顶' in b: b['顶'] = [(1 - u, v) for u, v in b['顶'][::-1]]
        B.append(b)
    街画.城('x', -40, 0, W + 80, HH + 40, B, sd=sd, 版=2, 阴=.27); at = 街画.表['换']['x']['at']; o = Image.new('RGBA', (W, HH)); im = Image.open(街画.OUT / 'x.png').convert('RGBA'); 贴(o, im, *at); return o.transpose(Image.FLIP_LEFT_RIGHT) if 镜 else o
def 调(im, 乘=(1, 1, 1), 掺=None, k=0.):
    a = np.array(im).astype(float); a[..., :3] = a[..., :3] * 乘; a[..., :3] = a[..., :3] * (1 - k) + np.array(掺 or (0, 0, 0)) * k; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def 近():
    """前头：左边罐子摊、右边晾着的布，都在脸的两边。左下 (20..326, 108..142) 总压着名牌，罐子要摆在它上头"""
    h = 张(5); L = []
    棚柱(h, 26, 40, HH, 4, .30); 棚柱(h, 190, 40, HH, 4, .30); q = h.box(14, 37, 204, 40); h.put(q, '木', .34); h.dv(q & (h.Y == 37), .14)
    for y in (102, 146): q = h.box(28, y, 192, y + 3); h.put(q, '木', .30); h.dv(q & (h.Y == y), .12)
    for x, y, w, H_, k, v, a in ((44, 101, 18, 21, '陶', .42, 0), (62, 101, 12, 14, '米', .42, .06), (80, 101, 23, 30, '陶', .45, 0), (101, 101, 13, 16, '陶', .39, 0), (133, 101, 14, 27, '米', .44, 0), (152, 101, 19, 18, '陶', .43, -.05), (174, 101, 17, 23, '陶', .47, 0),
                              (48, 145, 21, 22, '陶', .36, 0), (92, 145, 18, 25, '米', .38, 0), (150, 145, 23, 23, '陶', .40, 0)): 歪罐(h, x, y, w, H_, k, v, a, 亮=.20)
    草顶(h, [(12, 38), (62, 41), (110, 39), (158, 41), (206, 38)], [(10, 54), (62, 60), (110, 57), (158, 61), (208, 55)], '席', .54, 3, 4, 4); L.append(h)
    h = 张(6); 绳 = lambda x: 41 + (np.asarray(x, float) - 200) * .09 + 12 * (1 - ((np.asarray(x, float) - 262) / 62) ** 2)
    幅(h, 216, 246, 62, 38, '布粉', .50, 3, 8, 3, 2, 0, 0, None, 3, .7, lambda X: 绳(X) + 1); 幅(h, 252, 268, 62, 26, '米', .58, 2, 9, 3, 2, 0, 0, None, 3, .7, lambda X: 绳(X) + 1); 幅(h, 276, 304, 62, 46, '布粉', .43, 3, 10, 3, 2, 0, 0, None, 3, .7, lambda X: 绳(X) + 1)
    for x in range(200, 324): y = round(float(绳(x))); h.put(h.box(x, y, x, y), '木', .34)
    y = round(float(绳(323))); q = h.box(320, y - 1, 326, y + 1); h.put(q, '木', .36); h.dv(q & (h.Y == y - 1), .14)
    L.append(h)
    h = 张(7); 棚柱(h, 796, 50, HH, 4, .30); 棚柱(h, 928, 50, HH, 4, .30); 幅(h, 806, 852, 52, 74, '米', .56, 4, 12, 3, -4, 0, 0, None, 7, .6); 幅(h, 846, 890, 52, 50, '布粉', .48, 4, 13, 3, -4, 0, 0, None, 7, .6); 幅(h, 896, 922, 52, 64, '布粉', .40, 3, 14, 3, -3, 0, 0, None, 7, .6)
    q = h.box(786, 47, 940, 51); h.put(q, '木', .34); h.dv(q & (h.Y == 47), .16)
    for x, w, H_, k, v in ((650, 27, 29, '陶', .40), (676, 16, 18, '米', .42), (770, 22, 35, '陶', .42), (822, 25, 21, '陶', .38), (866, 15, 24, '米', .42)): 歪罐(h, x, 151, w, H_, k, v, 0, 亮=.22)
    L.append(h); return L
def 迎光(im, 边, 晚, 级=1.):
    """离太阳近的亮起来，像光从布后头透过来；朝太阳的那条边描一道亮边，断的不要"""
    a = np.array(im).astype(float); m = a[..., 3] > 0; Y, X = np.mgrid[:HH, :W]; 近 = np.exp(-np.hypot((X - 日[0]) / 150, (Y - 日[1]) / 95)); n = 街画.nz; 近 = np.clip(近 + .10 * (n(X, Y, 34, 5, 81) - .5) + .05 * (n(X, Y, 11, 3, 82) - .5), 0, 1); 近 = np.round(近 * 12) / 12
    a[..., :3] = a[..., :3] * (1 + .34 * 级 * 近[..., None]) + np.array((26, 14, 0)) * 级 * 近[..., None]; 右 = m & ~街画.移(m, -1, 0) & (X < 日[0]); 左 = m & ~街画.移(m, 1, 0) & (X > 日[0]); e = 街画.长段(右 | 左, 6)
    k = (.30 + .55 * 近)[..., None]; a[..., :3] = np.where(e[..., None], a[..., :3] * (1 - k) + np.array(边) * k, a[..., :3]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def 墙花(im, 晚):
    """脸后头那面墙：抹的泥一片深一片浅、几个露头的檩子、一条裂口。都只差一两档，不许比脸抢眼"""
    a = np.array(im).astype(float); m = a[..., 3] > 0; Y, X = np.mgrid[:HH, :W]; n = 街画.nz; v = np.zeros((HH, W))
    e = n(X, Y, 46, 15, 71) + .5 * n(X, Y, 15, 6, 72); v += .035 * (e > .98) - .035 * (e < .52); v[(Y > 118 + 6 * n(X, Y, 40, 9, 74))] -= .045
    for i, x in enumerate((568, 581, 595, 608, 622)): z = (abs(X - x) < 1.6) & (Y > 66) & (Y < 70); v[z] -= .26; v[(X > x) & (X < x + 4) & (Y >= 70) & (Y < 76 + i % 3)] -= .07
    裂 = np.abs(X - 334 - 5 * n(0 * X, Y, 9, 11, 75) - (Y - 62) * .16) < .8; v[裂 & (Y > 62) & (Y < 98)] -= .13; a[..., :3] = np.where(m[..., None], a[..., :3] * (1 + v[..., None]), a[..., :3]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def 绳高(x):
    x = np.asarray(x, float); L = np.polyfit((0, 58, 250), (3, 8, 14), 2); R = np.polyfit((560, 674, 910), (3, 10, 4), 2); return np.where(x < 440, np.polyval(L, x), np.polyval(R, x))
def 条(晚):
    o = 天(晚); 顶 = 街画
    最远 = 房([D(a=-20, b=60, t=50, z=1, k=2, 顶=顶.小屋), D(a=196, b=262, t=34, z=2, k=2, 顶=顶.两层, 窗=[(214, 44, 6, 9, 1), (232, 44, 6, 9, 1)]), D(a=140, b=330, t=54, z=1, k=0, 顶=顶.矮墙)], 51)
    远 = 房([D(a=-20, b=84, t=74, z=1, k=1, 顶=顶.塌左), D(a=76, b=180, t=84, z=2, k=2, 顶=顶.矮墙, 窗=[(118, 72 + 40, 8, 11, 1)]), D(a=170, b=256, t=72, z=1, k=2, 顶=顶.缓, 窗=[(206, 84, 8, 12, 1)]), D(a=246, b=340, t=62, z=2, k=2, 顶=顶.塌右, 窗=[(312, 74, 7, 10, 1)])], 31)
    中 = 房([D(a=312, b=640, t=50, z=0, k=1, 顶=[(0, 0), (.12, 0), (.125, 8), (.30, 8), (.305, 0), (.80, 0), (.82, -5), (.90, -6), (.92, -12), (1, -13)])], 37)
    右 = 房([D(a=628, b=806, t=87, z=2, k=2, 阴=.16, 顶=[(0, 14), (.05, 13), (.06, 8), (.17, 7), (.18, 2), (.44, 1), (.445, -4), (.56, -4), (.565, 3), (.78, 3), (.785, -1), (1, -1)], 窗=[(664, 106, 8, 11, 1), (752, 112, 8, 9, 0)], 皮=[(708, 118, 13, 7)]), D(a=792, b=900, t=66, z=1, k=0, 顶=顶.右小屋, 窗=[(842, 52, 7, 9, 1)]), D(a=884, b=970, t=46, z=2, k=2, 顶=顶.缓, 窗=[(916, 62, 8, 12, 1)])], 43, False)
    边 = (255, 178, 98) if 晚 else (255, 240, 200); 气 = (196, 106, 80) if 晚 else (240, 200, 172)
    最远色, 远色, 中色, 近色 = ((.72, .48, .46), (.62, .41, .39), (.58, .39, .38), (.72, .50, .46)) if 晚 else ((1, .95, .93), (.97, .90, .87), (.77, .69, .66), (1, .97, .95))
    o.alpha_composite(迎光(调(最远, 最远色, 气, .55), 边, 晚, .3)); o.alpha_composite(迎光(调(远, 远色, 气, .22), 边, 晚, .4)); o.alpha_composite(迎光(调(右, 远色, 气, .16), 边, 晚, .5)); o.alpha_composite(迎光(墙花(调(中, 中色), 晚), 边, 晚, .35))
    雾 = (150, 84, 66) if 晚 else (206, 158, 130)
    for h in 近(): o.alpha_composite(迎光(调(Image.fromarray(图(h, 0, .35)[:HH, :W]), 近色, 雾, .24), 边, 晚))
    a = np.array(o); xs = np.arange(W); y = np.round(绳高(xs)).astype(int); z = y >= 0; a[y[z], xs[z], :3] = (74, 40, 36) if 晚 else (120, 78, 62); return Image.fromarray(a).convert('RGB')
def 陶片串():
    """绳上挂的一串陶片，两帧，一帧 28×34，线在正中：右边迎光，一片一个样子、一个颜色"""
    o = Image.new('RGBA', (56, 34)); from PIL import ImageDraw; d = ImageDraw.Draw(o); 色 = (((150, 84, 62), (196, 118, 84), (222, 150, 108)), ((160, 118, 92), (206, 164, 128), (228, 190, 150)), ((134, 72, 56), (178, 100, 72), (206, 130, 94)))
    形 = (((-5, 0), (3, -1), (5, 3), (1, 6), (-4, 5)), ((-3, 0), (4, 1), (5, 5), (-1, 6), (-5, 3)), ((-6, 1), (0, -1), (5, 1), (4, 5), (-3, 6)), ((-3, 0), (2, 0), (4, 4), (0, 7), (-4, 4)))
    for f in (0, 1):
        x0 = f * 28 + 14; 摆 = (0, 0, -1, -1) if f == 0 else (0, 1, 1, 2); 点 = [(x0, 0)] + [(x0 + 摆[i], 4 + i * 7) for i in range(3)]; d.line(点, fill=(96, 60, 48, 255))
        for i, P in enumerate(形[:3]):
            c = 色[(i * 2 + 1) % 3]; Q = [(点[i + 1][0] + (x if f == 0 or i % 2 else x + (1 if x < 0 else 0)), 点[i + 1][1] + y) for x, y in P]; m = Image.new('L', o.size); ImageDraw.Draw(m).polygon(Q, fill=255); m = np.array(m) > 0; a = np.array(o); X = np.mgrid[:34, :56][1]; a[m] = (*c[1], 255); a[m & (X < 点[i + 1][0] - 1)] = (*c[0], 255); a[m & ~街画.移(m, -1, 0)] = (*c[2], 255); o = Image.fromarray(a); d = ImageDraw.Draw(o); o.putpixel((点[i + 1][0], 点[i + 1][1] + 1), (70, 40, 34, 255))
    return o
if __name__ == '__main__' and C[:1] == ['出']: OUT.mkdir(parents=True, exist_ok=True); 条(False).save(OUT / 'portrait_bg.png'); 条(True).save(OUT / 'portrait_bg_傍晚.png'); 陶片串().save(OUT / 'portrait_lamp.png')
