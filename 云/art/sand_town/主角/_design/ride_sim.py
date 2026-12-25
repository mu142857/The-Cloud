"""主角第 4 轮三套姿势的静图稿：吊在飞碟底下飞（hook）、骑粮袋（sack）、坐吊篮（basket）。
每个函数返回 {层名: 150×184 的 RGBA}，脚底在 (92,100)，朝右，和 hero_body.gd 用同一块画布。帽子、脸、上半身用现成的格，胳膊、下摆、触手新画。
直接跑出一张对照：python3 -B ride_sim.py 出图路径"""
import sys, math
import numpy as np
import hero_sim as S, climb_sim as M
from caught_sim import skirt, tube, bez, glove, PRESS, clean, blank, lerp, rnd, G
H, W, OX, OY = 150, 184, 54, 34                                 # 80×72 的格子贴在画布哪儿
SKIN = np.array([(74,34,52),(107,47,60),(140,64,64),(169,85,63),(194,109,75),(215,138,94)]); CUP = (223,165,130); LIGHT = (-.502,-.622,.602)
YY, XX = np.mgrid[:H, :W]
def pad(): return np.zeros((H, W, 4), np.uint8)
def over(a, *bs):
    for b in bs: m = b[..., 3] > 127; a[m] = b[m]
    return a
def put(cell): o = pad(); o[OY:OY+72, OX:OX+80] = cell; return o
def curve(ps, n=40):
    """过每个点的平滑线"""
    ps = [np.array(p, float) for p in ps]; q = [2*ps[0]-ps[1]] + ps + [2*ps[-1]-ps[-2]]; out = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out + [ps[-1]])
def leg(o, ps, far=False, r0=4.2, r1=1.2, cut=(0, 1), dim=0, hem=None):
    """一条触手，照 hero_legs.gdshader 上色。cut = 只画从根数起第几成到第几成（绕到后面的那段留给另一层）"""
    c = curve(ps); d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; long = d[-1]; u = np.linspace(0, long, 34); P = np.c_[np.interp(u, d, c[:, 0]), np.interp(u, d, c[:, 1])]; v = u/long; R = r0+(r1-r0)*v**.85
    best = np.full((H, W), 1.0001); F = np.zeros((3, H, W))
    for k in range(33):
        if not cut[0] <= (v[k]+v[k+1])/2 <= cut[1]: continue
        dx, dy = P[k+1]-P[k]; t = np.clip(((XX-P[k, 0])*dx+(YY-P[k, 1])*dy)/max(dx*dx+dy*dy, 1e-4), 0, 1); r = R[k]+(R[k+1]-R[k])*t; wx = (XX-P[k, 0]-dx*t)/r; wy = (YY-P[k, 1]-dy*t)/r; m = np.hypot(wx, wy); z = m < best; best[z] = m[z]; F[:, z] = np.array([wx[z], wy[z], (u[k]+(u[k+1]-u[k])*t)[z]])
    hi = 4 if far else 5; z = np.sqrt(np.maximum(0, 1-F[0]**2-F[1]**2)); lv = np.clip(np.floor((F[0]*LIGHT[0]+F[1]*LIGHT[1]+z*LIGHT[2]+.55)/1.5*hi+.5), 0, hi)-dim; lv = lv-((F[1] > .62) & (F[2] > .4*long)); c = SKIN[np.clip(lv, 0, 5).astype(int)]
    if not far and not dim: c[(F[2] > .35*long) & (F[2] % 4 < .8) & (F[1] > .35) & (F[1] < .95)] = CUP
    k = best <= 1
    if hem is not None: k &= YY >= hem
    o[k, :3] = c[k]; o[k, 3] = 255; return o
def spiral(x, y, r, a0, turns, n=7, way=1):
    """尖儿卷起来的那个圈"""
    return [(x+way*r*(1-.62*k/(n-1))*math.cos(a0+turns*math.tau*k/(n-1)), y+r*(1-.62*k/(n-1))*math.sin(a0+turns*math.tau*k/(n-1))) for k in range(n)]
def torso(): t = M.TORSO.copy(); t[44:] = 0; return t
CUP_ = [".LL..L.", "LLLLLLL", "MLLLLLM", ".MLMLD.", "..DDD.."]      # 手心朝上托着
def head(o, dx=0, dy=0, mouth=False, hat=0, look=0):
    """头和帽子。dx、dy = 头挪几格；hat = 帽子再晚几格"""
    h = M.HEADS[0].copy(); hm = np.zeros((72, 80), bool); hm[:19] = S.HATS[0]; f = h.copy(); f[hm] = 0; c = h.copy(); c[~hm] = 0
    if mouth: f[26:28, 39:42] = (74, 34, 52, 255); f[25, 40:42] = (107, 47, 60, 255)
    if look:                                                      # 斜眼往下看左边
        for x0 in (34, 43): f[20, x0:x0+4, :3] = SKIN[1]; f[21:23, x0:x0+4, :3] = (245, 201, 92); f[23, x0:x0+4, :3] = (220, 150, 50); f[22:24, x0:x0+2, :3] = (30, 20, 36)
    f = np.roll(f, (dy, dx), (0, 1)); o[f[..., 3] > 127] = f[f[..., 3] > 127]
    for k in range(0, hat+(1 if hat >= 0 else -1), 1 if hat >= 0 else -1): q = np.roll(c, (dy, dx+k), (0, 1)); m = q[..., 3] > 127; m[:19+dy-4] &= k == hat; o[m] = q[m]      # 帽子挪开以后，帽檐底下别漏出洞
    return o
def collar(o, dx=0, dy=0):
    c = S.SHEET[:, :80]; m = (c[..., 3] > 127) & (c[..., 1] > c[..., 0]); m[:26] = m[33:] = False; q = blank(); q[m] = c[m]; q = np.roll(q, (dy, dx), (0, 1)); z = q[..., 3] > 127; o[z] = q[z]; return o

# ---------------------------------------------------------------- 一、吊在飞碟底下飞
NAPE = (23, 25)                                                   # 后领被钩住的那点，格子里：在帽檐后头，链子才看得见
def flag(o, x0, y0, half, L, ang, ph, wave=1.):
    """被风吹着的下摆：从腰带那条线往一个方向飘。ang = 从正下方往后偏几度"""
    dep = np.full((72, 80), -9.)
    for s in np.linspace(-1, 1, 260):
        x, y = x0+s*half, y0+s*1.; lng = L*(1.12 if s < 0 else 1.)+1.5*math.sin(s*5+ph)
        for t in np.linspace(0, 1, 70):
            a = math.radians(-ang*min(1, .35+t)+s*17*(1-.35*t)+math.sin(t*4.4-ph+s*1.6)*13*t*wave); x += math.sin(a)*lng/70; y += math.cos(a)*lng/70; X, Y = int(math.floor(x)), int(math.floor(y))
            if not (0 <= X < 80 and 0 <= Y < 72) or t+s*.2 < dep[Y, X]: continue
            dep[Y, X] = t+s*.2; f = math.sin(s*11+.6+t*1.2); lit = 2.7-1.2*(s*.5+.5)-.8*t+(.9 if f > .72 else -1. if f < -.72 else 0)+(.7 if math.sin(t*4.4-ph+s*1.6) > .55 else 0)
            if t > .93: lit -= .7
            o[Y, X] = (*G[int(np.clip(rnd(lit), 0, 5))], 255)
    return o
HOOK = {"起": dict(sl=.16, ang=6, wave=.35, hx=0, root=0, e=(20, 40), el=(23, 47)), "飞": dict(sl=.50, ang=48, wave=1., hx=1, root=-4, e=(18, 47), el=(25, 44)),
        "放": dict(sl=-.20, ang=-16, wave=.35, hx=1, root=1, e=(31, 53), el=(28, 46)), "踩": dict(sl=-.06, ang=-4, wave=.2, hx=1, root=0, e=(24, 50), el=(24, 44))}
TREAD = [-21, -8, 10, -15, 2, 17]                                 # 落地以后六条各踩在离正中多远
def _leg(st, i, rx, ry, ph, floor):
    """这一段里第 i 条触手过哪几个点"""
    dx, L = [(-4, 31), (1, 36), (3, 29), (-3, 33), (0, 38), (3, 30)][i]; p = ph+i*1.3; x = rx+dx
    if st == "起": return [(x, ry), (x+dx*.9+1.8*math.sin(p), ry+L*.4), (x+dx*1.5-2*math.sin(p), ry+L*.75), (x+dx*2.1+2.5*math.sin(p+.6), ry+L*1.02)]
    if st == "飞":
        th = math.radians([82, 60, 36, 72, 50, 26][i]+5*math.sin(ph+i)); ux, uy = -math.sin(th), math.cos(th); w = lambda k: 4.6*math.sin(p-k*1.7)*min(k, 2)/2
        return [(x, ry)]+[(x+ux*L*k*.30-uy*w(k)*.9, ry+uy*L*k*.30+ux*w(k)*.9+(2 if k == 1 else 0)) for k in (1, 2, 3, 4)]
    if st == "放":                                                # 快到地了：根根伸直往下探，尖儿先往外撇
        s = 1 if TREAD[i] > 0 else -1; g = TREAD[i]; return [(x, ry), (x+g*.22, ry+L*.33), (x+g*.42+1.2*math.sin(p), ry+L*.62), (x+g*.62+1.2*math.sin(p), ry+L*.86), (x+g*.62+s*4, ry+L*.9)]
    s = 1 if TREAD[i] > 0 else -1; g = TREAD[i]; top = min(ry+1, floor-12)      # 踩：膝盖往外顶起来，尖儿贴着地
    return [(x, ry), (x+g*.6, top), (x+g*1.12, top+4.), (x+g*1.08, floor-4.), (x+g*1.0+s*4, floor-1.4), (x+g*1.0+s*9, floor-1.2)]
def _same(ps, n=7):
    """换成一样多的点，两段之间才好慢慢变过去"""
    c = curve(ps); d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; u = np.linspace(0, d[-1], n); return np.c_[np.interp(u, d, c[:, 0]), np.interp(u, d, c[:, 1])]
def hook(st, ph=0., to=None, k=0., sink=0, pull=0):
    """后领挂在钩上。身子从后领往下荡开：每往下一格往后错 sl 格。返回 腿、身 两层，后领那点不动。
    to、k = 往哪一段变、变到几成；sink = 踩着地以后身子坐下去几格；pull = 刚被钩住，领子往上揪几格"""
    A_, B_ = HOOK[st], HOOK[to or st]; m_ = lambda n: lerp(A_[n], B_[n], k); near = st if k < .5 else to
    sl = m_("sl")+.05*math.sin(ph); sh = lambda y: rnd(-max(y-30, 0)*sl); t = np.roll(torso(), -2, 0); o = blank()
    wx = 40+sh(42); flag(o, wx, 40.5, 7.2, 12.5, m_("ang"), ph, m_("wave"))
    for y in range(72): z = np.roll(t[y], sh(y), 0); m = z[:, 3] > 127; o[y, m] = z[m]
    hx = rnd(m_("hx")); head(o, hx, 0, near == "起"); collar(o, hx, -2); ny = NAPE[1]-pull
    for x in range(NAPE[0], 36):                                  # 后领揪成一个尖，褶子从钩子那儿散到肩上
        u = (x-NAPE[0])/12; top = ny+(8+pull)*u**1.15; bot = ny+2+(13+pull)*u**.75
        for y in range(rnd(top), rnd(bot)+1): v = (y-top)/max(bot-top, 1); f = math.sin(v*9+.5); o[y, x] = (*G[int(np.clip(rnd(4.4-2.8*v+(.8 if f > .6 else -.9 if f < -.6 else 0)), 0, 5))], 255)
    e = [lerp(a, b, k) for a, b in zip(A_["e"], B_["e"])]; el = [lerp(a, b, k) for a, b in zip(A_["el"], B_["el"])]
    if near == "起": e[0] += 2*math.sin(ph)
    if near == "飞": e[1] += 1.5*math.sin(ph)
    tube(o, bez((33+sh(36), 36), (29, 39), tuple(el), tuple(e)), 2.7, 2.3, M.NEAR); glove(o, M.OPEN if near == "起" else M.OPEN[::-1], rnd(e[0])-3, rnd(e[1])-(5 if near == "起" else 1))
    hd = (48.5+hx, 12.); tube(o, bez((48.5+sh(36), 35.5), (55, 38), (57+hx, 27), (hd[0]+2.5, hd[1]+3.5)), 2.7, 2.3, M.FAR_); glove(o, [r[::-1] for r in PRESS], rnd(hd[0])-2, rnd(hd[1])-2, 1)
    B = pad(); rx = OX+wx+rnd(m_("root")); ry = OY+45.5+sink
    for i in range(6):
        a = _same(_leg(st, i, rx, ry, ph, 100))
        if to: a = a*(1-k)+_same(_leg(to, i, rx, ry, ph, 100))*k
        a[:, 1] = np.minimum(a[:, 1], 99.) if "踩" in (st, to) else a[:, 1]; leg(B, a, i < 3, 4.7, 1.1)
    return {"腿": B, "身": np.roll(put(clean(o)), sink, 0)}

# ---------------------------------------------------------------- 二、骑粮袋
SIT = -15                                                         # 她的正中在绳子左边几格
BOWL = (15, 40)                                                   # 骑着袋子端碗：碗底正中在格子里的哪儿
def sack(full, ph=0., hold=False, hole=(-9, 37), bw=22., bowl=False):
    """袋口在 (92,100)，绳子往上、x 也是 92。full = 还剩几成：越瘪她滑得越低。返回 袋后、袋前、绳前 三层；hole = 洞在袋口的哪里，bw = 袋子半宽；bowl = 近处那只手不抱绳子了，在身子左边托着一碗面，眼睛看着碗（碗不画）"""
    slip = rnd((1-full)*10); y0 = 14+slip; A, B, C = pad(), pad(), pad(); cx, cy = 92+SIT, 100; body = blank(); o = body
    skirt(o, .10+.35*full, .6, top=43, L=11); t = torso(); m = t[..., 3] > 127; o[m] = t[m]; head(o, 0 if bowl else 1, 1, look=-1 if bowl else 0); collar(o)
    put_ = lambda c: (lambda q: np.roll(q, (y0, SIT), (0, 1)))(put(c)); top = y0-14+100                    # 大衣下摆大约落在哪
    rx = 53-SIT-13-0; rope = 40-SIT                                # 绳子在格子里的 x
    # 远处那只手从绳子后头绕过去抓住，近处那只从前面抱过来
    back = blank(); tube(back, bez((47, 36), (52, 37), (56, 36), (rope+2, 30)), 2.7, 2.2, M.FAR_)
    front = blank()
    if bowl: bx, by = BOWL; tube(front, bez((32, 37), (25, 53), (13, 55), (bx, by+4)), 2.9, 2.2, M.NEAR); glove(front, CUP_, bx-4, by-2)
    else: tube(front, bez((34, 37), (33, 46), (45, 49), (rope-1, 39)), 2.9, 2.3, M.NEAR); glove(front, M.FIST, rope-3, 35)
    fist = blank(); glove(fist, M.FIST, rope-3, 25, 1)
    hipx, hipy = cx, OY+50+y0
    w = bw; Y = 100
    # 后面的两条：从袋子背后绕，只在两边露一点
    leg(A, [(hipx-2, hipy), (92-w-5, hipy+3), (92-w-3, Y+20), (92-w*.4, Y+31)], True, 3.8, 1.6); leg(A, [(hipx+8, hipy), (92+w*.5, Y+4), (92+w+1.5, Y+14), (92+w*.4, Y+26)], True, 3.8, 1.6)
    # 前面的：左边一条兜过袋肚子，右边一条反着兜过来，尖儿各卷一个小圈
    g = 1.2*math.sin(ph)
    leg(B, [(hipx+7, hipy-2), (92+min(w*.45, 8), Y+3+slip*.4), (92+w*.86, Y+10+slip*.4), (92+w*.98, Y+19+slip*.4), (92+w*.55, Y+27+slip*.4), (92+w*.05, Y+28+slip*.4+g)]+spiral(92-w*.05-1, Y+23+slip*.4+g, 3.4, 1.3, .7), False, 4.2, 1.3)
    free = [(hipx-3, hipy-1), (92-w-3, hipy+3), (92-w-3.5, Y+13), (92-w*.72, Y+17+g)]+spiral(92-w*.45, Y+14+g, 3.6, 1.7, .75)
    if hold:
        hx, hy = 92+hole[0], Y+hole[1]
        shut = [(hipx-3, hipy-1), (92-w*.8, hipy+5), (92-w-4, Y+18), (92-w-3, hy-7), (hx-4, hy-1), (hx+1, hy), (hx+5, hy-3), (hx+4, hy-7), (hx+1, hy-6)]
        leg(B, _same(shut, 13)*float(hold)+_same(free, 13)*(1-float(hold)), False, 4.3, 1.9)      # hold 是几成：伸过去、捂住
    else: leg(B, free, False, 4.2, 1.3)
    if full > .3: leg(B, [(hipx+1, hipy), (hipx+4, hipy+7), (hipx+9, Y+12+slip*.3), (hipx+15, Y+13+slip*.3)]+spiral(hipx+18, Y+10+slip*.3, 2.8, 1.4, .7), False, 4.2, 1.2)
    A2 = put_(back); over(A, A2); over(B, put_(clean(body))); over(C, put_(front), put_(fist)); return {"袋后": A, "袋前": B, "绳前": C}

# ---------------------------------------------------------------- 三、坐吊篮
EDGE = ([-26, -21, -10, 0, 10, 15, 26], [-18, -17, -19, -20, -20, -21, -23])      # 前沿离筐底多高，sand-lift 量的
def sit_bowl(rx):
    """端着碗坐吊篮，碗底正中在画布哪儿：搁在扶着筐沿的那只手上"""
    hx = 92+max(-18, -23-rx); return rnd(hx), rnd(100+float(np.interp(hx+rx-92, *EDGE)))-5
def basket(lag=0, hat=0, ph=0., rx=2, tilt=0., pull=0., bowl=False):
    """筐底在 (92,100)。lag = 上半身晚几格（筐往右荡，人还在左边是负的），hat = 帽子再晚几格。返回 筐里（前帮后头）、筐外（前帮前头）两层"""
    A, B = pad(), pad(); o = blank(); t = torso(); sh = lambda y: rnd(lag*np.clip((44-y)/20, 0, 1)); low = 0; edge = lambda x: 100+float(np.interp(x+rx-92, *EDGE))+tilt*(x+rx-92)/28; hx, hx2 = 92+max(-18, -23-rx), 92+min(16, 23-rx); low += rnd(7*pull); side = lambda x: min(max(x, 92-21-rx), 92+21-rx)
    skirt(o, .5, .3, top=43, L=10)
    for y in range(72): z = np.roll(t[y], sh(y), 0); m = z[:, 3] > 127; o[y, m] = z[m]
    head(o, lag, 1, hat=hat, look=-1 if bowl else 0); collar(o, lag)
    # 近处的手扶着筐沿，远处的手拽着那边的吊绳根
    e = (hx-OX, edge(hx)-OY-low-2.); tube(o, bez((33+lag, 37), (25, 45), (e[0]+1, 56), e), 2.8, 2.3, M.NEAR)
    e2 = (hx2-OX, edge(hx2)-OY-low-2.); tube(o, bez((47+lag, 36), (54, 45), (e2[0]+1, 55), e2), 2.6, 2.2, M.FAR_)
    over(A, np.roll(put(clean(o)), low, 0))
    # 触手：三条翻过前沿搭在外面，长短不一，尖儿卷着；一条从左边沿探出去
    def hung(x0, x1, L, way, far=False, wv=0.):
        L = L*(1-pull)-3*pull; x1 = side(x1)
        R = edge((x0+x1)/2); g = 1.3*math.sin(ph+x1)-lag*.6; leg(B, [(x0, R+4), (lerp(x0, x1, .5), R-1.6), (x1, R+1), (x1+g*.3+wv, R+L*.5), (x1+g, R+L)]+spiral(x1+g+way*3.4*(1-pull*.5), R+L+1.5, 3.1*(1-pull*.5), math.pi if way > 0 else 0, -.8 if way > 0 else .8, 6), far, 3.6, 1.2)
    hung(86, 83, 12, -1); hung(92, 93, 15, 1); hung(98, 103, 9, 1)
    if bowl: glove(B, CUP_, sit_bowl(rx)[0]-4, sit_bowl(rx)[1]-2)
    else: glove(B, PRESS, rnd(hx)-3, rnd(edge(hx))-3)
    glove(B, PRESS, rnd(hx2)-3, rnd(edge(hx2))-3, 1); return {"筐里": A, "筐外": B}

if __name__ == "__main__":
    from PIL import Image
    L = [hook("起", 0), hook("起", 2.), hook("飞", 0), hook("飞", 1.6), hook("飞", 3.1), hook("飞", 4.7), hook("放", 0), hook("放", 2.)]+[sack(1.), sack(.5, 1, bw=19), sack(.5, 1, True, bw=19), sack(.1, 2, bw=9)]+[basket(), basket(-2, -1, 1.), basket(2, 1, 2.)]
    o = Image.new("RGB", (120*5, 126*3), (196, 150, 108))
    for i, q in enumerate(L):
        a = pad(); over(a, *q.values()); im = Image.fromarray(a).crop((30, 20, 150, 146)); o.paste(im, (i % 5*120, i//5*126), im)
    o.resize((o.width*3, o.height*3), 0).save(sys.argv[1])
