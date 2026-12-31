"""第二步（偷窃）交图：三家的偷窃界面各一张，用的是进游戏的那几张图；护着包的街上，三家各一张。
python3 -B oscar_shops/step2.py → docs/奥斯卡商业城/店铺/第二步/"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_shops import board, book, scene as SC, screen as SS, ui
SC.OUT = SC.OUT.parent / "第二步"; Q = lambda k: book.SHOPS[k]["steal"]
def bags():
    """古董店：他看不见，手正伸进去；帽子店：他低头伸手进来摸；俱乐部：攥住了"""
    a = SS.steal("antique", hand=(*SS.route("antique", "spare_lens", far=.6), 1), pose=("忙", 1), said=Q("antique")["ask"]["q"][0])
    b = SS.steal("hats", took=("ribbon",), sec=31, bar=.5, opts=False, said=Q("hats")["chat"]["look"][0][0], pose=("低", 1), grip=(200, 168, 1))
    r = SS.route("club", "small_change", far=.8); t = math.radians(r[1]); x, y = r[0][-1][0] + 23 * math.cos(t), r[0][-1][1] + 23 * math.sin(t) + 14; c = SS.steal("club", took=("hanky",), sec=24, bar=.2, opts=False, said=Q("club")["chat"]["feel"][1][0], hand=(*r, 1), pose=("抓", 2), grip=(x, y, 2))
    return [("古董店_看不见你", a), ("帽子店_伸手进来摸", b), ("俱乐部_攥住你的手", c)]
def street(k):
    """偷过以后再选「偷窃」：他抱着包，只说那一句"""
    q = {"add": [(n, 2 if i == SC.SET[k]["who"] else b, *r) for i, (n, b, *r) in enumerate(SC.SET[k]["add"])], "tape": 0}; im, _, (x, y, t) = SC.shot(k, q=q); ui.bubble(im, x, t - 3, Q(k)["guard"][0], 204); return im
if __name__ == "__main__":
    O = SC.OUT; O.mkdir(parents=True, exist_ok=True); L = bags(); [(a.save(O / f"偷窃_{n}_原大.png"), a.resize((1920, 1080), 0).save(O / f"偷窃_{n}_放大.png")) for n, a in L]
    for k, n in (("antique", "古董店"), ("hats", "帽子店"), ("club", "俱乐部")): SC.save(street(k), f"护着包_{n}")
