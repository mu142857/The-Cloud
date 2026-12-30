"""砂岩星腿短的居民：把走路那几格的脚换成会弯膝盖、脚跟先落脚尖后走的腿。身子还是原图（脸、衣服、手里的东西一格不改），整个抬高两格，好让腿露出来。
步子按 folk3d/bones.py 算，踩着的脚每格往后退的正好是往前走的，不打滑。脚的颜色从原图脚底那两行取，两张一套的（_素）各取各的。
  python3.11 -B planets/tools/walk_legs.py [谁 …]        只能对着没换过的图跑：换过的 json 里有 legs，会跳过。要重来先 git checkout 那个人的 png 和 json"""
import json, math, sys, numpy as np
from pathlib import Path
from collections import Counter
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "planets/tools"))
from folk3d.bones import Gait
# cut 脚底往上几行以下算脚；x 两条腿的胯在哪（离正中）；r 腿多粗；f 脚多长；lift 抬多高；up 身子抬几格；first 哪一格是近的那只脚正好伸到最前；bend 膝盖弯多少（腿比站直长几成）
WHO = {
    "sand_crowd_01": dict(cut=4, x=(-3.1, 2.1), r=2.5, f=5),
    "sand_crowd_02": dict(cut=2, x=(-2.1, 3.1), r=1.8, f=3.6, lift=1.6),
    "sand_crowd_07": dict(cut=3, x=(-4.6, 0.6), r=1.7, f=3.6),
    "sand_crowd_08": dict(cut=3, x=(-3.1, 2.1), r=2.1, f=4.6, also=("walk_bare",)),
    "sand_crowd_11": dict(cut=4, x=(-3.1, 2.1), r=1.4, f=5.4),
    "sand_crowd_13": dict(cut=4, x=(-2.6, 2.6), r=2.2, f=4),
    "sand_crowd_15": dict(cut=4, x=(-3.6, 1.6), r=3.2, f=6),
    "sand_crowd_16": dict(cut=2, x=(-4.1, 1.1), r=1.9, f=4, lift=1.8),
    "sand_crowd_18": dict(cut=4, x=(-3.1, 2.1), r=2.2, f=4),
    "sand_gaigai": dict(cut=3, x=(-3.1, 2.1), r=1.7, f=3.6),
}
lum = lambda c: c[0] * .3 + c[1] * .59 + c[2] * .11
def feet_colors(a, b, frames):
    """原图脚底两行用过的颜色，和从暗到亮挑出来的四档"""
    W, H = b["frame"]; ay = b["anchor"][1]; n = Counter()
    for k in frames:
        c = cell(a, b, k)[ay - 1:ay + 2]; n.update(map(tuple, c[c[..., 3] > 60][:, :3].tolist()))
    top = sorted([c for c, _ in n.most_common(9)], key=lum); return set(n), [top[round(i * (len(top) - 1) / 3)] for i in range(4)]
def cell(a, b, k): W, H = b["frame"]; q = b["cols"]; return a[k // q * H:k // q * H + H, k % q * W:k % q * W + W]
def leg(o, ax, ay, h, k, an, tilt, r, f, R, far):
    """一条腿：大腿小腿一个膝盖，朝上朝左那边亮，背面暗，远的那条整条暗一档"""
    H, W = o.shape[:2]; Y, X = np.mgrid[0:H, 0:W]; P = lambda p: (ax + p[0], ay + .5 - p[1]); m = np.zeros((H, W), bool)
    for p, q, r0, r1 in ((h, k, r * 1.1, r), (k, an, r, r * .8)):
        for i in range(15): u = i / 14; x, y = P((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)); m |= (X - x) ** 2 + (Y - y) ** 2 <= max(.6, r0 + (r1 - r0) * u) ** 2
    t = math.radians(tilt); Z = 3; im = Image.new("L", (W * Z, H * Z)); s = [(-r - .3, -1.7), (-r - .1, 1.0), (r * .8, 1.2), (f - 1.6, .5), (f - .4, -.5), (f - .4, -1.7)]      # 鞋的轮廓，三倍画了再取中间那格
    ImageDraw.Draw(im).polygon([((x + .5) * Z, (y + .5) * Z) for x, y in (P((an[0] + a * math.cos(t) - c * math.sin(t), an[1] + a * math.sin(t) + c * math.cos(t))) for a, c in s)], fill=255); g = np.array(im)[1::Z, 1::Z] > 0
    m[int(ay) + 1:] = False; g[int(ay) + 1:] = False
    put = lambda b, i: o.__setitem__((b, slice(None)), (*R[max(0, min(3, i))], 255)); d = 1 if far else 0
    put(m, 2 - d); put(m & ~np.roll(m, -1, 1) & np.roll(m, 1, 1), 1 - d); put(m & ~np.roll(m, 1, 1) & np.roll(m, -1, 1), 3 - d) if r > 1.3 else None
    put(g, 2 - d); put(g & ~np.roll(g | m, 1, 0), 3 - d); put(g & ~np.roll(g, -1, 0), 0)
    return m | g
def one(a, b, k, t, S, keep, R):
    W, H = b["frame"]; ax, ay = b["anchor"]; src = cell(a, b, k).copy(); o = np.zeros_like(src); cut, up = S["cut"], S.get("up", 2)
    low = src[ay - cut + 1:]; low[(low[..., 3] > 0) & np.array([[tuple(p[:3]) in keep for p in row] for row in low.tolist()])] = 0
    q, n = nd.label(src[..., 3] > 0, np.ones((3, 3))); big = np.argmax(np.bincount(q.ravel())[1:]) + 1
    for i in range(1, n + 1):                                                                 # 抠掉脚以后剩下的零星几点
        if i != big and (q == i).sum() < 9 and np.nonzero(q == i)[0].min() > ay - 12: src[q == i] = 0
    g = Gait(hip=cut + up + 3.4, stride=S["walk"] / 10 * len(S["frames"]) * .6, lift=S.get("lift", 2.6), bob=0, sway=0, lean=0, twist=0, swing=0, foot=1.6, toe=S["f"] - .6, wide=0)
    for side, h, kn, an, tilt in g.pose(t)["legs"][::-1]:
        x = S["x"][1 if side > 0 else 0]; leg(o, ax, ay, (h[0] + x, h[1]), (kn[0] + x, kn[1]), (an[0] + x, an[1]), tilt, S["r"], S["f"], R, side < 0)
    body = np.zeros_like(src); body[:H - up] = src[up:]; m = body[..., 3] > 0
    sh = (np.roll(m, 1, 0)) & ~m & (o[..., 3] > 0); o[sh] = (*R[0], 255)                         # 身子底下一道影
    o[m] = body[m]; cell(a, b, k)[:] = o
def run(who):
    P = ROOT / f"planets/art/patrol/{who}"; b = json.loads((P / f"{who}.json").read_text())
    if "legs" in b: print(who, "换过了，跳过"); return
    S = dict(WHO[who]); frames = b["anims"]["walk"]["frames"]; first = min(frames); S.update(walk=b["walk"], frames=frames)
    sets = [frames] + [b["anims"][n]["frames"] for n in S.get("also", ())]
    for f in sorted(P.glob("*.png")):
        a = np.array(Image.open(f).convert("RGBA")); keep, R = feet_colors(a, b, frames)
        for fr in sets:
            for k in fr: one(a, b, k, ((k - min(fr)) / len(fr) + .04) % 1, S, keep, R)
        Image.fromarray(a).save(f, optimize=True)
    up = S.get("up", 2)
    for k in {k for fr in sets for k in fr}:
        if b.get("eyes") and b["eyes"][k]: b["eyes"][k][1] -= up
        if b.get("tops"): b["tops"][k] -= up
    b["legs"] = "走路的腿是 planets/tools/walk_legs.py 换的"; (P / f"{who}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1)); print(who, "好了")
if __name__ == "__main__":
    for w in sys.argv[1:] or WHO: run(w)
