"""见习律师事务所第二单「免费的伞」的分步拼图，用法和 oscar_office_preview.py 一样，写进 docs/奥斯卡事务所/伞_分步_<语言>.png。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_office_preview2.py [zh|en|fr] [--out=路径] [两位格号…]
另外几张：--near 桌面近景 1 倍和 4 倍；--acts 刺猬全部动作；--pair 和第一单并排。都是拼图，不是游戏截图。
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

import oscar_office_art as art
import oscar_office_preview as p
from oscar_office_kit import H

U = (p.S / "case_umbrella.gd").read_text(); STEPS, BENCH = p.table("STEPS", U), p.table("BENCH", U); MOUTH = p.table("MOUTH", U); B = p.J["brolly"]; HOG = p.P["hedgehog"]
C, METER, WINDOW, SLOT, TIP = (p.const(n, "bench_umbrella") for n in ("C", "METER", "WINDOW", "SLOT", "TIP")); INK = p.hexc("29303a")


def marker(o, x, y, wide, k=1.0):
    for r in range(15): a = round(x - 5 + ((1, 0, 2, 0, 1)[r % 5] if r < 4 or r > 11 else 0)); b = round(x - 3 + (wide + 8) * k - 3 * abs(r - 7) / 7); q = o[int(y) + r - 13, max(0, a):max(0, b)]; q[:] = q * .36 + np.array((250, 204, 87)) * .64


def table(lang="zh", turn=0.0, said=None, squeeze=0.0, fold=None, lie=None, dings=0, feed=1.0, ring=0, glow=0, spilt=0.0, hand=None, pinch=False, hint=None, drops=(), off=0, crook=0):
    """照 bench_umbrella.gd 的 _paint 走一遍。said：灯下那片读到第几句；dings：响过几声。"""
    g = p.LANG[lang]; o = np.zeros((H, 480, 3)); o[:] = np.asarray(Image.open(p.A / "table.png").convert("RGB")); put = lambda n, x, y, i=0, k=1.0, info=None: p.blend(o, p.fade(p.cell(n, info or B[n], i), k), x, y); T = lambda x, y, s, c=INK, room=None: (p.type_(o, x, y, s, c), p.OUT.append((s, x, x + p.wide(s), room)))
    seg = B["seg"]["cell"][0]
    if lie is not None:
        put("spilt", 60, 110); k = lie; i = min(3, int(k * 4)); e = k * k * (3 - 2 * k); sx, sy = ((C[j] - TIP[j]) * (1 - e) for j in (0, 1)); f = B["fell"][i]; q = np.radians(-24); cx, cy = TIP[0] + sx + np.cos(q) * 222 * f, TIP[1] + sy + np.sin(q) * 222 * f
        put("seg", cx + 24, cy - 8); put("seg", cx + 24 + seg, cy - 8, 1); put("shut", TIP[0] - 22 + sx, TIP[1] - 150 + sy, i); put("meter", cx - 35, cy - 30, 2)
    else:
        if spilt: put("spilt", 60, 110, 0, spilt)
        bx, by = B["canopy"]["at"]; bx += off; quarter = round(turn / 45) % 2; stage = fold if fold is not None else min(4, int(squeeze * 5)) if squeeze > .04 else None
        if stage is not None: put("fold", bx, by, quarter * 10 + stage)
        else:
            put("canopy", bx, by, round(turn / B["step"]) % 30)
            if said is not None:
                put("leaf", bx + B["leaf"]["at"][0], by, quarter); ls = BENCH["terms"][said][g]
                for i, s in enumerate(ls):
                    w = p.wide(s); d = B["rows"][i]; x, y = C[0] - round(w / 2), C[1] - d + 5
                    if glow and said == 7: marker(o, x, y, w, glow)
                    T(x, y, s); room = 2 * ((d - 7) * np.tan(np.radians(22.5)) - 3)
                    if w > room: TIGHT.append((lang, s, round(w), round(room)))
        hours = [(BENCH["clock"] - 1 - i + dings) % 24 for i in range(5)]
        for i, h in enumerate(hours[:3 + dings]):
            x = SLOT[0] + off + (i - 1 + feed) * seg; a = max(x, SLOT[0] + off - 40)
            if a >= 480: continue
            c = p.cell("seg", B["seg"], h % 2)[:, int(a - x):]; p.blend(o, c, round(a), SLOT[1])
            if i == 0 and feed < .5: continue
            s = f"{h:02d}:00"
            if glow: marker(o, round(x) + 7, SLOT[1] + 17, p.wide(s), glow)
            T(x + 7, SLOT[1] + 17, s, INK, x + 45); T(x + 47, SLOT[1] + 17, BENCH["unit"][g], INK, x + seg)
        put("crook", C[0] - 46 + off, C[1] - 16 + round(7 * squeeze) + crook); put("meter", METER[0] + off, METER[1], ring); s = f"{BENCH['owed'] + BENCH['rate'] * dings:,}"; T(WINDOW[0] + off - round(p.wide(s) / 2), WINDOW[1], s, p.hexc("c9e2c2"), METER[0] + off + 60)
    for x, y in drops: o[int(y):int(y) + 3, int(x):int(x) + 2] = o[int(y):int(y) + 3, int(x):int(x) + 2] * .3 + np.array((168, 199, 189)) * .7
    if hand: put("hand", hand[0] - 20, hand[1] - 11, int(pinch), 1, p.B["hand"])
    p.blend(o, p.png("pool"), 0, 0)
    if hint: p.label(o, hint, 3)
    return o
TIGHT = []


def spray(n, r0, r1, seed, c=C): g = np.random.default_rng(seed); a, r = g.uniform(-np.pi, np.pi, n), g.uniform(r0, r1, n); return [(x, y) for x, y in zip(c[0] + r * np.cos(a), c[1] + r * np.sin(a)) if 0 < x < 477 and 0 < y < 266]


def shots(lang):
    g = p.LANG[lang]; L = dict(lang=lang, kind="hedgehog", heap=None); seat = lambda pose=(10, 0): dict(x=155, foot=208, pose=pose, z="seat"); W, OA, OB = (HOG["paths"][n] for n in ("walk", "out_a", "out_b")); says = [s for s in STEPS if s[0] == "say"]; mine = [s for s in says if s[1] == "self"]; hers = [s for s in says if s[1] == "client"]; asks = next(s for s in STEPS if s[0] == "ask")[1]
    H_ = lambda k: next(p.json.loads(m) for m in p.re.findall(r"row_text\((\[[^\]]+\])\)", p.SRC["bench_umbrella"]) if k in m)[g]; O_ = lambda k: next(p.json.loads(m) for m in p.re.findall(r"row_text\((\[[^\]]+\])\)", p.SRC["office"]) if k in m)[g]
    def she(o, s, mood, spot=335, cam=4): p.say(o, "client", s[g], spot + MOUTH[mood][0] - cam, MOUTH[mood][1], lang); return o
    def me(o, n): p.say(o, "self", mine[n][2][g], 151, 144, lang); return o
    def tip(o, s): p.label(o, s, 238); return o
    S = lambda c, pose=(10, 0), **k: p.scene(who=seat(pose), client=c, cam=k.pop("cam", 4), **k, **L)
    yield "01 上一单完了，再拉一次灯绳", tip(p.scene(who=seat(), gift=False, cam=4, lang=lang), O_("叫下一位"))
    yield "02 她撑着伞进门", S(("walk", 5), door=4, papers=-.25, spot=335 + W[5], cam=120)
    yield "03 抖一地水，走过来", S(("walk", 32), spot=335 + W[32], cam=40)
    yield "04 蹦上椅子", S(("sit", 3), sway=4)
    yield "05 在街口领了把免费伞", she(S(("talk", 1)), hers[0][2], 0)
    yield "06 叮一声就欠十二块", she(S(("talk", 3)), hers[1][2], 0)
    yield "07 收的什么钱", me(S(("idle", 4), (10, 4)), 0)
    yield "08 您看这伞里头", she(S(("talk", 5)), hers[2][2], 0)
    yield "09 往前一翻", S(("offer", 3), sway=-4)
    yield "10 倒扣在桌上", S(("offer", 6), sway=4)
    yield "11 伞落到桌上", table(lang, turn=-24, off=110, drops=spray(12, 120, 200, 3))
    yield "12 第一片", table(lang, 0, 0, hint=H_("转伞"), hand=(96, 170))
    yield "13 转着，水甩出去", table(lang, 21, None, dings=1, feed=.3, ring=1, drops=spray(16, 150, 235, 4), hand=(112, 118), pinch=True, hint=H_("转伞"))
    yield "14 第四片", table(lang, 135, 3, dings=3)
    yield "15 第七片", table(lang, 270, 6, dings=6)
    yield "16 最后一片：自己亮起来", table(lang, 315, 7, dings=8, glow=1)
    yield "17 捏住伞柄一拉，它不响了", table(lang, 315, squeeze=.62, dings=8, glow=1, hand=(209, 219), pinch=True, hint=H_("拉伞柄"))
    yield "18 松手弹开，又响", table(lang, 315, 7, dings=9, feed=.4, ring=1, glow=1, hand=(209, 215), drops=spray(14, 140, 230, 6), hint=H_("拉到底"))
    yield "19 拉到底", table(lang, 315, fold=6, squeeze=1, dings=9, glow=1, hand=(209, 222), pinch=True)
    yield "20 水全泼出来", table(lang, 315, fold=9, squeeze=1, dings=9, glow=1, spilt=.6, drops=spray(40, 40, 170, 8))
    yield "21 倒下去", table(lang, lie=.6, drops=spray(12, 120, 220, 9))
    yield "22 只剩雨声", table(lang, lie=1.0, hint=H_("抬头"))
    yield "23 它不响了", she(S(("still", 3)), hers[3][2], 1)
    yield "24 那我怎么回家", she(S(("talk0", 1)), hers[4][2], 1)
    o = S(("idle0", 2)); p.menu(o, [a[0][g] for a in asks], 2); yield "25 三个答复", o
    yield "26 选「撑伞回去」：嘭", S(("pop", 5), sway=4, papers=-.15)
    yield "27 叮。她不敢动", S(("pop", 11), (10, 4))
    yield "28 选「等雨停」", she(S(("gaze", 3)), asks[1][1][1], 1)
    yield "29 淋雨要钱吗", she(S(("talk0", 3)), hers[5][2], 1)
    yield "30 暂时不要", me(S(("idle0", 6), (24, 2)), 1)
    o = S(("idle0", 4), (10, 4), drawer=3, sway=4); p.label(o, "+300 元" if lang == "zh" else "+300", 148, "#d5dfd6", x=201); yield "31 三百", o
    yield "32 跳下椅子", S(("down", 3), sway=-4)
    yield "33 拎着伞往外走", S(("out_a", 22), spot=335 + OA[22], cam=70)
    yield "34 插进接水的桶里", S(("drop", 3), spot=479, cam=110)
    yield "35 伞送你了", she(S(("talk1", 1), spot=479, cam=110, gift=True), hers[6][2], 2, 479, 110)
    yield "36 出门", S(("out_b", 20), spot=335 + OB[20], door=4, papers=-.2, gift=True, cam=160)
    yield "37 她从窗外走过去", p.scene(who=seat(), gift=True, passer=414, cam=4, lang=lang)


def sheet(pick, k, cols, out):
    w, h = 480 * k, 270 * k + 26; im = Image.new("RGB", (cols * (w + 8), -(-len(pick) // cols) * (h + 8)), (12, 14, 16)); d = ImageDraw.Draw(im)
    for i, (n, o) in enumerate(pick): x, y = i % cols * (w + 8), i // cols * (h + 8); im.paste(Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).resize((w, 270 * k), 0), (x, y + 24)); d.text((x + 4, y + 4), n, font=p.FONT, fill=(220, 214, 190))
    im.save(out)


def every(out):
    """刺猬全部动作，一行一个，2 倍。"""
    names = dict(walk="撑伞进门（挑几格）", sit="蹦上椅子", idle="坐着，撑着伞", talk="说话，撑着伞", offer="把伞倒扣到桌上", peer="凑近看", idle0="坐着，伞收了", talk0="说话，伞收了", still="看着不响了的伞", pop="又撑开：叮", gaze="斜眼看窗外", down="跳下椅子", out_a="拎着伞走（挑几格）", drop="插进桶里", idle1="站着", talk1="站着说话", out_b="空手出门（挑几格）"); w, h = HOG["cell"]; rows = []
    for n, t in names.items(): s, k = HOG["acts"][n]; f = list(range(k)) if k <= 12 else [round(i * (k - 1) / 11) for i in range(12)]; rows.append((t, [s + i for i in f]))
    im = Image.new("RGB", (12 * w * 2 + 190, len(rows) * h * 2 + 2 * 170), (40, 48, 50)); d = ImageDraw.Draw(im)
    for r, (t, fs) in enumerate(rows):
        d.text((8, r * h * 2 + h), t, font=p.FONT, fill=(220, 214, 190))
        for i, f in enumerate(fs): c = Image.fromarray(p.cell("hedgehog", HOG, f)).resize((w * 2, h * 2), 0); im.paste(c, (190 + i * w * 2, r * h * 2), c)
    y = len(rows) * h * 2 + 8; d.text((8, y + 60), "窗外，淋透了", font=p.FONT, fill=(220, 214, 190)); inf = p.P["passer"]
    for i in range(inf["n"]): c = Image.fromarray(p.cell("passer", inf, i)).resize((160, 160), 0); im.paste(c, (190 + i * 200, y), c)
    im.save(out)


def main():
    lang = next((a for a in sys.argv[1:] if a in p.LANG), "zh"); want = [a for a in sys.argv[1:] if a.isdigit()]; D = art.DOC
    if "--acts" in sys.argv: every(D / "刺猬_全部动作.png"); return
    if "--near" in sys.argv:
        pick = dict(shots("zh")); one = [pick[n] for n in pick if n[:2] in ("12", "16", "19", "22")]; big = np.concatenate(one, 1); Image.fromarray(np.clip(big, 0, 255).astype(np.uint8)).save(D / "伞_近景_1倍.png"); sheet([(n, pick[n]) for n in pick if n[:2] in ("12", "16", "19", "22")], 4, 2, D / "伞_近景_4倍.png"); return
    if "--pair" in sys.argv:
        a, b = dict(p.shots("zh")), dict(shots("zh")); one = [k for n in ("08", "12", "15", "24") for k in a if k.startswith(n + " ")]; two = [k for n in ("06", "14", "17", "23") for k in b if k[:2] == n]; sheet([z for x, y in zip(one, two) for z in (("第一单 " + x[3:], a[x]), ("第二单 " + y[3:], b[y]))], 2, 2, D / "两单并排.png"); return
    out = next((a[6:] for a in sys.argv[1:] if a.startswith("--out=")), str(D / f"伞_分步_{lang}.png")); pick = [(n, o) for n, o in shots(lang) if not want or n[:2] in want]; sheet(pick, 2, 4 if len(pick) > 9 else 2 if len(pick) > 1 else 1, out)
    bad = [q for q in p.OUT if (len(q) > 3 and q[3] and q[2] > q[3]) or (len(q) < 4 and (q[1] < 0 or q[2] > 480))]; print(len(pick), "格；出框的字：", bad or "没有", "；伞面上太挤的：", TIGHT or "没有")


if __name__ == "__main__": main()
