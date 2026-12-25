"""主角（穿大衣的章鱼）的图：从 ../云/art/characters/hero/hero_small.png（只读）做出 art/hero/hero.png 和 ball.png。
改了原图就重跑：python3 -B tools/hero_make.py。要用 ../云/art/sand_town/主角/_design/ 里那几个 .py（样板就是它们画的）。

hero.png 一格 80×76，脚底在 (38, 70)：
  第 0 行  15 格大衣（0～5 站着，6 眨眼，7～14 走）。帽子的像素透明度是 254，着色器靠这个认帽子
  第 1 行  爬梯子的零件：没有胳膊的身子、平视的头、抬一半、抬足、压在下巴前头的衣领
  第 2 行  缩成一团 14 格：身子    第 3 行  同上：帽子、脸、两只手（盖在近处的触手前面）
ball.png 96×72，缩到底的那一团，脚底在 (48, 67)，变身从它开始（scripts/hero_morph.gd）。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
C = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(C.parent / "云/art/sand_town/主角/_design"))
import hero_sim as S, hide_sim as D, climb_sim as M
from stage import HERO, tone, lab, rgb
W, H, UP = 80, 76, 4
def hat_mark(a, m): a = a.copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0); a[..., 3][m & (a[..., 3] > 0)] = 254; return a
sheet = np.zeros((H * 4, W * 15, 4), np.uint8)
def put(r, c, a): sheet[r * H + UP:r * H + UP + a.shape[0], c * W:c * W + W] = a
for i in range(15): m = np.zeros((72, 80), bool); m[:19] = S.HATS[i]; put(0, i, hat_mark(S.SHEET[:, i * 80:i * 80 + 80], m))
for i, a in enumerate([M.TORSO, *M.HEADS]): put(1, i, hat_mark(a, np.zeros((72, 80), bool)))
cm = S.SHEET[:, :80].copy(); k = (cm[..., 3] > 127) & (cm[..., 1] > cm[..., 0]); k[:26] = k[33:] = False; cm[~k] = 0; put(1, 4, cm)
class Flat(D.Curl):
    """站在平地上缩，触手不画"""
    def __init__(s): s.h = S.Hero(lambda x, y: y >= 1, 0, 0); s.h.x = s.h.px = 0; s.h.y = s.h.py = 0; s.h.hem_x = 0; s.hem0 = 0; s.gy = 0; s.dy = [0] * S.CW; s.frm = [list(l.nodes) for l in s.h.legs]
    def cut(s): x, y = S.CO[0] - 38, S.CO[1] - 66; q = s.im[y - UP:y + 72, x:x + 80].copy(); assert s.im[..., 3].sum() == q[..., 3].sum(), "画到格子外面了"; return q
    def two(s, k):
        out = []; body, hands, leg = D.Curl.body, D.Curl.hands, D.Curl.leg
        s.leg = lambda *a: None; s.hands = lambda *a: None; full = s.paint(k); h = s.cut()
        s.im = np.zeros((S.CH, S.CW, 4), np.uint8); e = D.sit(k); e1 = S.clamp(e, 0, 1); tot = D.HEM_ROW - D.NECK + 1; hh = int(S.clamp(S.rnd(S.lerp(tot, 8, e)), 7, tot + 2)); hem = S.CO[1] + S.rnd(S.lerp(D.HEM_ROW - S.FOOT[1], -1, e1)); body(s, hem=hem, h=hh, e=e1); a = s.cut()
        s.im = np.zeros((S.CH, S.CW, 4), np.uint8); fx = 6 * 80 if k > .8 else 0
        for y in range(D.NECK):
            for x in range(80):
                c = S.SHEET[y, fx + x]
                if c[3] > 127: s.put(x, hem - hh - (D.NECK - 1 - y), c)
        hands(s, k, hem, hh, e1); return a, s.cut()
f = Flat()
for i in range(14):
    a, b = f.two(i / 13)
    for r, q in ((2, a), (3, b)): q[..., 3] = np.where(q[..., 3] > 127, 255, 0); sheet[r * H:r * H + H, i * W:i * W + W] = q
sheet[sheet[..., 3] == 0] = 0; out = C / "art/hero"; out.mkdir(exist_ok=True); Image.fromarray(sheet).save(out / "hero.png")
im = Flat().paint(1.); x, y = S.CO[0] - D.FX, S.CO[1] - D.FY; ball = im[y:y + D.MH, x:x + D.MW].copy(); hat = D.cap(ball)
ball[..., :3] = np.clip(rgb(tone(lab(ball[..., :3].astype(float)), HERO["晒"])), 0, 255).round(); ball = hat_mark(ball, hat); ball[ball[..., 3] == 0] = 0; Image.fromarray(ball).save(out / "ball.png")      # 太阳底下她身上本来就压暗一点，照着压好，变的头一格才不闪
print(sheet.shape, "眼睛", [[tuple(int(v) for v in S.SHEET[r, c, :3]) for c in range(34, 47)] for r in (21, 22)])
