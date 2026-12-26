"""蹲着拽：桥底下只有 38 格高，帽顶到脚底不过 36。五格：low(0) 蹲着攥住、low(1..3) 往后坐、越使劲坐得越低；low(4) 手一松，往后一墩，两只手张开。
low_hand(n) 攥着触手的那只手，画在触手前头。身子是蹲着重新画的，不是把站着的压扁。
cells() 给 cloud_steam/tools/hero_make.py 用。python3 -B crouch_sim.py 出图路径"""
import sys
from tug_sim import *
FOOT = 66; HEM = 63
TOP = [30, 30, 31, 32, 31]                    # 帽顶在第几行
HX = [2, 0, -3, -8, -5]                       # 脑袋往后让几格
BACK = [30.5, 28.5, 26., 22.5, 25.]            # 后背那一坨的正中
GRIP = [(50, 57), (49, 57), (47, 57), (44, 57), (47, 53)]
TIP = [.06, -.02, -.07, -.12, -.16]            # 帽子前后歪多少，单片眼镜跟着帽檐
SKIP = [3, 5, 9, 12]                          # 帽子叠掉这几行，跟钻矮门洞那几格一样
def low(n, top=None, look_=None, arms=None, hands=None):
    """look_ 换脸、arms = (远处, 近处) 换胳膊、hands(o, 哪只) 换手：端碗放到脚边用（carry_sim.py），不给就是蹲着拽"""
    o = blank(); top = TOP[n] if top is None else top; hx = HX[n]; k = min(n, 3)/3; gx, gy = GRIP[n]; yy, xx = np.mgrid[:72, :80]; hat_m = np.zeros((72, 80), bool)
    # 远处那条胳膊，在身子后头
    far = blank(); fs = (43+hx, 52. if n < 4 else 57.); fe = (gx+4, gy-1) if n < 4 else (54, 53)      # 松手那格：肘子沉着，小臂立起来，别伸直斜举
    tube(far, bez(fs, *arms[0]) if arms else bez(fs, (fs[0]+4, 56), (fe[0]-3, fe[1]+1), fe) if n < 4 else bez(fs, (fs[0]+6, 61), (55, 63), fe), 2.6, 2.2, M.FAR_); lay(o, far)
    # 身子：后背拱着，屁股往后坐，衣摆堆在地上。左边是背、右边敞着怀
    cx = BACK[n]; hump = top+13+1.*k; back = cx-11.5-1.5*k; front = 45.+hx*.35+(5 if top < 26 else 0)
    t = np.clip((yy+.5-hump)/(HEM-hump), 0, 1)
    lx = back+9.*(1-t)**2.6+np.where(t > .8, (t-.8)*-9., 0); rx = front-3.*(1-t)+np.where(t > .78, (t-.78)*14, 0)
    m = (yy >= hump) & (yy <= HEM) & (xx+.5 >= lx) & (xx+.5 <= rx); u = np.clip((xx+.5-lx)/np.maximum(rx-lx, 1), 0, 1)
    fold = np.sin(u*9.5-t*3.2+.8)                                         # 褶从肩膀斜着往屁股后头拉
    lv = 3.5-1.5*u-1.5*t+.8*(fold > .66)-.9*(fold < -.72)*(t > .2)+.9*(t < .13)-.5*(t > .9)
    o[m, :3] = np.array(G)[np.clip(np.floor(lv[m]+.5), 0, 5).astype(int)]; o[m, 3] = 255
    for x in range(80):                                                    # 衣摆边：有高有低，不切成一条直线
        if m[HEM, x] and np.sin(x*.9+n) > .35: o[HEM, x] = 0
    belt = m & (np.abs(yy-(58+rnd(0))-((u-.5)*-2.).round()) < 1) & (u > .12); o[belt, :3] = (31, 33, 43)
    bx = rnd(front-8+hx*.2); o[57:60, bx:bx+3, :3] = (196, 146, 60); o[58, bx+1, :3] = (62, 48, 44)
    # 脸：咬着牙，低头，下巴埋进领子
    h, f, c = parts(); f = look_(f) if look_ else strain(f) if n in (1, 2, 3) else f; keep = [y for y in range(72) if y not in SKIP]; drop = len(SKIP)
    q = np.zeros_like(f); z = f[keep]; q[:len(z)] = z
    cc = c[26:33]; cq = blank(); cq[top+22:top+29] = cc; cq = np.roll(cq, hx, 1); lay(o, cq)
    fq = blank(); src = q[:30]; fq[top:top+30] = src; mono = fq.copy(); mono[:, :49] = 0; fq[:, 49:] = 0; fq = np.roll(fq, hx, 1); lay(o, fq)
    hq = np.zeros_like(h); z = h[keep]; hq[8:8+19-drop] = z[:19-drop]; hq = tilt(hq, TIP[n], 0, 0)
    hh = blank(); r0 = np.nonzero(hq[..., 3].any(1))[0][0]; hh[top:top+30] = hq[r0:r0+30]
    hh = np.roll(hh, hx, 1); lay(o, np.roll(np.roll(mono, rnd(12*TIP[n])+8-r0, 0), hx, 1)); lay(o, hh); hat_m = hh[..., 3] > 127
    # 近处那条胳膊：胳膊肘往后顶
    s = (cx+4.5, hump+8.5); near = blank()
    if arms: hands(o, 1); tube(near, bez(s, *arms[1]), 2.9, 2.3, M.NEAR); hands(near, 0)
    elif n < 4:
        glove(o, PRESS, gx+1, gy-5, 1); el = (s[0]-3.5+k, 59.5); tube(near, bez(s, (s[0]-4, 57), (el[0]+8, 62), (gx-4, gy)), 2.9, 2.3, M.NEAR)
    else:
        tube(near, bez(s, (s[0]+1, 58), (gx-9, 59), (gx-3, gy+3)), 2.9, 2.3, M.NEAR); glove(near, M.OPEN, gx-4, gy-1); glove(o, M.OPEN, 53, 48, 1)
    lay(o, near); hat_m &= near[..., 3] < 128
    o = lone(clean(o))
    if n == 4 and not arms:                                                # 指缝里漏出来的那一点黑，填成手套的颜色
        for y, x in np.argwhere(o[..., 0] < 60):
            if 48 < y < 58 and 40 < x < 50 and o[y, x-1, 0] > 200 and o[y, x+1, 0] > 200: o[y, x] = o[y, x+1]
    return o, hat_m & (o[..., 3] > 127)
def low_hand(n): o = blank(); gx, gy = GRIP[n]; glove(o, PRESS, gx-5, gy-2); return o, np.zeros((72, 80), bool)
def cells(): return [low(n) for n in range(5)]+[low_hand(n) for n in range(4)]
if __name__ == "__main__":
    from PIL import Image
    o = Image.new("RGB", (64*5, 50), (222, 178, 138))
    for i in range(5):
        a = low(i)[0]
        if i < 4: lay(a, low_hand(i)[0])
        im = Image.fromarray(a.astype(np.uint8)).crop((8, 24, 72, 72)); im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0)); o.paste((176, 128, 92), (i*64, 42, i*64+64, 50)); o.paste(im, (i*64, 0), im)
        print(i, "高", 66-np.nonzero(a[..., 3].any(1))[0][0])
    o.resize((o.width*5, o.height*5), 0).save(sys.argv[1])
