"""小东西换成逆光（定调说明第 6 节）。原图不动，存到 art/sand_town/逆光/小东西/ 和 逆光/小物件/，图名尺寸一样。
  换光.py          全出
  换光.py 看 图    再把每件「原图 / 换完放暗底 / 换完放亮底」拼一张
换光只调 ../定调一屏/光.py。侧边一律不勾（镜头会走）。布和纸透光，草和花勾淡边，灯芯留亮，地下的不勾边再压暗，屋里的跟 sand-houses 的屋里一个暗法。"""
import sys; from pathlib import Path; HERE_ = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE_.parent / '定调一屏')]; from 光 import *
sys.path[:] = [str(HERE_)] + [q for q in sys.path if not q.endswith('定调一屏')]; import 屏 as P
from PIL import Image, ImageDraw, ImageFont
NEW = P.ROOT / '云/art/sand_town/逆光'; A = lambda p: np.array(Image.open(p).convert('RGBA'))
lum = lambda c: c[..., :3] @ np.array([.299, .587, .114])
# 透光的地方：名 → [(x0, y0, x1, y1)]，图里的像素；None = 整张
THRU = {'小孩插的风车': [(0, 0, 25, 27)], '桥栏上晒的百家被': [(4, 3, 42, 25)], '竹躺椅': [(20, 3, 35, 14)], '架着的一担水': [(24, 0, 32, 13)], '晾着的裤子': [(9, 3, 30, 37), (33, 3, 41, 21)],
        '落在晒场的风筝': None, '看风的布鱼': [(5, 0, 99, 99)], '两条腿短的坡凳': [(20, 17, 29, 37)], '铁钩和一排火照': [(0, 10, 7, 27)], '赶鸟的大鼓': 'o'}
SOFT = {'长了花的旧泥靴': [(0, 0, 40, 18)], '没扎完的稻草人': [(0, 38, 60, 60)], '长疯了的一盆葱': None}
CORE = {'豆子落下的饭盒': [(43, 17, 56, 33)]}                        # 灯芯
UNDER = {'豆子的头盔和木剑', '豆子落下的饭盒', '捏坏了的狮子', '一拖板灰泥', '挖土人的鸟笼', '长疯了的一盆葱', '镇瓜的木盆', '水洞里的破罐', '老窑的水罐', '牛的草料筐', *(f'泥块{i}' for i in range(1, 11)), '泥桶', '旧坯架', '扔在洞里的泥桶'}
POST = {'搓衣板和湿裤子': (lambda L, C, h: (h > 220) & (h < 300) & (C > .035), .09), '一拖板灰泥': (lambda L, C, h: (C < .035) & (L > .55) & ((h < 200) | (h > 320)), .012)}
WETTOP = {'一拖板灰泥': .145}                                         # 湿的反光（本色最亮的那几格）另外提多少      # 换完以后再单独提一截的：哪些像素、提多少
DEEP = {**{f'泥块{i}': 35 for i in (1, 2, 3, 4, 7, 8, 9, 10)}, '旧坯架': 37, '老窑的水罐': 35, '牛的草料筐': 36}      # 太像后墙的：整件压到这个亮度（墙的中间值 53 左右）
SHAFT = {'挖土人的鸟笼': (0, 99), '泥块5': (0, 15)}                       # 站在光柱里的：照得到的那几列，朝天的边勾亮
BROWN = {'豆子的头盔和木剑': 35, '捏坏了的狮子': 42}                       # 红得像章鱼的，往褐里拉
LIFT = {'台子底下打盹的狗': .08, '老窑的水罐': .08, '挖土人的鸟笼': .04, '豆子落下的饭盒': .04}                                                          # 糊成一团的，本色提多少
def zone(a, R):
    h, w = a.shape[:2]; z = np.zeros((h, w), bool); Y, X = np.mgrid[:h, :w]
    if R == 'o': return ((X - 18) / 12.) ** 2 + ((Y - 19) / 14.) ** 2 < 1
    for x0, y0, x1, y1 in R or [(0, 0, w, h)]: z |= (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    return z
def light(a, n, inside=False):
    h = a.shape[0]; m = a[..., 3] > 127; k = LIFT.get(n, 0); a = a.copy()
    if k: l = rgb2lab(a[..., :3]); l[..., 0] += k; a[m, :3] = lab2rgb(l)[m]
    dark = inside or n in UNDER; o = backlit(a, foot=h, bounce=1.15, rim=not dark)
    if n in SOFT and not dark: z = zone(a, SOFT[n]); o[z] = backlit(a, foot=h, bounce=1.15, soft=True)[z]
    l0 = rgb2lab(a[..., :3]); wh = np.clip((l0[..., 0] - .74) / .14, 0, 1) * np.clip(1 - np.hypot(l0[..., 1], l0[..., 2]) / .06, 0, 1); l = rgb2lab(o[..., :3])      # 盐、白鹭、面、蛋：背着光也得看得出是白的
    q = wh * (l[..., 0] < .86) * m; q[lum(o) > 225] = 0; l[..., 0] += .13 * q; l[..., 1:] *= (1 - .25 * q)[..., None]; o[q > .05, :3] = lab2rgb(l)[q > .05]
    if n in THRU: z = zone(a, THRU[n]) & m; o[z] = through(a)[z]
    if dark:
        c = lum(o); q = np.median(c[m]); t = 36 if not inside else 32; l = rgb2lab(o[..., :3]); s = (t * (q / 100) ** .35 / q) ** .42
        l[..., 0] = l[..., 0] * s; gr = l0[..., 1] < -.025; l[..., 1] = l[..., 1] * .95 + np.where(gr, 0, .010); l[..., 2] *= np.where(gr, .9, .78); o[m, :3] = lab2rgb(l)[m]
    l = rgb2lab(o[..., :3]); C = np.hypot(l[..., 1], l[..., 2]) + 1e-9; t = np.where(zone(a, THRU[n]), .105, .085) if n in THRU else .085; q = (C > t) & m; l[..., 1:] *= (np.where(q, t + (C - t) * .45, C) / C)[..., None]; o[q, :3] = lab2rgb(l[q])      # 太艳的收一收，最艳的留给章鱼
    l = rgb2lab(o[..., :3]); C = np.hypot(l[..., 1], l[..., 2]) + 1e-9; hu = np.degrees(np.arctan2(l[..., 2], l[..., 1])); h0 = np.degrees(np.arctan2(l0[..., 2], l0[..., 1])); c0 = np.hypot(l0[..., 1], l0[..., 2])
    if n in BROWN: z = m & (h0 > 5) & (h0 < 66) & (c0 > .03) & (c0 < .10); C = np.where(z, np.minimum(C, .060), C); hu = np.where(z, BROWN[n] + (hu - 46) * .3, hu)
    z = m & (hu > 45) & (hu < 130) & ((h0 < 100) | (c0 < .03)) & (c0 < .10); w = np.clip((.68 - l[..., 0]) / .16, 0, 1); hu = np.where(z, hu - (hu - 43) * w, hu)      # 木头、草编的暗处不许发绿（色相 20～45），叶子不动
    l[..., 1], l[..., 2] = C * np.cos(np.radians(hu)), C * np.sin(np.radians(hu)); o[m, :3] = lab2rgb(l)[m]
    if n in POST:
        g, k = POST[n]; z = m & g(l0[..., 0], c0, h0); l = rgb2lab(o[..., :3]); l[..., 0] += k * np.clip((l0[..., 0] - .35) / .35, .5, 1.6); w = l0[..., 0] > .92; l[..., 0] += np.where(w, WETTOP.get(n, 0), 0); l[..., 1:] *= np.where(c0 < .035, .9, 1.15)[..., None]; o[z, :3] = lab2rgb(l)[z]
    if n in DEEP:
        l = rgb2lab(o[..., :3]); hi = m & (l0[..., 0] > np.median(l0[..., 0][m]) + .07); hi = m & zone(a, [(0, 0, 99, 10)]) if n == '牛的草料筐' else hi; lo, up = 0., 1.                          # hi：绳子、布、开口的边
        for _ in range(12):
            k = (lo + up) / 2; q = l.copy(); q[..., 0] *= k; lo, up = (k, up) if np.median(lum(lab2rgb(q))[m]) < DEEP[n] else (lo, k)
        q[hi, 0] += .10; hu = np.arctan2(q[..., 2], q[..., 1]); C = np.clip(np.hypot(q[..., 1], q[..., 2]), .046, .060); hu = np.clip(hu, 0, np.radians(np.where(hi, 58, 34))); q[..., 1], q[..., 2] = C * np.cos(hu), C * np.sin(hu); o[m, :3] = lab2rgb(q)[m]
    if n in SHAFT:
        X = np.arange(a.shape[1])[None]; z = m & (h0 > 60) & (h0 < 115) & (c0 > .10); l = rgb2lab(o[..., :3]); l[..., 0] += .13; l[..., 1:] *= 1.25; o[z, :3] = lab2rgb(l)[z]      # 笼子里的鸟
        p0, p1 = (backlit(a, foot=h, bounce=1.15, rim=t) for t in (False, True)); z = (p0 != p1).any(-1) & (X >= SHAFT[n][0]) & (X < SHAFT[n][1]); o[z] = p1[z]
    if n in CORE: z = zone(a, CORE[n]) & m & (rgb2lab(a[..., :3])[..., 0] > .72); o[z] = a[z]
    return o
TOWN = '鸽子_屋脊一 鸽子_屋脊二 鸽子_木杆 晾_小褂 晾_条纹单子 晾_袜子 晾绳 面铺布幌 秋千 陶铃一 陶铃二 陶铃三 水碗 草_台阶脚 草_树根左 草_树根右 草_面铺墙角 落叶'.split()      # 标杆_镇里/件 里和房子无关的；晾面、染布是 sand-houses 换的
THRU.update({n: None for n in TOWN if n.startswith('晾_') or n == '面铺布幌'}); SOFT.update({n: None for n in TOWN if n.startswith('草_') or n == '落叶'})
def jobs():
    R = [('标杆_镇里/件', n, P.TN / '件' / f'{n}.png', False) for n in TOWN if (P.TN / '件' / f'{n}.png').exists()] + [('小东西', p['名'], P.OUT / f"{p['名']}.png", False) for p in P.newlist()]; got = set()
    for p in P.oldprops():                                         # 全镇的旧件，原大图优先用 小物件/ 里那张
        f = P.Path(str(p['f']) + '.png'); t = P.pic(f)
        if t is None or f.stem in got: continue
        got.add(f.stem); q = P.ROOT / '云/art/sand_town/小物件' / f.name; R.append(('小物件', f.stem, q if q.exists() and Image.open(q).size == t.size else f, bool(p.get('house'))))
    return R
if __name__ == '__main__':
    J = jobs(); T = []
    for d, n, f, ins in J: a = A(f); o = light(a, n, ins); (NEW / d).mkdir(parents=True, exist_ok=True); assert o.shape == a.shape; Image.fromarray(o).save(NEW / d / f'{n}.png'); T.append((n, a, o, ins or n in UNDER))
    print(len(J), '件，小东西', sum(j[0] == '小东西' for j in J), '小物件', sum(j[0] == '小物件' for j in J), '镇里的件', sum(j[0] == '标杆_镇里/件' for j in J))
    import subprocess; subprocess.run([sys.executable, '-B', str(HERE_ / '屋里光.py')], check=True)      # 缸婆家、面铺、拉坯铺屋里那 9 件另有一套
    if len(sys.argv) > 2:
        F = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 13); k = 3; W = 1900; s = Image.new('RGB', (W, 4200), (90, 90, 90)); d = ImageDraw.Draw(s); x = y = h = 0
        for n, a, o, u in T:
            w, g = a.shape[1] * k, a.shape[0] * k
            if a.shape[0] > 60: continue
            if x + 3 * w + 14 > W: x = 0; y += h + 20; h = 0
            for i, (t, c) in enumerate(((a, (150, 110, 95)), (o, (52, 28, 26) if not u else (44, 28, 24)), (o, (214, 170, 130) if not u else (66, 42, 34)))): b = Image.new('RGB', (w, g), c); q = Image.fromarray(t).resize((w, g), 0); b.paste(q, (0, 0), q); s.paste(b, (x + i * w, y))
            d.text((x, y + g + 2), n, font=F); x += max(3 * w, 100) + 10; h = max(h, g)
        s.crop((0, 0, W, y + h + 20)).save(sys.argv[2]); print(y + h)
