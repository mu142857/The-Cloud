"""打磨第二轮：凉沟三屏让开大叶以后空了，各补一件大的（sand-things 画）。只动 沟口、半腰 的 12_前景近.png（横速 1.6）。
  python3 -B 补前景.py            从 补前_原图/ 重新叠一遍，写回 沟口/、半腰/
  python3 -B 补前景.py 试 夹      写到别处，另出一份 云/planets 的小副本给 查挡.py --工程 用
三件都挂在那两根横绳上，镜头上下走也不会露出断头：沟10 葫芦藤，沟20 垂芋，沟22 鸟巢藤。颜色用 前景.py 的 褐、绿 两组。
重跑 出沟口.py、出半腰.py 会把它们盖掉，跑完再跑一次这个就行（它认得出图被重出过）。"""
import sys, json, math, shutil, hashlib; from pathlib import Path
sys.dont_write_bytecode = True; ARG = sys.argv[1:]; sys.argv = ['x']; T = Path(__file__).resolve().parents[1]; O = T.parents[1] / 'art/sand_town/凉沟'; 原 = O / '补前_原图'
import re, numpy as np; from PIL import Image
sys.path[:0] = [str(T / '前景')]; import 笔 as B; from 笔 import F, spline, lch
源 = (T / '凉沟/前景.py').read_text(); 褐, 绿 = (eval(re.search(rf'^{n} = (.*)$', 源, re.M)[1].split('      #')[0], dict(lch=lch)) for n in '褐绿')      # 只借两组颜色，不跑那边的脚本
绿 = [lch(*c) for c in 绿[1.6]]; 褐 = 褐[1.6]
B.叶[:] = [绿[i] for i in (0, 1, 2, 3, 4, 5, 6)]; B.木[:] = [褐[i] for i in (0, 1, 1, 2, 3, 3, 4)]; B.瓜[:] = [绿[i] for i in (0, 1, 2, 3, 4, 5, 5)]; B.tone = lambda *_: None; B.EDGE['沟'] = [np.array(c, np.uint8) for c in (绿[8], 绿[7], 绿[6])]
叶, 木, 瓜 = B.叶, B.木, B.瓜
def 芋(s, x, y, a, ln, z, t=0.):                          # 一片芋叶：大心形，尖朝 a 度，叶脉从柄那儿岔开，半边亮半边暗
    r = math.radians(a); c, e = math.cos(r), math.sin(r); u = ((s.X - x) * c + (s.Y - y) * e) / ln; g = (-(s.X - x) * e + (s.Y - y) * c) / ln; g = g - .10 * np.sin(np.clip(u, 0, 1) * 3)
    w = np.where(u > 0, .52 * np.clip(1 - np.clip(u, 0, 1), 0, 1) ** 1.5 * (1 + 2 * np.clip(u, 0, 1)), .52 * np.sqrt(np.clip(1 - (u / .30) ** 2, 0, 1))) * (1 + .05 * np.sin(u * 17 + x)); m = (np.abs(g) < w) & (u > -.30) & (np.abs(g) > np.clip(-u, 0, 1) * .42)
    v = np.minimum(np.abs(g) * 1.2, np.min([np.abs(np.abs(g) - (u - k) * 1.05 * np.where(u > k, 1, 9)) for k in (-.02, .22, .44, .64)], 0)); 亮 = g * (1 if c >= 0 else -1) < 0
    s.put(m, z + 6 - 9 * g * g + 1.5 * np.abs(np.sin(u * 9)), 叶, t + np.where(亮, .13, -.05)); s.tint(m & (s.Z < z + 8) & (v < 1.1 / ln * (1.6 - np.clip(u, 0, 1))) & (s.Z > z - 3), -.13); return m
def 缠(s, x, y): [s.tube([(x + d - 9, y - 7), (x + d + 3, y), (x + d - 5, y + 9)], 5, 4, 木, 34, .03 * (n % 2), .15) for n, d in enumerate((-8, 0, 8, 15))]      # 藤在绳子上绕的几圈
def 葫芦(s, P, r, t=0.): x, y = P[-1]; s.tube(P, 4, 3, 叶, 8, -.04); s.stone(x, y + r * .7, r * .56, r * .74, r * .5, 瓜, 14, t + .03, 2, 0); s.stone(x, y + r * 1.95, r, r * 1.04, r * .7, 瓜, 13, t, 2.1, 0)
def 瓜叶(s, x, y, r, a, z, t=0.):                         # 一片葫芦叶：圆圆的五个浅裂，柄那儿凹进去，五条叶脉岔开，朝光的半边亮。a 是叶尖朝哪边
    q = np.degrees(np.arctan2(s.Y - y, s.X - x)) - a; q = (q + 180) % 360 - 180; d = np.hypot(s.X - x, s.Y - y); 边 = r * (.85 + .15 * np.cos(np.radians(q * 5)) * np.clip(1.1 - np.abs(q) / 200, .3, 1)) * np.where(np.abs(q) > 142, 1 - (np.abs(q) - 142) / 38 * .72, 1) * (1 + .03 * np.sin(np.radians(q * 23))); m = d < 边
    脉 = np.min([np.abs(d * np.sin(np.radians(q - k))) + 99 * (np.cos(np.radians(q - k)) < 0) for k in (-144, -72, 0, 72, 144)], 0); 亮 = (s.X - x) * .5 - (s.Y - y) * .8 > -r * .1; s.put(m, z + 5 - 4 * (d / r) ** 2, 叶, t + np.where(亮, .10, -.05)); s.tint(m & (s.Z > z) & (s.Z < z + 5.1) & (脉 < 1.) & (d < 边 * .86), .16); s.tint(m & (s.Z < z + 5.1) & (d > 边 - 1.6), -.12); return m
def 须(s, x, y, d=1): s.tube([(x, y), (x + 7 * d, y + 9), (x + 3 * d, y + 17), (x - 3 * d, y + 12), (x + 2 * d, y + 6), (x + 9 * d, y + 20)], 1.7, 1, 叶, 20, .08)      # 打卷的须
def 葫芦藤(w=230, h=270):
    """右头崖边上，一根葫芦藤绕着绳子垂下来：一片一片分得开的圆叶子，中间漏着后头，坠着一大一小两只葫芦。叶子全在绳子底下，沟07 只在屏幕最底下露一条。左边的桥和天光、章鱼脚边都空着。"""
    s = F(w, h, 801, 44); s.tube([(26, 2), (110, 3), (228, -4)], 4, 9, 木, 10, .02, .22); [缠(s, x, 2) for x in (62, 150)]
    s.tube([(58, 0), (46, 46), (62, 96), (50, 150), (60, 214)], 6, 2, 木, 6, .0, .18); s.tube([(146, 0), (150, 50), (134, 104), (146, 160)], 7, 3, 木, 6, .0, .18)
    葫芦(s, [(62, 40), (88, 78), (90, 108)], 27, .05); 葫芦(s, [(142, 60), (118, 120), (122, 158)], 20, .02)
    for n, (x, y, r, a) in enumerate(((38, 24, 21, 128), (72, 26, 20, 52), (36, 108, 21, 150), (74, 190, 19, 40), (36, 152, 19, 140), (62, 222, 15, 84), (118, 32, 23, 110), (164, 40, 27, 60), (126, 82, 20, 150), (166, 98, 25, 50), (150, 156, 22, 96), (196, 26, 25, 100), (208, 78, 22, 70))): s.tube([(x + (52 - x) * .3 if x < 100 else x + (148 - x) * .3, y - r * .9), (x, y)], 2.4, 1.8, 叶, 12, .02); 瓜叶(s, x, y, r, a, 24 + n % 4 * 3, .03 * (n % 3 - 1))
    须(s, 26, 126, -1); 须(s, 84, 214); return s.out((.5, -.8), 7, 1.05, '沟', 底=.42, 沉=.12)
def 垂芋(w=330, h=290):
    """一蓬芋藤从绳上垂下来，大心形叶子尖全朝下，越往右垂得越低。叶子从绳子底下一大截才长起，绳上只有几圈藤：从上面几屏往下看，看不到切断的叶子；左边那三分之一收掉，索桥头和光都让出来。"""
    s = F(w, h, 811, 44); s.tube([(58, -10), (100, -4), (140, 6), (180, 9), (221, 18), (262, 19), (300, 26)], 4, 7, 木, 6, .02, .2); [缠(s, x, y) for x, y in ((66, -12), (136, 4), (238, 19))]; s.tube([(62, -12), (54, 4), (60, 18), (52, 30)], 3, 1.4, 木, 6, .04)      # 顺着绳子缠，绳头也缠住
    s.tube([(130, 6), (116, 44), (120, 84)], 8, 5, 木, 5, .0, .2); s.tube([(202, 14), (216, 80), (204, 168)], 10, 5, 木, 5, .0, .2); s.tube([(272, 22), (256, 60), (264, 120)], 9, 5, 木, 5, .0, .2)
    for x, y, a, l, z in ((206, 158, 80, 116, 14), (160, 76, 98, 112, 20), (120, 66, 108, 84, 22), (262, 118, 72, 100, 17), (222, 84, 66, 88, 26), (194, 116, 122, 82, 25), (270, 78, 100, 70, 12)): 芋(s, x, y, a, l, z, .05 * ((x // 9) % 3 - 1))
    return s.out((-.45, -.85), 7, 1.05, '沟', 底=.42, 沉=.12)
def 鸟巢藤(w=240, h=420):
    """从绳子上一直垂下来的两股粗藤，拧在一起，底下吊着一只织布鸟编的长窝，窝口朝着沟里。"""
    s = F(w, h, 821, 44); f = lambda y, d: 120 + 12 * math.sin(y / 62) + d * 9 * math.sin(y / 27 + 1); 缠(s, 120, 4)
    for d in (1, -1): s.tube([(f(y, d), y) for y in range(-14, h - 126, 12)], 11, 7, 木, 10 + 3 * d, .02 * d, .2)
    y0 = h - 142; x = f(y0, 0); u = np.clip((s.Y - y0) / 128, 0, 1); r = np.interp(u, [0, .10, .30, .55, .80, .94, 1], [5, 15, 32, 46, 48, 35, 14]) + 1.6 * np.sin(s.Y * .9 + s.X * .2); m = (s.Y >= y0) & (s.Y < y0 + 128) & (np.abs(s.X - x - 5 * u) < r); e = (s.X - x - 5 * u) / r
    s.put(m, 20 + 24 * np.sqrt(np.clip(1 - e * e, 0, 1)), 木, .06 + np.where(np.mod(s.Y * .55 + s.X * .30 + 3 * np.sin(s.X * .16), 6) < 1.4, -.14, 0) + np.where(np.mod(s.Y * .42 - s.X * .42, 9) < 1.2, .10, 0)); g = (((s.X - x + 13) / 14) ** 2 + ((s.Y - y0 - 84) / 17) ** 2); s.tint(m & (g < 1), -.6); s.tint(m & (g >= 1) & (g < 1.5), .12)
    for n in range(9): a = x - 26 + n * 7; s.tube([(a, y0 + 118), (a + (n % 3 - 1) * 4, y0 + 132 + (n * 5) % 9)], 2.4, 1.2, 木, 12, .05)
    for y, sd, l in ((70, -1, 90), (112, 1, 86), (160, -1, 92), (210, 1, 84), (h - 176, -1, 78), (h - 156, 1, 66)): 芋(s, f(y, 0) + sd * 5, y, 90 - sd * 38, l, 26 + y * .01, .04 * ((y // 7) % 3 - 1))
    return s.out((.5, -.8), 7, 1.05, '沟', 底=.42, 沉=.12)
# 件, 哪一块, 镜头（沟坐标，和 镜头.json 的 沟10、沟20、沟22 是同一个）, 图左上角在屏幕哪儿
放 = [(葫芦藤, '沟口', (2180, 597), (372, 66)), (垂芋, '半腰', (1110, 1357), (230, -119)), (鸟巢藤, '半腰', (1310, 1557), (290, -293))]
块 = dict(沟口=0, 半腰=1040)
指纹 = lambda f: hashlib.md5(f.read_bytes()).hexdigest()
def 叠():
    R = {}
    for f, d, (cx, cy), (x, y) in 放:
        if d not in R:
            p = 原 / d / '12_前景近.png'
            now = O / d / p.name; 上次 = p.with_suffix('.上次')      # 现在的图不是我上次写的那张 = 出沟口.py、出半腰.py 重出过，拿它当新的原图
            if not p.exists() or not 上次.exists() or 上次.read_text() != 指纹(now): p.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(now, p)
            R[d] = np.array(Image.open(p).convert('RGBA'))
        a = f(); X, Y = x + round(1.6 * (cx - 1000)) + 60, y + cy - 块[d]; b = R[d]; h, w = a.shape[:2]; i0, j0 = max(0, -X), max(0, -Y); t = b[Y + j0:Y + h, X + i0:X + w]; q = a[j0:j0 + t.shape[0], i0:i0 + t.shape[1]]; m = q[..., 3] > 0; t[m] = q[m]
    return R
if __name__ == '__main__':
    R = 叠()
    if ARG[:1] != ['试']: [(Image.fromarray(a).save(O / d / '12_前景近.png', optimize=True), (原 / d / '12_前景近.上次').write_text(指纹(O / d / '12_前景近.png'))) for d, a in R.items()]; sys.exit(print('写好了', *R))
    D = Path(ARG[1]); C = T.parents[2] / '云/planets'; (D / 'data/maps').mkdir(parents=True, exist_ok=True); J = json.loads((C / 'data/maps/sand_lg.json').read_text())
    for q in J['gou']['front']:
        p = D / q['pic'].removeprefix('res://planets/'); p.parent.mkdir(parents=True, exist_ok=True); d = q['n'].split('_')[0]
        if q['n'].endswith('12_前景近') and d in R: im = Image.fromarray(R[d]); b = im.getbbox(); im.crop(b).save(p); q.update(size=[b[2] - b[0], b[3] - b[1]], at=[-60 + b[0], 块[d] + b[1]]); im.save(D / f'{d}.png')
        else: shutil.copyfile(C / q['pic'].removeprefix('res://planets/'), p)
    (D / 'data/maps/sand_lg.json').write_text(json.dumps(J, ensure_ascii=False)); print('试的在', D)
