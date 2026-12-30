"""python -m oscar_look.export（在 planets/tools 里跑）→ docs/奥斯卡商业城/定调/ 三屏、_放大、对照、色板。只读 Codex 的站台和旧版截图"""
from PIL import Image, ImageDraw, ImageFont
from . import scenes, kit
import numpy as np
R = scenes.ROOT; D = R / "docs/奥斯卡商业城"; O = D / "定调"; F = lambda n: ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", n)
def main():
    O.mkdir(exist_ok=True); new = {k: f().convert("RGB") for k, f in scenes.ALL.items()}
    for k, im in new.items(): im.save(O / f"{k}.png"); l = np.array(im).astype(float) @ [.299, .587, .114]; print(k, im.size, "亮度中位", round(np.median(l)), "最亮2%", round(np.percentile(l, 98)))
    (O / "_放大").mkdir(exist_ok=True); [im.resize((1920, 1080), 0).save(O / "_放大" / f"{k}_4倍.png") for k, im in new.items()]
    op = lambda p: Image.open(p).convert("RGB"); cell = [("作者原来的城市：兜帽大街（art/city）", op(D / "打磨/_机位/兜帽大街.png")), ("Codex 的站台", op(R / "planets/art/oscar/central.png"))]
    for k, v in new.items(): cell += [("上一版暗红·" + k[2:], op(O / "_旧版_暗红" / f"{k}.png")), ("这一版粉红带金·" + k[2:], v)]
    s = Image.new("RGB", (1944, 4 * 572 + 6), "#26262a"); t = ImageDraw.Draw(s)
    for i, (n, im) in enumerate(cell): x, y = 8 + i % 2 * 968, 4 + i // 2 * 572; t.text((x, y), n, fill="#d9c8b4", font=F(18)); s.paste(im.resize((960, 540), 0), (x, y + 26))
    s.save(O / "对照.png")
    rows = [("night", "天：天顶到楼顶"), ("hull", "远楼"), ("stone", "淡蓝磨光石"), ("gold", "金楼、柱头"), ("copper", "铜框、扶手、灯杆"), ("amber", "灯和窗里的光"), ("glass", "玻璃和水"), ("wine", "丝绒、旗、遮阳篷"), ("wood", "木头"), ("leaf", "盆栽"), ("hedge", "前景树篱"), ("cloth", "西装、报纸"), ("skin", "皮肤、羽毛")]
    s = Image.new("RGB", (1180, 20 + len(rows) * 66), "#0d0a10"); t = ImageDraw.Draw(s)
    for j, (n, z) in enumerate(rows):
        t.text((12, 30 + j * 66), z, fill="#d9c8b4", font=F(18)); c = kit.SRC[n].split()
        for i, h in enumerate(c): x = 190 + i * 98; t.rectangle((x, 12 + j * 66, x + 92, 50 + j * 66), fill="#" + h); t.text((x, 53 + j * 66), "#" + h, fill="#8d8078", font=F(12))
    s.save(O / "色板.png")
main()
