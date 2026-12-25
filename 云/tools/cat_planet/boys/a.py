from kit import *
O = oklch
PAL_A = dict(
    h=(146, 134, 168),
    H=(174, 163, 194),
    J=(200, 191, 216),
    j=(222, 216, 234),
    i=(240, 236, 247),
    E=(96, 76, 92),
    I=(88, 150, 140),
    v=(130, 196, 182),
    a=(226, 208, 184),
    D=(248, 238, 222),
    L=(255, 250, 243),
    u=(108, 142, 152),
    U=(140, 172, 180),
    V=(172, 198, 202),
    y=(214, 186, 92),
    Y=(236, 216, 138),
    c=(118, 116, 140),
    C=(150, 150, 172),
    G=(150, 226, 226),
    g=(116, 198, 204),
    Z=(228, 251, 250),
    k=(214, 200, 196),
    K=(240, 230, 222),
    q=(252, 246, 238),
    b=(140, 108, 104),
    B=(176, 146, 122),
    x=(204, 178, 140),
    n=(176, 148, 120),
    N=(204, 180, 142),
    w=(254, 244, 234),
    t=(168, 168, 190),
    S=(255, 214, 197),
    s=(244, 190, 172),
    r=(255, 190, 186),
    M=(218, 150, 140),
    W=(255, 255, 255),
    P=(250, 200, 196),
    p=(232, 172, 174),
)
HEAD = [
"...h.........h....",
"..HJh.......HJh...",
"..HPJh.....HPJh...",
".HJPPHh...HJPPHh..",
".HJpPJHHHHHJpPHh..",
".HJJJJjjjjJJJHHHh.",
"HJJjjiiijjjJJJHHh.",
"HJJjjJJJJJJjJJHHHh",
"HJJJJJHJJHJJJHHHHh",
"HJJHJJHJJHJJHJHHhh",
"HJHHJhHJhHJHhJHhHh",
"HHHHhSShSSSShSShHh",
"HHHhSSSSSSSSSSSShh",
"HHHhSSSSSSSSSSSSHh",
"HHHhSSEEISSSSEEIHh",
"HHHhSrWvSSSSSWvSHh",
"HHHhSSSSSSSMSSSsHh",
"HHHh.SSSSSSSSSs.Hh",
"HHHHh.sSSSSSs...h.",
]
BODY = place([
"6:HJJHh 16:sSSs 28:nnnnnnn",
"6:HJJHh 15:cCCGCc 28:nwwwwwN",
"6:HJJHh 11:LLLDDLyYyDDDDa 28:nwtttwN",
"6:HJJHh 11:LLLVDDDyDDuDDDa 28:nwwwwwN",
"5:HJJJHhLLDVUUUUUUuDDDa 28:nwttwwN",
"5:HJJHHhLLDVUwUUUUuaDDDa 28:nwwwwwN",
"5:HJJHHhLLaVUUUUUUu 23:aDDa 28:nwtttwN",
"5:HJJHHhLDaVUUUUUUu 23:aDDDa 28:nwwwwwN 27:SS",
"5:HJHHHhLDaVUUUUUUu 24:aDDD 28:nnnnnnn 27:sS",
"5:HJHHHhLDa.VUUUUu 25:aaa",
"5:HJHHHhLDa.yYYYYYy",
"6:HHHHhLDaVVUUUUUUu",
"6:hHHHhaLaVUUUuUUUUu",
"7:hHh 11:SSsVVUUUuUUUUUu",
"8:h 11:sS 13:VUUUUuUUUUUUu",
"12:VVUUUUuUUUuUUUu",
"2:Hh 11:VVUUUUUuUUUuUUUUu",
"1:HjHh 11:VUUUUUUuUUUUuUUUu",
"1:HJJh 10:VVUUUUUUuUUUUuUUUUu",
"1:HJJHh 10:VUUUUuUUUuUUUUuUUUu",
"2:HJJHHh 10:yYYYYYYYYYYYYYYYYYy",
"3:hHJJHHH 10:wawwawwawwawwawwaww",
"4:hhHHHHhh 14:kKq 20:kKK",
"6:hhhh 14:kKq 20:kKK",
"14:kKq 20:kKK",
"14:kKq 20:kKK",
"14:kKq 20:kKK",
"14:kKK 20:kKK",
"14:kqq 20:kKq",
"14:kKK 20:kKK",
"14:kKK 20:kKK",
"14:kKK 20:kKK",
"14:kKK 20:kKK",
"14:kKK 20:kKK",
"14:bLx 20:bLx",
"14:bBBx 20:bBBx",
"14:bbbbb 20:bbbbb",
], 36)
A = place(['8:' + r.replace('.', '_') for r in HEAD], 36) + BODY


def make_a():
    im = grid(A, PAL_A)
    im = glass(im, (20, 12, 24, 15), PAL_A["G"], .42).copy()
    px = im.load()
    for y in (12, 13, 14):
        px[25, y] = (*PAL_A['c'], 255)
    px[25, 13] = (*PAL_A['Z'], 255)
    return im


if __name__ == '__main__':
    show(make_a(), '/tmp/ref/a.png')
