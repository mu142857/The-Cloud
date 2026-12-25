"""出 打散.py 的看图：每屏一张的长图（中午、傍晚），八处改前改后。python3 -B 看打散_出.py 中午|傍晚|对比"""
import sys, json; 命 = sys.argv[1:]; sys.argv = ['x']; import 看打散 as V; from PIL import Image, ImageDraw, ImageFont
出 = V.D.SRC / '重复的/看'; 出.mkdir(parents=True, exist_ok=True)
站 = [tuple(p) for p in json.loads((出.parent / '站.json').read_text())]; F = lambda n: ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', n)
八 = [('〇 黑道脚边的亮线：27 小段一样长 → 有长有短、有断有续', (5700, -1521), (150, 160, 470, 240)), ('一 井里土层的卵石：一排排浮着 → 几堆半埋的，中间空开', (6620, -945), (200, 60, 480, 170)), ('二、三 小台的亮线；断成点的根须', (6690, -785), (50, 30, 290, 150)), ('四 台沿的白竖条 → 石头面、裂口、两处水印', (7400, -895), (70, 160, 340, 250)), ('四、五 台沿；同一丛干草 → 每丛一个样', (7720, -1025), (60, 170, 330, 260)),
      ('六 岸上的蕨 → 每丛一种长法', (7140, -1198), (100, 150, 370, 215)), ('七 近岸的水草：每片都勾着亮边 → 只有几个尖受光', (7140, -1198), (0, 190, 300, 260)), ('八 石板台上的圆菜球 → 大叶菜、芋、藤、苗', (6700, -2515), (50, 140, 350, 225)), ('八 第三层石板台', (6760, -2205), (50, 140, 350, 225))]
if '对比' in 命:
    import numpy as np; k = 3; 高 = sum((r[3] - r[1]) * k * 2 + 44 for _, _, r in 八); o = Image.new('RGB', (1940, 高), (24, 20, 16)); d = ImageDraw.Draw(o); y = 0
    for 名, p, r in 八:
        d.text((8, y + 6), 名 + '　　左改前，右改后；上中午，下傍晚' + ('（这一条提亮了看）' if 名[0] == '〇' else ''), font=F(18), fill=(236, 220, 190)); y += 34; w, h = (r[2] - r[0]) * k, (r[3] - r[1]) * k
        for i, 晚 in enumerate((False, True)):
            for j, 新 in enumerate((False, True)):
                im = V.拍(*p, 晚=晚, 新=新, 净=True).crop(r).resize((w, h), 0)
                if 名[0] == '〇': im = Image.fromarray(np.clip(np.array(im) * 2.2 + 8, 0, 255).astype('uint8'))
                o.paste(im, (j * 970, y + i * (h + 2)))
        y += h * 2 + 10
    o.save(出 / '八处_改前改后.png'); print(o.size)
for t in ('中午', '傍晚'):
    if t not in 命: continue
    n = len(站); o = Image.new('RGB', (4 * 484, (n + 3) // 4 * 274)); d = ImageDraw.Draw(o)
    for i, p in enumerate(站): x, y = i % 4 * 484, i // 4 * 274; o.paste(V.拍(*p, 晚=t == '傍晚'), (x, y)); d.text((x + 4, y + 2), f'{i}  {p[0]},{p[1]}', font=F(11), fill='white', stroke_width=1, stroke_fill='black')
    o.save(出 / f'走一遍_{t}.png'); print(t, o.size)
    if t == '中午': g = o.convert('L').resize((o.width // 4, o.height // 4), Image.BOX); g.save(出 / '走一遍_去色缩小.png')
