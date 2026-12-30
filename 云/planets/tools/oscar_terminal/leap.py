"""翻出行李山逐帧图。先无窗口跑一遍，把每一帧触手的格子和大衣用的哪一格存下来：
    planets/tools/gt_headless.sh 25 /tmp/leap.log res://planets/scenes/oscar_terminal.tscn -- --warp --leap_dump --to=/某个文件夹 [--robe]
再在 tools 下：python -B -m oscar_terminal.leap 文件夹 出图.png [B]
触手是游戏里真的那几格；大衣下摆照 scripts/hero_coat.gdshader 错开；主角身上的光没有算，背景是离线图。"""
import json, sys
from pathlib import Path
from PIL import ImageDraw, ImageFont
from .halls import *
CX, CY = 92, 100
def coat(row, hood):
    im = Image.open(HE.ROOT / row["tex"].replace("res://", "").replace("_C.png", f"_{hood}.png")).convert("RGBA"); a = np.array(im); x, y, w, h = map(int, row["r"]); out = np.zeros((h, w, 4), np.uint8); X = np.arange(w)
    if y + h > a.shape[0]: h = a.shape[0] - y
    for j in range(h):
        t = np.clip((y + j - row["belt"]) / (row["hem"] - row["belt"]), 0, 1); s = np.clip((X - 39) / 12, -1, 1); k = np.abs(s) * np.where(s < 0, *row["push"])
        dx = np.floor(row["sway"] * t * t + .5) + np.sign(s) * np.floor(k * 2.4 * t * t + .5); out[j] = a[y + j, np.clip(x + X - dx.astype(int), 0, a.shape[1] - 1)]
    return Image.fromarray(out)
def frame(d, i, row, hood, cam=None):
    cam = int(row["cam"]) if cam is None else cam; im = view(2, cam, None, front=False).convert("RGBA"); px, py = map(int, row["at"])
    who = Image.open(d / f"{i:03d}.png").convert("RGBA"); q = coat(row, hood); b = Image.new("RGBA", who.size); b.paste(q, tuple(map(int, row["spr"]))); who.alpha_composite(b); HE.paste(im, who, px - cam - CX, py - CY)
    if row["z"] < 0: HE.paste(im, Image.open(HE.ROOT / "planets/art/oscar/terminal/2/heap.png").convert("RGBA"), -cam, 0)
    return im, px - cam, py
def main(d, out, hood="C", step=.05, z=4, W_=104, H_=112, cols=7, upto=1.37):
    d = Path(d); rows = json.loads((d / "rows.json").read_text()); font = ImageFont.load_default(22); got = []; t = rows[0]["t"]
    for i, r in enumerate(rows):
        if r["t"] + 1e-4 >= t and t <= upto: got.append(i); t += step
    im = Image.new("RGB", (cols * (W_ * z + 6) - 6, -(-len(got) // cols) * (H_ * z + 6) - 6)); g = ImageDraw.Draw(im)
    for n, i in enumerate(got):
        f, x, y = frame(d, i, rows[i], hood); big = Image.new("RGB", (W_, H_), (5, 8, 7)); y0 = min(max(0, y - 74), 270 - H_); big.paste(f.convert("RGB").crop((x - W_ // 2, y0, x + W_ // 2, y0 + H_)))
        at = (n % cols * (W_ * z + 6), n // cols * (H_ * z + 6)); im.paste(big.resize((W_ * z, H_ * z), 0), at); g.text((at[0] + 8, at[1] + 4), f"{rows[i]['t'] - rows[0]['t']:.2f}", (255, 240, 190), font, stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(out); print(len(got), im.size)
if __name__ == "__main__": main(*sys.argv[1:4])
