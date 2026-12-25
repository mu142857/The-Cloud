"""动图：三套警察的走路（8 帧），居民每个方向一个招牌动作；外加警察两只手抓着章鱼拖走的样子。100ms 一帧。"""
from kit import *
import police as PO, folk as FO, json
def step(k):
    """一只脚在第 k 格离身子多远、抬多高。走 26 像素/秒 = 每帧 2.6，贴地那 5 格正好往后退 2.6，不打滑"""
    k %= 8
    return (5.2-2.6*k, 0) if k <= 4 else {5: (-3.5, 3), 6: (.6, 4), 7: (4.2, 2)}[k]
def walk(kind):
    out = []
    for k in range(8):
        (a, la), (b, lb) = step(k), step(k+4); bob = [1, 1, 0, 0, 1, 1, 0, 0][k]; lag = [0, 1, 1, 0, 0, 1, 1, 0][k]; sw = [2, 1.4, 0, -1.4, -2, -1.4, 0, 1.4][k]
        if kind == 'beetle': p = dict(f1=(40+a, 74), l1=la, f2=(38+b, 74), l2=lb, bob=bob, lag=lag, arm=(57-round(sw), 56)); f = PO.beetle_xun
        if kind == 'tall': p = dict(f1=(43+a, 74), l1=la, f2=(42+b, 74), l2=lb, bob=0, arm=(33-round(sw), 58)); f = PO.tall_xun
        if kind == 'ball': p = dict(f1=(47+a, 74), l1=la, f2=(44+b, 74), l2=lb, bob=bob, a1=(19-round(sw*1.6), 60), a2=(75+round(sw*1.6), 58)); f = PO.ball_xun
        out.append(f(p).im())
    return out
def lady():      # 捞面：往上抻，抖两下，落回去
    L = [0, 0, 3, 8, 13, 16, 17, 14, 17, 14, 17, 12, 6, 1]; return [FO.ani_lady(dict(lift=l, eyes=int(6 <= i <= 9))).im() for i, l in enumerate(L)]
def rock():      # 端着三碗面颠一下：碗一个接一个跳起来，再稳稳接住
    D = [0, 0, 1, 2, 0, -1, 0, 0, 0, 1, 1, 0, 0, 0]; B0 = [0, 0, 0, 0, 5, 9, 8, 3, 0, 0, 0, 0, 0, 0]
    return [FO.rock_lady(dict(dy=D[i], bowls=tuple(B0[max(0, i-j)] for j in range(3)), arm=[0, 0, 0, 1, 3, 4, 4, 3, 2, 1, 0, 0, 0, 0][i], blink=int(i in (9, 10)))).im() for i in range(14)]
def cup():       # 听见动静就缩回杯子里，过一会儿探出两只眼睛
    U = [0, 0, 2, -3, -11, -11, -11, -11, -3, -3, -3, -3, 3, 1]; F = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1]; Y = [0, 0, -1, 0, 2, 2, 2, 2, 2, 2, 2, 2, -2, 0]
    return [FO.shell_kid(dict(up=U[i], feet=F[i], dy=Y[i])).im() for i in range(14)]
def bgf(im, scale=5, x=0, bg=(205, 165, 140)):
    o = Image.new('RGBA', (im.width, im.height+4), bg+(255,)); d = ImageDraw.Draw(o); d.rectangle([0, 75, im.width, im.height+4], fill=(150, 92, 84, 255))
    for t in range(-1, 6): X = round(t*20.8-x % 20.8); d.rectangle([X, 77, X+4, 77], fill=(128, 74, 70, 255))
    o.alpha_composite(im); return o.resize((o.width*scale, o.height*scale), 0).convert('RGB')
def gif(fr, path, move=0.):
    I = [bgf(f, x=i*move) for i, f in enumerate(fr)]; pal = I[0].quantize(255)
    w = Image.new('RGB', (I[0].width, I[0].height*len(I)))
    for i, f in enumerate(I): w.paste(f, (0, i*f.height))
    pal = w.quantize(255, dither=0); I = [f.quantize(palette=pal, dither=0) for f in I]
    I[0].save(path, save_all=True, append_images=I[1:], duration=100, loop=0, disposal=1)
SETS = {'甲虫_巡逻_走路': (lambda: walk('beetle'), 2.6), '立碑_巡逻_走路': (lambda: walk('tall'), 2.6), '沉球_巡逻_走路': (lambda: walk('ball'), 2.6),
        '动物_老板娘_捞面': (lady, 0), '层岩_老板娘_颠碗': (rock, 0), '借壳_小孩_缩进杯子': (cup, 0)}
if __name__ == '__main__':
    os.makedirs(OUT+'/动图', exist_ok=True); os.makedirs(OUT+'/单张', exist_ok=True); import sys
    rows = []
    for n, (f, mv) in SETS.items():
        fr = f(); gif(fr, f'{OUT}/动图/{n}.gif', mv); st = Image.new('RGBA', (96*len(fr), 80))
        for i, x in enumerate(fr): st.paste(x, (96*i, 0))
        st.save(f'{OUT}/单张/{n}.png'); rows.append(st)
    if len(sys.argv) > 1:
        o = Image.new('RGBA', (96*14, 84*len(rows)), (205, 165, 140, 255))
        for i, r in enumerate(rows): o.alpha_composite(r, (0, 84*i))
        o.resize((96*14*2, 84*len(rows)*2), 0).save(sys.argv[1])
