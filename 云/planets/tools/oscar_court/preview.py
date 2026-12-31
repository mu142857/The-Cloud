"""室内两屏的离线拼图：用 planets/art/oscar/court/ 里导出的分层图按 room.gd 的先后叠，看到的就是游戏里那套图。python3 -B -m oscar_court.preview
地面的倒影是仿的，按键牌、主角的灯没画。另出长廊整长一张、陆龟缩头动图、传送地图的两张小图。"""
import json, numpy as np
from PIL import Image
from .look import hero, Light, wetfloor
from . import rooms as RM, comp as Q, court as T, hall as A
from .make import OUT, save, im_
from oscar_terminal import hero as HE
D = RM.OUT; J = json.loads((D / "court.json").read_text()); pic = lambda n, f=0: (lambda i, c: i.crop((f * c[0], 0, (f + 1) * c[0], c[1])) if c else i)(Image.open(D / f"{n}.png").convert("RGBA"), J[n].get("cell"))
def room(part, hx, judge=0, near=(), fl=None, on=(1, 1, 0, 0), face=True):
    w = J[part]["wide"]; im = Image.new("RGBA", (w, 270), (0, 0, 0, 255)); put = lambda n, f=0: im.alpha_composite(pic(n, f), tuple(J[n]["at"]))
    for d in (("hall_gate", "hall_door") if part == "hall" else ("court_door",)): put(d)
    im.alpha_composite(Image.open(D / f"{part}.png").convert("RGBA"))
    if part == "hall":
        a = np.array(im).astype(int)
        for i in range(4):
            o = J[f"hall_lamp_{i}"]
            if bool(on[i]) != o["on"]: q = np.array(pic(f"hall_lamp_{i}")).astype(int); x, y = o["at"]; a[y:y + q.shape[0], x:x + q.shape[1], :3] += q[..., :3] * (q[..., 3:] > 0) * (-1 if o["on"] else 1)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); put = lambda n, f=0: im.alpha_composite(pic(n, f), tuple(J[n]["at"])); put("hall_files"); L = RM.hall_lamps(on)
    else: put("court_judge", judge); L = RM.court_lamps()
    [put(n) for n in J[part + "_folk"]]
    if part == "court": put("court_rail")
    if hx: hero(im, HE.stand(hx, fl or J[part]["floor"], face), L + [Light(hx, 40, .5, 90, 60, "a")], "甲", .72)
    if part == "court": put("court_dock")
    if part == "hall": im = wetfloor(im, J[part]["floor"])
    else:
        p0, p1, pit = J["court"]["pit"]; a, b = np.array(wetfloor(im, J[part]["floor"])), np.array(wetfloor(im, pit + 2)); a[:, p0 - 2:p1 + 2] = b[:, p0 - 2:p1 + 2]; im = Image.fromarray(a)
    n = Image.open(D / "near.png").convert("RGBA"); im = im.convert("RGBA"); [im.alpha_composite(n, (x, 214)) for x in near]; return im
cut = lambda im, x: im.crop((x, 0, x + 480, 270))
def main():
    e = 480; save(cut(room("hall", 800, near=(round(1010 - e * .35),)), e), "13_室内_长廊_进门")
    e = 170; save(cut(room("hall", 430, near=(round(330 - e * .35),)), e), "13_室内_长廊_当中")
    e = 150; save(cut(room("court", 396, 0, fl=J["court"]["pit"][2], near=(round(560 - e * .35),)), e), "14_室内_法庭")
    save(cut(room("court", 396, 10, fl=J["court"]["pit"][2], near=(round(560 - e * .35),)), e), "14_室内_法庭_陆龟缩头")
    save(room("hall", 800), "13_室内_长廊_整长"); save(room("hall", None, on=(0, 1, 1, 1)), "13_室内_长廊_换了灯", False)
    c = Image.new("RGB", (480, 270)); f = [0, 1, 2, 3, 0, 1, 2, 3] + list(range(4, 11)) + [10, 11, 10, 11] + list(range(10, 3, -1)); ims = [im_(cut(room("court", 396, k, fl=J["court"]["pit"][2]), e)).convert("RGB").crop((0, 0, 260, 180)).resize((780, 540), 0) for k in sorted(set(f))]; key = dict(zip(sorted(set(f)), ims)); p = ims[0].quantize(255, dither=0); g = [key[k].quantize(palette=p, dither=0) for k in f]
    dur = [500] * 8 + [100] * 7 + [900] * 4 + [190] * 7; g[0].save(OUT / "14_陆龟缩头.gif", save_all=True, append_images=g[1:], duration=dur, loop=0)
    W = RM.P.g.ROOT / "art/dev_warp"
    for n, x, t in (("law_statue", -104, 14), ("law_court", -490, -12)): im_(Q.street(x - 240, t, clock=4.4)).convert("RGB").resize((160, 90), Image.LANCZOS).save(W / f"home__{n}.png")
if __name__ == "__main__": main()
