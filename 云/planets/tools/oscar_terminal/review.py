"""自查用的对照图。python -B -m oscar_terminal.review 第几遍"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from .kit import ROOT, RAMP
from .make import OUT, NAME
from . import shot1, shot2, shot3
D = ROOT / "docs/奥斯卡折跃站/打磨"; FT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14)
def gray(im): return im.convert("L").convert("RGB")
def others():
    """另外三站各取一屏"""
    a = Image.open(ROOT / "docs/奥斯卡商业城/打磨/铺城_第一段/六屏一起看.png").convert("RGB").crop((0, 548, 960, 1088)).resize((480, 270), 0); b = Image.open(ROOT / "planets/docs/奥斯卡两站_重画对照.png").convert("RGB").crop((0, 26, 960, 566)).resize((480, 270), 0); c = Image.open(ROOT / "docs/奥斯卡探监区/红砖_整站.png").convert("RGB").crop((480, 0, 960, 270)); return [("商业城", a), ("法务部", b), ("探监区", c)]
def side(path, extra=()):
    """四站并排：原色、缩小一半、缩到六分之一、去色"""
    L = others() + [("折跃站", Image.open(OUT / f"{NAME['1']}.png")), *extra]; w = 480; im = Image.new("RGB", (len(L) * (w + 6), 24 + 270 + 6 + 135 + 6 + 45), (16, 16, 18)); d = ImageDraw.Draw(im); d.fontmode = "1"
    for i, (n, q) in enumerate(L): x = i * (w + 6); d.text((x + 4, 4), n, font=FT, fill=(230, 226, 210)); im.paste(q, (x, 24)); im.paste(q.resize((238, 135), 1), (x, 300)); im.paste(gray(q).resize((238, 135), 1), (x + 242, 300)); im.paste(q.resize((80, 45), 1), (x, 441)); im.paste(gray(q).resize((80, 45), 1), (x + 86, 441))
    im.save(path)
def main(k):
    im = Image.new("RGB", (1446, 24 + 276 * 3), (16, 16, 18)); d = ImageDraw.Draw(im); d.fontmode = "1"
    for i, (n, m) in enumerate((("1", shot1), ("2", shot2), ("3", shot3))): q = Image.open(OUT / f"{NAME[n]}.png"); im.paste(q, (i * 483, 24)); im.paste(gray(q), (i * 483, 300)); im.paste(m.draw(RAMP, people=False).convert("RGB"), (i * 483, 576))
    d.text((4, 4), f"第{k}遍：上 原图，中 去色，下 盖住人只看建筑", font=FT, fill=(230, 226, 210)); im.save(D / f"第{k}遍_三看.png"); side(D / f"第{k}遍_四站并排.png")
def finals():
    """交付用的几张：两个颜色并排、旅客十位、四站并排、三屏一起看"""
    from . import folk; from .kit import light, Light
    A, B = (Image.open(OUT / f"{NAME['1']}{t}.png") for t in ("", "_乙")); im = Image.new("RGB", (1926, 24 + 540 + 6 + 270), (16, 16, 18)); d = ImageDraw.Draw(im); d.fontmode = "1"
    for i, (n, q) in enumerate((("甲 · 奶白瓷砖，深绿石头（选这个）", A), ("乙 · 整面瓶绿釉砖，奶白石头", B))): x = i * 966; d.text((x + 4, 4), n, font=FT, fill=(230, 226, 210)); im.paste(q.resize((960, 540), 0), (x, 24)); im.paste(q, (x, 570)); im.paste(gray(q), (x + 480, 570))
    im.save(OUT / "一_两个颜色并排.png"); side(OUT / "四站并排.png", [("折跃站 乙", B)])
    W = 116; im = Image.new("RGB", (W * 5, 2 * 134), (34, 40, 36)); 
    for i, n in enumerate(folk.WHO): c, _ = folk.person(n); light(c, [Light(150, 0, 1.1, 90, 40, "a"), Light(-40, 30, .8, 90, 40, "q")], .45, 1.3, .4); q = c.image(); im.paste(q, ((i % 5) * W - 2, (i // 5) * 134 + 2), q)
    im.save(OUT / "旅客十位.png"); big = im.resize((W * 20, 268 * 4), 0); d = ImageDraw.Draw(big); d.fontmode = "1"; f = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 21); [d.text(((i % 5) * W * 4 + W * 2, (i // 5) * 536 + 490), folk.NAME[n], font=f, fill=(226, 222, 204), anchor="mm") for i, n in enumerate(folk.WHO)]; big.save(OUT / "旅客十位_4倍.png")
    im = Image.new("RGB", (480, 270 * 3 + 12), (16, 16, 18)); [im.paste(Image.open(OUT / f"{NAME[k]}.png"), (0, i * 276)) for i, k in enumerate("123")]; im.save(OUT / "三屏一起看.png")
if __name__ == "__main__": finals() if sys.argv[1] == "交" else main(sys.argv[1])
