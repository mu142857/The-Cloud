"""打磨用：python -m oscar_mall.polish 轮次 [改动最大的几屏]  → docs/奥斯卡商业城/打磨/第NN轮.png
上半：这一轮改的几屏，左改前右改后（2 倍）；中间：其中一屏和兜帽大街并排；下面：全部机位去色缩小。每轮的单屏另存在 _机位/NN/"""
import sys
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from . import build, comp, layout as L
OUT = Path(__file__).resolve().parents[3] / "docs/奥斯卡商业城/打磨"; CITY = OUT / "_机位/兜帽大街.png"
F = lambda n: ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", n)
def main():
    n = int(sys.argv[1]); pick = [x for x in sys.argv[2:] if x in L.SHOTS]; d = OUT / f"_机位/{n:02d}"; d.mkdir(parents=True, exist_ok=True); sc = comp.Scene(build.images())
    for k in L.SHOTS: comp.shot(sc, k, t=1.3).convert("RGB").save(d / f"{k}.png")
    if not n: return
    old = OUT / f"_机位/{n - 1:02d}"; op = lambda q, k: Image.open(q / f"{k}.png") if (q / f"{k}.png").exists() else Image.new("RGB", (480, 270), "#1a1a1a")
    rows = len(pick) + 1; H = 24 + rows * 560 + 4 * 150; o = Image.new("RGB", (1936, H), "#0a0a0b"); t = ImageDraw.Draw(o); y = 4
    for k in pick:
        t.text((8, y), f"{k}：左 改前　右 改后", fill="#bbb", font=F(15)); o.paste(op(old, k).resize((960, 540), 0), (4, y + 20)); o.paste(op(d, k).resize((960, 540), 0), (972, y + 20)); y += 566
    t.text((8, y), f"和兜帽大街并排：{pick[0]}", fill="#bbb", font=F(15)); o.paste(op(d, pick[0]).resize((960, 540), 0), (4, y + 20)); o.paste(Image.open(CITY).convert("RGB").resize((960, 540), 0), (972, y + 20)); y += 568
    for i, k in enumerate(L.SHOTS): o.paste(op(d, k).convert("L").convert("RGB").resize((240, 135), 1), (4 + i % 8 * 242, y + i // 8 * 140))
    o.crop((0, 0, 1936, y + 4 * 140)).save(OUT / f"第{n:02d}轮.png")
main()
