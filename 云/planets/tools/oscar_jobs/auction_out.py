"""拍卖行拆层：python -B -m oscar_jobs.auction_out（在 planets/tools 里跑，约半分钟）。写 art/oscar/mall/jobs/auction_*.png 和 auction.json。
买家每位三十一帧：七个样子各三帧（手上动作一下、两下、闭眼），再加变过去的路上那几帧。举牌的胳膊、椅子、拍品、拍卖师、价目板上的数字都单独一层。"""
import sys
from multiprocessing import Pool
from .pack import *
from . import auction as A, buyers as Q

BODY = [(n, u, b, 0) for n in range(7) for u, b in ((0, 0), (1, 0), (0, 1))] + [(n, 0, 0, t) for n in (1, 2, 3) for t in (.33, .66)] + [(n, 0, 0, t) for n in (5, 6) for t in (.7, .35)]
THINGS = ["toothpick", "box", "chair", "note"]


def one(a):
    kind, *q = a; k = sheet()
    if kind == "bg": k = B(); k = A.room(); return rgba(k)
    if kind == "throne": Q.throne(k)
    if kind == "body": Q.WHO[q[0]](k, *q[1])
    if kind == "bid": k.sh = None; Q.bid(k, q[0], q[1])
    if kind == "stand": A.stand(k)
    if kind == "thing": A.thing(k, q[0])
    if kind == "heron": A.heron(k, *q)
    if kind == "mine": A.mine(k, q[0])
    if kind == "chairs": A.crowd(k, heads=False)
    if kind == "heads": A.crowd(k, chairs=False)
    if kind == "board": A.board(k, " " * q[0])
    if kind == "digit":                       # 一张卡：0-9、逗号，最后一张是正在翻的
        A.board(k, "0123456789,"[q[0]] if q[0] < 11 else " "); a = rgba(k)
        if q[0] == 11: c = B(); c.rect(263, 46, 280, 54, "cloth", 4.6); c.rect(263, 46, 280, 47, "cloth", 7); c.rect(263, 54, 280, 56, "cloth", 0); z = np.array(c.image().convert("RGBA")); a[z[..., 3] > 0] = z[z[..., 3] > 0]
        o = np.zeros_like(a); o[42:66, 263:280] = a[42:66, 263:280]; return o
    return rgba(k)


def main():
    jobs = [(n, (n,)) for n in ("bg", "throne", "stand", "chairs", "heads")] + [("board", ("board", i)) for i in (3, 5, 6)] + [("digit", ("digit", i)) for i in range(12)] + [("thing", ("thing", t)) for t in THINGS] + [("mine", ("mine", i / 6)) for i in range(7)]
    jobs += [("heron", ("heron", 0, g / 3, b)) for g in range(4) for b in (0, 1)] + [("heron", ("heron", l / 5, 0, b)) for l in range(1, 6) for b in (0, 1)]
    for w in Q.WHO: jobs += [(w, ("body", w, q)) for q in BODY] + [(w + "_bid", ("bid", w, i / 8)) for i in range(9)]
    with Pool(8) as p: done = p.map(one, [a for _, a in jobs], 3)
    got = {}
    for (n, _), im in zip(jobs, done): got.setdefault(n, []).append(im)
    data = {"_": "tools/oscar_jobs/auction_out.py 写的，别手改。每帧：图集 x, y, 宽, 高, 往右, 往下", "things": THINGS}; total = 0
    for n, ims in got.items(): data[n] = pack("auction_" + n, ims, (263, 42) if n == "digit" else (0, 0), 1024); q = Image.open(OUT_ART / f"auction_{n}.png").size; total += q[0] * q[1]; print(n, len(ims), q)
    write("auction", data); print("一共", total * 4 // 1024 // 1024, "MB 显存")


if __name__ == "__main__": main()
