"""把「两个人的事」摆到它那条街上连着放：时间表照 er.json（和 pairs.json 一个写法），步子照 pairs.gd 的 _pose() 和 patrol_look.gd 的 stride() 走，光照 sun_body.gdshader。
  python3 -B er_place.py 文件夹 [哪件…]      每件：1 倍、3 倍动图，1 倍去色，一张关键几格"""
import sys, os, json; _Q = sys.argv[:]; sys.argv = ['x', 'no']
import os, er, place as PL, numpy as np; from PIL import Image
P = json.load(open('er.json')); FL = json.load(open('../../../cloud_steam/data/maps/sand_ji.json'))['flow']; B0 = json.load(open('../../../cloud_steam/data/maps/sand_ji.json'))
FEET = (2, 6); BEAT = .1
def line(x, y0):
    """街面在 x 有多高：几条线里挑离 y0 最近的"""
    o = [float(np.interp(x, [p[0] for p in f['line']], [p[1] for p in f['line']])) for f in FL if f['line'][0][0] <= x <= f['line'][-1][0]]; return min(o, key=lambda y: abs(y-y0))
def stride(w, n, sec, room):
    c = w.get('feet', FEET); best, off, k = sec, 9e9, 1
    if sec <= 0: return 0
    while True:
        t = (c[k % 2]-c[0]+n*(k//2))*BEAT
        if t > room+.001 or abs(t-sec) >= off: return best
        off, best = abs(t-sec), t; k += 1
def pose(w, t):
    """(离原处多远, 高低, 朝哪, 前后, 第几格)"""
    A = w['j']['anims']; x = dy = 0.; f = w['f']; z = 0; base = 'idle'; cur = None; t0 = 0.
    for i, s in enumerate(w['steps']):
        if t < s[0]: break
        o = s[2] if len(s) > 2 else {}; into = t-s[0]
        if s[1] == 'flip': cur = None; t0 = s[0]; f = o['face'] if into >= o.get('sec', .5)*.6-.001 else f; base = o.get('base', base); continue
        F = A[s[1]]['frames']
        if 'to' in o: sp = o.get('speed', w['j'].get(s[1], w['j']['walk'])); room = min([q[0]-s[0] for q in w['steps'] if q[0] > s[0]] or [9e9]); long = stride(w, len(F), abs(o['to']-x)/sp, room)
        else: long = len(F)*BEAT
        now = into < long-.001; z = o.get('z', z); base = o.get('base', base)
        if s[1] == 'turn': f = f if now else o['face']
        elif 'face' in o: f = o['face']
        if 'dy' in o: dy += (o['dy']-dy)*min(into/.3, 1)
        cur = None; t0 = s[0]+long
        if now: cur = F[(FEET[0]+int(into/BEAT+.001)*(-1 if o.get('back') and len(F) > 2 else 1)) % len(F)] if 'to' in o else F[min(int(into/BEAT+.001), len(F)-1)]
        if 'to' in o: k = min(into/max(long, 1e-6), 1); k = 1-(1-k)**2 if o.get('ease') else k; x = x+(o['to']-x)*k if now else o['to']
    if cur is None: F = A[base]['frames']; cur = F[int((t-t0)/.1+.001) % len(F)]
    return x, dy, f, z, cur
ROOM = {'喷嚏': 95, '让路': 95, '背上的草': 75, '矮棚': 135, '包子': 165}
def back(cam, part, keep=()):
    """空街，和盖在人前头的那一层。keep = [(中间, 高低, 多宽)]：这几段里的路人让开，跟 world.json 的 room 一样"""
    sys.path.insert(0, os.environ.get('路人', str(PL.游/'tools'))); import crowd_spots as CS      # 路人=抄本的 tools：照装好以后的名单站
    if not hasattr(CS, '原'): CS.原 = CS.people
    def out(*a): o = CS.原(*a); return [p for p in o if not any(abs(CS.now(p, 20.)[3]-x) < w and abs(CS.now(p, 20.)[4]-y) < 60 for x, y, w in keep)]
    CS.people = out
    a = np.array(PL.world(cam, part, [])); m = np.zeros((270, 480, 4), np.uint8); m[:] = (255, 0, 255, 255); b = np.array(PL.world(cam, part, [(m, cam[0], cam[1], cam[0]-300, cam[1]-300, 1, None, 0)])); return a, ~((b[..., 0] > 250) & (b[..., 1] < 5) & (b[..., 2] > 250))
TUFT = '../../art/characters/_新设计/正式/两个人的事/檐草.png'; DRAG = 3.4
def bit(q, u, floor):
    """一团气、一粒渣第 u 秒在哪、多大。q = [晚几秒, 往前多快, 往上多快, 半径, 活几秒, 往下坠多快]；坠的落到地上就停住。跟 pairs.gd 的 _bit() 同一条式子"""
    u -= q[0]
    if u < 0 or u >= q[4]: return None
    s = (1-np.exp(-DRAG*u))/DRAG; y = -q[2]*s+q[5]*u*u/2; down = q[5] > 0 and y >= floor
    return q[1]*s, floor if down else y, q[3] if q[5] > 0 else q[3]*min(1, .55+u*5)*(1-(u/q[4])**1.7), down
def lump(G, x, y, r, ink, n, flat=False):
    """一小团：一行一行横着填，左右不齐；上头偏前一块亮，底下一行暗。最外一圈不亮"""
    x, y = int(round(x)), int(round(y)); R = int(round(r)); H, W_ = G.shape[:2]
    def row(a, b, yy, c):
        if 0 <= yy < H and b > a: G[yy, max(a, 0):min(max(b, 0), W_), :3] = c
    if flat: row(x-R, x+R+1, y, ink[1]); R > 1 and row(x-R+1, x+R-1, y-1, ink[2]); return      # 落在地上：摊平
    if R < 2: [row(x, x+1+(r > .7 and (i == 0 or r > 1.1)), y-i, ink[1-(i == 0 and r > 1.1)]) for i in range(1+(r > .7))]; return      # 小的：一格、三格、四格
    for d in range(-R, R+1):
        w = np.sqrt(max(r*r-d*d, 0)); a, b = x-int(round(w+np.sin(d*1.9+n)*r*.22)), x+int(round(w+np.sin(d*1.3+n*2.1)*r*.22))+1; row(a, b, y+d, ink[0] if d >= R-(R > 2) else ink[1])
        if R > 1 and -R < d <= 0: row(max(a+1, x-R//3), min(b-1, x+(R+1)//2+1), y+d, ink[2])
def puffs(G, q, t, at, way):
    """at = 从屏上哪一点喷出来"""
    for n, z in enumerate(q['bits']):
        o = bit(z, t-q['t'], q['up'] if 'x' in q else q['from'][2])
        if o: lump(G, at[0]+way*o[0], at[1]+o[1], o[2], [tuple(int(c[i:i+2], 16) for i in (0, 2, 4)) for c in q['ink']], n, o[3])
BUN = TUFT.replace('檐草', '包子')
def dropped(k, x0, y0, x1, y1, hop):
    """第 k 份路程在哪：1 落地，1～1.7 弹起 hop 格再落。pairs.gd 的 _dropped() 同一条式子"""
    if k < 1: return x0+(x1-x0)*k*.8, y0+(y1-y0)*k*k
    m = min((k-1)/.7, 1); return x0+(x1-x0)*(.8+.2*m), y1-hop*4*m*(1-m)
def movie(k, dt=.1):
    q = P[k]; cam = q['cam']; night = float(q['part'] == 'evening'); y0 = {'喷嚏': 1250, '让路': 690, '背上的草': 690, '矮棚': 930, '包子': 690}[k]; bg, fg = back(cam, q['part'], [(q[s]['x'], y0, ROOM[k]) for s in 'ab']); W = {}; O = []
    for s in 'ab': u = q[s]; j, C, _ = er.make(u['who']); W[s] = dict(j=j, C=C, f=u['f'], steps=q['do'][s], x=u['x'], area=u['area'])
    for i in range(int(q['len']/dt)):
        im = Image.fromarray(bg).convert('RGBA'); L = []
        for s in 'ba': w = W[s]; x, dy, f, z, c = pose(w, i*dt+.0005); X = int(round(w['x']+x+5240)); Y = int(round(line(w['x']+x, y0)-292+dy)); L.append((z, dy, s, X, Y, f, c))
        for z, dy, s, X, Y, f, c in sorted(L, key=lambda r: r[:2]):
            w = W[s]; q_, ox, oy, dk = PL.shine(w['C'][c], X, Y, f < 0, cam, w['area'], night, None, '路人'); G = np.array(im).astype(float); yy, xx = np.mgrid[0:270, 0:480]; r = ((xx+cam[0]-X+.5)/15)**2+((yy+cam[1]-Y-2+.5)/2.8)**2; a = (PL.SUN['扁影透']*(1-.35*dk)*np.where(r > .62, .72, 1)*(r < 1))[..., None]; G[..., :3] = G[..., :3]*(1-a)+np.array([0x29, 0x0c, 0x13])*a; im = Image.fromarray(np.round(G).astype(np.uint8)); t = Image.new('RGBA', im.size); t.paste(Image.fromarray(q_), (int(ox-cam[0]), int(oy-cam[1]))); im.alpha_composite(t)
        o = np.array(im.convert('RGB'))
        for r in q.get('puff', []):
            if 'x' in r: X0 = W['a']['x']+r['x']; puffs(o, r, i*dt+.0005, (X0+5240-cam[0], line(X0, y0)-292-cam[1]-r['up']), 1); continue
            w = W[r['from'][0]]; x, dy, f, z, c = pose(w, i*dt+.0005); puffs(o, r, i*dt+.0005, (w['x']+x+5240-cam[0]+f*r['from'][1], line(w['x']+x, y0)-292+dy-cam[1]-r['from'][2]), f)
        for t0, t1, w_, x_, up, _ in q.get('cover', []):
            if t0 <= i*dt+.0005 < t1: z = Image.fromarray(o); c_ = Image.open(TUFT); z.paste(c_, (int(round(W[w_]['x']+x_+5240-cam[0]-c_.width//2)), int(round(line(W[w_]['x']+x_, y0)-292-cam[1]-up))), c_); o = np.array(z)
        for r in q.get('drop', []):                                                                    # 掉在地上的东西：落下来，弹一下，躺到第 keep 秒
            u = i*dt+.0005-r['t']
            if u < 0 or i*dt+.0005 >= r['keep']: continue
            w = W[r['from'][0]]; x, dy, f, z, c = pose(w, r['t']); X0 = w['x']+x+f*r['from'][1]; X1 = W['a']['x']+r['x']; Y1 = line(X1, y0); Y0 = line(w['x']+x, y0)-r['from'][2]; px, py = dropped(u/r['sec'], X0, Y0, X1, Y1, r.get('hop', 0))
            z = Image.fromarray(o); c_ = Image.open(BUN); z.paste(c_, (int(round(px))+5240-cam[0]-c_.width//2, int(round(py))-292-cam[1]-c_.height+1), c_); o = np.array(z)
        o[fg] = bg[fg]; O.append(Image.fromarray(o))
    return O, W
def gif(F, f): F[0].save(f, save_all=True, append_images=F[1:], duration=100, loop=0, optimize=False)
if __name__ == '__main__':
    D = _Q[1]; os.makedirs(D, exist_ok=True)
    BOX = {'喷嚏': (110, 95, 280, 140, 180), '让路': (60, 95, 370, 140, 150), '背上的草': (110, 80, 240, 125, 130), '矮棚': (60, 80, 280, 125, 130), '包子': (70, 95, 320, 150, 90)}      # 3 倍动图剪哪一块：左、上、宽、高；最后一个是放大图的左边
    T = {'喷嚏': [.4, 1.5, 1.8, 2.1, 2.5, 2.9, 3.1, 3.3, 3.7, 4.05, 5.4, 7.2, 8.6, 9.8, 10.3, 10.5, 10.9, 11.9], '让路': [1.4, 3.1, 3.4, 3.7, 4.3, 4.6, 5.1, 5.4, 6.0, 7.1, 9.9, 12.6, 16.5, 17.4, 18.2, 19.4, 22, 26],
         '背上的草': [.5, 1.4, 1.9, 2.2, 2.8, 4.6, 5.1, 6.1, 6.5, 7.0, 7.3, 7.5, 8.2, 9.0, 11.2, 12.1, 13.0, 13.8], '矮棚': [1.0, 3.1, 4.0, 5.1, 6.0, 6.5, 7.1, 7.5, 7.7, 8.4, 9.8, 10.5, 11.8, 12.9, 14.0, 15.1, 17, 19], '包子': [.6, 2.6, 3.4, 4.2, 5.2, 6.4, 6.9, 7.1, 7.6, 8.0, 9.0, 10.8, 12.6, 14.4, 16.0, 19.6, 20.9, 22]}
    T1 = {'喷嚏': [1.5, 2.5, 2.9, 3.1, 3.4, 8.6, 9.8, 10.5, 11.0], '让路': [3.1, 3.4, 3.7, 4.3, 4.6, 5.1, 5.4, 7.1, 17.4], '背上的草': [1.4, 1.9, 2.8, 5.1, 6.1, 7.1, 7.5, 9.0, 12.1], '矮棚': [3.1, 4.0, 5.1, 6.1, 6.5, 7.5, 7.7, 8.4, 9.8], '包子': [2.6, 4.2, 5.6, 6.6, 6.8, 7.6, 8.0, 9.8, 20.9]}
    for k in _Q[2:] or P:
        F, W = movie(k); x0, y1, w_, h_, x1 = BOX[k]; box = (x0, y1, x0+w_, y1+h_); C = [q.crop(box) for q in F]; gif(F, f'{D}/{k}_整屏_1倍.gif'); gif([q.resize((q.width*3, q.height*3), 0) for q in C], f'{D}/{k}_3倍.gif'); gif([q.convert('L').convert('RGB') for q in F], f'{D}/{k}_整屏_1倍去色.gif')
        S = Image.new('RGB', (3*w_*2, 6*h_*2)); [S.paste(C[int(t*10)].resize((w_*2, h_*2), 0), (i % 3*w_*2, i//3*h_*2)) for i, t in enumerate(T[k])]; S.save(f'{D}/{k}_关键几格_2倍.png'); y1 += h_-110
        G = Image.new('RGB', (3*200, 3*110)); [G.paste(F[int(t*10)].crop((x1, y1, x1+198, y1+108)).convert('L'), (i % 3*200, i//3*110)) for i, t in enumerate(T1[k])]; G.save(f'{D}/{k}_关键几格_1倍去色.png')
        G = Image.new('RGB', (3*600, 3*330)); [G.paste(F[int(t*10)].crop((x1, y1, x1+198, y1+108)).resize((594, 324), 0), (i % 3*600, i//3*330)) for i, t in enumerate(T1[k])]; G.save(f'{D}/{k}_放大.png'); print(k, len(F))
