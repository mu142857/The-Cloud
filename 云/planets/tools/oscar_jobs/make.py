"""出三家打工的定调图：python -B -m oscar_jobs.make canteen|gif|shoes|auction（在 planets/tools 里跑）。"""
import sys
from multiprocessing import Pool
from .board import *
OUT = ROOT / "docs/奥斯卡商业城/打工"


def big(im, name):
    im.save(OUT / f"{name}_1倍.png"); im.resize((W * 4, H * 4), 0).save(OUT / f"{name}_4倍.png")


# ---------------------------------------------------------------- 食堂
FILM = 15


def _frame(a):
    from .shake import scene
    s, mood, boss, point, broth, say, who = a; im = scene(s, mood, boss, point, broth).image().convert("RGB")
    if say: plate(im, say, 398 if who else 84, 84 if who else 4)
    return im


def shots():
    """整段抖勺每一帧要画什么。耳朵、手指都是慢慢过去的，不跳。"""
    from . import shake
    fr, says = shake.film(FILM); mood = 0.; pt = 0.; out = []
    for i, (s, say) in enumerate(zip(fr, says)):
        goal = shake.mood_of(s.left()); mood += (goal - mood) * .11; pt += ((1. if say else 0.) - pt) * .2; end = say.startswith("行")
        out.append((s, round(mood * 5) / 5, 2 if end else (1 if say else 0), round(pt * 6) / 6, i * .12, say, 1))
    return out


def gif():
    fr = shots()
    with Pool(8) as p: ims = p.map(_frame, fr, 8)
    pal = Image.new("RGB", (W, H * 6)); [pal.paste(ims[int(i * (len(ims) - 1) / 5)], (0, H * i)) for i in range(6)]; pal = pal.quantize(255, dither=0)
    ims = [im.quantize(palette=pal, dither=0) for im in ims]; ims[0].save(OUT / "食堂_抖勺.gif", save_all=True, append_images=ims[1:], duration=[30] * (len(ims) - 1) + [1200], loop=0, optimize=False); print(len(ims), "帧", (OUT / "食堂_抖勺.gif").stat().st_size // 1024, "KB")


def canteen():
    from . import shake
    fr = shots(); full = shake.L.Ladle(11, 9); at = lambda f: next(i for i, q in enumerate(fr) if f(q)); a = fr[at(lambda q: q[0].left() <= 7 and any(m.free and not m.gone for m in q[0].meat) and abs(q[0].tilt) > 8)]; b = fr[at(lambda q: q[5] == "多了。") + 14]; c = fr[at(lambda q: q[5] == "还多。") + 20]; d = fr[at(lambda q: q[5].startswith("行")) + 26]
    none = shake.L.Ladle(11, 9); none.meat = []; none.tilt = -3; none.soup = 5
    big(_frame((full, 0, 0, 0, 0, "", 1)), "食堂_近景")
    strip([(_frame((full, 0, 0, 0, 0, "", 1)), "舀起来满满一勺，耳朵竖着"), (_frame(a[:5] + ("", 1)), "左右抖，肉翻过勺边掉回锅里"), (_frame(b), "手停了，汤还在晃，经理开始数"), (_frame(c), "再抖，耳朵跟着往下掉"),
           (_frame(d), "只剩一块，算合格"), (_frame((none, 4, 2, 1., 0, "掉光了？省得切了。", 1)), "抖过头也能端出去，经理更满意，工钱多一点")], OUT / "食堂_分步.png")


# ---------------------------------------------------------------- 擦鞋、拍卖行
def _shoe(a):
    from . import shoes
    im = getattr(shoes, a[0])(a[1]).image().convert("RGB")
    if a[2]: plate(im, a[2], *a[3])
    return im


def shoes():
    todo = [("owl", 0, "", 0), ("owl", 1, "", 0), ("owl", 2, "", 0), ("owl", 3, "照得见我了。换一只。", (240, 6)), ("pede", 1, "", 0), ("pede", 2, "我就一位。", (240, 4)), ("owl", 2, "", 0), ("pede", 2, "", 0)]
    with Pool(8) as p: im = p.map(_shoe, todo)
    big(im[6], "擦鞋_近景"); big(im[7], "擦鞋_近景_蜈蚣")
    strip(list(zip(im[:6], ("脚伸上来，看不见是谁", "左右来回擦，擦到哪里亮到哪里", "鞋头照出了客人的脸", "整只亮了，换另一只", "第二单是蜈蚣，擦完一只又来一只，越擦越快", "一屏全是亮鞋。按位收费，和第一单一个价"))), OUT / "擦鞋_分步.png")


def _lot(a):
    from . import auction
    im = auction.scene(*a[0]).image().convert("RGB")
    if a[1]: plate(im, a[1], *a[2])
    return im


def auction():
    todo = [((0, "300"), "", 0), ((2, "1,500"), "", 0), ((3, "2,600"), "", 0), ((4, "4,900", 0.), "", 0), ((6, "4,900", 0., 0., 0., 0., True), "", 0), ((5, "5,200", 1., 1., 0., .7), "这件我们收回去，下一件注意点。", (134, 226)), ((2, "1,500"), "", 0)]
    with Pool(7) as p: im = p.map(_lot, todo)
    big(im[6], "拍卖行_近景")
    strip(list(zip(im[:6], ("拍的是大奥斯卡用过的牙签。你举，他也举，稳得很", "再举，他拿手绢擦汗", "再举，他扯松了领结", "他捂住钱包了，这时候该收手", "你没再举，归他了。提成到手", "举过了头，他不跟了，东西砸在你手里"))), OUT / "拍卖行_分步.png")


if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
