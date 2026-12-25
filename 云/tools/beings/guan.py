"""罐蟹（看懂能躲那场戏）：缩着就是一只罐子，灯走了才冒眼睛、长脚。
  python3 -B guan.py 看 图.png    每一格    python3 -B guan.py 场 出赶集路上的样子和动图    python3 -B guan.py 出 写进 正式/三处偷/sand_guanxie
颜色照赶集路 4418 那只真罐子，逆光压暗。它在戏里一直朝左走，图会翻过来，所以亮边画在图的左边。"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tou; from tou import *
from liu import feetcut, rot_
JR = ['#2a0d0c', '#3f1a15', '#582a20', '#70402e', '#8a5a41', '#a57858', '#c39a72']; RIM_ = '#f0c98c'; RP = ['#4a2f22', '#8d6a48', '#c2a070']
CR = ramp(28, .098, [.30, .39, .48, .57, .66], 18); CRF = ramp(30, .104, [.38, .48, .58, .68, .77], 18); STK_ = ramp(34, .070, [.38, .48, .58, .68], 16); LT = (-.5, -.72)
Z = dict(up=0, tilt=0, sq=0, eyes=(), legs=0, ph=None, claw=0, wave=0)
def guan(p=None):
    """up 罐子离地几格；tilt 歪几度；sq 往下墩；eyes = 每只 (冒出几格, 往哪瞟 -1～1, 闭着没有)；legs 腿伸出几成；ph 走到第几格；claw 两只钳子伸出几成；wave 举着的那只抬多高"""
    p = {**Z, **(p or {})}; L = []; u, q, a = p['up'], p['sq'], p['tilt']; cx, by = 36, 63.4-u
    def T(z):
        o = []
        for k in z.split():
            h = k.endswith('!'); w = k.rstrip('!').split(','); o.append(','.join(['%.2f' % (cx+(float(w[0])-36)*(1+q*.03)), '%.2f' % (by+(float(w[1])-63.4)*(1-q*.035))])+'!'*h)
        return rot(' '.join(o), a, cx, by-8)
    T_ = lambda z: ' '.join(T(','.join(k.split(',')[:2]))+','+k.split(',')[2] for k in z.split())
    def leg(i, near):
        e = p['legs']
        if e <= 0: return
        s = S(80, 68); x0 = 27+i*9; d = ((-.9, -.55, .75), (-1.15, .5, 1.1))[near][i]; fx = 36+(x0-36)*1.1+d*6.4*e; up = 0
        if p['ph'] is not None: x_, up = gait(p['ph']+(4 if (i+near) % 2 else 0), 8, 1.4, 0, 3.8 if i == 2 and near else 2); fx += x_
        hy = by-3.4; ky = min(hy+(1.2-4.6*e), 59); kx = (x0+fx)/2+d*3.4*e; R = CRF if i == 2 and near and p['ph'] is not None else CR if near else CR[:3]; ty = 63.7-up
        lm(s, f'{x0},{hy},2 {kx},{ky},1.8', R, 2); m = lm(s, f'{kx},{ky},1.7 {(kx+fx)/2+d*1.2},{(ky+ty)/2},1.2 {fx},{ty-.6},.7', R, 2); s.line(s.a, f'{kx-1},{ky-.8} {kx+.6},{ky-1}', R[-1]); L.append(feetcut(s))
    [leg(i, 0) for i in range(3)]
    # 罐口里头是黑的，眼睛从里头出来
    s = S(80, 68); s.fill(s.blob(T('28.6,38 31,36.4 41,36.4 43.4,38 41,40.6 31,40.6')), JR[0]); L.append(s)
    for k, e in enumerate(p['eyes']):
        if not e: continue
        h, look, shut = e; s = S(80, 68); x, y = [float(z) for z in T(f'{33.4+k*5.4},39').split(',')]; tx, ty = x+look*2.6+(k-.5)*1.2, y-h; lm(s, f'{x},{y+1},1.4 {(x+tx)/2-look*.6},{(y+ty)/2+1},1.2 {tx},{ty+1.6},1.2', STK_, 2)
        X, Y = int(round(tx)), int(round(ty)); s.px(X-2, Y-3, '.ww./wwwb/wwwb/wwwb/.bb.' if not shut else '..../.ss./ssss/dddd/.ss.', {'w': '#ffeec4', 'b': '#c99a68', 's': STK_[2], 'd': JR[0]})
        if not shut: s.px(X-1+int(round(look)), Y-1, 'kk/kk', {'k': '#1b0f0e'})
        L.append(s)
    # 罐子：矮胖，肩膀圆，颈上缠两道旧绳，肚子上补过一块
    s = S(80, 68); m = v(s, T('30.6,42! 41.4,42! 43,44.4 48,47.6 50.6,52.6 49,58.4 44.4,63.4! 27.6,63.4! 23,58.4 21.4,52.6 24,47.6 29,44.4'), JR[:6], 11, light=LT)
    s.cut(m, T('24,59.6 30,61 42,61 48.4,59.4 45,64 27,64'), JR[1]); s.cut(m, T('27,62.2 36,62.8 45.4,62 45,64 27,64'), JR[0])
    s.cut(m, T('38.6,51.6 43.6,51 45.4,54.6 42.6,57.6 38.4,56.6 37.4,54'), JR[2]); s.line(m, T('38.8,51.8 43.4,51.2 45,54.4'), JR[1]); s.line(m, T('27.4,48 26,52 27,56'), JR[5]); s.line(m, T('33,45.4 31.4,49 32.4,52.4'), JR[1]); s.line(m, T('32.4,52.4 30.6,55'), JR[2]); L.append(s)
    s = S(80, 68); n = v(s, T('30.4,39 41.6,39 41,41.4 42.4,44.4 29.6,44.4 31,41.4'), JR[1:6], 3, light=LT); [s.line(n, T(z), c) for z, c in (('30,42.4 36,43.4 42.4,42.2', RP[1]), ('30,43.6 36,44.6 42.6,43.4', RP[0]))]; lm(s, T_('40.6,43,.9 42.4,46,.8 41.8,48.6,.7'), RP, 1)
    r = v(s, T('28.2,38.6 31,39.8 41,39.8 43.8,38.6 43.4,40.8 40.6,42 31.4,42 28.6,40.8'), JR[2:7], 2, light=LT); L.append(s)
    [leg(i, 1) for i in range(3)]
    c = p['claw']
    # 两只钳子一边一只，左边那只小、垂着，右边那只大、举着
    for sd, x, w, g in ((-1, 25, .95, 0), (1, 47.4, 1.35, 1)) if c else ():
        s = S(80, 68); y = 57.4-u*.8; hx, hy = x+sd*(6+g*1.4)*c, y-(g*2.6+p['wave']*(1 if g else -.35))*c; R_ = CR if g else CR[:4]; k = w*(.5+.5*c); rr = -(14 if g else -8)*sd; z = lambda t: rot(' '.join('%.2f,%.2f' % (hx+sd*a_*k, hy+b_*k) for a_, b_ in t), rr, hx, hy)
        lm(s, f'{x-sd*2},{y+.6},1.7 {x+sd*3.4*c},{y+3},1.8 {hx-sd*.6},{hy+1.8},1.6', R_, 2)
        m = v(s, z(((-2.4, 2.4), (-3.4, -1), (-2.6, -4.4), (-.8, -6.4), (-.6, -3.2), (.4, -1.4), (2, -3), (2.6, -5), (4, -2.4), (3.4, 1.4), (.8, 3))), R_, 3, light=LT, sh=CR[0]); s.line(m, z(((-2.4, -.6), (-1.8, -3.6))), R_[-1]); L.append(s)
    o = S(80, 68)
    for t in L: o.over(t)
    a_ = arr(o.tidy()); return edge(a_, by-29)
def edge(a, top):
    """左上沿一线暖光，和真罐子一样只在肩膀往上，断在自然的地方"""
    m = a[..., 3] > 0; y, x = np.mgrid[:68, :80]; w2 = m & np.roll(m, 1, 1) & ~np.roll(m, 2, 1) & (y < top+15) & (y > top+5) & (x < 40); a[w2, :3] = np.round(a[w2, :3]*.72+np.array(hexc(RIM_)[:3])*.28); L_ = m & ~np.roll(m, 1, 1); t = m & ~np.roll(m, 1, 0); low = a[..., :3].sum(-1) < 640
    k = (L_ & (y < top+19) & (y > top+3) | t & (x < 38) & (y < top+22)) & low & (x < 46); a[k, :3] = np.round(a[k, :3]*.28+np.array(hexc(RIM_)[:3])*.72); return a
E2 = lambda h, l, s=0, h2=None, l2=None, s2=None: ((h, l, s), (h if h2 is None else h2, l if l2 is None else l2, s if s2 is None else s2))
ST = dict(up=8, legs=1, claw=1, eyes=E2(9, .4))
CEL = [ # 0 罐子　1 冒一点　2 一只眼睛　3 往左瞄　4 第二只也上来　5 6 往左、往右　7 各看各的　8 眨一下　9 往上一顶　10 腿撑出来，歪着　11 站直了　12 13 钳子　14 15 站着　16～23 走　24～27 坐下
    {}, dict(eyes=((3, 0, 0), 0)), dict(eyes=((8, 0, 0), 0)), dict(eyes=((8, -1, 0), 0)), dict(eyes=E2(8, -1, h2=4, l2=0)), dict(eyes=E2(9, -1)), dict(eyes=E2(9, 1)), dict(eyes=E2(9, -1, l2=1)), dict(eyes=E2(8, 0, 1)),
    dict(up=2, sq=-1.6, eyes=E2(8, .3), legs=.25), dict(up=5, tilt=7, eyes=E2(8.6, -.4), legs=.7), dict(up=9, tilt=-4, sq=-1, eyes=E2(10, .3), legs=1), dict(ST, claw=.45, eyes=E2(9, 1)), dict(ST, wave=5),
    dict(ST), dict(ST, up=7.4, sq=.5, wave=1, eyes=E2(8.6, .4))]+[dict(ST, up=8+(-1.2, .6, 1.4, .2)[i % 4], sq=(1.4, .2, -.8, 0)[i % 4], tilt=(1, -3.4, -5, -4, -1, 3.4, 5, 4)[i], ph=i, wave=(-1.4, 1, 3.4, 1)[i % 4], eyes=((9+(.8, -1.6, -.4, 1.6)[i % 4], .8+(.5, .2, -.5, -.2)[i % 4], 0), (9+(1.6, -.4, -1.8, .4)[i % 4], .8+(.5, .4, -.3, -.4)[i % 4], 0))) for i in range(8)]+[
    dict(up=5, legs=.7, claw=.4, tilt=3, eyes=E2(9, .4)), dict(up=1.4, legs=.2, eyes=E2(9.6, 0)), dict(sq=2.4, eyes=E2(7, 0, 1)), dict(sq=.6, eyes=E2(5, -1, h2=3, l2=1))]
ANI = {'jar': ([0], 0, '缩着，就是一只罐子'), 'out': ([1, 2, 3, 3, 4, 5, 5, 6, 6, 7, 7, 8, 9, 10, 11, 12, 13, 14], 0, '先冒一只眼睛，再一只，左右瞄，各看各的，眨一下，罐子一顶，腿撑出来，1.8 秒。末格接 idle'),
       'in': ([24, 25, 26, 26, 27, 1, 0], 0, '腿一收，往下一墩，眼睛最后缩进去，0.7 秒'), 'idle': ([14]*4+[15]*4+[14]*3+[13], 1, '站着，举一下钳子'), 'walk': (list(range(16, 24)), 1, '一格 1.4 像素，每秒 14')}
def cells(): return [guan(p) for p in CEL]
if __name__ == '__main__' and sys.argv[1:2] == ['看']:
    C = cells(); bad = 0
    for i, q in enumerate(C):
        m = q[..., 3] > 0; ys, xs = np.where(m); lab, n = ndi.label(m, np.ones((3, 3))); w = ([f'脚底 {ys.max()}'] if ys.max() != 63 else [])+(['碰边'] if xs.min() < 1 or xs.max() > 78 or ys.min() < 1 else [])+([f'断开 {n}'] if n > 1 else []); bad += bool(w); w and print(i, w)
    print(len(C), '毛病', bad); o = Image.new('RGB', (7*400, 4*340), (222, 178, 146)); [o.paste(q, (i % 7*400, i//7*340), q) for i in range(len(C)) for q in [Image.fromarray(C[i]).resize((400, 340), 0)]]; o.save(sys.argv[2])
if __name__ == '__main__' and sys.argv[1:2] == ['场']:
    import crowd_place as K; C = cells(); D_ = OUT+'/正式/三处偷/'
    def at(im, i, x, y, f=1): q = Image.fromarray(C[i][:, ::-1] if f else C[i]); im.paste(q, (x-(79-36 if f else 36), y-64), q)
    bg = np.array(K.shot([4120, 220], 'noon', K.crowd_new)[1])[..., :3]; X, Y = 4448-4120, 404-220+int(sys.argv[2]) if len(sys.argv) > 2 else 404-220; fr = []; px = X
    seq = [0]*8+ANI['out'][0]+[16+k % 8 for k in range(48)]+ANI['in'][0]+[0]*10
    for i in seq:
        px -= 1.4 if 16 <= i < 24 else 0; im = Image.fromarray(bg.copy()); d = ImageDraw.Draw(im, 'RGBA'); x = int(round(px)); [d.rectangle([x-13+abs(k-1)*2, Y+k-1, x+14-abs(k-1)*2, Y+k-1], fill=(43, 18, 26, 204)) for k in range(4)]; at(im, i, x, Y); fr.append(im)
    show = [fr[k].crop((210, 100, 380, 210)).resize((680, 440), 0) for k in (0, 10, 15, 20, 25, 45)]; o = Image.new('RGB', (2040+20, 890)); [o.paste(q, (k % 3*690, k//3*450)) for k, q in enumerate(show)]; o.save(D_+'罐蟹_4倍.png')
    o = Image.new('RGB', (970, 270)); o.paste(fr[0], (0, 0)); o.paste(fr[25].convert('L').convert('RGB'), (490, 0)); o.save(D_+'罐蟹_原大和去色.png'); G = [f.crop((200, 90, 400, 215)).resize((800, 500), 0) for f in fr]; pal = G[25].quantize(255, dither=0); G = [g.quantize(palette=pal, dither=0) for g in G]; G[0].save(D_+'动图_罐蟹.gif', save_all=True, append_images=G[1:], duration=100, loop=0)
if __name__ == '__main__' and sys.argv[1:2] == ['出']:
    import json
    C = cells(); n = 'sand_guanxie'; d = OUT+'/正式/三处偷/'+n; os.makedirs(d, exist_ok=True); o = Image.new('RGBA', (800, 68*-(-len(C)//10))); [o.paste(Image.fromarray(q), (i % 10*80, i//10*68)) for i, q in enumerate(C)]; o.save(f'{d}/{n}.png')
    J = json.load(open(f'{CH}/sand_crowd_11/sand_crowd_11.json')); J.pop('tops', None); J.update(_comment='tools/beings/guan.py 画的', sheet=n+'.png', note='罐蟹（看懂能躲那场戏）：缩着就是一只罐子。光画死在图里了，不用再打光', cols=10, count=len(C), eyes=[None]*len(C), look=[0]*len(C), anims={k: dict(frames=f, loop=bool(l), note=z) for k, (f, l, z) in ANI.items()})
    json.dump(J, open(f'{d}/{n}.json', 'w'), ensure_ascii=False, indent=1); print(n, len(C), {k: len(a['frames']) for k, a in J['anims'].items()}, list(J))
