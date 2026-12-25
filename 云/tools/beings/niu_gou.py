"""被钩的牛（赶集路，scripts/tether.gd）：断角那头，戴着麻绳笼头，拴在下巴底下的短木桩上。飞碟的钩子勾住笼头往上提，提不动。
  python3 -B niu_gou.py 看 图.png     python3 -B niu_gou.py 场     python3 -B niu_gou.py 出 → 正式/三处偷/tether_牛/
钩子在世界里不动（代码拿「被钩」第一格的点），所以被钩四格的钩点一样，头往上去，笼头上那圈绳子越来越短。"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import niu as NI; from niu import *
NI.coat(1); ROP = ramp(68, .050, [.36, .48, .60, .71, .80], 14); WOD = ramp(40, .044, [.24, .32, .41, .50, .60], 18)
WD = 116; HOOK = (97, 3); POST = (84, 63); ly = NI.ly = lambda: S(WD, 68)
def bake(L):
    o = np.zeros((68, WD, 4), np.uint8); A = [arr(s.tidy()) for s in L]
    for q in A: o = np.where(q[..., 3:] > 0, q, o)
    m = o[..., 3] > 0; e = o*0
    for q in A: z = tou.lit(q, 1, m); e = np.where(z[..., 3:] > 0, z, e)
    return o, e
def one(p):
    """niu() 的一格，加笼头、木桩。up=1 时笼头给钩子扯着。返回 (素, 带光), 缰绳系在哪"""
    p = {**B0, **p}; L = NI.niu(p); (X, Y), ht = p['head'], p['ht']
    r = lambda *q: rot(' '.join('%.2f,%.2f' % (X+a*1.12, Y+b*1.14) for a, b in q), ht, X, Y)
    s = ly(); q = lambda z, w: ' '.join(k+f',{w}' for k in z.split())
    lm(s, q(r((1.4, 8.4), (6, 6.4), (10.6, 5)), .75), ROP[:4], 1); lm(s, q(r((11.8, -.4), (10.6, 3), (10, 8)), .95), ROP, 1)          # 腮帮一道，鼻梁一道
    ring = [float(k) for k in r((9.6, 9)).split(',')]; v(s, f'{ring[0]-1.6},{ring[1]} {ring[0]},{ring[1]-1.6} {ring[0]+1.6},{ring[1]} {ring[0]},{ring[1]+1.6}', HRN[:4], 1)
    if p.get('up'):          # 鼻梁上那道绳子给钩子扯成一个尖，两股都绷着
        a, b = ([float(k) for k in r(z).split(',')] for z in ((11.8, -.6), (10, 7.6))); hx, hy = HOOK
        for e in (b, a): lm(s, f'{e[0]},{e[1]},.8 {(e[0]+hx)/2},{(e[1]+hy)/2},.7 {hx},{hy+.6},.8', ROP[:4] if e is b else ROP, 1)
    L.append(s)
    # 短木桩：劈出来的，顶上砸毛了，缠两圈绳
    s = ly(); x, y = POST; m = v(s, f'{x-2},{y+.4}! {x-2.6},{y-6} {x-3},{y-11.4}! {x-1.2},{y-12} {x-.4},{y-13.6}! {x+1.4},{y-12.8} {x+2.4},{y-11}! {x+2.8},{y-5} {x+1.8},{y+.4}!', WOD, 3, light=(-.2, -.8)); s.line(m, f'{x+.8},{y-11} {x+.2},{y-7} {x+1},{y-1}', WOD[0]); s.line(m, f'{x-1.4},{y-10.4} {x-1.6},{y-6}', WOD[4])
    lm(s, f'{x-3},{y-4.4},.8 {x},{y-3.4},.9 {x+3},{y-4.2},.8', ROP[:4], 1); lm(s, f'{x+2.4},{y-4},.7 {x+4.6},{y-1.4},.6 {x+3.8},{y+.2},.6', ROP[:4], 1); s.a[64:] = False; L.append(s)
    return bake(L), ring
T0 = B0['tail']; UP = dict(up=1, shut=2, neck=0); BK = ((27, 0), (36, 0))          # 后腿往前收，屁股往下坐
P_ = [ # 0 1 嚼　2 眨眼　3 扇耳朵　4～11 甩尾巴　12 13 14 15 被钩　16～21 松开
    {}, dict(jaw=1.2, br=.6), dict(shut=1, br=.4), dict(ear=-26)]+NI.STAND[5:13]+[
    dict(UP, head=(83, 23.4), ht=4, ear=-20, tail=(T0[0], (15, 36), (13, 44), (14, 50))),
    dict(UP, head=(82, 20), ht=-16, tilt=-6, dy=1, ear=-44, feet=(*BK, (62, 1.4), (69, 0)), tail=(T0[0], (13, 33), (9, 39), (7, 45))),
    dict(UP, head=(80.6, 18.4), ht=-28, tilt=-10, dy=1.6, ear=-58, feet=(*BK, (62, 3.2), (69, 1)), tail=(T0[0], (12, 32), (7, 36), (4.6, 42))),
    dict(UP, head=(81.4, 19), ht=-24, tilt=-9, dy=1.8, ear=-46, feet=(*BK, (63, 1), (68, 3.4)), tail=(T0[0], (12.6, 33), (8, 39), (7.4, 45)), jaw=1.4),
    dict(head=(82, 29), ht=46, tilt=-3, dy=1.2, ear=10, shut=1, feet=((26, 0), (34, 0), (63, 0), (70, 0)), tail=(T0[0], (15, 36), (13, 44), (14, 50))),
    dict(head=(83, 33), ht=52, tilt=1, dy=.8, ear=24, shut=1), dict(head=(82.6, 29), ht=42, ear=-34, shut=1), dict(head=(82.4, 28), ht=39, ear=16), dict(ear=-34), dict(ear=6, shut=1)]
ROW = {'平时': [0]*5+[1]*3+[0]*3+[1]*3+[0]*2+[2]+[0]*6+[3]+[0]*5+list(range(4, 12))+[0]*4+[1]*3+[0]*3+[1]*3+[0]*7+[2]+[0]*5+[4, 5, 6, 7, 8, 9, 10, 11]+[0]*6, '被钩': [12, 13, 14, 15], '松开': [16, 16, 17, 17, 18, 19, 20, 21]}
def allc(): return [one(p) for p in P_]
if __name__ == '__main__' and sys.argv[1:2] == ['看']:
    Q = allc()
    for i, ((_, q), _) in enumerate(Q): m = q[..., 3] > 0; lab, c = ndi.label(m, np.ones((3, 3))); ys, xs = np.where(m); (ys.min() < 1 or xs.min() < 1 or xs.max() > WD-2 or ys.max() != 63 or c != 1+(lab[60, POST[0]] != lab[30, 40])) and print(i, '毛病', c, ys.min(), xs.min(), xs.max(), ys.max())
    o = Image.new('RGB', (6*WD*4, 4*280), (222, 178, 146))
    for i, q in enumerate(Q): z = Image.fromarray(q[0][1]).resize((WD*4, 272), 0); o.paste(z, (i % 6*WD*4, i//6*280), z)
    o.save(sys.argv[2])
if __name__ == '__main__' and sys.argv[1:2] == ['场']:
    # 赶集路上：甩尾巴 → 钩子下来 → 咬住提不动 → 松开。钩子、机身、绳子都是游戏里的图，绳子照 tether.gd 的 _rope 画
    import crowd_place as K; import guan; G_ = str(K.游/'art/newlook')+'/'; im_ = lambda n: Image.open(G_+n).convert('RGBA'); Q = allc(); CAM = (4310, 196); OX = (4498, 404)
    bg = K.shot(list(CAM), 'noon', K.crowd_new)[1]; bg = Image.fromarray(np.array(bg)[..., :3]); body = im_('drone/机身.png').crop((0, 0, 124, 86)); eye = im_('drone/眼.png').crop((0, 0, 124, 86)); hk = im_('drone/钩子.png').crop((248, 360, 372, 480)); rp = np.array(im_('tether/绳子.png')); jar = Image.fromarray(guan.guan({})[:, ::-1])
    def frame(c, sag, reach, off=0):
        im = bg.copy(); ox, oy = OX[0]-CAM[0], OX[1]-CAM[1]; im.paste(jar, (4448-CAM[0]-43, oy-64), jar); z = Image.fromarray(Q[c][0][1]); im.paste(z, (ox-50, oy-63), z)
        a = np.array([ox-50+POST[0], oy-12.]); b = np.array(Q[c][1])+(ox-50, oy-63); n = int(max(abs(b-a))+4*abs(sag))
        for i in range(n+1):
            k = i/n; p = np.round(a+(b-a)*k+np.array([0, sag])*4*k*(1-k)).astype(int); fl = abs(b[0]-a[0]) >= abs(b[1]-a[1])
            for j in range(3):
                q = rp[1+j, i % 64]; q[3] and im.putpixel((int(p[0]+(0 if fl else j-1)), int(p[1]+(j-1 if fl else 0))), tuple(int(e) for e in q[:3]))
        hx, hy = ox-50+HOOK[0], oy-63+HOOK[1]; lx, ly_ = hx+off, hy-50-(50-reach)*.6
        if reach > 17: h = hk.crop((0, 106-reach+17-0, 124, 107)) if reach < 50 else hk.crop((0, 56, 124, 120)); im.paste(h, (int(lx)-62, int(ly_)+(17 if reach < 50 else 0)), h)
        im.paste(body, (int(lx)-62, int(ly_)-56), body); im.paste(eye, (int(lx)-62, int(ly_)-56), eye); return im
    seq = [(c, 7, 0, 46-i*1.2) for i, c in enumerate([0]*4+list(range(4, 12))+[0]*6)]+[(0, 7, r_, 14-i*2.4) for i, r_ in enumerate((18, 26, 36, 44, 48))]+[(12, 0, 50, 0), (13, 0, 50, -1)]+[(14+i % 2, 0, 50, -2-(i % 3)) for i in range(14)]+[(c, 7, max(0, 40-i*10), -6-i*3) for i, c in enumerate(ROW['松开'])]+[(c, 7, 0, -28-i*3) for i, c in enumerate([0]*10)]
    fr = [frame(*q) for q in seq]; D_ = tou.DST3+'/'; show = [fr[k].crop((90, 60, 260, 230)).resize((680, 680), 0) for k in (0, 7, 23, 25, 26, 40)]; o = Image.new('RGB', (2060, 1370)); [o.paste(q, (k % 3*690, k//3*690)) for k, q in enumerate(show)]; o.save(D_+'被钩的牛_4倍.png')
    o = Image.new('RGB', (970, 270)); o.paste(fr[27], (0, 0)); o.paste(fr[27].convert('L').convert('RGB'), (490, 0)); o.save(D_+'被钩的牛_原大和去色.png'); g = [f.crop((90, 50, 270, 230)).resize((720, 720), 0) for f in fr]; pal = g[27].quantize(255, dither=0); g = [q.quantize(palette=pal, dither=0) for q in g]; g[0].save(D_+'动图_被钩的牛.gif', save_all=True, append_images=g[1:], duration=100, loop=0)
if __name__ == '__main__' and sys.argv[1:2] == ['出']:
    import json; Q = allc(); d = tou.DST3+'/tether_牛'; os.makedirs(d, exist_ok=True); o = Image.new('RGBA', (WD*len(Q), 68)); [o.paste(Image.fromarray(q[0][1]), (i*WD, 0)) for i, q in enumerate(Q)]; o.save(d+'/牛.png')
    J = {'_': 'tools/beings/niu_gou.py 画的。木桩画在格子里，在脚往右 %d；tether.json 的 stake 要跟着：[ox 的 x + %d, ox 的 y]' % (POST[0]-50, POST[0]-50), '格': [WD, 68], '脚': [50, 63], **ROW, '钩': [list(HOOK)]*len(Q), '缰': [[int(round(k)) for k in q[1]] for q in Q]}; json.dump(J, open(d+'/牛.json', 'w'), ensure_ascii=False); print(len(Q), J)
