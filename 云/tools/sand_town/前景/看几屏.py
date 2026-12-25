"""放大看几屏：python3 -W ignore -B 看几屏.py 图.png noon|evening|… 新|旧 格号或x,y …"""
import sys; from pathlib import Path; 令 = sys.argv[1:]; sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = ['x']; import 看镇上 as K; from PIL import Image, ImageDraw
ns = [tuple(map(int, x.split(','))) if ',' in x else int(x) for x in 令[3:]]; W = Image.new('RGB', (1926, -(-len(ns) // 2) * 556)); d = ImageDraw.Draw(W)
for k, i in enumerate(ns):
    r = K.屏(i, 令[1], 令[2] == '新'); m, q = K.量(r); W.paste(r['全'].resize((960, 540), 0), (k % 2 * 966, k // 2 * 556 + 16)); d.text((k % 2 * 966, k // 2 * 556 + 3), f"{i} jing{r['镜']} zhan{q['占']:.0%} ping{q['平']:.0%} gao{q['高']} dang{q['挡人']:.0%}", fill='white')
W.save(令[0])
