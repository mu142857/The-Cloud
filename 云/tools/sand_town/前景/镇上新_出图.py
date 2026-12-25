"""八处的成品图：python3 -W ignore -B 镇上新_出图.py 中午|傍晚 起 止（每处两行：左改前右改后），再 去色 / 收。存 前景/镇上新/看/"""
import sys; from pathlib import Path; 令 = sys.argv[1:]; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.argv = ['x']; import 看镇上 as K; from PIL import Image, ImageDraw
处 = [(17, '17 窑坡顶：风箱'), (21, '21 土坑边：放风筝的线轮'), (24, '24 看瓜棚：一车泥块'), (30, '30 进集市前：摔碎的瓜'), (32, '32 车棚东头：驼鞍'), (43, '43 伞摊西边：大秤'), (46, '46 面饼摊东边：织毯架'), (51, '51 场边：石碾'), (37, '37 集市中段：补缝的小船')]
看 = K.夹 / '看'
if 令[0] == '去色':
    for 段 in ('中午', '傍晚'):
        im = Image.open(看 / f'八处_{段}_左改前右改后.png').convert('L'); W, h = im.size; o = Image.new('L', (4 * 246, 3 * 73), 20)
        for k in range(len(处)):
            for j in (0, 1): o.paste(im.crop((j * 966, k * 566 + 24, j * 966 + 960, k * 566 + 564)).resize((120, 68), Image.BOX), (k % 4 * 246 + j * 122, k // 4 * 73))
        o.resize((4 * 246 * 2, 3 * 146), 0).save(看 / f'八处_{段}_去色缩小.png')
else:
    段, a, b = 令[0], int(令[1]), int(令[2]); f = 看 / f'八处_{段}_左改前右改后.png'; o = Image.open(f) if a else Image.new('RGB', (1926, len(处) * 566), (30, 26, 22)); d = ImageDraw.Draw(o)
    for k in range(a, b):
        i, n = 处[k]; d.rectangle((0, k * 566, 1926, k * 566 + 23), fill=(30, 26, 22)); d.text((6, k * 566 + 3), n, font=K.字(16), fill='white')
        for j in (0, 1): o.paste(K.屏(i, 'noon' if 段 == '中午' else 'evening', bool(j))['全'].resize((960, 540), 0), (j * 966, k * 566 + 24))
    o.save(f)
