"""她的脸：身子、帽子、脸的轮廓照原来那格，只改眼和嘴那几个像素，存到空着的格号里。hero_make.py 最后一步叫 faces(sheet)"""
import numpy as np
SK = [(74, 34, 52), (107, 47, 60), (140, 64, 64), (169, 85, 63), (194, 109, 75)]
WHITE, GOLD, AMBER, PUPIL, TOOTH = (236, 217, 178), (245, 201, 92), (220, 150, 50), (30, 20, 36), (250, 236, 214)
H, W = 76, 80
def dots(a, c, *at):
    for x, y in at:
        if a[y, x, 3] == 255: a[y, x, :3] = c      # 帽子（254）、牌子（253）、空的地方不碰
def lids(a, X, Y, n=4):
    """把两只眼擦成皮肤。X、Y 是近处那只眼左上角，远处那只在右边九格"""
    for x0 in (X, X+9):
        for y in range(Y-1, Y+2): dots(a, SK[2], *[(x, y) for x in range(x0, x0+n)])
def down(a, X, Y, side=1, big=False):
    """往下看着手上的东西。big：睁大一行，眼里有光"""
    lids(a, X, Y)
    for x0 in (X, X+9):
        p = x0+(3 if side > 0 else 0)
        dots(a, SK[1], *[(x, Y-1) for x in range(x0, x0+4)])
        if big: dots(a, GOLD, *[(x, Y-1) for x in range(x0, x0+4)]); dots(a, WHITE, (x0, Y-1), (x0+1, Y-1))
        dots(a, GOLD, *[(x, Y) for x in range(x0, x0+4)]); dots(a, AMBER, *[(x, Y+1) for x in range(x0, x0+4)]); dots(a, PUPIL, (p, Y), (p, Y+1))
        if big: dots(a, PUPIL, (p-1, Y), (p-1, Y+1))
def up(a, X, Y, side=1):
    """抬眼看人"""
    lids(a, X, Y)
    for x0 in (X, X+9):
        dots(a, GOLD, *[(x, y) for x in range(x0, x0+4) for y in (Y-1, Y)]); dots(a, AMBER, *[(x, Y+1) for x in range(x0, x0+4)])
        p = x0+(2 if side > 0 else 0); dots(a, PUPIL, *[(x, y) for x in (p, p+1) for y in (Y-1, Y)]); dots(a, WHITE, (x0 if side > 0 else x0+3, Y-1))
def tight(a, x, y):
    """嘴抿成一条，底下托着一点光"""
    dots(a, SK[0], *[(i, y) for i in range(x, x+5)]); dots(a, SK[3], (x+1, y+1), (x+2, y+1), (x+3, y+1))
def smile(a, x, y, tooth=True):
    """嘴角翘起来。露的那点牙是她本来就有的"""
    dots(a, SK[0], *[(i, y) for i in range(x, x+4)], (x-1, y-1), (x+5, y-1))
    dots(a, TOOTH if tooth else SK[0], (x+4, y))
def clean(a, x0, x1, y0, y1):
    """原来的嘴擦掉"""
    for y in range(y0, y1):
        for x in range(x0, x1):
            if tuple(a[y, x, :3]) in (SK[0], (255, 255, 255), TOOTH) or a[y, x, :3].min() > 170: dots(a, SK[2], (x, y))
def bowl(a, Y): clean(a, 36, 46, Y+2, Y+7); tight(a, 39, Y+5)
def give(a): clean(a, 41, 51, 28, 33); up(a, 40, 26); smile(a, 44, 31)
def got(a): clean(a, 38, 48, 28, 32); down(a, 37, 26, big=True); smile(a, 41, 31, False)
def found(a): clean(a, 43, 52, 48, 51); down(a, 43, 46, big=True); smile(a, 45, 50, False)
def rise(a, X, Y): clean(a, X, X+12, Y+3, Y+8); down(a, X, Y, big=True); smile(a, X+4, Y+5, False)
def pocket(a): clean(a, 31, 42, 30, 34); down(a, 30, 28); smile(a, 34, 33)
def stand(a, Y, look):
    clean(a, 35, 45, Y+3, Y+8); lids(a, 34, Y)
    dots(a, SK[2], (38, Y), (38, Y+1), (46, Y-1))
    if look == "手": down(a, 34, Y)
    else: up(a, 34, Y, -1)
    tight(a, 38, Y+6)
def reach0(a): dots(a, SK[2], (43, 27)); dots(a, SK[3], (39, 29)); dots(a, SK[0], *[(x, 28) for x in range(39, 44)]); dots(a, SK[3], (40, 29), (41, 29), (42, 29))
def reach1(a):
    """够到头了：近处那只眼使劲眯上，另一只还盯着上头，嘴咬着"""
    dots(a, SK[2], *[(x, y) for x in range(33, 37) for y in (22, 23, 24)]); dots(a, SK[1], (33, 22), (34, 22), (35, 21), (36, 21)); dots(a, SK[0], (32, 24), (33, 23), (34, 23), (35, 22), (36, 22), (37, 23)); dots(a, SK[4], (34, 24), (35, 24), (35, 23), (36, 23))
    dots(a, SK[2], (41, 26), (38, 28), (39, 28)); dots(a, SK[0], *[(x, 27) for x in range(37, 42)], (37, 28), (41, 28)); dots(a, TOOTH, (38, 28), (39, 28), (40, 28)); dots(a, SK[0], (38, 29), (39, 29), (40, 29))
def sorry(a, shut=False):
    """洒了：眼皮耷下来看着地上那摊，嘴角往下撇"""
    clean(a, 35, 45, 30, 34); lids(a, 34, 27)
    for x0 in (34, 43):
        dots(a, SK[1], *[(x, 26) for x in range(x0, x0+4)])
        if shut: dots(a, SK[2], *[(x, 27) for x in range(x0, x0+4)]); dots(a, SK[0], *[(x, 28) for x in range(x0, x0+4)]); dots(a, SK[3], (x0+1, 29), (x0+2, 29))
        else: dots(a, SK[0], *[(x, 27) for x in range(x0, x0+4)]); dots(a, AMBER, (x0, 28), (x0+1, 28)); dots(a, PUPIL, (x0+2, 28), (x0+3, 28)); dots(a, SK[1], *[(x, 29) for x in range(x0, x0+4)])
    dots(a, SK[1], (38, 25), (39, 26), (42, 26))                                                     # 眉头往上挤
    dots(a, SK[0], *[(x, 31) for x in range(38, 42)], (37, 32), (42, 32)); dots(a, SK[3], (39, 32), (40, 32))
def heave(a, hard=False):
    """搬着沉东西：眯着眼咬住牙。hard 是又往上掂一下，眼睛闭紧"""
    X, Y = 37, 25; clean(a, 38, 48, 28, 32); lids(a, X, Y)
    for x0 in (X, X+9):
        if hard: dots(a, SK[0], (x0-1, Y+1), (x0, Y), (x0+1, Y), (x0+2, Y), (x0+3, Y+1)); dots(a, SK[3], (x0, Y+1), (x0+1, Y+1), (x0+2, Y+1))
        else: dots(a, SK[0], *[(x, Y) for x in range(x0, x0+4)]); dots(a, GOLD, (x0, Y+1), (x0+1, Y+1)); dots(a, PUPIL, (x0+2, Y+1), (x0+3, Y+1))
    dots(a, SK[1], (X+5, Y-1), (X+6, Y), (X+7, Y))
    x, y = 41, 29; dots(a, SK[0], *[(i, y) for i in range(x, x+5)], (x-1, y+1), (x+5, y+1), *[(i, y+2) for i in range(x, x+5)]); dots(a, TOOTH, *[(i, y+1) for i in range(x, x+5)]); dots(a, SK[1], (x+2, y+1))
def aim(a, n):
    """甩绳：近处那只眼眯上，用另一只瞄，嘴歪到一边"""
    X, Y = [(32, 25), (39, 23)][n]
    dots(a, SK[2], *[(x, y) for x in range(X, X+5) for y in (Y-1, Y, Y+1)]); dots(a, SK[1], (X, Y-1), (X+1, Y-1), (X+2, Y-2)); dots(a, SK[0], (X-1, Y+1), (X, Y), (X+1, Y), (X+2, Y-1), (X+3, Y-1), (X+4, Y)); dots(a, SK[4], (X+1, Y+1), (X+2, Y), (X+3, Y))
    if n == 0: clean(a, 35, 42, 27, 31); dots(a, SK[0], (38, 29), (39, 28), (40, 28)); dots(a, SK[3], (39, 29), (40, 29))
    else: clean(a, 43, 49, 25, 30); dots(a, SK[0], (45, 28), (46, 27), (47, 27)); dots(a, SK[3], (46, 28), (47, 28))
MUD = [(60, 42, 44), (94, 64, 54), (130, 90, 66), (164, 118, 84), (206, 164, 122)]
LUMP = ["""
......343......
...33443332....
..3443333221...
.344333222211..
33333322222211.
3333222222211110
2322222221111100
122211211101100.
.1210.110..00...
..110..10.......
..10...0........
...0............""", """
....343....
..3443321..
.344332221.
33332222110
23222211100
.1211110...
..10..0....
..0........""", """
...33..
.343221
3322211
.21110."""]
def lumps():
    """帽子上那坨泥，三种大小，竖着排在一格里：第 0、16、28 行起"""
    o = np.zeros((H, W, 4), np.uint8)
    for y0, t in zip((0, 16, 28), LUMP):
        for y, l in enumerate(t.strip("\n").split("\n")):
            for x, c in enumerate(l):
                if c != ".": o[y0+y, x] = (*MUD[int(c)], 255)
    return o
#        存到哪（行, 列）、照哪格（行, 列）、怎么改
CELLS = [((15, 10), (10, 0), lambda a: bowl(a, 26)), ((15, 11), (10, 1), lambda a: bowl(a, 27)), ((15, 12), (10, 2), lambda a: bowl(a, 28)),      # 端着满碗走
         ((15, 13), (10, 11), give), ((15, 14), (10, 10), got),                                       # 递给人、接过来
         ((16, 12), (24, 14), found), ((12, 7), (17, 6), lambda a: rise(a, 40, 37)), ((12, 8), (17, 2), lambda a: rise(a, 41, 29)), ((16, 13), (14, 4), pocket),                                    # 捡到手、带着这个神情站起来、塞进怀里
         ((16, 14), (8, 8), reach0), ((17, 13), (8, 9), reach1),                                      # 踮脚够
         ((17, 14), (0, 0), lambda a: stand(a, 25, "手")), ((13, 13), (0, 3), lambda a: stand(a, 26, "手")), ((13, 14), (0, 0), lambda a: stand(a, 25, "旁边")), ((14, 14), (0, 3), lambda a: stand(a, 26, "旁边")),
         ((12, 9), (10, 5), sorry), ((12, 10), (10, 5), lambda a: sorry(a, True)), ((12, 11), (10, 10), heave), ((12, 12), (10, 10), lambda a: heave(a, True)), ((12, 13), (9, 4), lambda a: aim(a, 0)), ((12, 14), (9, 5), lambda a: aim(a, 1))]      # 站着伸触手：盯着、瞟一眼旁边
def faces(sheet):
    for (r, c), (r0, c0), f in CELLS:
        a = sheet[r0*H:r0*H+H, c0*W:c0*W+W].copy(); to = sheet[r*H:r*H+H, c*W:c*W+W]; assert not to[..., 3].any(), (r, c); f(a); to[:] = a
