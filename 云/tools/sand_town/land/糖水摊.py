"""活板一底下的糖水摊：原来 65 宽，正好堵在梯子脚下，梯子像从桌子和布棚里穿过去。改成立在梯子左边的窄架子，两层，缸一上一下；梯子两边空出来。
图的大小、左上角和原来一样（开张 65×47，收摊 63×47），数据不用动。画布和料用 集市小件/摊.py 的。
python3 -B 糖水摊.py      出 云/art/sand_town/地上地下二/摊子/"""
import sys; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parents[1]; sys.argv = ['x']; sys.path[:0] = [str(H / '集市小件')]
import 摊 as T; from 摊 import *; from PIL import Image
H = Path(__file__).resolve().parents[1]; 出 = H.parents[1] / 'art/sand_town/地上地下二/摊子'; 原 = H.parents[1] / 'art/sand_town/逆光/集市小件'; 框 = (8566, 888, 8660, 956); 日 = (8650, 880)
def 缸(h, x, 底, r, k, v, 满):
    y = 底 - r * .92; q = 圆(h, x, y, r, r * .98) & (h.Y <= 底); 口 = h.box(x - r * .5, y - r - 2, x + r * .5, y - r + 1); h.put(q | 口, '布白', .62, True, True); w = q & (h.Y > y + r - 2 * r * 满) & 圆(h, x, y, r - 1.2); h.put(w, k, v + .10 * (h.Y - y) / r, True, True)
    h.dv(w & (h.X < x - r * .3), .10); h.dv(q & ~圆(h, x, y, r - 1.2) & (h.X > x), -.16); z = h.box(x - r * .6, y - r - 3, x + r * .6, y - r - 2); h.put(z, '木', .34, True, True)
def 架(h, d=0):
    竿(h, 8582, 910, 952, 2, 1); 竿(h, 8603, 907, 952, 2, 0); 横竿(h, 8579 + d, 910, 8606, 907, 2)
    for y, a, b in ((936, 8580, 8606), (949, 8582, 8604)): q = h.box(a, y, b, y + 1); h.put(q, '木', .34, True, True); h.dv(q & (h.Y == y), .18)
def 开张(h):
    架(h); 缸(h, 8592, 935, 7, '布黄', .68, .72); 缸(h, 8589, 948, 4.4, '布红', .50, .66)
    for x in (8597, 8600): q = h.poly([(x - 2, 944), (x + 2, 944), (x + 1, 948), (x - 1, 948)]); h.put(q, '米', .46, True, True); h.dv(q & (h.Y == 944), .14)
    大布(h, [(8579, 910), (8606, 907)], [(8579, 916), (8585, 919), (8592, 916), (8600, 919), (8606, 915)], '黄', .50, 4, .05, 2, .14)
    h.杆([(8605, 918), (8605, 924)], '席', .40, 1); q = 圆(h, 8605, 926, 2); h.put(q, '木', .40, True, True)      # 挂在竿头的瓢
def 收摊(h):
    架(h, 1); 卷篷(h, 8581, 912, 8606, 909, '黄', .44, 2, 2.8); 盖布(h, [(8584, 936), (8585, 927), (8588, 921), (8595, 919), (8599, 923), (8601, 930), (8602, 936)], '米', .44, 3)
    for y, a, b in ((947, 8586, 8595), (944, 8587, 8594), (941, 8588, 8593)): q = h.box(a, y, b, y + 1); h.put(q, '米', .38 + (949 - y) * .01, True, True); h.dv(q & (h.Y == y), .12)      # 洗好的碗摞着
for 名, g, 左 in (('摊_挂铺糖水', 开张, 1379 + 7200), ('摊_挂铺糖水_收', 收摊, 1380 + 7200)):
    太阳(*日); h = 张(*框, 903, .40, foot=框[3]); g(h); a, x, y = 裁(图(h, .04, .5), h.x0, h.y0); 旧 = Image.open(原 / f'{名}.png'); a = a if isinstance(a, Image.Image) else Image.fromarray(a); o = Image.new('RGBA', 旧.size); at = (x - 左, y - 906); o.paste(a.convert('RGBA'), at)
    assert at[0] >= 0 and at[1] >= 0 and at[0] + a.width <= o.width and at[1] + a.height <= o.height, (名, at, a.size, o.size); 出.mkdir(parents=True, exist_ok=True); o.save(出 / f'{名}.png'); print(名, o.size, '占', at, a.size)
