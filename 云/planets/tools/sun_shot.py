#!/usr/bin/env python3
"""太阳光的合成图（只支持 macOS，不开 Godot 窗口）：先让 Godot headless 把试光场地每一帧要画的东西原样写出来（scripts/sun_dump.gd），
再把 scripts/sun_*.gdshader 放到显卡上离屏画。东西、参数、着色器都和游戏里是同一份，只有「怎么摆」是这里挑的。
python3 tools/sun_shot.py 出图到哪个文件夹 [清单.json]        不写清单就出下面 SHOTS 那些
python3 tools/sun_shot.py --time                              量显卡：同一屏带光和不带光各叠画 300 遍，差多少毫秒
作者在用电脑时不跑（tools/author_gate.zsh），退出码 3；作者亲口说了「去测试」才在最前面加 --作者说去测试
环境变量 PROJ = 用哪个工程跑（默认就是这里；素材没导入过就先 --import）"""
import ctypes as C, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = Path(os.environ.get("PROJ", Path(__file__).resolve().parents[1])); OPEN = [sys.argv.pop(1)] if sys.argv[1:2] == ["--作者说去测试"] else []
g = C.CDLL("/System/Library/Frameworks/OpenGL.framework/OpenGL"); g.glUniform1f.argtypes = [C.c_int, C.c_float]
def context():
    p, n, c = C.c_void_p(), C.c_int(), C.c_void_p(); assert g.CGLChoosePixelFormat((C.c_int * 8)(99, 0x3200, 8, 24, 0, 0, 0, 0), C.byref(p), C.byref(n)) == 0 and p.value
    assert g.CGLCreateContext(p, None, C.byref(c)) == 0; g.CGLSetCurrentContext(c); a, b, f = C.c_uint(), C.c_uint(), C.c_uint(); g.glGenVertexArrays(1, C.byref(a)); g.glBindVertexArray(a); g.glGenBuffers(1, C.byref(b)); g.glBindBuffer(0x8892, b)
    for i, (k, o) in enumerate(((2, 0), (2, 8), (4, 16))): g.glEnableVertexAttribArray(i); g.glVertexAttribPointer(i, k, 0x1406, 0, 32, C.c_void_p(o))
    t = tex(np.zeros((270, 480, 4), np.uint8)); g.glGenFramebuffers(1, C.byref(f)); g.glBindFramebuffer(0x8D40, f); g.glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, t, 0); g.glViewport(0, 0, 480, 270); g.glEnable(0x0BE2)
def tex(a):
    a = np.ascontiguousarray(a.astype(np.uint8)); t = C.c_uint(); g.glGenTextures(1, C.byref(t)); g.glBindTexture(0x0DE1, t); g.glTexParameteri(0x0DE1, 0x2801, 0x2600); g.glTexParameteri(0x0DE1, 0x2800, 0x2600)
    g.glTexImage2D(0x0DE1, 0, 0x8058, a.shape[1], a.shape[0], 0, 0x1908, 0x1401, a.ctypes.data_as(C.c_void_p)); return t
TEX, PROG, TIMES = {}, {}, [1]
def pic(p):
    if p not in TEX:
        im = Image.open(R / p.replace("res://planets/", "")) if p else Image.new("RGBA", (1, 1), (255,) * 4); a = np.array(im.convert("RGB" if im.mode in "RGBL" else "RGBA").convert("RGBA")); TEX[p] = (tex(a), im.size)
    return TEX[p]
def comp(kind, src):
    s = g.glCreateShader(kind); p = C.c_char_p(src.encode()); g.glShaderSource(s, 1, C.byref(p), None); g.glCompileShader(s); ok = C.c_int(); g.glGetShaderiv(s, 0x8B81, C.byref(ok))
    if not ok.value: log = C.create_string_buffer(8000); g.glGetShaderInfoLog(s, 8000, None, log); sys.exit(log.value.decode() + "\n".join(f"{i+1}: {l}" for i, l in enumerate(src.split("\n"))))
    return s
PLAIN = "void fragment() { COLOR = texture(TEXTURE, UV) * vcol; }"
def cut(s, name):                                        # 把一个函数从源码里切出来
    i = s.find(f"void {name}()")
    if i < 0: return s, "{}"
    j = s.index("{", i); n, k = 1, j + 1
    while n: n += (s[k] == "{") - (s[k] == "}"); k += 1
    return s[:i] + s[k:], s[j:k]
def program(path):
    """Godot 的写法换成 GLSL：只改头尾，算法一个字不动。"""
    if path in PROG: return PROG[path]
    s = (R / path.replace("res://planets/", "")).read_text() if path else PLAIN; s = re.sub(r'#include "res://planets/([^"]+)"', lambda m: (R / m[1]).read_text(), s)
    s = re.sub(r"shader_type.*?;|render_mode.*?;", "", s); s = re.sub(r"(uniform[^;:]*?)\s*:\s*filter_nearest(, repeat_enable)?", r"\1", s); s, v = cut(s, "vertex"); s, f = cut(s, "fragment")
    va = lambda io: re.sub(r"varying (flat )?", lambda m: (m[1] or "") + io + " ", s); head = "#version 330\n#define TEXTURE_PIXEL_SIZE TPS\nuniform sampler2D TEXTURE; uniform vec2 TPS;\n"
    vs = head + "layout(location=0) in vec2 v_; layout(location=1) in vec2 uv_; layout(location=2) in vec4 col_; uniform vec2 node_; uniform vec2 cam_; out vec2 UV; out vec4 vcol;\n#define MODEL_MATRIX mat4(vec4(1,0,0,0),vec4(0,1,0,0),vec4(0,0,1,0),vec4(node_,0,1))\nvec2 VERTEX; vec4 COLOR;\n" + va("out") + "\nvoid main() { VERTEX = v_; UV = uv_; COLOR = col_; vcol = col_;\n" + v + "\ngl_Position = vec4((VERTEX + node_ - cam_) / vec2(240.0, 135.0) - 1.0, 0.0, 1.0); }"
    fs = head + "in vec2 UV; in vec4 vcol; out vec4 COLOR;\n" + va("in") + "\nvoid main() " + f
    p = g.glCreateProgram(); g.glAttachShader(p, comp(0x8B31, vs)); g.glAttachShader(p, comp(0x8B30, fs)); g.glLinkProgram(p); ok = C.c_int(); g.glGetProgramiv(p, 0x8B82, C.byref(ok)); assert ok.value, path; PROG[path] = p; return p
def draw(q, cam, lit=True):
    m = q["m"]; sh = m["shader"] if lit else ""; p = program(sh); g.glUseProgram(p); loc = lambda n: g.glGetUniformLocation(p, n.encode()); t, size = pic(q.get("tex", "")); units = [("TEXTURE", t)]; un = dict(m["un"] if sh else {}, TPS=[1 / size[0], 1 / size[1]], cam_=cam, node_=[0, 0] if "pts" in q else q["at"])
    for k, v in un.items():
        if isinstance(v, dict): units.append((k, pic(v["tex"])[0])); continue
        if isinstance(v, bool): g.glUniform1i(loc(k), int(v)); continue
        a = np.ascontiguousarray(np.atleast_1d(np.array(v, np.float32))); n = a.shape[0] if a.ndim > 1 else 1; getattr(g, f"glUniform{a.shape[-1]}fv")(loc(k), n, a.ctypes.data_as(C.c_void_p))
    for i, (k, h) in enumerate(units): g.glActiveTexture(0x84C0 + i); g.glBindTexture(0x0DE1, h); g.glUniform1i(loc(k), i)
    if "pts" in q: v, uv, col = q["pts"], q["uv"], q["col"]
    else:
        w, h = q["r"][2:] if "r" in q else q["size"]; v = [[0, 0], [w, 0], [w, h], [0, h]]; col = q.get("mod", [1, 1, 1, 1]); x, y = q["r"][:2] if "r" in q else (0, 0); uv = [[(x + a) / size[0], (y + b) / size[1]] for a, b in v] if "r" in q else [[0, 0], [1, 0], [1, 1], [0, 1]]
        if q.get("flip"): uv = [uv[1], uv[0], uv[3], uv[2]]
    a = np.array([[*v[i], *uv[i], *col] for i in (0, 1, 2, 0, 2, 3)], np.float32); g.glBufferData(0x8892, C.c_ssize_t(a.nbytes), a.ctypes.data_as(C.c_void_p), 0x88E0); g.glBlendFunc(1 if m.get("pre") else 0x0302, 1 if m["add"] else 0x0303); g.glDrawArraysInstanced(4, 0, 6, TIMES[0])
def frame(s, lit=True, keep=lambda q: True):
    g.glClearColor(C.c_float(0), C.c_float(0), C.c_float(0), C.c_float(1)); g.glClear(0x4000)
    for q in sorted(s["items"], key=lambda q: q["z"]):
        if keep(q): draw(q, s["cam"], lit)
def grab(): o = np.zeros((270, 480, 4), np.uint8); g.glReadPixels(0, 0, 480, 270, 0x1908, 0x1401, o.ctypes.data_as(C.c_void_p)); e = g.glGetError(); assert e == 0, e; return o[..., :3]
def dump(jobs):                                          # 锁常在别人手里，最多等 25 分钟
    f = Path(tempfile.mkdtemp()) / "jobs.json"; f.write_text(json.dumps(jobs)); log, o = Path(str(f) + ".log"), Path(str(f) + ".out.json")
    r = subprocess.run([str(Path(__file__).resolve().parent / "gt_headless.sh"), *OPEN, "300", str(log), "--script", "res://planets/test/lighting.gd", "--", f"--sundump={f}"], env=os.environ | {"GT_PROJ": str(R.resolve().parent)}, timeout=1500)
    if r.returncode == 3: sys.exit(3)                    # 作者在用电脑，gt_headless.sh 已经说了
    t = log.read_text(errors="replace")
    if "ERROR" in t or not o.exists(): sys.exit(t)
    return json.loads(o.read_text())
W_, X_, D_ = "镇西开阔地", "下街", "旧土洞"
N_ = dict(alone=True); E_ = dict(part="evening")
SHOTS = [dict(name="镇西，挨着飞船", place=W_, x=-1530, **N_), dict(name="镇西，走进树干的影子", place=W_, x=-1420, frame=14, **N_), dict(name="镇西，傍晚", place=W_, x=-1300, **E_), dict(name="河沟底", place="河沟", x=-240), dict(name="旧水道，光柱底下", place="旧水道", x=870, **N_),
    dict(name="旧水道西口漏进来的天光", place="旧水道", x=-40, **N_), dict(name="断撑木，灯底下", place="断撑木", x=1676, **N_), dict(name="老窑", place="老窑", x=2060),
    dict(name="老窑，傍晚：太阳红了，灯不变", place="老窑", x=2250, **E_), dict(name="旧土洞", place=D_, x=3186), dict(name="碎瓦坡", place="碎瓦坡", x=2880), dict(name="土坑底", place="土坑", x=3480, **N_), dict(name="瓜地，傍晚", place="瓜地", x=3860, **E_),
    dict(name="赶集路，翻了的车", place="赶集路", x=4440, **N_), dict(name="赶集路，走在车前头，傍晚", place="赶集路", x=4290, **E_), dict(name="赶集路，门板上", place="赶集路", x=4680, **N_), dict(name="赶集路，沟底", place="沟底", x=4640, **N_),
    dict(name="赶集路，歇脚石，傍晚", place="赶集路", x=5140, left=True, **E_, **N_), dict(name="赶集路，杆子边上", place="赶集路", x=4960, **N_), dict(name="暗渠地上，头两口井", place="渠上", x=1240, **N_), dict(name="暗渠地上，碎了的大缸", place="渠上", x=2520, **N_), dict(name="暗渠地上，傍晚", place="渠上", x=3300, **E_), dict(name="暗渠地上，断墙和吊杆", place="渠上", x=3940, **N_), dict(name="暗渠地上，塌井的板桥", place="渠上", x=4560, **N_), dict(name="暗渠地上，枯树", place="渠上", x=5080, **N_), dict(name="暗渠，西口", place="暗渠", x=790, **N_), dict(name="暗渠，灯洞那口井", place="暗渠", x=1545, **N_), dict(name="暗渠，格栅漏下来的碎光", place="暗渠", x=1830, **N_), dict(name="暗渠，旧渠底接住光", place="旧渠", x=2450, **N_), dict(name="暗渠，深井", place="暗渠", x=2940, **N_),
    dict(name="暗渠，歇脚井，只亮右边", place="暗渠", x=3500, **N_), dict(name="暗渠，大洞，最亮的一口", place="暗渠", x=4030, **N_), dict(name="暗渠，大洞，傍晚", place="暗渠", x=3990, **E_, **N_), dict(name="暗渠，塌井", place="暗渠", x=4860, **N_), dict(name="暗渠，水闸关着", place="暗渠", x=5330, **N_), dict(name="暗渠，水闸开了", place="暗渠", x=5330, gate=1, **N_), dict(name="下街，漏光", place=X_, x=196), dict(name="面铺，晌午，进屋", place=X_, x=330, **{"in": True}, **N_), dict(name="面铺，窗子亮到一半", place=X_, x=440, turn=.72, to="evening", **N_), dict(name="面铺，傍晚，门外", place=X_, x=440, **E_, **N_), dict(name="面铺，傍晚，进屋", place=X_, x=370, left=True, **{"in": True}, **E_, **N_)]
def sheet(shots, f):
    ft = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 24); n = (len(shots) + 1) // 2; W = Image.new("RGB", (1940, n * 590 + 10), (34, 22, 24)); d = ImageDraw.Draw(W)
    for i, (t, a) in enumerate(shots): x, y = 5 + i % 2 * 970, 10 + i // 2 * 590; d.text((x + 5, y + 4), "合成，不是真窗口截图：" + t, font=ft, fill=(255, 214, 150)); W.paste(Image.fromarray(a).resize((960, 540), 0), (x, y + 38))
    W.save(f)
if __name__ == "__main__":
    context(); a = sys.argv[1:]
    if a[0] == "--time":
        for s in dump([dict(name=f"{p}，晌午", place=p, x=x) for p, x in ((W_, -1440), (X_, 330), (D_, 3186))]):
            r = []
            for lit in (False, True):                    # 每样东西叠画 N 遍，减去叠画 1 遍的，剩下的就全是显卡的活
                keep = (lambda q: True) if lit else (lambda q: "pts" not in q and "size" not in q); best = {}
                for N in (1, 301):
                    for _ in range(12): g.glFinish(); t = time.perf_counter(); TIMES[0] = N; frame(s, lit, keep); g.glFinish(); best[N] = min(best.get(N, 9), time.perf_counter() - t)
                r.append((best[301] - best[1]) / 300 * 1000)
            print("%s：%d 样东西，显卡 不带光 %.3f 毫秒，带光 %.3f 毫秒，光占 %.3f" % (s["name"], len(s["items"]), *r, r[1] - r[0]))
        sys.exit()
    out = Path(a[0]); out.mkdir(parents=True, exist_ok=True); jobs = json.loads(Path(a[1]).read_text()) if len(a) > 1 else SHOTS; res = []
    for i, s in enumerate(dump(jobs)): frame(s); im = grab(); res.append((s["name"], im)); Image.fromarray(im).resize((1920, 1080), 0).save(out / f"{i + 1}_合成_4倍.png")
    sheet(res, out / "合成总览.png")
