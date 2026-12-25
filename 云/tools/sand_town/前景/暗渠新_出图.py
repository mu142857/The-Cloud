"""暗渠八处的成品图：python3 -W ignore -B 暗渠新_出图.py 中午|傍晚 起 止（左改前右改后），再 去色。存 前景/暗渠新/看/"""
import sys; from pathlib import Path; 令 = sys.argv[1:]; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.argv = ['x']; import 看暗渠 as A; from PIL import Image, ImageDraw
处 = [('上06', '上06 大罐铺东边：灰浆桶'), ('上10', '上10 矮屋外：蒲苇'), ('上12', '上12 断墙边：沙筛'), ('上17', '上17 石拱前：大螺壳'), ('下04', '下04 大陶管底下：管垛'), ('下10', '下10 小瀑布上头：水位桩'), ('下17', '下17 塌坡东边：竹筏'), ('中0', '中0 井底的台子：菌木'), ('下07', '下07 陶管（只补花样）')]
看 = A.夹 / '看'
if 令[0] == '去色':
    for 段 in ('中午', '傍晚'):
        im = Image.open(看 / f'八处_{段}_左改前右改后.png').convert('L'); o = Image.new('L', (4 * 246, 3 * 73), 20)
        for k in range(len(处)):
            for j in (0, 1): o.paste(im.crop((j * 966, k * 566 + 24, j * 966 + 960, k * 566 + 564)).resize((120, 68), Image.BOX), (k % 4 * 246 + j * 122, k // 4 * 73))
        o.resize((4 * 246 * 2, 3 * 146), 0).save(看 / f'八处_{段}_去色缩小.png')
else:
    段, a, b = 令[0], int(令[1]), int(令[2]); f = 看 / f'八处_{段}_左改前右改后.png'; o = Image.open(f) if a else Image.new('RGB', (1926, len(处) * 566), (30, 26, 22)); d = ImageDraw.Draw(o)
    for k in range(a, b):
        i, n = 处[k]; d.rectangle((0, k * 566, 1926, k * 566 + 23), fill=(30, 26, 22)); d.text((6, k * 566 + 3), n, font=A.K.字(16), fill='white')
        for j in (0, 1): o.paste(A.屏(i, 'noon' if 段 == '中午' else 'evening', bool(j))['全'].resize((960, 540), 0), (j * 966, k * 566 + 24))
    o.save(f)
