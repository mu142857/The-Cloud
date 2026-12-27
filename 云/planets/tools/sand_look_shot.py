#!/usr/bin/env python3
"""定调试走的合成图：不开 Godot 窗口，把 scripts/sand_look_*.gdshader 原样放到显卡上离屏画（只支持 macOS），再按层叠起来。
python3 tools/sand_look_shot.py               出全部图和一张动图，到 ../art/sand_town/定调试走/
python3 tools/sand_look_shot.py 外 x 秒 文件   只画一张：章鱼站在 x，沙尘飘了几秒（外 是街上，里 是棚子里）
图是合成的，不是真窗口截图：走路、镜头、换场时的样子看不出来。"""
import ctypes as C, json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parents[1]; OUT = R.parent / "art/sand_town/定调试走"; KEY = R.parent / "art/sand_town/定调一屏"
CONF = json.loads((R / "data/sand_look.json").read_text()); OCTO = json.loads((R / "art/octo/octo.json").read_text())
DIR = lambda w: f"art/sand_look/{CONF[w]}/"
J = {w: json.loads((R / DIR(w) / "look.json").read_text()) for w in "外里"}
g = C.CDLL("/System/Library/Frameworks/OpenGL.framework/OpenGL")
def context():
    p, n, c = C.c_void_p(), C.c_int(), C.c_void_p(); assert g.CGLChoosePixelFormat((C.c_int * 8)(99, 0x3200, 8, 24, 0, 0, 0, 0), C.byref(p), C.byref(n)) == 0 and p.value
    assert g.CGLCreateContext(p, None, C.byref(c)) == 0; g.CGLSetCurrentContext(c)
    a, b, f = C.c_uint(), C.c_uint(), C.c_uint(); g.glGenVertexArrays(1, C.byref(a)); g.glBindVertexArray(a); g.glGenBuffers(1, C.byref(b)); g.glBindBuffer(0x8892, b)
    q = np.array([0, 0, 1, 0, 0, 1, 1, 1], np.float32); g.glBufferData(0x8892, C.c_ssize_t(32), q.ctypes.data_as(C.c_void_p), 0x88E4); g.glEnableVertexAttribArray(0); g.glVertexAttribPointer(0, 2, 0x1406, 0, 0, None)
    g.glGenFramebuffers(1, C.byref(f)); g.glBindFramebuffer(0x8D40, f); g.glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, tex(np.zeros((270, 480, 4), np.uint8)), 0); g.glViewport(0, 0, 480, 270)
def tex(a):
    a = np.asarray(a); a = a[..., None] if a.ndim == 2 else a; a = np.dstack([a] * 3) if a.shape[2] == 1 else a; a = np.dstack([a, np.full(a.shape[:2], 255)]) if a.shape[2] == 3 else a
    a = np.ascontiguousarray(a.astype(np.uint8)); t = C.c_uint(); g.glGenTextures(1, C.byref(t)); g.glBindTexture(0x0DE1, t); g.glTexParameteri(0x0DE1, 0x2801, 0x2600); g.glTexParameteri(0x0DE1, 0x2800, 0x2600)
    g.glTexImage2D(0x0DE1, 0, 0x8058, a.shape[1], a.shape[0], 0, 0x1908, 0x1401, a.ctypes.data_as(C.c_void_p)); return t
def comp(kind, src):
    s = g.glCreateShader(kind); p = C.c_char_p(src.encode()); g.glShaderSource(s, 1, C.byref(p), None); g.glCompileShader(s); ok = C.c_int(); g.glGetShaderiv(s, 0x8B81, C.byref(ok))
    if not ok.value: log = C.create_string_buffer(8000); g.glGetShaderInfoLog(s, 8000, None, log); sys.exit(log.value.decode() + "\n".join(f"{i+1}: {l}" for i, l in enumerate(src.split("\n"))))
    return s
PROG, TEX = {}, {}
NONE = np.array([[-1, 0, 1.]] * 6)
def program(name):
    """Godot 的写法换成 GLSL：只改头尾，中间一个字不动。"""
    if name in PROG: return PROG[name]
    s = (R / f"scripts/{name}.gdshader").read_text(); s = s.replace('#include "res://planets/scripts/sand_look.gdshaderinc"', (R / "scripts/sand_look.gdshaderinc").read_text())
    s = re.sub(r"shader_type.*?;|render_mode.*?;", "", s); s = re.sub(r"\s*:\s*filter_nearest", "", s); s = re.sub(r"void vertex\(\).*?\}", "", s).replace("varying vec2 at;", ""); s = re.sub(r"\bCOLOR\b", "COL", s).replace("void fragment()", "void main()")
    fs = "#version 330\nout vec4 COL; in vec2 pos_; uniform sampler2D TEXTURE; uniform vec4 cell_; uniform vec2 org_; uniform float left_; uniform vec2 TPS;\n#define TEXTURE_PIXEL_SIZE TPS\nvec2 at, UV;\n" + s
    fs = fs.replace("void main() {", "void main() {\n\tat = pos_ * vec2(480.0, 270.0); UV = pos_;\n\tif (left_ > -0.5) { vec2 q_ = at - org_; if (q_.x < 0.0 || q_.y < 0.0 || q_.x >= cell_.z || q_.y >= cell_.w) { COL = vec4(0.0); return; } if (left_ > 0.5) q_.x = cell_.z - q_.x; UV = (cell_.xy + q_) * TPS; }", 1)
    p = g.glCreateProgram(); g.glAttachShader(p, comp(0x8B31, "#version 330\nin vec2 pos; out vec2 pos_; void main(){ pos_=pos; gl_Position=vec4(pos*2.0-1.0,0.0,1.0);}")); g.glAttachShader(p, comp(0x8B30, fs)); g.glBindAttribLocation(p, 0, b"pos"); g.glLinkProgram(p)
    ok = C.c_int(); g.glGetProgramiv(p, 0x8B82, C.byref(ok)); assert ok.value, name; PROG[name] = p; return p
def pic(path):
    if path not in TEX: TEX[path] = (tex(np.array(Image.open(R / path).convert("RGBA") if "motes" not in path else Image.open(R / path))), Image.open(R / path).size)
    return TEX[path]
def draw(name, tx, un):
    p = program(name); g.glUseProgram(p); loc = lambda n: g.glGetUniformLocation(p, n.encode()); un = dict(dict(left_=-1.0, has_near=0, haze=np.zeros(3), dim=0.0, grains=0, rim_top=NONE, rim_side=NONE, rim_side2=NONE, rim_top2=NONE, rim_low=np.full((6, 1), 270.)), **un)          # 设过的会一直留着，每次都要清
    for i, (k, f) in enumerate(tx.items()): g.glActiveTexture(0x84C0 + i); g.glBindTexture(0x0DE1, pic(f)[0]); g.glUniform1i(loc(k), i)
    for k, v in un.items():
        if isinstance(v, (int, bool, np.integer)): g.glUniform1i(loc(k), int(v)); continue
        v = np.atleast_1d(np.array(v, np.float32)); c = v.shape[-1]; n = v.shape[0] if v.ndim > 1 else 1; v = np.ascontiguousarray(v); getattr(g, f"glUniform{c}fv")(loc(k), n, v.ctypes.data_as(C.c_void_p))
    g.glDisable(0x0BE2); g.glDrawArrays(5, 0, 4); e = g.glGetError(); assert e == 0, (name, e)
    o = np.zeros((270, 480, 4), np.uint8); g.glReadPixels(0, 0, 480, 270, 0x1908, 0x1401, o.ctypes.data_as(C.c_void_p)); return o
def ground(way, x): return float(np.interp(x + J[way]["WX"], *J[way]["路"]))
def shot(way, x, clock=8.0, frame=0, left=False, cam=None, up=0, octo=True, dim=None):
    """x：章鱼走到哪；up：跳起来多高。和 sand_look.gd 的 _apply() 一一对应。"""
    S, D, G = J[way], DIR(way), J[way]["光"]; cam = int(np.clip(x - 246, *S["镜头"])) if cam is None else cam; sx = x - cam; gy = ground(way, x); feet = np.array((sx, round(gy) - up), float); im = np.zeros((270, 480, 3), int); F = lambda v: np.array(v, float)
    cell = F((frame % OCTO["cols"] * 96, frame // OCTO["cols"] * 80, 96, 80)); sv = G.get("太阳速度", 0); sun = F(G.get("太阳", (0, 0))) + (int(sv * 480 + .5) - int(sv * (480 + cam) + .5), 0); things = D + next(q["文件"] for q in S["层"] if q.get("种") == "东西")
    if dim is None and "太阳" in G:
        M = np.array(Image.open(R / things))[..., 3] > 127; n = 0
        for y in range(-52, -8, 6):
            for dx in range(-16, 17, 4): p = feet + (dx, y); q = np.floor(p + np.clip((sun - p) * .05, (-7, -5), (7, 0))).astype(int) + (480 + cam, -2); n += bool(0 <= q[0] < M.shape[1] and 0 <= q[1] < 270 and M[q[1], q[0]])
        dim = n / 72
    def over(o, add=False): nonlocal im; m = o[..., 3:] > 127; im = np.where(m, np.minimum(im + o[..., :3], 255) if add else o[..., :3], im)
    def me():
        b = G.get("光柱", (0, 0, 0, 0)); shed = G.get("棚", (0, 0)); B = G["章鱼"]
        if "影色" in G:
            q = x - (gy - b[2]) * b[3]; ink = G["影色"][2 if x < shed[0] - 3 or x > shed[1] + 14 else 0 if b[0] - 8 < q < b[1] + 8 else 1]; k = np.clip(1 - (round(gy) + 1 - gy + up) / 110, .5, 1); rx, ry = 33 * k, 4.2 * k
            for y in range(-4, 5):
                if abs(y) < ry: w = int(rx * (1 - y * y / ry / ry)**.5); im[round(gy) + 1 + y, max(sx + 4 - w, 0):sx + 5 + w] = ink
        over(draw("sand_look_octo", dict(TEXTURE="art/octo/octo.png", things=things), dict(inside="光柱" in G, scroll=480 + cam, dim=float(dim or 0), flip=-1.0 if left else 1.0, at_sun=sun, feet=feet, ground_x=float(cam), beam=F(b), shed=F(shed), slits=F(G.get("缝", [(0, 0)] * 4)),
            sunny=F(B["晒"][:4]), sunny_tint=F(B["晒"][4:]), dull=F(B["影"][:4]), dull_tint=F(B["影"][4:]), edge=F(B["亮边"]) / 255, edge_top=F(B["顶边"]) / 255, edge_under=F(B["亮边二"]) / 255, edge_dull=F(B["影边"]) / 255, cell_=cell, org_=feet - (47 if left else 48, 60), left_=1.0 if left else 0.0, TPS=1 / F(pic("art/octo/octo.png")[1]))))
    for q in S["层"]:
        k = q.get("种", "层"); un = dict(scroll=int(np.floor(q["速度"] * (480 + cam) + .5)), at_sun=sun); tx = {"dust" if k == "沙尘" else "art": D + q["文件"]}; name = dict(地="ground", 沙尘="dust", 光柱="beam").get(k, "layer")
        if "迎光" in q: tx.update(art_near=D + q["迎光"], art_left=D + q["在右"]); un["has_near"] = 1
        if "光宽" in q: un["spread"] = F(q["光宽"])
        if "热浪" in q: un.update(haze=F(q["热浪"]), tick=float(np.floor(clock * 10) / 10))
        if "亮边" in q:
            tx["rim"] = D + "rim.png"
            for u, n in (("rim_top", "顶"), ("rim_top2", "顶二"), ("rim_side", "侧"), ("rim_side2", "侧二")): v = NONE.copy(); [v.__setitem__(int(i), e[n]) for i, e in q["亮边"].items() if n in e]; un[u] = v
            v = np.full((6, 1), 270.); [v.__setitem__(int(i), e.get("到", 270)) for i, e in q["亮边"].items()]; un["rim_low"] = v
        if k == "地": tx.update(art_shade=D + q["影"], relief=D + "relief.png", cast_map=D + "cast.png", octo="art/octo/octo.png"); un.update(lean=F(G["影斜"]), squash=float(G["影压"]), octo_up=float(up), octo_cell=cell * (1 if octo else 0), octo_feet=feet, octo_left=left)
        if k == "沙尘": un.update(band=F(q["高"]), wind=F(q["风"]), thick=float(q["浓"]), grains=int(q.get("沙粒", False)), tint=F(G["尘色"]) / 255, tint_lit=F(G["亮尘色"]) / 255, clock=float(clock))
        if k == "光柱": tx["motes"] = D + "motes.png"; un.update(beam=F(G["光柱"]), grain_tint=F(G["粒色"]) / 255, clock=float(clock))
        o = draw("sand_look_" + name, tx, un)
        if k == "沙尘": z = o[..., 3:] / 255; im = np.round(im * (1 - z) + o[..., :3] * z).astype(int)
        else: over(o, q["叠亮"])
        if q.get("人前") and octo: me()
    return im.astype(np.uint8)
RUN = OCTO["anims"]["run"]["frames"]
SHOTS = [("街上，开头那屏", dict(way="外", x=312, cam=0)), ("走进树干的影子里", dict(way="外", x=378, clock=11, frame=RUN[2])), ("走进飞船的影子里，只剩头顶晒得到", dict(way="外", x=205, clock=16, frame=RUN[1], left=True)),
    ("往西走，太阳在右边，影子往左拉", dict(way="外", x=-150, clock=25, frame=RUN[3], left=True)), ("走到棚口，换场之前", dict(way="外", x=890, clock=40, frame=RUN[2])), ("棚子里，刚进来", dict(way="里", x=70, clock=42, frame=RUN[4])), ("棚子里，站在光柱里", dict(way="里", x=J["里"]["站"], clock=46)), ("棚子里，走出光柱", dict(way="里", x=330, clock=50, frame=RUN[1]))]
def film(f):
    """从空地走过树干、再回头走过飞船。镜头照 sand_look.gd 的追法，一秒 10 张。"""
    P, x, c = [], 300., 54.; path = [(1, 1.3), (0, .5), (-1, 3.3), (0, .7)]; t = 0
    for d, sec in path:
        for i in range(int(sec * 10)): x += d * 15; c += (np.clip(x - 246, -480, 480) - c) * (1 - np.exp(-.6)); t += .1; idle = OCTO["anims"]["idle"]["frames"]; left = d < 0 or (d == 0 and t > 3); P.append(Image.fromarray(shot("外", round(x), clock=8 + t, frame=RUN[int(t * 10) % len(RUN)] if d else idle[int(t * 10) % len(idle)], left=left, cam=round(c))).resize((960, 540), 0))
    pal = P[len(P) // 2].quantize(255, dither=0); P = [p.quantize(palette=pal, dither=0) for p in P]; P[0].save(f, save_all=True, append_images=P[1:], duration=100, loop=0)
if __name__ == "__main__":
    context(); a = sys.argv[1:]
    if a: Image.fromarray(shot(a[0], int(a[1]), float(a[2]))).resize((1920, 1080), 0).save(a[3]); sys.exit()
    OUT.mkdir(parents=True, exist_ok=True); ft = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 24); W = Image.new("RGB", (1940, 4 * 590 + 10), (34, 22, 24)); d = ImageDraw.Draw(W)
    for i, (t, k) in enumerate(SHOTS):
        im = Image.fromarray(shot(**k)); im.resize((1920, 1080), 0).save(OUT / f"{i + 1}_合成_4倍.png"); x, y = 5 + i % 2 * 970, 10 + i // 2 * 590; d.text((x + 5, y + 4), "合成，不是真窗口截图：" + t, font=ft, fill=(255, 214, 150)); W.paste(im.resize((960, 540), 0), (x, y + 38))
    W.save(OUT / "合成总览.png"); b = Image.open(KEY / "定稿/飞船_正.png").convert("RGB"); a = shot(**SHOTS[0][1]); W = Image.new("RGB", (1940, 588), (34, 22, 24)); d = ImageDraw.Draw(W)
    for i, (t, im) in enumerate((("定稿原图", b), ("合成，不是真窗口截图：开头那屏", Image.fromarray(a)))): d.text((10 + i * 970, 14), t, font=ft, fill=(255, 214, 150)); W.paste(im.resize((960, 540), 0), (5 + i * 970, 48))
    W.save(OUT / "和定稿并排.png"); e = np.abs(a.astype(int) - np.array(b)).max(-1); print("开头那屏和定稿原图差得明显（>40）的像素 %.1f%%" % ((e > 40).mean() * 100)); film(OUT / "合成动图_走过树影和船影.gif")
