"""出第一步那一套图，外加「从看见到得手到逃掉」的分格图。python3 -B oscar_shops/board.py [shops|menu|steal|pawn|board]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image
from oscar_look import folk as FK
from oscar_shops import book, scene as SC, ui, people as PE, screen as SS, things
G_ = book.GUARD; Q = book.SHOPS["antique"]["steal"]
def small(fn): f = PE.Pose(); fn(f); return f.c.image()
JAR = lambda: small(lambda f: PE.jar(f, 0, 4, 1.0))
def rhino(t=None, face=1, point=False): return PE.sprite("犀", point, face, "l", .5) if t is None else FK.person("犀", (t,), face, "l", .5, .1).image()
def view(hero, face, cell=(0, 0), drop=(), add=(), jar=None, cam=None, prop=None):
    """→ (480×270, 镜头)。jar：手里抱着罐子，离脚多远"""
    g = SC.G = SC.G or SC.Mall(); g.cast(drop, add); g.main = g.main0.copy(); prop and [g.main.alpha_composite(a, p) for a, p in prop]; g.hero = SC.hero(cell[::-1], face)
    if jar: a = JAR(); g.hero = g.hero.copy(); g.hero.alpha_composite(a.crop((30, 60, 66, 100)), (40 + jar[0] * face - 18, 58 - jar[1] - 38)) if face > 0 else g.hero.alpha_composite(a.crop((30, 60, 66, 100)), (40 - jar[0] - 18, 58 - jar[1] - 38))
    cx, cy = cam or g.cam(*hero); return g.view(cx, cy, hero, 3.0, False), (cx, cy)
def cut(im, cam, x, y): x0 = min(max(x - cam[0] - 160, 0), 160); y0 = min(max(y - cam[1] - 140, 0), 90); return im.crop((x0, y0, x0 + 320, y0 + 180)).resize((640, 360), 0)
def table():
    """后门的失物台：一张旧木桌，一块牌子，上面摆着收回来的罐子和帽子"""
    c = SC.K(64, 54); c.poly([(3, 30), (61, 30), (61, 34), (3, 34)], "wood", 5.6); c.rect(3, 30, 61, 31, "wood", 8); c.rect(5, 34, 59, 38, "wood", 3); [(c.poly([(x, 38), (x + 4, 38), (x + 3, 53), (x + 1, 53)], "wood", 4), c.line([(x, 38), (x + 1, 53)], "wood", 6)) for x in (7, 53)]; c.rect(12, 46, 53, 48, "wood", 3); im = c.image()
    a = JAR(); im.alpha_composite(a.crop((36, 72, 60, 97)), (2, 5)); h = PE.F(); PE.tophat(h, 0, 4, 8, 7, "cloth", 2.6); a = h.c.image(); im.alpha_composite(a.crop((34, 82, 62, 98)), (24, 16)); f = PE.F(); PE.FK.paper(f, 0, 20, 11, 12); a = f.c.image(); im.alpha_composite(a.crop((38, 80, 58, 98)), (44, 13)); return im
def talk(im, cam, x, foot, top, w, s, wd=150): ui.bubble(im, x - cam[0], foot - cam[1] - top, s, wd)
def storyboard():
    O = []; mole = lambda b: (PE.sprite("鼹", b, -1, "l", .7), 832, 1380); pen = (PE.sprite("企鹅", 0, 1, "l", .5), 926, 1380); moo = (PE.sprite("麋", 0, -1, "l", .5), 961, 1380); D = [(838, 1380)]; J = (15, 4)
    im, c = view((792, 1380), 1, (0, 0), D, [mole(0), pen, moo]); ui.tag(im, 832 - c[0], 1380 - c[1], "说话"); talk(im, c, 832, 1380, 50, 0, book.SHOPS["antique"]["hello"][0], 200); O.append((cut(im, c, 822, 1380), "他看着你。先聊两句"))
    im, c = view((804, 1380), 1, (0, 0), D, [mole(1), pen, moo]); ui.menu(im, 822 - c[0], 1380 - c[1], [book.MENU[m][0] for m in ("talk", "trade", "steal", "leave")], 2); talk(im, c, 836, 1380, 50, 0, Q["blind"][0], 200); O.append((cut(im, c, 822, 1380), "放大镜举起来，他只看得见罐子"))
    a = SS.shot("antique"); O.append((a.crop((320, 36, 960, 396)), "手伸进木箱。响一声，他就回神"))
    im, c = view((764, 1380), -1, (13, 0), D, [mole(1), pen, moo], J); talk(im, c, 780, 1380, 60, 0, "罐底有个指印。是满姨的。", 200); O.append((cut(im, c, 800, 1380), "得手。先别跑"))
    im, c = view((874, 1380), 1, (13, 0), D, [mole(0), pen, moo, (rhino(None, 1, True), 776, 1380)], J); talk(im, c, 786, 1380, 70, 0, G_["see"][0], 170); O.append((cut(im, c, 840, 1380), "保安走过来，看见你手里的罐子"))
    im, c = view((992, 1380), 1, (13, 1), D, [mole(0), pen, moo, (rhino(.12, 1), 888, 1380)], J); O.append((cut(im, c, 940, 1380), "他个子大，跑得比你慢一点"))
    im, c = view((1072, 1380), -1, (19, 0), D, [mole(0), pen, moo, (rhino(.6, 1), 990, 1380)], None); talk(im, c, 990, 1380, 72, 0, G_["lost"][0], 176); O.append((cut(im, c, 1022, 1380), "混进站着的人里，别动"))
    im, c = view((1430, 1270), 1, (13, 1), [], [(rhino(None, 1, False), 1212, 1380)], J); O.append((cut(im, c, 1330, 1340), "或者换一层，他不上扶梯"))
    a = SS.pawn(SS.BAG, 0, True); O.append((a.crop((320, 36, 960, 396)), "拿去典当行，标价三千，给三百"))
    im, c = view((4116, 1350), 1, (15, 3), [], [(PE.sprite("河马", 0, -1, "l", .6), 4152, 1350)]); talk(im, c, 4116, 1350, 62, 0, book.SHOPS["soap"]["drink"][0], 150); O.append((cut(im, c, 4126, 1350), "有钱了，买一瓶尝尝"))
    im, c = view((372, 1750), 1, (19, 0), [(440, 1750)], [(rhino(None, -1), 414, 1750)]); talk(im, c, 414, 1750, 70, 0, G_["door"][0], 190); O.append((cut(im, c, 392, 1750), "要是被抓：东西收走，人送到地铁口"))
    im, c = view((4022, 1590), 1, (10, 0), [(4120, 1590), (3930, 1590)], [(rhino(None, 1), 4128, 1590)], prop=[(table(), (4036, 1590 - 53))]); ui.tag(im, 4066 - c[0], 1590 - c[1], "偷回来"); O.append((cut(im, c, 4070, 1590), "东西摆在后门失物台上，还能偷回来"))
    W, H = 640, 360; P_ = 20; T = 52; o = Image.new("RGB", (4 * W + 5 * P_, 3 * (H + T) + P_ * 2), "#0f1522")
    for i, (a, s) in enumerate(O):
        x, y = P_ + i % 4 * (W + P_), P_ + i // 4 * (H + T); o.paste(a, (x, y)); t = Image.new("RGBA", (W // 2, 24)); ui.text(t, 2, 17, f"{i + 1}", "#e2b069"); ui.text(t, 22, 17, s, "#ffe6b8"); t = t.resize((W, 48), 0); o.paste(t, (x, y + H), t)
    return o
def menus():
    """选项框：三种店各一张，外加英文法文"""
    A = [("古董店_选项", "antique", 2, 0), ("典当行_选项", "pawn", 1, 0), ("食堂_选项", "canteen", 1, 0), ("古董店_选项_英", "antique", 1, 1), ("帽子店_选项_法", "hats", 2, 2), ("洗澡水_选项", "soap", 1, 0)]; return [(n, SC.options(k, p, l)) for n, k, p, l in A]
def sheet(L, col, z=2, gap=8):
    w, h = L[0].size; o = Image.new("RGB", (col * (w * z + gap) - gap, -(-len(L) // col) * (h * z + gap) - gap), "#0f1522"); [o.paste(a.resize((w * z, h * z), 0), (i % col * (w * z + gap), i // col * (h * z + gap))) for i, a in enumerate(L)]; return o
if __name__ == "__main__":
    W = sys.argv[1:] or ["shops", "menu", "steal", "pawn", "board"]; O = SC.OUT; O.mkdir(parents=True, exist_ok=True)
    if "shops" in W: L = [(n, SC.opened(k)) for k, n in SC.NAME.items()]; [SC.save(a, f"一_{n}") for n, a in L]; sheet([a for _, a in L], 3).save(O / "一_九家一起看.png")
    if "menu" in W: L = menus(); [SC.save(a, f"二_{n}") for n, a in L]; sheet([a for _, a in L], 3).save(O / "二_选项一起看.png")
    if "steal" in W: L = [(n, SS.shot(k)) for k, n in (("antique", "古董店"), ("hats", "帽子店"), ("club", "俱乐部"))]; [(a.save(O / f"三_偷窃_{n}_原大.png"), a.resize((1920, 1080), 0).save(O / f"三_偷窃_{n}_放大.png")) for n, a in L]; sheet([a for _, a in L], 3, 1).save(O / "三_三家一起看.png")
    if "pawn" in W: [(a.save(O / f"四_典当行柜台_{n}_原大.png"), a.resize((1920, 1080), 0).save(O / f"四_典当行柜台_{n}_放大.png")) for n, a in (("报价", SS.pawn(SS.BAG, 0)), ("成交", SS.pawn(SS.BAG, 0, True)))]
    if "board" in W: storyboard().save(O / "五_从看见到逃掉.png")
