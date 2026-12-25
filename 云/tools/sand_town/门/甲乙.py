"""第 2 轮给主对话挑的对照图。python3 -B 甲乙.py 图 块/屋    森林、甲、乙各六刻，上下排
python3 -B 甲乙.py 动 块/屋 甲|乙    进去再出来的动图"""
import sys, subprocess, tempfile, math
from pathlib import Path
A = sys.argv[1:]; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); ART = HERE.parents[2] / "art"; OUT = ART / "sand_town/门/每一扇门/第2轮"; OUT.mkdir(exist_ok=True)
sys.argv = ["x", "--" + (A[2] if len(A) > 2 else "甲")]; import 六刻 as S
import numpy as np
from PIL import Image
T = [-9., .36, .46, .58, 1.6, -.3]
def forest(k):
    """森林树屋：前墙没了几成。底图是现成的参照图，前墙照 story_world.gd 整张一起淡"""
    r = np.array(Image.open(ART / "sand_town/定调一屏/进屋/森林树屋_参照.png").convert("RGB").resize((480, 270), 0)).astype(float); o = r.copy(); x, y = 126, -7; f, b = [np.array(Image.open(ART / f"forest_story/treehouse_{n}.png").convert("RGBA")).astype(float)[7:] for n in ("front", "back")]
    H, W = f.shape[:2]; q = r[:H, x:x + W]; m = b[..., 3] > 127; gain = np.median(q[m], 0) / np.maximum(np.median(b[m][:, :3], 0), 1); a = f[..., 3:] / 255 * (1 - k); o[:H, x:x + W] = q * (1 - a) + f[..., :3] * gain * a
    box = np.s_[178:232, 258:294]; me = (r[..., 0] - r[..., 1] > 34) | (r.min(-1) > 95); keep = np.zeros(me.shape, bool); keep[box] = me[box]; o[keep] = r[keep]; return Image.fromarray(o.clip(0, 255).astype(np.uint8))
def six(h, mode):
    S.MODE = mode; go = S.Go(h); return [S.moment(h, S.at(go, t)) for t in T]
if A[0] == "图":
    h = S.house(A[1]); rows = []; share = []
    for m in "甲乙":
        r = []
        for (im, cam), t in zip(six(h, m), T): x = max(0, min(260, int(round(h["x"])) - cam[0] - 110)); r.append(im.crop((x, 66, x + 220, 216)))
        rows.append(r)
    sine = lambda t: .5 - .5 * math.cos(math.pi * min(1, max(0, t))); rows.insert(0, [forest(sine(k)).crop((160, 90, 380, 240)) for k in (0, .25, .43, .64, 1, .46)])
    W = Image.new("RGB", (6 * 223, 3 * 154)); [W.paste(im, (i * 223, j * 154)) for j, r in enumerate(rows) for i, im in enumerate(r)]; W.resize((W.width * 2, W.height * 2), 0).save(OUT / f"{h['name']}_上森林_中甲_下乙.png")
else:
    h = S.house(A[1]); go = S.Go(h, wait=1.5, out=1.2, still=.3); d = Path(tempfile.mkdtemp(dir=sys.argv[3] if len(sys.argv) > 3 else None)); ts = [-9.] * 8 + [i / 30 for i in range(1, 46)] + [-i / 30 for i in range(1, 36)]; n = 0
    for t in ts: S.moment(h, S.at(go, t))[0].save(d / f"{n:03d}.png", compress_level=1); n += 1
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(d / "%03d.png"), "-vf", "scale=iw*3:ih*3:flags=neighbor", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(OUT / f"{h['name']}_{A[2]}.mp4")], check=True); [f.unlink() for f in d.iterdir()]; d.rmdir()
