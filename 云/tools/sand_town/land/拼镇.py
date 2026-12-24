"""整个镇子拼起来看：背景、所有层、房子、小物件，放几只章鱼量大小。→ 陶瓦镇/_preview/ 整个镇子.png、定调图_*_4倍.png、屏_*.png"""
import 拼 as PI; from 镇 import *; from 看 import put
W, H, X0, Y0 = 6200, 1050, 2060, 270; BL = json.loads('{}')      # 整张图左上角 = 世界 (-100, 190)
def q(im, path, x, y): f = Image.open(path).convert('RGBA'); put(im, f, round(x + X0), round(y + Y0))
def town(octo=(), prop=True):
    im = Image.new('RGBA', (W, H)); order = ['sand_zhenxi', 'sand_yaopo', 'sand_tukeng', 'sand_tu_xi', 'sand_tu_zhong', 'sand_tu_dong', 'sand_lan_xi', 'sand_lan_dong']
    for n in ('cliff', 'upper', 'lower', 'main'):
        for k in order: (TOWN / k / f'{n}.png').exists() and q(im, TOWN / k / f'{n}.png', *RECT[k][:2])
        q(im, LAND / f'{n}.png', 0, 0)
    [PI.house(h_ := im.crop((X0, Y0, X0 + GW, Y0 + GH)), h) or im.paste(h_, (X0, Y0)) for h in PI.WALK['houses']]; t = im.crop((X0, Y0, X0 + GW, Y0 + GH)); PI.props(t); im.paste(t, (X0, Y0))
    for k, n, x, y in (('sand_zhenxi', 'che', 1050, 233), ('sand_yaopo', 'pu', -28, 564), ('sand_yaopo', 'peng', 198, 186), ('sand_yaopo', 'yao', 370, 350)): [q(im, OUT / n / f'{a}.png', x + RECT[k][0], y + RECT[k][1]) for a in ('屋身', '室内', '前墙')]
    for p in T2['props'] if prop else ():
        n, x, y = p['id'], p['x'] - p['w'] / 2 - OX, round(p['foot']) - p['h'] - OY; f = next(TOWN.glob(f'*/props/{n}.png'), None)
        if f: q(im, f.with_name(f'{n}_影.png'), x, y); q(im, f, x, y)
        elif p['at'] not in ('yao', 'pu', 'che') and (OUT / '小物件' / f'{n}.png').exists(): q(im, OUT / '小物件' / f'{n}.png', x, y)
    for x, y, fr, fl in octo: PI.person(im, 'octo', x + X0, y + Y0, fr, fl)
    return im
def back(cx, cy, w=480, h=270):                         # 天和远处：和游戏里一样，天不动、远处跟着走 0.12
    im = Image.new('RGBA', (w, h)); s = PI.lay('sky'); p = PI.lay('plain'); [im.paste(s if k % 2 == 0 else s.transpose(Image.FLIP_LEFT_RIGHT), (480 * k, 0)) for k in range(w // 480 + 1)]; [put(im, p, k * p.width - round((cx * .12) % p.width), -cy) for k in range(w // p.width + 3)]; return im
def screen(im, cx, cy, front=None):
    s = back(cx, cy); s.alpha_composite(im.crop((cx + X0, cy + Y0, cx + X0 + 480, cy + Y0 + 270)))
    if front and cy < 215: k = 'sand_zhenxi' if front == '西' else 'sand_tukeng'; put(s, Image.open(TOWN / k / 'front.png').convert('RGBA'), -round((cx - RECT[k][0]) * 1.25), RECT[k][1] - cy)
    return s
OCT = [(-330, None, 0, False), (-1140, 382, 0, True), (2300, None, 0, True), (2700, None, 0, True), (3355, None, 0, False), (3870, 328, 0, True), (2620, 630, 1, True)]
VIEWS = dict(河沟=(-500, 330, '西'), 窑坡=(1700, 120, None), 土坑=(3210, 480, None), 镇西=(-1910, 192, '西'), 装车台=(-1330, 192, '西'), 车马店=(-900, 192, '西'), 街尾=(1420, 160, None), 碎瓦坡=(2560, 130, None), 老窑=(1800, 420, None), 旧土洞=(2700, 420, None), 坑上=(3090, 250, None), 瓜地=(3660, 192, '坑'), 晒场=(1000, -90, None), 吊水=(-300, 60, None))
if __name__ == '__main__':
    o = [(x, float(ground(np.array([float(x)]))[0]) if y is None else y, a, b) for x, y, a, b in OCT]; im = town(o); im.save(TP / '_层' / '整条.png')
    b = Image.new('RGBA', (W, H), (*from_lch(.40, .036, 20)[:3], 255)); sky = back(0, 0, W, 680); hz = Image.new('RGBA', (W, 270), sky.getpixel((3, 0))); b.paste(hz, (0, 0)); b.paste(sky, (0, 270)); b.alpha_composite(im); b.save(TP / '整个镇子.png')
    for n, (cx, cy, f) in VIEWS.items(): s = screen(im, cx, cy, f); s.resize((1920, 1080), 0).save(TP / (f'定调图_{n}_4倍.png' if n in ('河沟', '窑坡', '土坑') else f'屏_{n}.png'))
