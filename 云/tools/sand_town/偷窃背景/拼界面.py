"""把整个偷窃界面照 cloud_steam/scripts/steal_game.gd 的 _paint 拼成一张 960×540（不开 Godot）。
  python3 -B 拼界面.py 新|旧 中午|下午|傍晚 说|选|空 出.png [脸的文件夹]     说 = 他在说话；选 = 我们在挑一句；空 = 都没有"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parents[4]; A = R / 'cloud_steam/art/steal'; 新 = R / '云/art/steal/新'; F = ImageFont.truetype(str(R / 'cloud_steam/fonts/PixelFont_ui.ttf'), 28)
def 图(p): return Image.open(p).convert('RGBA')
def 拼(哪, 时, 态, 脸=None, 物=None):
    P = lambda n: 图(A / f'{n}.png'); J = lambda n: 图(Path(脸) / f'portrait_{n}.png') if 脸 else 图(A / 'jar_seller' / f'portrait_{n}.png')
    o = Image.new('RGBA', (960, 540), (11, 11, 14, 255)); d = ImageDraw.Draw(o); d.fontmode = '1'; up = lambda im, x, y: o.alpha_composite(im, (round(x * 2), round(y * 2)))
    def 字(s, x, y, c='#dfe8e2', 中=False, f=F): w = d.textlength(s, font=f); d.text((round(x * 2 - (w / 2 if 中 else 0)), round(y * 2)), s, fill=c, font=f)
    def 盒(x, y, w, h): [d.rectangle([x * 2 + i, y * 2 + i, (x + w) * 2 - 1 - i, (y + h) * 2 - 1 - i], fill=c) for i, c in enumerate(('#442e20', '#ba8a3e', '#0a1415'))]
    旧 = 哪 == '旧'; up(图(A / 'jar_seller/portrait_bg.png') if 旧 else Image.blend(图(新 / 'portrait_bg.png'), 图(新 / 'portrait_bg_傍晚.png'), {'中午': 0, '下午': .35, '傍晚': 1}[时]), 4, 4); 灯 = 图(A / 'jar_seller/portrait_lamp.png') if 旧 or not (新 / 'portrait_lamp.png').exists() else 图(新 / 'portrait_lamp.png')
    for k, (x, y) in enumerate(((22, 4), (118, 7), (330, 5), (448, 2))): up(灯.crop((k % 2 * 28, 0, k % 2 * 28 + 28, 34)), 4 + x, 4 + y)
    格 = lambda n, c, r=0, h=152: J(n).crop((c * 300, r * h, c * 300 + 300, r * h + h)); 裁 = lambda n: J(n).crop((0, 0, 300, 152))
    up(裁('body'), 165, 4); up(裁('basket'), 165, 4); e = J('eyes')
    for (cx, cy), w, b, bw in (((146, 68), 0, 40, 7), ((176, 68), 20, 48, 6)): up(e.crop((w, 0, w + 20, 12)), 165 + (cx - 10) / 2, 4 + (cy - 6) / 2); up(e.crop((b, 0, b + bw, 8)), 165 + (cx - 3) / 2, 4 + (cy - 4) / 2)
    up(格('head', 0, 2), 165, 4); up(格('jaw', 2 if 态 == '说' else 0, 2), 165, 4); up(裁('arm'), 165, 4); up(P('frame_top'), 4, 4)
    if 态 == '说':
        s = '我刚才没睡着吧？'; w = d.textlength(s, font=F) / 2; 盒(314, 14, w + 14, 18)
        for k in range(12): y = 62 + k; x = 646 - k; d.line([x - 1, y, x + 11 - k, y], fill='#ba8a3e'); d.line([x, y, x + 10 - k, y], fill='#0a1415') if k < 11 else None
        字(s, 321, 15)
    if 态 == '选':
        盒(10, 7, 150, 50); d.rectangle([22, 16, 220, 18], fill='#e8b860'); d.rectangle([23, 21, 316, 50], fill='#2f4a40')
        for i, s in enumerate(('你打呼了。', '你睁着眼睡的。', '你睡了三天。')): 字(s, 20 if i == 0 else 17, 10 + 15.5 * i, '#dfe8e2' if i == 0 else '#8fa69a')
    nw = d.textlength('卖罐子的', font=F) / 2; 盒(14, 58, nw + 14, 17); 字('卖罐子的', 21, 59); e = 14 + nw + 14; 盒(e + 1, 58, 163 - e, 17); 字('走神', e + 6, 59); l = e + 11 + d.textlength('走神', font=F) / 2; 盒(l - 1, 62, 162 - l, 9); d.rectangle([l * 2, 126, l * 2 + (160 - l) * 1.3, 139], fill='#5f9a7c'); d.rectangle([l * 2, 126, l * 2 + (160 - l) * 1.3, 128], fill='#8fc4a2')
    up(P('bag_inside') if 旧 or not (新 / 'bag_inside.png').exists() else 图(新 / 'bag_inside.png'), 92, 84); d.rectangle([184, 530, 775, 539], fill='#2e2228'); a, b = P('zip_tooth_a'), P('zip_tooth_b'); i, x = 0, 92
    while x < 385:
        if abs(x - 240) > 12: up(a if i % 2 == 0 else b, x, 265 + i % 2)
        x += 3; i += 1
    for n, (x, y) in zip(物 or ('item_jar', 'item_spring', 'item_shard', 'item_blue_stone', 'item_music_box', 'item_clay_bowl'), ((196, 198), (262, 134), (200, 102), (356, 102), (330, 220), (130, 140))): im = P(n); 影 = Image.new('RGBA', im.size, (13, 5, 15, 115)); 影.putalpha(im.getchannel('A').point(lambda v: v * 115 // 255)); up(影, x - im.width / 4 + 1.5, y - im.height / 4 + 2); up(im, x - im.width / 4, y - im.height / 4)
    g = P('glove').crop((0, 0, 40, 38)); up(P('sleeve').crop((0, 0, 14, 20)), 236.5, 260); up(g, 230, 237.5)
    up(P('panel_side'), 4, 84); up(P('panel_side'), 392, 84); K, KW = P('key'), P('key_wide')
    for y, q in ((94, '←→'), (198, '↑↓')): [(up(K, x, y), 字(c, x + 8, y - .5, '#3a2c34', True)) for x, c in ((11, q[0]), (28, q[1]))]
    up(KW, 20, 153); 字('空格', 46, 152.5, '#3a2c34', True); 字('瞄准', 48, 93); 字('出手', 46, 170, 中=True); 字('选话', 48, 197); up(P('watch'), 416, 89); 字('42', 434, 127, 中=True, f=F.font_variant(size=56)); 字('到手 0 / 6', 434, 184, '#8fa69a', True); s = P('slot'); [up(s, 399 + k % 3 * 24, 204 + k // 3 * 25) for k in range(6)]
    return o.convert('RGB')
if __name__ == '__main__': a = sys.argv[1:]; 拼(*a[:3], *(a[4:5])).save(a[3])
