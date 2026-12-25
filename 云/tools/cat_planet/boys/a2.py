"""职员第二种画法：成熟的身材和气质（作者：「没有那种成熟的美感」）。小头、长颈、收腰长裙、低马尾。"""
from kit import *
from a import PAL_A
PAL = dict(PAL_A, M=(206, 120, 124))
ROWS = [
"11:H 19:H",
"10:HJH 18:HJH",
"10:HPJHHHHHHJPH",
"9:HJpJJjjjJJJpJH",
"9:HJJjjijjJJJJJH",
"8:hHJJJJJJHJJJJJHh",
"8:hHJJHJSSSHJSSJHh",
"8:hHJHSSSSSSJSSSSh",
"8:hHHSSEEESSSSEEESh",
"8:hHHSSSvISSSSSvISh",
"8:hHHsSSSSSSSSSSSs",
"8:hHHhsSSSSSSMMSs",
"9:hHh_sSSSSSSSs 23:SS",
"8:hH 15:sSSSs 23:SS",
"7:hHy 16:sSS 24:yY",
"6:hHJH 16:sSS 24:LDa",
"5:hHJH 15:cCGc 25:LD",
"4:hHJJH 12:LLLDDSSDDDa 25:LDa",
"4:hHJH 11:LLLLDDSDDDDDDa 26:Da",
"3:hHJJH 11:LLaLDDDDDDaDDDa 26:D",
"3:hHJH 11:LLaLDDDDDDa 23:aDDa",
"3:hHJH 11:LDa_LDDDDDa 24:aDa",
"4:hHH 11:LDa_LLDDDa",
"4:hH 11:LDa_LLDDDa",
"5:h 11:LDa_LLDDDa",
"11:LDa_VUUUUu",
"11:yYy_VUUUUUu",
"14:VVUUUUUu 10:SSs",
"13:VVUUUUUUu 5:nnnnnnn 10:sSs",
"13:VUUUUUUUUu 5:nwwwwwN",
"13:VUUUUUUUUu 5:nwtttwN",
"13:VUUUUUUuUu 5:nwwwwwN",
"13:VUUUUUUuUu 5:nwttwwN",
"13:VUUUUUuUUu 5:nwwwwwN",
"14:VUUUUuUUu 5:nwtttwN",
"14:VUUUUuUSs 5:nwwwwwN",
"14:VUUUUuSSs 5:nnnnnnn 1:j",
"14:VUUUuSSSs 9:HHJHH 0:Hj",
"14:VUUUu 20:SSs 6:HJJH 0:HJ",
"14:VUUUu 20:SSs 4:HJH 0:HJ",
"14:VUUUu 21:Ss 2:HJH",
"14:yYYYy 21:Ss 1:HJH",
"15:SSs 21:Ss",
"15:Ss 21:Ss",
"15:Ss 21:bBx",
"14:bBBx 21:bbbb",
"14:bbbbb",
]
W = 32
# 远侧的手臂：手肘在下，小臂折上来，手托着脸
for y, seg in {17: '25:LDa', 18: '26:LDa', 19: '24:aD 26:LDa', 20: '25:aDDa', 21: '24:aaa'}.items():
    ROWS[y] = ' '.join(t for t in ROWS[y].split() if int(t.split(':')[0]) < 22) + ' ' + seg
ROWS[19] = ROWS[19].replace('11:LLaLDDDDDDaDDDa', '11:LLaLDDDDDDa')


def without(rows, ys, xmax):
    """去掉这些行里起始列不超过 xmax 的段（换发型用）。"""
    out = list(rows)
    for y in ys:
        out[y] = ' '.join(t for t in out[y].split() if int(t.split(':')[0]) > xmax)
    return out


def add(rows, extra):
    out = list(rows)
    for y, seg in extra.items():
        out[y] = seg + ' ' + out[y]          # 垫在最底下
    return out


# 一、低马尾 + 开衩长裙
V1 = ROWS
# 二、长发披下来走一条 S，长裙到脚踝不开衩
V2 = add(without(ROWS, range(13, 25), 7), {12: '7:hH', 13: '6:hHH', 14: '5:hHJH', 15: '5:hHJJH', 16: '6:hHJJH',
     17: '7:hHJJH', 18: '7:hHJH', 19: '6:hHJH', 20: '5:hHJJH', 21: '4:hHJJH', 22: '3:hHJJH', 23: '3:hHJH',
     24: '4:hHJH', 25: '5:hHJH', 26: '6:hHH', 27: '7:hH'})
for y, seg in {35: '14:VUUUUuUUu', 36: '14:VUUUUuUUu', 37: '14:VUUUUuUUUu', 38: '13:VVUUUUuUUUu', 39: '13:VUUUUUuUUUUu',
               40: '13:VUUUUUuUUUUu', 41: '13:yYYYYYYYYYYy'}.items():
    V2[y] = ' '.join([seg] + [t for t in V2[y].split() if int(t.split(':')[0]) < 13])
# 三、盘发 + 过膝的工作长外套，敞着怀露出里面的裙子
V3 = add(without(ROWS, range(13, 25), 7), {10: '5:hHJH', 11: '4:hHJJH', 12: '5:hHyH', 13: '6:hH'})
for y in range(25, 37):
    segs = []
    for t in V3[y].split():
        x, body = t.split(':')
        if 13 <= int(x) <= 15 and body[0] in 'VUuy':
            x = int(x); new = ''
            for i, ch in enumerate(body):
                cx = x + i
                new += ch if 17 <= cx <= 18 or ch in 'Ss' else {'V': 'L', 'U': 'D', 'u': 'a', 'Y': 'D', 'y': 'L'}.get(ch, ch)
            body = new
        segs.append(f'{x}:{body}')
    V3[y] = ' '.join(segs)


def make_a2(rows=None):
    rows = place(rows or V1, W)
    im = grid(rows, PAL)
    im = glass(im, (19, 7, 23, 10), PAL['G'], .42).copy()
    px = im.load(); px[24, 8] = (*PAL['c'], 255); px[24, 9] = (*PAL['Z'], 255)
    return im


if __name__ == '__main__':
    import sys
    from PIL import ImageDraw, ImageFont
    sn = Image.open(sys.argv[1]).convert('RGBA'); K = 8; BG = (176, 196, 190, 255)
    ims = [make_a2(V1), make_a2(V2), sn]
    s = Image.new('RGBA', (44 * 3 + 6, 54), BG)
    for k, im in enumerate(ims):
        s.alpha_composite(im, (8 + 44 * k, 51 - im.height))
    s = up(s, K); big = Image.new('RGBA', (s.width, s.height + 40), BG); big.alpha_composite(s)
    d = ImageDraw.Draw(big); f = ImageFont.truetype(sys.argv[3], 24)
    for k, n in enumerate(['一：低马尾、开衩长裙', '二：长发、及踝长裙', '蛇女（对照）']):
        d.text(((8 + 44 * k + 16) * K, s.height + 4), n, (50, 60, 70), font=f, anchor='ma')
    big.save(sys.argv[2])
