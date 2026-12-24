"""把整条画好的层切成游戏里的块，存到 art/sand_town/陶瓦镇/<块名>/。"""
from 镇 import *
KILNART = CLOUD / 'art' / 'sand_town' / '窑坡_窑'
USE = dict(sand_zhenxi=dict(cliff=['cliff_墩', 'cliff_沟'], upper=['upper_西'], lower=['lower_西'], main=['main_西']), sand_yaopo=dict(cliff=['cliff_坡'], lower=['lower_坡物'], main=['main_坡']), sand_tukeng=dict(cliff=['cliff_坡', 'cliff_坑'], lower=['lower_坑'], main=['main_坑']),
           sand_tu_xi=dict(main=['main_西']), sand_tu_zhong=dict(main=['main_中']), sand_tu_dong=dict(main=['main_坡']), sand_lan_xi=dict(lower=['lower_西头'], main=['main_西']), sand_lan_dong=dict(lower=['lower_东头'], main=['main_坑']))
for k, ls in USE.items():
    x, y, w, h = RECT[k]; d = TOWN / k; d.mkdir(exist_ok=True)
    for n, src in ls.items():
        im = Image.new('RGBA', (w, h))
        if (k, n) == ('sand_yaopo', 'lower') and (KILNART / 'lower_窑.png').exists(): im.alpha_composite(Image.open(KILNART / 'lower_窑.png').convert('RGBA'))      # 窑、窑棚、烟囱是 sand-houses 画的
        for s in src: a, (ax, ay) = load_layer(s); t = Image.new('RGBA', (w, h)); t.paste(a, (ax - x, ay - y)); im.alpha_composite(t)
        im.save(d / f'{n}.png')
for k, n in (('sand_zhenxi', '西'), ('sand_tukeng', '坑')): Image.open(LY / f'front_{n}.png').save(TOWN / k / 'front.png')
# 「槐树下」两头各几十列：两边的土犬牙交错地咬进去，缝就没了。只动脚下的土和地下的后壁，不动路面。反复跑结果一样；重跑过 全出.sh 就要再跑一次这里
X, Y = np.meshgrid(np.arange(GW) + .5, np.arange(GH) + .5); F = cavef(X); R = cavetop(X)
for n, src, zone in (('main', ('main_西', 'main_坡'), ((Y > surf(X) + 8) & (Y < R - 5)) | (Y > F + 7)), ('cliff', ('cliff_沟', 'cliff_坡'), (Y > R - 2) & (Y < F + 3))):
    a = np.array(Image.open(LAND / f'{n}.png').convert('RGBA'))
    for s, d in zip(src, (X, GW - X)):
        b, (bx, by) = load_layer(s); t = Image.new('RGBA', (GW, GH)); t.paste(b, (bx, by)); t = np.array(t); w = 24 + 22 * bnoise(X, Y, 23, 9, 801) + 7 * bnoise(X, Y, 7, 4, 802); m = zone & (d < np.clip(w, 3, 54)) & (t[..., 3] > 0) & (a[..., 3] > 0); a[m] = t[m]
    Image.fromarray(a).save(LAND / f'{n}.png')
