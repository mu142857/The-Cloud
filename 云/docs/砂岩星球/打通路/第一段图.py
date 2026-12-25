#!/usr/bin/env python3
"""第一段的图：先出四屏现在的画面（cloud_steam/tools/town_map.py，只读），再把飞碟、大秤、门照 第一段.json 的坐标标上去；上面两条是没打通和打通以后走得到哪。
用 AI Oscar/.venv 的 python 跑。出 打通路/第一段_图.png"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; STEAM = HERE.parents[3] / "cloud_steam"; D = json.loads((HERE / "第一段.json").read_text())
sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    G = {"__file__": str(HERE / "第一段_核.py")}; exec(compile((HERE / "第一段_核.py").read_text().replace("sys.exit(bool(bad))", ""), "第一段_核.py", "exec"), G)
F = lambda n: ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", n)
INK, RED, GOLD, GREY, DARK = (62, 36, 40), (196, 58, 40), (250, 206, 110), (176, 150, 138), (34, 26, 32)
W = 1980; im = Image.new("RGB", (W, 1890), (246, 232, 212)); q = ImageDraw.Draw(im)
q.text((20, 14), "砂岩星球第一段：赶集路 → 牌坊 → 集市 → 水窖后门", font=F(34), fill=INK)
# 上面：两条走得到哪
def strip(y0, title, have, marks):
    q.text((20, y0), title, font=F(24), fill=INK)
    a = G["go"]("sand_zhenxi/飞船", have); N = G["N"]
    def P(n): x, y = N[n]; return 30 + (x + 2060) * 1920 / 13100, y0 + 78 + ((y + 1420) * .12 if y < -700 else 88 + (y + 100) * .11)
    for n in N:
        if n.startswith("sand_lg"): continue
        for m, w, tag in G["E"].get(n, []):
            if m.startswith("sand_lg") or (N[n][1] < -700) != (N[m][1] < -700): continue
            on = n in a and m in a and (not tag or tag in have)
            q.line([P(n), P(m)], fill=(214, 96, 44) if on else (206, 190, 176), width=5 if on else 3)
    for n, t, c, dy in marks:
        x, y = P(n); q.ellipse([x - 9, y - 9, x + 9, y + 9], fill=c, outline=INK, width=2); q.text((x - 8 * len(t), y + dy), t, font=F(18), fill=INK)
S_, C_ = D["scale"]["flag"], D["door"]["flag"]
strip(64, "没打通：从飞船只走得到橙色的。灰的走不到（凉沟那条绕路没画）", set(), [("sand_zhenxi/飞船", "飞船", GOLD, -34), ("sand_ji_s1/水铺檐右", "大秤", RED, -36), ("sand_qu_x1/窖水路口", "后门，里头闩着", RED, 12)])
strip(372, "打通以后：集市三层全开，井底到飞船从 58 秒变成 28 秒", {S_, C_}, [("sand_zhenxi/飞船", "飞船", GOLD, -34), ("sand_ji_s1/水铺檐右", "大秤的残骸", GREY, -36), ("sand_ji_x2/井底", "井底", GOLD, 12), ("sand_qu_x1/窖水路口", "后门开了", GOLD, 12)])
# 下面：四屏
os.chdir(STEAM); tmp = tempfile.mkdtemp()
def shot(x, y):
    f = f"{tmp}/{x}_{y}.png"; subprocess.run([sys.executable, "-B", "tools/town_map.py", "屏", str(x), str(y), f, "--newlook"], check=True, stdout=subprocess.DEVNULL)
    return Image.open(f).convert("RGBA").resize((960, 540), Image.NEAREST)
def panel(k, cam, title, draw):
    s = shot(*cam); o = Image.new("RGBA", s.size); d = ImageDraw.Draw(o); M = lambda x, y: ((x - cam[0]) * 2, (y - cam[1]) * 2)
    draw(d, M); s = Image.alpha_composite(s, o); x, y = 20 + (k % 2) * 980, 690 + (k // 2) * 610
    q.text((x, y), title, font=F(22), fill=INK); im.paste(s.convert("RGB"), (x, y + 36))
def tag(d, xy, t, c=(255, 244, 220)):
    b = d.textbbox(xy, t, font=F(18)); d.rectangle([b[0] - 6, b[1] - 5, b[2] + 6, b[3] + 5], fill=DARK + (215,)); d.text(xy, t, font=F(18), fill=c)
def ufo(d, M, x, g):
    r = D["drone"]; l = r["lens_y"]; d.polygon([M(x - r["light_top"] / 2, l), M(x + r["light_top"] / 2, l), M(x + 60, g), M(x - 60, g)], fill=(255, 236, 170, 105))
    d.ellipse([*M(x - 48, l - 30), *M(x + 48, l - 6)], fill=DARK + (255,)); d.ellipse([*M(x - 24, l - 40), *M(x + 24, l - 16)], fill=DARK + (255,)); d.ellipse([*M(x - 11, l - 13), *M(x + 11, l + 3)], fill=(255, 226, 140, 255))
def one(d, M):
    c = D["drone"]["cover"][0]; ufo(d, M, 4540, 414); d.rectangle([*M(c["x0"], 414), *M(c["x1"], 450)], outline=RED + (255,), width=3)
    tag(d, (40, 420), "红框：板桥底下，灯照不到"); tag(d, (40, 40), "灯照地上 120 宽，每秒走 75"); x, y = M(4664, 448); d.ellipse([x - 9, y - 18, x + 9, y], outline=RED + (255,), width=3); tag(d, (560, 420), "桥底多一只整罐子")
def two(d, M):
    ufo(d, M, 5200, 408)
    for x, t in ((4895, "瓜、木箱"), (5045, "歇脚石")): a, b = M(x, 330); tag(d, (a - 36, b), t)
    tag(d, (40, 40), "这一截没有顶，只能变成瓜、木箱、石头；灯过去了再跑到车棚")
def three(d, M):
    s = D["scale"]; B = DARK + (255,); w, r = s["wheel"], s["wheel_r"]; tr = s["travel"] * .36
    d.ellipse([*M(5975, 160), *M(6125, 236)], fill=B); d.rectangle([*M(5975, 205), *M(6125, 244)], fill=B); d.ellipse([*M(6022, 192), *M(6058, 226)], fill=(255, 214, 120, 255)); d.ellipse([*M(6034, 206), *M(6046, 220)], fill=B)
    for x in (5970, 6120): d.rectangle([*M(x, 236), *M(x + 14, 398)], fill=B)
    for x in (5990, 6085, 6098): d.line([M(x, 244), M(x, 392)], fill=B, width=3)
    d.line([M(6074, 240), M(6080, 290), M(6068, 296)], fill=B, width=9)
    p = s["pan"]; c = s["weight"]; d.line([M(p["x"], w[1]), M(p["x"], p["y"] + tr)], fill=(120, 70, 50, 255), width=3); d.line([M(c["x"], w[1]), M(c["x"], c["top"] - tr)], fill=(120, 70, 50, 255), width=3)
    d.rectangle([*M(p["x"] - 28, p["y"] + tr), *M(p["x"] + 28, p["y"] + tr + 6)], fill=(90, 54, 44, 255)); d.rounded_rectangle([*M(p["x"] - 24, p["y"] + tr - 34), *M(p["x"], p["y"] + tr)], 12, fill=(168, 84, 56, 255)); d.rectangle([*M(c["x"] - 11, c["top"] - tr), *M(c["x"] + 11, c["top"] - tr + 26)], fill=(70, 60, 66, 255))
    t = D["tap"]["trough"]; d.line([M(*t[0]), M(*t[1])], fill=(150, 88, 60, 255), width=9)
    for x, y, s_ in ((5838, 238, "屋顶水嘴，差一个把手"), (5880, 285, "水槽"), (6090, 356, "秤砣"), (6096, 276, "爪子"), (5924, 352, "秤盘和水缸"), (6166, 322, "闸绳，只有背后够得着")): tag(d, M(x, y), s_)
def four(d, M):
    x, y = M(7412, 1194); d.rectangle([x - 22, y - 92, x + 22, y - 4], fill=(96, 62, 46, 255), outline=RED + (255,), width=3); d.rectangle([x - 26, y - 56, x + 26, y - 46], fill=(60, 44, 40, 255)); tag(d, (x - 60, y - 136), "后门：门闩在这边"); tag(d, (560, 60), "从桥上下来，顺井梯到底")
panel(0, (4400, 186), "一、赶集路：跟着灯躲到板桥底下", one); panel(1, (4840, 186), "二、歇脚石到车棚", two)
panel(2, (5830, 172), "三、牌坊上趴着大秤（草图，只看位置和大小）", three); panel(3, (7300, 960), "四、水窖后门", four)
shutil.rmtree(tmp); im.save(HERE / "第一段_图.png"); print(im.size)
