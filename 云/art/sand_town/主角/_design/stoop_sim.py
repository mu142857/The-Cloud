"""进矮门：弯腰低头，一只手扶着帽子。六格，越来越低：帽顶到脚底高 57 51 46 41 36 31（HIGH）。
弓着的背从帽子后头拱出来，头探到前头、低下去，眼睛从帽檐底下往前看；另一只手垂在身前。不是把站着的图压扁。
cells() 给 cloud_steam/tools/hero_make.py 用，放在 hero.png 第 7 行。python3 -B stoop_sim.py 出图路径"""
import sys, math
import numpy as np
import hero_sim as S, climb_sim as M
from caught_sim import skirt, tube, bez, glove, PRESS, clean, blank, lerp, rnd, G
from tumble_sim import dome, tilt, hm, SK
HIGH = [57, 51, 46, 41, 36, 31]
SINK = [2, 4, 6, 7, 8, 9]                      # 下摆往下坐几格，look_hero.gd 的 SQUASH 对着
FOOT = 66
def pick(cell, rows, cols=None):
    """只留这几行几列，紧挨着排到左上角"""
    q = cell[rows]; return q if cols is None else q[:, cols]
def lay(o, q, x, y, m=None):
    for j in range(q.shape[0]):
        for i in range(q.shape[1]):
            if q[j, i, 3] > 127 and 0 <= y+j < 72 and 0 <= x+i < 80: o[y+j, x+i] = q[j, i]; m is not None and m.__setitem__((y+j, x+i), True)
HATDROP = [[], [9], [5, 11], [5, 9, 12], [3, 6, 9, 12], [3, 5, 7, 10, 12]]
BRIM = [[], [24], [24, 52], [24, 26, 51], [23, 25, 28, 50, 52], [23, 25, 28, 47, 50, 52]]      # 帽子歪下去以后窄一点
TILT = [.10, .18, .26, .32, .36, .36]; FWD = [2, 3, 5, 6, 6, 6]                             # 帽子朝前歪多少、头往前探几格
def stoop(n):
    top = FOOT-HIGH[n]; k = (n+1)/6; hem = 54+SINK[n]; o = blank(); hat = np.zeros((72, 80), bool)
    hump = top+[9, 5, 3, 4, 5, 5][n]; hx = FWD[n]; bx = [-1, -1, -2, -3, -3, -3][n]; low = [0, 0, 0, 0, 0, 1][n]; top += low      # low：头往下埋几格。帽顶永远是最高的，背在它后头（12-25 改：原来背和袖子盖在帽子上）
    # 大衣：下摆照旧，腰以上往前弓
    b = blank(); skirt(b, .08+.16*k, .6, top=43, half=7.+k, L=11); t = M.TORSO.copy(); t[44:] = 0; t[:33] = 0; z = t[..., 3] > 127; b[z] = t[z]
    rows = [y for y in range(33, 55) if b[y, :, 3].any()]; need = hem-(hump+8); cut = max(0, len(rows)-need); drop = np.linspace(1, len(rows)-3, cut).astype(int) if cut else []; rows = [y for i, y in enumerate(rows) if i not in set(drop)]
    for i, y in enumerate(rows): lay(o, b[y:y+1], bx+rnd(1.5*k*(1-i/len(rows))), hem-len(rows)+i)
    # 背：从腰后头拱上来，朝天的那面亮；褶子顺着脊背往前头散
    yy, xx = np.mgrid[:72, :80]; cx, rx, ry = 38.5+bx+1.*k, 10.8+.8*k, max(hem-len(rows)+3-hump, 9); u, v = (xx+.5-cx)/rx, (yy+.5-(hump+ry))/ry; base = hem-len(rows)+2; m = ((u*u+np.abs(v)**2.2 < 1) & (v < 0)) | ((np.abs(u) < 1-.12*np.clip(v, 0, 1)) & (v >= 0) & (yy < base+3)); v = np.minimum(v, .4)
    f = np.sin(u*7.5+v*2.6+.6); lv = 3.1-1.5*v*0-1.35*(u*.75+.1)-1.6*(v+1)+(.9*(f > .72))-(.9*(f < -.7))+.9*(v < -.8); o[m, :3] = np.array(G)[np.clip(np.floor(lv[m]+.5), 0, 5).astype(int)]; o[m, 3] = 255
    # 远处那只手垂在前头
    s = (cx+7, hump+11); e = (49.5+bx+k, hem-3-3*k); q = blank(); tube(q, bez(s, (s[0]+4, s[1]+3), (e[0]+3, e[1]-7), e), 2.6, 2.2, M.FAR_); glove(q, M.OPEN[::-1], rnd(e[0])-3, rnd(e[1]), 1); under = q
    m = under[..., 3] > 127; o[m] = under[m]
    # 脸：低着，下巴收进领子
    hd = M.HEADS[0]; face = hd.copy(); face[hm] = 0; mono = face.copy(); mono[:, :49] = 0; face[:, 49:] = 0; face = dome(face); hatc = hd.copy(); hatc[~hm] = 0
    hk = [y for y in range(19) if y not in HATDROP[n]]; ck = [x for x in range(80) if x not in BRIM[n]]; fy = top+len(hk)-19      # 帽子叠掉几行以后，脸跟着往上贴
    fk = [y for y in range(9, 28) if y not in [[], [26], [26], [25, 26], [24, 25, 26], [24, 25, 26]][n]]; w = tilt(np.concatenate([face[fk], np.zeros((72-len(fk), 80, 4), np.uint8)]), TILT[n]*.45, 0, 4, 40); fy += rnd(TILT[n]*9); lay(o, w[:30], hx, fy+5)
    c = S.SHEET[:, :80]; m = (c[..., 3] > 127) & (c[..., 1] > c[..., 0]); m[:26] = m[33:] = False; col = blank(); col[m] = c[m]; cy = fy+len(fk)+9-2      # 领子
    if n < 3: lay(o, col[26:33], hx-1, cy)
    else: lay(o, col[26:32, :38], hx-3, min(cy-1, hem-5))
    # 近处那只手：胳膊肘架在身后，袖子从帽子后头绕上去，只有手掌压在帽檐后半边上头
    l = sum(x < 38 for x in BRIM[n]); a = (cx-3.5, hump+8.5); hand = (hx+l+27.5+k, top+4.5-2.*k+(0 if n < 3 else 3.6)); el = (a[0]-5.5+1.5*k, a[1]+4-1.5*k); arm = bez(a, el, (hand[0]-10+2*k, hand[1]+9-3*k), (hand[0]-2., hand[1]+3))
    def sleeve(): tube(o, [(x-.3, y+1.6) for x, y in arm[:-2]], 2.7, 2.2, [G[0]]*4); tube(o, arm, 2.7, 2.2, M.NEAR[1:]+[G[5]] if isinstance(M.NEAR, list) else M.NEAR)
    if n >= 3: sleeve()
    h = tilt(np.concatenate([hatc[hk], np.zeros((72-len(hk), 80, 4), np.uint8)]), TILT[n], 0, 8); h = h[np.nonzero(h[..., 3].any(1))[0][0]:]; h = h[:, ck]; l = sum(x < 38 for x in BRIM[n]); lay(o, h[:30], hx+l, top, hat)
    if n < 3: lay(o, mono[13:28], hx-(80-len(ck)-l), fy+13+rnd(TILT[n]*4))
    if n < 3: sleeve()
    glove(o, PRESS, rnd(hand[0])-2, rnd(hand[1])); hat &= ~((o[..., 0] > 150) & (o[..., 2] > 120))
    o = clean(o); return o, hat & (o[..., 3] > 127)
def cells(): return [stoop(n) for n in range(6)]
if __name__ == "__main__":
    from PIL import Image
    o = Image.new("RGB", (56*7, 76), (222, 178, 138))
    for i in range(7):
        a = S.SHEET[:72, :80] if i == 0 else stoop(i-1)[0]; im = Image.fromarray(a.astype(np.uint8)).crop((12, 0, 68, 72)); im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0)); o.paste((176, 128, 92), (i*56, 66, i*56+56, 76)); o.paste(im, (i*56, 0), im)
    o.resize((o.width*4, o.height*4), 0).save(sys.argv[1])
