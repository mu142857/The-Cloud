"""换掉剩下的人形（12-25，octo-anim）：数哥（竹节虫）、驼叔（骆驼）、瞌叔（猫头鹰）、墩子（河狸）。一帧 80×68，脚底 (36,63)，朝右，100 毫秒一格。
动作名、格数、每格是什么都照 cloud_steam/art/patrol/sand_*/ 里原来那份 json，换图就能用。
  python3 -B ju.py 看 图.png 名字 [从 到]     排开看
  python3 -B ju.py 出 名字                   查一遍，写到 云/art/sand_town/居民/"""
import sys, json
from tou import *
import tou
K0 = '#1c120e'
def P_(*q): return ' '.join(','.join(f'{a:.2f}' for a in t) for t in q)
def way(a, e, h): return np.degrees(np.arctan2((a[1]+h[1])/2-e[1], (a[0]+h[0])/2-e[0]))
# ═════ 数哥：坯棚里数砖坯的，一只竹节虫。背着两只手踱步，另两只手掰着指头数，数到一半老忘
TWG = ramp(100, .052, [.27, .36, .46, .56, .66, .75, .83], -30); BRK = ramp(62, .046, [.34, .44, .54, .64], 10); PNK = ramp(38, .062, [.46, .56, .66, .75], 14)
RUST = ramp(36, .072, [.25, .33, .41, .50, .59, .67], 22); STRW = ramp(82, .066, [.40, .52, .64, .75, .85], 6); SCF = ramp(118, .050, [.36, .46, .57, .67], -10)
def shuge(p=None):
    p = {**dict(lean=0, dy=0, head=(46, 19), tilt=6, shut=0, hip=(34.6, 40), legs=((32, 62, 0), (40, 62, 0)), sway=0, ant=0, hat=(0, 0, 0), up1=None, up0=None, lo1=((28, 40), (25.6, 45)), lo0=None, n1='数', n0='捏', nl='背', flip=0, front=0, back=0, sit=0, mouth=0, brow=0, knee=None), **(p or {})}
    L = []; ly = lambda: S(80, 68); b, d = p['lean'], p['dy']; X, Y = p['head']; r3 = lambda q: rot(q, p['tilt'], X, Y); w = p['sway']; hx, hy = p['hip']; hy += d
    sx, sy = 38+b, 27+d*.9+(hy-d-40)*.75                                              # 肩
    def leg(i, R, ox):
        s = ly(); fx, fy, lift = p['legs'][i]; h = (hx+ox, hy+2); k = p['knee'][i] if p['knee'] else ((h[0]+fx)/2+4.6+lift*.6, 50.4+d*.45-lift*.55)
        # 大腿细长，膝盖是一个圆疙瘩，小腿更细，踝子一小节往前翘
        flesh(s, ((*h, 2.8), ((h[0]+k[0])/2+.8, (h[1]+k[1])/2-.4, 2), (*k, 2.5), ((k[0]+fx)/2+.5, (k[1]+fy)/2, 1.5), (fx, fy-1.4, 1.4)), R, 3, sh=TWG[0] if i == 0 else None, inner=180, deep=.6)
        v(s, f'{fx-2},{fy+1.4} {fx-1.8},{fy-1.6} {fx+1.4},{fy-2} {fx+4.6},{fy-.6} {fx+6.4},{fy+1.4}', R, 2); s.line(s.a, f'{fx+1.6},{fy+1} {fx+3.2},{fy-.2}', R[1]); s.a[64:] = False; return s
    def hand(s, x, y, k, R):
        q = {'数': '.d.e/.d.d/ccdd/bccb/.bb.', '数2': 'd.d.e/d.d.d/ccddd/bcccb/.bb..', '捏': 'ccd./bbcd/.bb.', '背': '.cc/bcc/bcb/.ab', '张': 'd..e/.d.d/bccd/.bbcd/..b.', '伸': '..dde/bcc../bcccd/.bbce', '按': '.ccdd/bcb.c/b.b..', '撑': '.cc./bccc/d.d.e'}[k]; o = {'数': (-2, -3), '数2': (-2, -3), '捏': (-1, -1), '背': (-1, -1), '张': (-1, -3), '伸': (-1, -2), '按': (-2, -1), '撑': (-2, -1)}[k]
        s.px(int(round(x+o[0])), int(round(y+o[1])), q, {'a': R[0], 'b': R[1], 'c': R[-3], 'd': R[-2], 'e': R[-1]})
    def armof(a, e, h, R, k, near):
        s = ly(); flesh(s, ((*a, 2.5), ((a[0]+e[0])/2-.3, (a[1]+e[1])/2+.3, 1.9), (*e, 2.3), ((e[0]+h[0])/2, (e[1]+h[1])/2+.2, 1.7), (*h, 1.4)), R, 3, sh=RUST[0] if near else None, inner=way(a, e, h), limb=1, deep=.6); hand(s, *h, k, R); return s
    # 远处的腿、远处两只手
    L.append(leg(1, TWG[:5], 1.6))
    if p['lo0']: L.append(armof((hx+4, hy-9), *p['lo0'], TWG[:5], p['nl'], 0))
    if p['up0']: L.append(armof((sx+3.4, sy+2.4), *p['up0'], TWG[:5], p['n0'], 0))
    # 身子：一根弯着的细杆，肚子那节拖在后头当尾巴
    s = ly(); lm(s, P_((hx-1, hy+1, 3.4), (hx-5-w*.3, hy+6, 2.7), (hx-8-w*.7, min(hy+11-d*.4, 61.6), 2), (hx-8.6-w-(5 if hy > 50 else 0), min(hy+15-d*.6, 62.4), 1.2)), TWG[:6], 3)
    for t in ((-5.4, 6.4), (-7.6, 10.6)): s.line(s.a, f'{hx+t[0]-2-w*.5},{hy+t[1]-1} {hx+t[0]+2.6-w*.5},{hy+t[1]+1}', TWG[1])
    lm(s, P_((hx, hy+2, 4), ((hx+sx)/2-1, (hy+sy)/2+1, 3.2), (sx, sy+1.6, 4), (sx+2.6, sy-4, 2.7), ((sx+X)/2+1.4, (sy+Y)/2, 2.3), (X-3.4, Y+1.4, 2.5)), TWG, 4); s.line(s.a, P_((sx+1.4, sy-3.2), (sx+4, sy-3)), TWG[1]); s.line(s.a, P_((sx+3, sy-5.6), (sx+5.4, sy-5)), TWG[2]); L.append(s)
    L.append(leg(0, TWG, -.6))
    if p['lo1']: s0 = armof((hx-1.6, hy-9.4), *p['lo1'], TWG, p['nl'], 1)
    # 长褂子：没有袖子，肩上一挂，两片前襟敞着，下摆宽，慢半拍
    s = ly(); K = v(s, P_((sx-4.6, sy-2.4), (sx+1.6, sy-3.4), (sx+4.6, sy-.6), (sx+4.4, sy+6), (hx+7+b*.1, hy-6), (hx+8.4+w*.4, hy+1), (hx+8+w, hy+6.4), (hx+3+w, hy+8), (hx-2+w, hy+7), (hx-6.4+w, hy+8.6), (hx-8.4+w*.7, hy+3), (hx-6.6, hy-6), (sx-7, sy+6)), RUST, 6, sh=TWG[0], bias=.02)
    f = lambda *q: P_(*[(hx+x+(w*.85 if y > 3 else w*.35 if y > -4 else 0)+(sx-hx-3.4)*max(0, min(1, (-y-2)/13)), hy+y) for x, y in q])
    s.cut(K, f((3.4, -12), (4.4, -6), (4.2, 1), (5.6, 8.6), (3.4, 8.6), (2.4, 1), (2.8, -6)), RUST[0])                                         # 敞着的那道缝
    s.cut(K, f((-3.6, -9), (-1.4, -9.4), (-1.2, -2), (-2.6, 8.4), (-4.4, 8.6), (-3.4, 0)), RUST[1]); s.line(K, f((-3.8, -8), (-4, 0), (-5, 8)), RUST[0]); s.line(K, f((.6, -5), (1, 1), (.2, 7.6)), RUST[1]); s.line(K, f((-6, 0), (-6.6, 6)), RUST[1])
    s.cut(K, f((-.8, -10), (1.6, -10.4), (1.4, -5), (.2, -3)), RUST[4]); s.cut(K, f((-6, -4), (-4.6, -4.4), (-4.8, 2), (-6.4, 3)), RUST[4]); s.cut(K, f((5.4, -4), (7, -3), (7, 3), (6, 4)), RUST[4])
    s.cut(K, f((-2, 1.6), (1.6, 1), (2, 5), (-1.4, 5.6)), RUST[3]); s.line(K, f((-2, 1.6), (1.6, 1)), RUST[1]); s.line(K, f((-1.6, 5.4), (2, 5)), RUST[1]); L.append(s)                       # 一只贴兜
    if p['lo1']: L.append(s0)
    if not p['sit']: s = ly(); v(s, P_((hx-8.6-w*.6, hy+9), (hx-12.4-w*.6, hy+7), (hx-13-w*.6, hy+9.6), (hx-10.6-w*.6, hy+11.6)), SCA[1:5], 1); L.insert(1, s)      # 尾巴上冒的一片小叶子
    # 围脖：一截旧布，打个结，尾巴甩在后头
    s = ly(); q = v(s, P_((sx-3.4, sy-4), (sx+2, sy-6), (sx+5.6, sy-3.6), (sx+4.4, sy-.4), (sx-1, sy+.6), (sx-4.6, sy-1)), SCF, 3, sh=RUST[0]); s.line(q, P_((sx-3.4, sy-1.8), (sx+1, sy-1.8), (sx+5, sy-3)), SCF[0]); v(s, P_((sx-3.4, sy-3), (sx-7-w*.4, sy-1.6), (sx-9.6-w*.9, sy+3), (sx-7-w*.8, sy+3.6), (sx-3.6, sy)), SCF[:3], 2, sh=RUST[0]); L.append(s)
    # 头：横着一根粗节，嘴在前头。眼睛鼓在两边
    n0 = len(L); EYE.append(None); A = p['ant']; h = ly()
    lm(h, r3(P_((X+3, Y-3, 1), (X+8, Y-8-A, .9), (X+15, Y-9.4-A*1.4, .85), (X+20, Y-6-A*2, .9))), TWG[1:4], 1)
    H = v(h, r3(P_((X-6.4, Y-.6), (X-4, Y-4.6), (X+1, Y-5.4), (X+6, Y-3.8), (X+10, Y-1.6), (X+11.4, Y+1.6), (X+9.4, Y+4), (X+4, Y+4.6), (X-1, Y+5), (X-5.4, Y+3.4))), TWG, 5, sh=TWG[0], bias=.03)
    h.cut(H, r3(P_((X-3, Y-3.8), (X+1.4, Y-4.6), (X+4, Y-3.4), (X, Y-2.4))), TWG[6]); h.cut(H, r3(P_((X+6, Y-2.8), (X+9.4, Y-1), (X+9, Y+.4), (X+6.4, Y-.8))), TWG[6])                      # 额头、鼻梁
    h.cut(H, r3(P_((X-1.6, Y+1.4), (X+2, Y+1), (X+4.4, Y+2), (X+2.6, Y+3.8), (X-1, Y+3.8))), PNK[2]); h.cut(H, r3(P_((X-.4, Y+1.6), (X+2.4, Y+1.6), (X+1.4, Y+2.8))), PNK[3])              # 腮
    h.cut(H, r3(P_((X+8, Y+.8), (X+11, Y+1), (X+10.4, Y+3.4), (X+7.4, Y+3.8))), BRK[2]); h.cut(H, r3(P_((X-5, Y+2.6), (X+1, Y+4), (X+6, Y+3.8), (X+4, Y+5.4), (X-4, Y+5))), TWG[1])        # 嘴皮子、下巴底下
    h.line(H, r3(P_((X-4.6, Y-3.4), (X-5, Y), (X-4.4, Y+3))), TWG[2]); h.line(H, r3(P_((X+10.6, Y+2.2), (X+8, Y+2.4), (X+6, Y+3.4))), K0); lm(h, r3(P_((X+8.6, Y+3.4, .8), (X+9.6, Y+6, .8), (X+8, Y+7.2, .8))), TWG[1:4], 1)      # 嘴、一根须
    if p['mouth']: h.cut(h.a, r3(P_((X+7, Y+2.4), (X+10.4, Y+2), (X+9.6, Y+4.6), (X+7, Y+4.4))), '#5a2a26')
    h.cut(H, r3(P_((X+1.4, Y-3), (X+5.4, Y-3), (X+7, Y-.6), (X+5, Y+1.6), (X+1.6, Y+1), (X+.4, Y-1))), TWG[1])
    ex, ey = (int(round(float(q))) for q in r3(f'{X+3.8},{Y-.9}').split(',')); EYE[-1] = None if p['shut'] == 1 else [ex, ey]
    h.px(ex-1, ey-1, {0: 'www/wkw/.kk', 1: 'lll/kkk/.l.', 2: 'lll/wkw/.kk', 3: 'wwww/wkkw/wkkw/.ww.'}[p['shut']], {'k': K0, 'w': '#ffe8c0', 'l': TWG[2]})
    h.line(H, r3(P_((X+.6, Y-2.6-p['brow']*.5), (X+3.6, Y-3.6-p['brow']), (X+6.4, Y-2.4-p['brow']*.4))), TWG[5])
    lm(h, r3(P_((X+1, Y-4, 1.1), (X+4, Y-10-A, .95), (X+10, Y-13.4-A*1.6, .85), (X+16, Y-12.4-A*2.2, .95))), TWG[2:6], 1); L.append(h)
    # 草帽：小小一顶，扣在后脑勺上，沿子编得毛毛的
    ox, oy, ot = p['hat']; s = ly(); r4 = lambda q: rot(q, p['tilt']-10+ot, X-1, Y-4, ox, oy)
    v(s, r4(P_((X-7, Y-4), (X-5.6, Y-8.6), (X-1.4, Y-10.8), (X+2.6, Y-9), (X+4.4, Y-4.4))), STRW, 5, sh=TWG[0]); T = v(s, r4(P_((X-10.6, Y-3), (X-4, Y-5.4), (X+3, Y-5.6), (X+8.4, Y-3.6), (X+3, Y-2.4), (X-5, Y-1.8))), STRW, 2, sh=TWG[0])
    s.line(s.a, r4(P_((X-6.6, Y-5.4), (X-1, Y-6.8), (X+3.8, Y-5.8))), RUST[1]); s.line(T, r4(P_((X-9, Y-2.6), (X-3, Y-3.2), (X+4, Y-3.4))), STRW[1]); s.line(s.a, r4(P_((X-3.6, Y-9), (X-4.4, Y-6.6))), STRW[1]); s.line(s.a, r4(P_((X+.6, Y-9.6), (X+1.2, Y-7))), STRW[2]); L.append(s)
    if p['back']:
        c2 = int(round(2*(sx+1.6))); src = c2-np.arange(80); ok = (src >= 0) & (src < 80); src = np.clip(src, 0, 79)
        for z in L[n0:]: z.a = z.a[:, src] & ok; z.rgb = z.rgb[:, src]
        EYE[-1] = EYE[-1] and [c2-ex, ey]
    if p['front']:
        del L[n0:]; EYE[-1] = None; x, y = X-4, Y+.6; h = ly()
        for e in (-1, 1): lm(h, P_((x+e*2, y-4, 1.1), (x+e*6, y-9, .95), (x+e*11, y-11, .85), (x+e*16, y-9, .95)), TWG[1:5], 1)
        F = v(h, P_((x-5, y-4), (x, y-6), (x+5, y-4), (x+5.6, y+.6), (x+4, y+5), (x+2.6, y+8.4), (x-2.6, y+8.4), (x-4, y+5), (x-5.6, y+.6)), TWG, 5, sh=TWG[0], bias=.02)
        h.cut(F, P_((x-2, y-4), (x+2.4, y-4.4), (x+1.4, y+1), (x-1, y+1)), TWG[6]); h.cut(F, P_((x-2.6, y+5), (x+2.6, y+5), (x+2, y+7.6), (x-2, y+7.6)), BRK[2]); h.line(F, P_((x-1.8, y+6.4), (x, y+6.8), (x+1.8, y+6.4)), K0)
        for e in (-1, 1): v(h, P_((x+e*3, y-2.6), (x+e*6.4, y-3), (x+e*7.6, y), (x+e*6, y+2.4), (x+e*3, y+1.6)), TWG[1:4], 2); h.px(int(round(x+e*5))-1, int(round(y-1)), 'wkw/.kk' if not p['shut'] else 'lll/kkk', {'k': K0, 'w': '#ffe8c0', 'l': TWG[2]}); h.cut(F, P_((x+e*2, y+2.6), (x+e*4.6, y+2.6), (x+e*3.4, y+4.8)), PNK[2])
        v(h, P_((x-6, y-4.6), (x-4.4, y-9), (x, y-11), (x+4.4, y-9), (x+6, y-4.6)), STRW, 5, sh=TWG[0]); v(h, P_((x-10, y-3.6), (x-4, y-5.8), (x+4, y-5.8), (x+10, y-3.6), (x+4, y-3), (x-4, y-3)), STRW, 2, sh=TWG[0]); h.line(h.a, P_((x-5.4, y-6), (x, y-7), (x+5.4, y-6)), RUST[1]); L.append(h)
    # 近处上头那只手
    if p['up1']: L.append(armof((sx-1.6, sy+2.6), *p['up1'], TWG, p['n1'], 1))
    for z in L: z.a[64:] = False
    if p['flip']: mirror(L); EYE[-1] = EYE[-1] and [72-EYE[-1][0], EYE[-1][1]]
    return L
CNT = dict(up1=((41, 38.6), (49, 33.6)), up0=((47, 37), (52.4, 35)))
def cnt(k, dx=0, e_=0, **q): return dict(up1=((41+dx, 38+e_), (48.6+dx, 32.6+e_+(.8 if k else 0))), up0=((47+dx, 36.4+e_), (52.4+dx, 34.4+e_)), n1='数2' if k else '数', **q)
def shuwalk(i):
    n, f = gait(i, 8, 2.6, 34.6, 3.6), gait(i+4, 8, 2.6, 36.4, 3.6); d = (.6, 1.6, .7, -.4)[i % 4]; g = (.6, 1.6, .7, -.4)[(i-1) % 4]; a = 2*np.pi*i/8; w = -1.4*np.sin(a*2+.6)
    return cnt(i//2 % 2, 1, d*.6, lean=1.6, dy=d, head=(47+.5*(i % 4 == 1), 18.6+g*.9), tilt=7+2*(i % 4 == 1), ant=g*.5, sway=w-.8, legs=((n[0], 62-n[1], n[1]), (f[0], 62-f[1], f[1])), lo1=((28+w*.3, 38.6+d), (25.4+w*.3, 44+d)))
def shurun(i):
    n, f = gait(i, 6, 6.4, 34, 6), gait(i+3, 6, 6.4, 36, 6); d = (1.8, .2, -1.6)[i % 3]; u = np.sin(2*np.pi*i/6); return dict(lean=7, dy=d, head=(52, 21+d*.8), tilt=11, ant=-1.6+d*.5, sway=(-3.4, -4.6, -5.4)[i % 3], shut=0, mouth=i % 3 == 0, legs=((n[0], 62-n[1], n[1]), (f[0], 62-f[1], f[1])), up1=((36, 22+d*.8), (45.4, 13.6+d*.8)), n1='按', up0=((54, 34+d), (61, 31+d+u)), n0='张', lo1=((31-u*4, 40+d), (38-u*7, 43+d)), lo0=((47+u*3, 41+d), (53+u*5, 38+d)), nl='捏')
SITT = dict(sit=1, hip=(29, 55), legs=((46, 62, 0), (51, 62, 0)), knee=((38.4, 50), (43, 51)), lo1=((22, 53), (20.4, 61)), nl='撑', shut=1)
def shudiz(i):
    a = 2*np.pi*i/6; u, z = np.sin(a), np.cos(a); return dict(SITT, lean=u*1.2, head=(41+u*2.4, 37.6+z*1.1), tilt=9+u*7, ant=2*z, hat=(1.6, 1, 14+u*4), sway=u*.6, up1=((36+u, 51), (42+u, 53)), n1='捏')
FAR_ = dict(cnt(0), lean=3.4, dy=1, head=(49, 20.4), tilt=7, n0='按', shut=2, ant=-1)
def peer(x, y, **q): return dict(FAR_, up0=((x+3, y+12), (x+8.6, y-5.4)), head=(x, y), up1=((x-7, y+19), (x-.6, y+17)), n1='捏', **q)
SHU0 = [ # 0～5 站着掰指头　6～13 走　14～17 掉头（最后一格已经朝左）　18～25 手搭帽檐张望　26～30 一惊，帽子弹起来　31～36 跑　37～41 抓　42 43 被弹开　44～49 坐着发晕　50～52 扶帽子爬起来
    cnt(0), cnt(0, 0, .2, dy=.3, head=(46, 19.2)), cnt(1, 0, .4, dy=.6, head=(46, 19.8), tilt=9), cnt(1, 0, .5, dy=.8, head=(46, 20), tilt=9, ant=.6), cnt(0, 0, .4, dy=.6, head=(46, 19.6), tilt=7, ant=.4), cnt(1, 0, .2, dy=.3, head=(46, 19.2), shut=1)] \
    + [shuwalk(i) for i in range(8)] + [
    dict(cnt(0, -1), lean=-.6, front=1, dy=.4, sway=.8), dict(lean=-1.6, front=1, head=(43, 19), dy=.8, sway=-.6, up1=((36, 38), (42.6, 34)), up0=((46, 37), (43, 33)), n1='捏'), dict(lean=-1.4, back=1, head=(44, 19), dy=.8, sway=-1, up1=((35, 38), (40.6, 36)), n1='捏'), dict(cnt(0), flip=1, dy=.4, sway=1),
    dict(cnt(0), lean=1, head=(46.6, 19.4), up0=((51, 33), (55.6, 24)), n0='捏', shut=2), peer(48, 19.6), {**peer(50.4, 21.8), 'lean': 4.4, 'dy': 1.8}, {**peer(51.4, 22.6), 'lean': 5, 'dy': 2.2, 'shut': 0}, {**peer(51.4, 22.8), 'lean': 5, 'dy': 2.2, 'ant': .6}, {**peer(48, 19), 'lean': 2, 'dy': .8, 'tilt': -9, 'ant': 1.2, 'up0': ((51, 31), (56, 12.6))}, {**peer(48, 19.2), 'lean': 2, 'dy': .8, 'tilt': -10, 'ant': .2, 'shut': 1, 'up0': ((51, 31), (56, 12.8))}, dict(cnt(1), lean=1, dy=.6, head=(46.8, 19.4), up0=((51, 34), (55.4, 26)), n0='捏'),
    dict(lean=-1, dy=1.4, head=(45, 21), tilt=2, shut=3, ant=2, up1=((38, 38), (46, 35)), up0=((47, 37), (53, 34)), n1='张', n0='张', brow=1), dict(lean=-3, dy=-.6, head=(43, 19), tilt=-6, shut=3, ant=1.6, hat=(-1, -5, -6), up1=((36, 36), (45, 34)), up0=((48, 34), (54, 29)), n1='张', n0='张', brow=1.6, mouth=1, sway=1.6, lo1=((25, 36), (20, 39)), nl='张'), dict(lean=-3.4, dy=-.7, head=(42.4, 19), tilt=-6, shut=3, ant=1.2, hat=(-2, -4.6, -12), up1=((36, 36.4), (45, 35)), up0=((48, 34.4), (54, 30)), n1='张', n0='张', brow=1.6, mouth=1, sway=2, lo1=((25, 37), (20.4, 40.4)), nl='张'), dict(lean=0, dy=1.6, head=(46, 21), tilt=4, shut=3, ant=.6, hat=(0, 1, 2), up1=((39, 40), (47, 38)), up0=((49, 38), (55, 35)), n1='张', n0='张', brow=.6, sway=-1), dict(lean=3.6, dy=2, head=(49.4, 22), tilt=8, shut=0, ant=-1, up1=((41, 40), (49, 40)), up0=((51, 38), (58, 36)), n1='张', n0='张', sway=-1.6, lo1=((28, 41), (30, 47)))] \
    + [shurun(i) for i in range(6)] + [
    dict(lean=-1, dy=1.6, head=(45, 20.6), tilt=3, ant=1, up1=((33, 37), (39, 31)), n1='张', up0=((48, 36), (54, 31)), n0='张', sway=1.4), dict(lean=8, dy=3.4, head=(53.6, 25.4), tilt=12, shut=3, mouth=1, ant=-2, up1=((49, 40), (62, 38)), up0=((56, 38), (67, 34)), n1='伸', n0='伸', lo1=((42, 45), (53, 46.4)), lo0=((50, 44), (59, 44)), nl='伸', legs=((25, 62, 0), (44, 62, 0)), sway=-3), dict(lean=9, dy=5, head=(54.4, 28.6), tilt=15, ant=-.6, up1=((50, 45), (62, 46)), up0=((57, 43), (66, 42)), n1='捏', n0='捏', lo1=((43, 49), (53, 52)), lo0=((51, 48), (58, 50)), nl='捏', legs=((25, 62, 0), (44, 62, 0)), sway=1.4), dict(lean=8, dy=4.6, head=(53.4, 28), tilt=16, shut=2, up1=((49, 45.4), (59, 45)), up0=((56, 43.4), (63, 41)), n1='捏', n0='捏', lo1=((42, 49), (51, 51)), nl='捏', legs=((25, 62, 0), (44, 62, 0)), sway=.4), dict(lean=3.6, dy=2, head=(49.2, 22.4), tilt=11, shut=2, up1=((43, 40.6), (51, 39)), up0=((49, 39), (55, 36)), n1='捏', legs=((29, 62, 0), (42, 62, 0))),
    dict(lean=-6, dy=1, head=(38.6, 20.6), tilt=-14, shut=1, mouth=1, ant=1.6, hat=(-3, -5, -16), up1=((34, 36), (43, 34)), up0=((46, 34), (52, 29)), n1='张', n0='张', sway=3, lo1=((22, 38), (17, 42)), nl='张', legs=((27, 62, 0), (45, 57, 5))), dict(SITT, hip=(29, 51), lean=-3, head=(37, 31), tilt=-8, ant=3, hat=(-2, -6, -10), legs=((46, 60, 2), (51, 57, 5)), knee=((38, 46), (43.6, 47)), up1=((34, 45), (43, 43)), n1='张', lo1=((21, 49), (18.4, 56)), mouth=1, sway=1.4)] \
    + [shudiz(i) for i in range(6)] + [
    dict(SITT, head=(41, 37), tilt=8, hat=(1, .6, 10), up1=((33, 41), (40, 29.6)), n1='按'), dict(hip=(31, 47), lean=4, dy=0, head=(46, 27), tilt=12, shut=2, up1=((34, 30), (41.6, 20.6)), n1='按', legs=((29, 62, 0), (43, 62, 0)), lo1=((32, 48), (39, 50)), nl='按', sway=-.6), dict(hip=(33.6, 41.6), lean=2, head=(47, 21), tilt=9, up1=((36, 25), (42.6, 15.6)), n1='按', legs=((31, 62, 0), (41, 62, 0)))]
# ═════ 驼叔：背瓦的，一头老骆驼，用两条腿走。筐比他高，搁在驼峰上；眼皮一直耷拉着，下嘴唇也耷拉着
CAM = ramp(66, .056, [.30, .39, .48, .57, .66, .74, .82], 22); CLP = ramp(66, .040, [.50, .60, .70, .79], 12); PLUM = ramp(352, .044, [.25, .32, .40, .48, .56, .65], 26); BSK = ramp(76, .050, [.30, .39, .48, .57, .66, .75], 14); TILE = ramp(38, .092, [.34, .43, .52, .61, .70], 16); PAD = ramp(80, .034, [.46, .57, .68, .78, .87], 10); TUFT = ramp(48, .050, [.24, .32, .40, .49], 14)
def tuo(p=None):
    p = {**dict(lean=0, dy=0, head=(57, 26.4), tilt=4, shut=2, legs=((32.6, 62, 0), (41.4, 62, 0)), sway=0, bask=(0, 0, 0), hop=0, near=((39.6, 45.6), (47.4, 42)), far=((49, 45.4), (53, 41)), shard=None, face=0, body=0, flip=0, lip=0, puff=0, brow=0, k=0), **(p or {})}
    L = []; ly = lambda: S(80, 68); b, d = p['lean'], p['dy']; X, Y = p['head']; r3 = lambda q: rot(q, p['tilt'], X, Y); w = p['sway']; bx, by, bt = p['bask']; F = p['body']
    def leg(i, R, hx):
        s = ly(); fx, fy, lift = p['legs'][i]; h = (hx, 45+d); k = ((h[0]+fx)/2+2.8+lift*.6+d*.5+p['k'], 53+d*.4-lift*.4)
        if F: k = (fx+(-1.2 if i == 0 else 1.2), 54.4+d*.4)
        flesh(s, ((*h, 4.6), ((h[0]+k[0])/2+.6, (h[1]+k[1])/2, 3.6), (*k, 3.1), ((k[0]+fx)/2+.3, (k[1]+fy)/2+.4, 2), (fx, fy-1.8, 2)), R, 5, sh=CAM[0] if i == 0 else None, inner=180, deep=.8)
        s.cut(s.a, P_((k[0]+.4, k[1]-1.6), (k[0]+3, k[1]-1), (k[0]+2.6, k[1]+1.6), (k[0]+.6, k[1]+1.4)), CLP[1 if i == 0 else 0])                        # 膝盖上一块磨秃的茧
        v(s, P_((fx-3.4, fy+1.4), (fx-3.6, fy-1), (fx-.6, fy-2.6), (fx+3, fy-1.8), (fx+5, fy), (fx+5, fy+1.4)), R, 2); s.line(s.a, P_((fx+2, fy-1.4), (fx+2.6, fy+1)), R[0]); return s
    def armof(a, e, h, R, near):
        s = ly(); flesh(s, ((*a, 3.3), ((a[0]+e[0])/2-.3, (a[1]+e[1])/2+.2, 2.9), (*e, 2.8), ((e[0]+h[0])/2, (e[1]+h[1])/2+.3, 2.2), (*h, 1.8)), R, 4, sh=PLUM[0] if near else None, inner=way(a, e, h), limb=1, deep=.7, bias=.04 if near else 0)
        c = PLUM if near else PLUM[:4]; ux, uy = e[0]-a[0], e[1]-a[1]; n = max(np.hypot(ux, uy), 1); ux, uy = ux/n, uy/n; at = lambda k, o: (a[0]+ux*n*k-uy*o, a[1]+uy*n*k+ux*o)
        q = v(s, P_(at(-.3, -2.6), at(-.42, 0), at(-.3, 2.8), at(.35, 4.1), at(.82, 4.5), at(.96, .4), at(.84, -4.2), at(.3, -3.9)), c, 4, sh=CAM[0], bias=.04 if near else 0)
        s.line(q, P_(at(.8, 4), at(.9, .2), at(.8, -3.8)), c[0]); s.line(q, P_(at(.66, 3.4), at(.74, 0), at(.66, -3.4)), c[-1]); s.line(q, P_(at(.08, 1.8), at(.4, .8), at(.56, 1.6)), c[1]); s.line(q, P_(at(.3, -2.6), at(.5, -1.2)), c[1])
        s.px(int(round(h[0]))-2, int(round(h[1]))-2, '.ddd./cddde/bccca/cddde/.bbb.', {'a': R[0], 'b': R[1], 'c': R[2], 'd': R[-2], 'e': R[-1]}); return s
    def basket():
        """柳条筐：口大底小，三道箍，筐口冒着一堆瓦。编纹只在几处露出来"""
        s = ly(); cx, cy = 29+b*.55, 47+d*.9; q4 = lambda q: rot(q, bt-13*(0 if F else 1), cx, cy, bx+(7 if F else 0), by); u = lambda *q: q4(P_(*[(cx+x, cy+y) for x, y in q]))
        z = p['hop']
        for (x, y, a, c) in ((-6.4, -33, -24, 1), (4.6, -33.4, 30, 2), (-1, -35.4, 6, 0), (-3.6, -33.6, 38, 3), (7.6, -31.8, 62, 1), (1.6, -33.4, -34, 3)):                      # 瓦：一片片弯的，朝哪都有
            q = rot(P_((cx+x-4, cy+y+2.6-z), (cx+x-3.4, cy+y-1.4-z), (cx+x, cy+y-3-z), (cx+x+3.6, cy+y-1.6-z), (cx+x+4, cy+y+2.6-z), (cx+x+1.8, cy+y+2.4-z), (cx+x, cy+y+.6-z), (cx+x-1.8, cy+y+2.4-z)), a, cx+x, cy+y-z); m = v(s, q4(q), TILE, 2, sh=TILE[0] if c else None, bias=(.0, .03, -.04, .05)[c])
        B = v(s, u((-10.6, -31), (0, -29.4), (10.8, -31), (10.2, -20), (8.4, -8), (6.4, 1.4), (0, 2.8), (-6, 1.4), (-8, -8), (-9.8, -20)), BSK, 7, sh=TILE[0], bias=.0)
        for x0, x1, k in ((-6.6, -4, 1), (-1, -.6, 2), (4.8, 3.4, 1)): s.line(B, u((x0, -29), ((x0+x1)/2, -14), (x1, 1.4)), BSK[k])                                       # 竖着的骨架
        for y, ww in ((-22, 10), (-11, 8.8)): m = s.blob(u((-ww-.6, y-1.4), (0, y+.6), (ww+.6, y-1.4), (ww+.4, y+1), (0, y+3), (-ww-.4, y+1))) & B; s.vol(m, BSK[1:], light=(.42, -.72), round_=2, clean=1); s.line(B, u((-ww, y+1.4), (0, y+3.4), (ww, y+1.4)), BSK[0])
        for q, k in ((((-3.6, -27), (-.6, -26.6), (-.8, -24.4), (-3.8, -24.8)), 4), (((1, -18.4), (4.6, -18.8), (4.2, -16.2), (1.2, -15.8)), 4), (((-6.4, -17.6), (-3, -17.2), (-3, -15.2), (-6, -15.6)), 1), (((-3, -6.6), (.4, -6.4), (.2, -4), (-2.8, -4.2)), 1), (((5, -27.6), (8.4, -28.2), (8, -25.4), (5, -24.8)), 5), (((1.6, -5.4), (4.6, -6), (4, -3.2), (1.8, -2.8)), 3)): s.cut(B, u(*q), BSK[k])
        R_ = v(s, u((-11.8, -32), (-6, -30.4), (0, -29.8), (6, -30.4), (12, -32), (12, -29), (6, -27.4), (0, -26.8), (-6, -27.4), (-11.6, -29)), BSK[1:], 2, sh=BSK[0]); s.line(R_, u((-7, -29.6), (-4.4, -27.8)), BSK[1]); s.line(R_, u((2, -29.2), (4.4, -27.6)), BSK[1]); return s
    if p['shard']: x, y, a = p['shard']; s = ly(); v(s, rot(P_((x-2, y+1), (x-1, y-1.4), (x+1.6, y-1), (x+2, y+1.2)), a, x, y), TILE[1:], 1); L.append(s)
    if F:
        # 身子正对着这边：筐在背后，两边露出来
        L.append(basket()); L += [leg(1, CAM[:6], 40.6), leg(0, CAM, 32)]; s = ly(); x0 = 36.4+b*.4
        M = v(s, P_((x0-7.6, 36+d), (x0-4, 31+d), (x0+4, 31+d), (x0+7.6, 36+d), (x0+8, 44+d), (x0+7, 50+d*.8), (x0, 52+d*.7), (x0-7, 50+d*.8), (x0-8, 44+d)), CAM, 8)
        K = v(s, P_((x0-8.4, 37+d), (x0-4.6, 31.6+d), (x0+4.6, 31.6+d), (x0+8.4, 37+d), (x0+8.8, 45+d), (x0+9+w, 52+d*.7), (x0+3+w, 53.8+d*.6), (x0-3+w, 52.8+d*.6), (x0-8.6+w, 53+d*.7), (x0-8.8, 45+d)), PLUM, 7, sh=CAM[0], bias=.02)
        for q, c in (((-3.6, 40), (-4.6, 46), (-5+w, 52.6), 0), ((2.6, 42), (3.4, 47), (2.6+w, 53), 1), ((-7, 44), (-7.4+w*.6, 50), (-7.4+w, 52), 1)) and [((q[:-1]), q[-1]) for q in (((-3.6, 40), (-4.6, 46), (-5+w, 52.6), 0), ((2.6, 42), (3.4, 47), (2.6+w, 53), 1), ((-7, 44), (-7.4+w*.6, 50), (-7.4+w, 52), 1))]: s.line(K, P_(*[(x0+x, y+d*.8) for x, y in q]), PLUM[c])
        s.cut(K, P_((x0-1.6, 43+d), (x0+1.6, 42.6+d), (x0+1.8, 48+d), (x0-1.4, 49+d)), PLUM[4]); [lm(s, P_((x0+e*5, 32+d, 1.8), (x0+e*5.6, 39+d, 1.7), (x0+e*7.4, 45+d, 1.5)), PAD, 1, sh=PLUM[0]) for e in (-1, 1)]; L.append(s)
        for e in (1, -1): L.append(armof((x0+e*8, 36.4+d), (x0+e*10.4, 45+d), (x0+e*5, 42.6+d), CAM if e < 0 else CAM[:6], 1))
        X, Y = x0+p['head'][0]-55, 21.6+d+p['head'][1]-30; n = ly(); lm(n, P_((x0, 38+d, 4.4), (x0, 34+d, 4.2), (X, Y+3, 3.8)), CAM, 4, sh=PLUM[0]); L.append(n); p['face'] = 1
    else:
        L.append(leg(1, CAM[:5], 39.6+b*.3)); L.append(armof((45.6+b, 36+d), *p['far'], CAM[:5], 0)); L.append(basket())
        # 尾巴、驼峰和身子：弓着，屁股撅在后头
        s = ly(); lm(s, P_((28.4+b*.2, 45+d, 1.7), (24.6-w*.7, 49+d, 1.3), (24-w*1.3, 54+d*.6, 1.1)), CAM[:5], 2); v(s, P_((22.6-w*1.3, 53.4+d*.6), (25.4-w*1.3, 53.4+d*.6), (25.8-w*1.6, 57.4+d*.5), (23.6-w*1.7, 58.8+d*.5), (22-w*1.6, 57+d*.5)), TUFT, 1); L.append(s)
        s = ly(); M = v(s, P_((27+b*.3, 43+d), (29+b*.5, 37+d), (32.6+b*.7, 32+d), (36+b*.8, 31+d), (40+b, 32.6+d), (45+b, 32.6+d), (48.6+b, 36+d), (48+b*.7, 41+d), (45+b*.3, 46+d), (37, 48.6+d*.8), (29.6, 47.4+d*.8)), CAM, 9, bias=.02); s.cut(M, P_((44+b, 34.4+d), (48+b, 36.4+d), (47+b*.8, 41+d), (43.6+b*.7, 40+d)), CAM[5]); L.append(s)
        L.append(leg(0, CAM, 32.4+b*.3))
        # 坎肩：旧的，肩上垫一块厚布，后摆被筐压着，前摆敞开垂下来
        s = ly(); K = v(s, P_((28.6+b*.4, 40+d), (32+b*.7, 33+d), (38+b, 31.4+d), (44+b, 32+d), (47.4+b, 36+d), (46.6+b*.7, 43+d), (46.2+b*.3+w*.5, 47.6+d*.9), (43+w, 51+d*.7), (38+w, 49.6+d*.8), (33+w*.9, 51.4+d*.7), (27.8+w*.7, 49.4+d*.8), (26.8+b*.1, 44+d)), PLUM, 8, sh=CAM[0], bias=.02)
        g = lambda *q: P_(*[(x+b*max(0, min(1, (52-y)/18))+(w*.85 if y > 49 else w*.35 if y > 45 else 0), y+d*(1 if y < 48 else .75)) for x, y in q])
        s.cut(K, g((40.6, 38), (42.4, 38), (42.2, 46), (43.6, 54), (40.4, 54), (40.6, 46)), PLUM[0]); s.cut(K, g((32.6, 40), (34.4, 39.6), (33.6, 46), (34.4, 54.6), (31.6, 54.6), (32, 47)), PLUM[1]); s.line(K, g((32.4, 40.6), (31.8, 47), (31, 54)), PLUM[0]); s.line(K, g((37.4, 44), (37.8, 49), (37, 53)), PLUM[1]); s.line(K, g((29.4, 45), (29, 51)), PLUM[1])
        s.cut(K, g((35, 38), (37.6, 37.6), (37, 43), (35.4, 45)), PLUM[4]); s.cut(K, g((28.6, 42), (30.4, 41.6), (30.4, 47), (28.4, 48)), PLUM[4]); s.cut(K, g((43.6, 42), (45.6, 41.6), (46, 48), (44.4, 50)), PLUM[5]); s.cut(K, g((35, 44.4), (38.6, 44), (39, 47.6), (35.4, 48)), PAD[1]); s.line(K, g((35, 44.6), (38.4, 44.2)), PAD[3]); s.line(K, g((35.4, 48), (39, 47.8)), PLUM[0]); L.append(s)      # 屁股后头打了块补丁
        s = ly(); q = v(s, P_((31+b*.7, 33.6+d), (36+b*.9, 30+d), (43+b, 30.4+d), (46+b, 33+d), (43+b, 36+d), (37+b*.9, 35.6+d), (32+b*.7, 37.4+d)), PAD, 3, sh=PLUM[0]); s.line(q, P_((33+b*.8, 35.4+d), (37+b*.9, 33+d), (43.6+b, 33.4+d)), PAD[1]); s.line(q, P_((36+b*.9, 31+d), (41+b, 31.2+d)), PAD[4]); lm(s, P_((34+b*.8, 33+d, 1.4), (41+b, 34+d, 1.5), (45.4+b, 38+d, 1.4), (44+b*.8, 44+d, 1.3), (36+b*.4, 46+d, 1.2)), TWIG[1:], 1, sh=PLUM[0]); L.append(s)                # 背筐的皮带
        s = ly(); q = v(s, P_((34+b*.8, 34+d), (35.4+b*.9, 29+d), (39+b, 25.4+d), (42.6+b, 26.8+d), (45+b, 31+d), (47+b, 34.6+d), (43+b, 34+d), (38+b*.9, 33.4+d)), CAM, 5, sh=CAM[0], bias=.03); s.cut(q, P_((38.6+b, 27+d), (41.6+b, 27+d), (43+b, 30+d), (40+b, 30+d)), CAM[6]); v(s, P_((36.4+b*.9, 28.4+d), (38+b, 24.4+d), (39.6+b, 25+d), (41.4+b, 23.8+d), (43+b, 27.2+d), (41+b, 26.8+d), (39.4+b, 28.4+d), (38+b, 27.4+d)), TUFT, 2); s.line(s.a, P_((38.6+b, 25.6+d), (41+b, 25+d)), TUFT[3]); L.insert(-1, s)
        # 脖子：先往下坠再抬起来，底下挂着一溜长毛
        s = ly(); a = (45+b, 36+d); m_ = ((a[0]+X)/2+1.8, max(a[1], Y+5)+2.6); lm(s, P_((a[0]-1, a[1]-.6, 5), (m_[0]-2.6, m_[1]-1, 3.9), (m_[0]+1.8, m_[1]-1.6, 3.2), ((m_[0]+X)/2+1.2, (m_[1]+Y)/2+1, 2.8), (X-2.4, Y+2, 3)), CAM, 5, sh=CAM[0])
        v(s, P_((a[0]+1, m_[1]), (m_[0]+1, m_[1]+.8), (m_[0]+3.6, m_[1]-1.4), (m_[0]+3-w*.3, m_[1]+2), (m_[0]+1-w*.4, m_[1]+4), (m_[0]-.8-w*.4, m_[1]+2.8), (m_[0]-2.6-w*.3, m_[1]+4.4), (a[0]+1.4, m_[1]+1.8)), TUFT, 2); s.line(s.a, P_((m_[0]-1, m_[1]+1.6), (m_[0]-1.6-w*.3, m_[1]+4)), TUFT[3]); L.append(s)
    # 头
    h = ly(); EYE.append(None)
    if p['face']:
        x, y = (X, Y) if F else (X-2.6, Y+.4)
        for e in (-1, 1): v(h, P_((x+e*3, y-4.4), (x+e*6, y-7), (x+e*8.4, y-6.4), (x+e*7.4, y-3.6), (x+e*4.4, y-2)), CAM if e < 0 else CAM[:6], 2, sh=CAM[0]); h.line(h.a, P_((x+e*4.6, y-4.2), (x+e*7, y-5.6)), CLP[0])
        H = v(h, P_((x-4.6, y-4.6), (x, y-6.6), (x+4.6, y-4.6), (x+5.2, y), (x+4, y+4), (x+4.8, y+7.6), (x+2.6, y+10.4), (x-2.6, y+10.4), (x-4.8, y+7.6), (x-4, y+4), (x-5.2, y)), CAM, 6, sh=CAM[0], bias=.03)
        h.cut(H, P_((x-1.8, y-4), (x+2, y-4), (x+1.6, y+3), (x-1.4, y+3)), CAM[6]); h.cut(H, P_((x-4, y+5.4), (x+4, y+5.4), (x+4, y+8), (x+2, y+9.6), (x-2, y+9.6), (x-4, y+8)), CLP[2]); h.cut(H, P_((x-2.6, y+5.6), (x+2, y+5.4), (x+1.4, y+6.8), (x-2, y+6.8)), CLP[3]); h.line(H, P_((x, y+6.4), (x, y+8)), CLP[0]); h.line(H, P_((x-3.4, y+8.8), (x, y+8.2), (x+3.4, y+8.8)), '#4a261e'); [h.line(H, P_((x+e*2.8, y+5.6), (x+e*1.8, y+6.6)), CAM[0]) for e in (-1, 1)]
        for e in (-1, 1): h.cut(H, P_((x+e*2, y-2.4), (x+e*5, y-2.4), (x+e*5, y+1.6), (x+e*2.4, y+1.6)), CAM[2]); h.px(int(round(x+e*3.6))-1, int(round(y-1)), 'lll/kwk' if p['shut'] == 2 else 'lll/kkk', {'k': K0, 'w': '#ffe8c0', 'l': CAM[1]}); h.line(H, P_((x+e*1.8, y-2.6), (x+e*4.8, y-3)), CAM[5])
        v(h, P_((x-3.6, y-4), (x-3, y-7.6), (x-.6, y-7), (x+1, y-9), (x+3, y-7), (x+3.6, y-4), (x+1.4, y-4.6), (x-1, y-3.6)), TUFT, 2); L.append(h)
    else:
        l = p['lip']
        v(h, r3(P_((X-3.6, Y-3.4), (X-6.6, Y-5.6), (X-7.4, Y-8), (X-4.6, Y-7.8), (X-2, Y-5))), CAM[:6], 2, sh=CAM[0]); h.line(h.a, r3(P_((X-6, Y-6.8), (X-4, Y-5.2))), CLP[0])
        H = v(h, r3(P_((X-5.4, Y+1), (X-5, Y-3.2), (X-1.6, Y-5.6), (X+2, Y-4.8), (X+5.4, Y-2.4), (X+9, Y-1.8), (X+11.6, Y+.6), (X+11.6, Y+3.4), (X+8.4, Y+4.4), (X+4, Y+4.4), (X, Y+5.6), (X-4, Y+4.6))), CAM, 6, sh=CAM[0], bias=.04)
        v(h, r3(P_((X+2.6, Y+3.4), (X+7, Y+3.6), (X+10.4, Y+3.8+l*.4), (X+10.6, Y+6+l), (X+8, Y+6.8+l), (X+4.6, Y+5.8+l*.5))), CLP, 2, sh=CAM[0])                                                      # 下嘴唇耷拉着
        h.cut(H, r3(P_((X-3, Y-4), (X+1, Y-4.6), (X+3, Y-3.4), (X-1, Y-2.6))), CAM[6]); h.cut(H, r3(P_((X+4.6, Y-2), (X+8.4, Y-1.2), (X+8.4, Y+.4), (X+5, Y-.4))), CAM[6]); h.cut(H, r3(P_((X+7.4, Y-.6), (X+11, Y+.6), (X+11.2, Y+3.2), (X+8, Y+3.8), (X+6.6, Y+2))), CLP[2]); h.cut(H, r3(P_((X+8.4, Y-.4), (X+10.8, Y+.8), (X+10, Y+1.8), (X+8.2, Y+1))), CLP[3])
        h.cut(H, r3(P_((X-2, Y+1.2-p['puff']*.5), (X+3, Y+1), (X+4, Y+3), (X, Y+4.6), (X-2.4, Y+3.4))), CAM[5]); h.cut(H, r3(P_((X-.6, Y+1.8), (X+2, Y+1.8), (X+1.6, Y+3))), PNK[3]); h.cut(H, r3(P_((X-4.4, Y+3), (X, Y+4.6), (X+4, Y+3.8), (X+2, Y+5.6), (X-3.6, Y+5))), CAM[1])
        h.line(H, r3(P_((X+11, Y+3.4), (X+8, Y+3.6), (X+5.4, Y+2.6), (X+4.6, Y+1.6))), '#4a261e'); h.line(H, r3(P_((X+9, Y+.8), (X+10.2, Y+.4))), CAM[0]); h.line(H, r3(P_((X+10.6, Y+1.4), (X+10, Y+3))), CLP[0])
        h.cut(H, r3(P_((X-.6, Y-3), (X+3.6, Y-3), (X+4.8, Y-1), (X+3, Y+.8), (X, Y+.6))), CAM[2]); ex, ey = (int(round(float(q))) for q in r3(f'{X+2},{Y-1}').split(',')); EYE[-1] = [ex, ey]
        h.px(ex-1, ey-1, {0: '.lll/kwkk/.kk.', 1: '..../lllk/.k.k', 2: '.lll/lkwk/..kk'}[p['shut']], {'k': K0, 'w': '#ffe8c0', 'l': CAM[1]}); h.line(H, r3(P_((X-.4, Y-3.4), (X+2.4, Y-3.8), (X+4.6, Y-2.6))), CAM[5]); h.line(H, r3(P_((X, Y+1), (X+3, Y+1))), CAM[1])
        v(h, r3(P_((X-5, Y-2.6), (X-4.6, Y-6), (X-2, Y-8), (X-1.6, Y-6.4), (X+1.6, Y-7.4), (X+1.4, Y-5.4), (X+3.4, Y-4.8), (X, Y-3.8), (X-2.6, Y-3.6))), TUFT, 2); h.line(h.a, r3(P_((X-3.6, Y-5.4), (X-1.8, Y-6.6))), TUFT[3]); L.append(h)
    if not F:
        hh = p['near'][1]; s = ly(); lm(s, P_((41+b, 31.4+d, 1.3), (45+b, 34.4+d, 1.3), (hh[0], hh[1], 1.2), (hh[0]-2.4, hh[1]+4.4, 1.1), (hh[0]-7, hh[1]+6.4, 1)), TWIG[1:], 1, sh=CAM[0]); L.append(s); L.append(armof((41+b, 36.6+d), *p['near'], CAM, 1))
    for z in L: z.a[64:] = False
    if p['flip']: mirror(L)
    return L
def tuowalk(i):
    """八格一圈，一格 1.8。落脚那格膝盖一软，筐晚两格才沉下来；脖子一伸一缩"""
    n, f = gait(i, 8, 1.8, 35, 3), gait(i+4, 8, 1.8, 38.6, 3); D = (.8, 1.7, .8, -.2); d = D[i % 4]; g = D[(i-2) % 4]; u = np.sin(2*np.pi*(i-1)/8); c = np.cos(4*np.pi*i/8)
    return dict(lean=1.2, dy=d, k=.4, head=(57.4+c*1.1, 27.4+D[(i-1) % 4]*.7), tilt=6+c*2, legs=((n[0], 62-n[1], n[1]), (f[0], 62-f[1], f[1])), sway=-u*1.3, lip=.3+(i % 4 == 2)*.6, bask=(-.6, (g-d)*.55, u*2.4), hop=.9*(i % 4 == 3), near=((40, 46+d*.6), (47.8, 42.4+d*.7)), far=((49.4, 45.6+d*.5), (53.4, 41.4+d*.6)))
BK = dict(lean=-.8, dy=.3)
TUO = [ # 0 1 弯着腰喘气　2～9 走　10～17 往上颠筐，掉一片　18 19 头先转　20 21 身子正对着　22～26 朝左了，筐晚半拍荡过来
    dict(), dict(dy=1.1, head=(56.6, 29.4), tilt=11, shut=1, lip=.9, puff=1, bask=(0, -.2, .8))] \
    + [tuowalk(i) for i in range(8)] + [
    dict(dy=3, k=1.6, head=(57.6, 31), tilt=10, bask=(-.4, -.6, -2), sway=.6, near=((39, 48), (46.6, 45.4)), far=((49, 48.4), (53, 44.6))), dict(dy=5.4, k=3, lean=1.4, head=(59, 35), tilt=15, shut=1, lip=.6, bask=(-1, .2, -3), sway=1.2, near=((39, 50), (47, 48)), far=((49.4, 50.4), (54, 47.6))),
    dict(dy=-1.8, k=-1.6, lean=1, head=(57, 23.4), tilt=-4, shut=0, bask=(1, -1, 5), hop=1, sway=-1, near=((39.6, 43), (47, 38.6)), far=((49, 42), (53, 37.4)), legs=((32.6, 62, 0), (41.4, 62, 0))), dict(dy=-1, k=-1.4, lean=1, head=(57, 24.4), tilt=-1, shut=0, bask=(1.4, -5, 6), hop=2, sway=-1.6, near=((39.6, 43.6), (47.2, 39.4)), far=((49, 43), (53, 38.4)), shard=(10.6, 12, 30)),
    dict(dy=2.6, k=1.6, head=(57, 30.6), tilt=12, shut=1, lip=1.4, bask=(0, 1.2, -1), sway=1.4, near=((39, 47.6), (46.8, 45)), far=((49, 48), (53, 44)), shard=(9.4, 27, 80)), dict(dy=1.2, k=.6, head=(56.8, 28.4), tilt=6, lip=.4, bask=(0, .4, 1.6), sway=-.6, shard=(8, 48, 150)),
    dict(dy=.2, head=(57, 26.6), tilt=3, bask=(0, -.2, -.6), sway=.3, shard=(7, 60.6, 190)), dict(shard=(6.6, 62, 180)),
    dict(face=1, head=(55, 27.4), dy=.3), dict(face=1, head=(52.6, 27.6), lean=-1, dy=1, k=.4, sway=.8, legs=((32, 62, 0), (40, 60, 2)), bask=(0, -.2, -1)),
    dict(body=1, head=(55.6, 30), dy=.8, legs=((31.4, 62, 0), (40.6, 62, 0)), sway=.8, bask=(-6, 0, -6)), dict(body=1, head=(54.4, 30.6), dy=1.2, legs=((31.6, 62, 0), (40.8, 62, 0)), sway=-.4, bask=(-2.6, .6, -3)),
    dict(flip=1, dy=.8, lean=-.4, head=(55, 27.6), tilt=5, bask=(8, 0, 12), legs=((33, 62, 0), (40, 59, 3)), sway=1.6), dict(flip=1, dy=1.6, lean=.6, head=(56.6, 28.4), tilt=7, lip=.6, bask=(3, .4, 6), sway=.6), dict(flip=1, dy=1.4, lean=1, head=(57.4, 28.4), tilt=8, bask=(-1.6, .6, -4), sway=-1.4), dict(flip=1, dy=.8, lean=.4, head=(57.2, 27.4), tilt=6, bask=(-.8, .2, -2), sway=-.8), dict(flip=1, dy=.1)]
def bakes(f, P): return [bake(f(q)) for q in P]
def look(name, out, a=0, b=None, cols=7, sc=3, k=1):
    f, P = WHO4[name][:2]; P = P[a:b]; A = bakes(f, P); o = Image.new('RGB', (cols*80*sc, -(-len(A)//cols)*68*sc), (168, 122, 98))
    for i, q in enumerate(A): z = Image.fromarray(q[k]).resize((80*sc, 68*sc), 0); o.paste(z, (i % cols*80*sc, i//cols*68*sc), z)
    o.save(out)
PAT_ = os.path.normpath(HERE+'/../../../cloud_steam/art/patrol/'); DST4 = os.path.normpath(HERE+'/../../art/sand_town/居民')
def check4(name):
    """半透明、碰边、脚底行、飘着的碎块、胳膊伸直斜举"""
    f, P, who, off = WHO4[name]; bad = 0; A = []; EYE.clear()
    for k, q in enumerate(P):
        ARMS.clear(); L = f(q); A.append(bake(L)); im = A[-1][1]
        for a in ARMS:
            a = np.array(a); d = a[-1]-a[0]; n = np.hypot(*d); go = np.hypot(*np.diff(a, axis=0).T).sum(); up = np.degrees(np.arctan2(-d[1], abs(d[0])))
            if n > 10 and n/go > .9 and 15 < up < 80: print(name, k, '胳膊伸直斜举', a.round(1).tolist()); bad += 1
        m = im[..., 3] > 0; lab, c = ndi.label(m, np.ones((3, 3))); sz = sorted(ndi.sum(m, lab, range(1, c+1)))[:-1]; ys, xs = np.where(m); w = []
        if set(np.unique(im[..., 3]))-{0, 255}: w.append('半透明')
        if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: w.append(f'碰边 {ys.min()} {xs.min()} {xs.max()}')
        if ys.max() != 63 and k not in off: w.append(f'脚底 {ys.max()}')
        if sz and k not in off: w.append(f'单独的块 {[int(z) for z in sz]}')
        if w: print(name, k, w); bad += 1
    print(name, len(P), '格，毛病', bad); return A, list(EYE), bad
def out4(name):
    f, P, who, off = WHO4[name]; A, eyes, bad = check4(name); J = json.load(open(f'{PAT_}/{who}/{who}.json')); assert len(P) == J['count'], (len(P), J['count']); d = f'{DST4}/{who}'; os.makedirs(d, exist_ok=True); c = J['cols']
    for k, suf in ((1, ''), (0, '_素')):
        w = Image.new('RGBA', (c*80, -(-len(A)//c)*68)); [w.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(A)]; w.save(f'{d}/{who}{suf}.png')
    J['_comment'] = J['_comment'].replace(J['_comment'].split(' ')[0], 'tools/beings/ju.py'); J['note'] = NOTE[name]; J['eyes'] = [e if o else None for e, o in zip(eyes, J['eyes'])]; J['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in A]
    json.dump(J, open(f'{d}/{who}.json', 'w'), ensure_ascii=False, indent=1); print(who, len(A), '格', {k: len(a['frames']) for k, a in J['anims'].items()})
NOTE = {'驼叔': '驼叔：背瓦的，一头老骆驼，两条腿走，筐比他高，不抓人', '数哥': '数哥：坯棚里数砖坯的，一只竹节虫，背着两只手踱步，另两只手掰指头数'}
WHO4 = {'数哥': (shuge, SHU0, 'sand_pacer', {27, 28, 42, 43}), '驼叔': (tuo, TUO, 'sand_porter', {13, 14, 15, 16, 17})}
if __name__ == '__main__':
    if sys.argv[1] == '看': look(sys.argv[3], sys.argv[2], *(int(x) for x in sys.argv[4:6]), **({'sc': int(sys.argv[6]), 'cols': int(sys.argv[7])} if len(sys.argv) > 7 else {}))
    if sys.argv[1] == '查': check4(sys.argv[2])
    if sys.argv[1] == '出': out4(sys.argv[2])
