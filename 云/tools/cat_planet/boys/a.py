from kit import *
O = oklch
PAL_A = dict(
    h=O(.34, .05, 285), H=O(.46, .06, 280), J=O(.58, .06, 275), j=O(.71, .05, 270),
    s=O(.64, .075, 38), S=O(.79, .06, 55), T=O(.87, .045, 62), r=O(.72, .10, 22),
    E=O(.25, .04, 300), I=O(.52, .12, 165), v=O(.70, .12, 160), i=O(.82, .04, 265), W=O(.96, .02, 95), M=O(.50, .10, 18),
    P=O(.72, .09, 12), p=O(.58, .09, 8),
    a=O(.66, .045, 60), D=O(.84, .04, 85), L=O(.94, .025, 95),
    u=O(.30, .045, 235), U=O(.40, .055, 228), V=O(.50, .06, 222),
    y=O(.66, .13, 80), Y=O(.82, .15, 92),
    c=O(.28, .03, 262), C=O(.40, .035, 255), G=O(.80, .10, 195), g=O(.66, .10, 205), Z=O(.93, .06, 188),
    k=O(.27, .035, 300), K=O(.35, .04, 295), q=O(.44, .045, 290),
    b=O(.32, .06, 40), B=O(.44, .08, 45), x=O(.56, .08, 50),
    n=O(.52, .05, 65), N=O(.70, .05, 75), w=O(.92, .02, 95), t=O(.60, .03, 260),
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
"HHHhEEEEESSSSEEEHh",
"HHHhSEIWSSSSSIWSHh",
"HHHhSSvISSSSSvISHh",
"HHHhSrrSSSSMSSrsHh",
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
