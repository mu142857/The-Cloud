"""第二版两段往上走的小动图。python -B -m oscar_terminal.roll 甲 乙"""
import sys, numpy as np
from PIL import Image
from . import cab_a, cab_b, hero as HE
def film(w):
    n = 63 if w == "甲" else 52
    f = cab_a.FL + 2 if w == "甲" else cab_b.FC + 1; h = HE.stand(392 if w == "甲" else 262, f, True); o = []
    for i in range(n):
        o.append((cab_a.frame(8 * i, i * .04, hero=h) if w == "甲" else cab_b.frame(-64 + 5 * i, i * .05, hero=h)).convert("RGB"))
        for _ in range(3): h.step(.04 / 3)
    return o
def gif(fr, path, colors=72, ms=40):
    """和上一帧一样的格留透明，文件小一半"""
    v, c = np.unique(np.concatenate([np.array(f)[::1, ::1].reshape(-1, 3) for f in fr[::8]]) // 4 * 4 + 2, axis=0, return_counts=True); sat = v.max(1).astype(int) - v.min(1); c = np.ceil(c ** .5 / 6 * (1 + sat / 40)).astype(int); u = np.repeat(v, c, 0).astype(np.uint8)      # 颜色按种类挑，不按面积挑：小块的紫、橙才留得住
    p = Image.fromarray(u[None]).quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=2, dither=0); a = [np.array(f.quantize(palette=p, dither=0)) for f in fr]; pal = (p.getpalette() + [0] * 768)[:768]; o = []
    for i, x in enumerate(a): y = x.copy(); y[(x == a[i - 1]) & (i > 0)] = colors; q = Image.fromarray(y.repeat(2, 0).repeat(2, 1)); q.putpalette(pal); o.append(q)
    o[0].save(path, save_all=True, append_images=o[1:], duration=ms, loop=0, disposal=1, transparency=colors, optimize=False)
if __name__ == "__main__":
    for w in sys.argv[1:]: fr = film(w); p = cab_a.OUT / f"{w}_往上走_2倍.gif"; gif(fr, p, *((128, 40) if w == "甲" else (112, 50))); print(p.name, len(fr), "帧", round(p.stat().st_size / 1e6, 2), "MB"); np.save(f"/private/tmp/claude-501/s/185641076374/scratchpad/{'a' if w == '甲' else 'b'}.npy", np.array([np.array(f) for f in fr]))
