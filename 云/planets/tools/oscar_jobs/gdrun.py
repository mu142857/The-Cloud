"""不开 Godot，把三家打工的 .gd 原文翻成 Python 跑一遍：逻辑、名字写错、缺图缺字缺声音都会当场报出来，画面用 PIL 拼。
只认这三份脚本用到的那点语法，不是 Godot：类型不对、引擎自己的脾气查不出来，那些要等 gt_headless.sh 能跑。
python -B -m oscar_jobs.gdrun check           三家各自动玩：键盘一遍、鼠标一遍、中途走一遍，三种语言轮着
python -B -m oscar_jobs.gdrun gif canteen     连着玩一单，出 docs/奥斯卡商业城/打工/ 里的 gif"""
import json, math, random, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[3]; JOBS = ROOT / "planets/scripts/oscar_mall/jobs"
FONT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14); W, H = 480, 270
real = lambda p: ROOT / str(p).removeprefix("res://")


# ---------------------------------------------------------------- 引擎里那几样东西，只做用得到的

class GStr(str):
    def __mod__(s, a): return GStr(str.__mod__(s, tuple(a) if isinstance(a, list) else a))
    def __add__(s, a): assert isinstance(a, str), f"字符串加了 {a!r}"; return GStr(str.__add__(s, a))
    def __getitem__(s, i): return GStr(str.__getitem__(s, i))
    def length(s): return len(s)
    def left(s, n): return GStr(s[:n])
    def substr(s, a, n=-1): return GStr(s[a:] if n < 0 else s[a:a + n])
    def strip_edges(s): return GStr(s.strip())
    def begins_with(s, a): return s.startswith(a)
    def replace(s, a, b): return GStr(str.replace(s, a, b))


class GArray(list):
    def size(s): return len(s)
    def has(s, a): return a in s
    def is_empty(s): return not s
    def remove_at(s, i): del s[i]
    def erase(s, a): s.remove(a) if a in s else None
    def pick_random(s): return random.choice(s)
    def append(s, a): list.append(s, a)
    def resize(s, n): s[:] = (s + [0.] * n)[:n]
    def fill(s, v): s[:] = [v] * len(s)
    def shuffle(s): random.shuffle(s)
    def any(s, f): return any(f(a) for a in s)
    def all(s, f): return all(f(a) for a in s)
    def find(s, a): return s.index(a) if a in s else -1
    def back(s): return s[-1]
    def pop_front(s): return s.pop(0)
    def pop_back(s): return s.pop()
    def __getitem__(s, i): assert not isinstance(i, float), "拿小数当下标"; return list.__getitem__(s, i)


class GDict(dict):
    def __getattr__(s, k):
        if k in s: return s[k]
        raise AttributeError(f"字典里没有 {k}，有 {list(s)[:12]}")
    def __setattr__(s, k, v): s[k] = v
    def has(s, a): return a in s
    def is_empty(s): return not s
    def size(s): return len(s)
    def erase(s, a): s.pop(a, None)
    def keys(s): return GArray(dict.keys(s))
    def __hash__(s): return id(s)


def wrap(o): return GDict({GStr(k): wrap(v) for k, v in o.items()}) if isinstance(o, dict) else GArray(wrap(v) for v in o) if isinstance(o, list) else GStr(o) if isinstance(o, str) else float(o) if isinstance(o, int) and not isinstance(o, bool) else o   # Godot 读 json，数字全是小数


class Vec:
    F = "xy"
    def __init__(s, *a): a = a or (0.,) * len(s.F); [setattr(s, f, float(v)) for f, v in zip(s.F, a)]
    def _l(s): return [getattr(s, f) for f in s.F]
    def _o(s, o, f): return type(s)(*[f(a, b) for a, b in zip(s._l(), o._l() if isinstance(o, Vec) else [o] * len(s.F))])
    def __add__(s, o): return s._o(o, lambda a, b: a + b)
    def __sub__(s, o): return s._o(o, lambda a, b: a - b)
    def __mul__(s, o): return s._o(o, lambda a, b: a * b)
    def __truediv__(s, o): return s._o(o, lambda a, b: a / b)
    def __neg__(s): return s * -1
    def __eq__(s, o): return isinstance(o, Vec) and s._l() == o._l()
    def round(s): return type(s)(*[math.floor(a + .5) for a in s._l()])
    def length(s): return math.sqrt(sum(a * a for a in s._l()))
    def distance_to(s, o): return (s - o).length()
    def lerp(s, o, k): return s + (o - s) * k
    def __repr__(s): return f"({', '.join(f'{a:.1f}' for a in s._l())})"


class Vector2(Vec): pass
class Vector3(Vec): F = "xyz"
class Vector4(Vec): F = "xyzw"
Vector2.ZERO, Vector2.ONE = Vector2(0, 0), Vector2(1, 1)


class Rect2:
    def __init__(s, *a): s.position, s.size = (Vector2(a[0], a[1]), Vector2(a[2], a[3])) if len(a) == 4 else (Vector2(*a[0]._l()), Vector2(*a[1]._l())) if a else (Vector2(), Vector2())
    def grow(s, n): return Rect2(s.position.x - n, s.position.y - n, s.size.x + 2 * n, s.size.y + 2 * n)
    def has_point(s, p): return s.position.x <= p.x < s.position.x + s.size.x and s.position.y <= p.y < s.position.y + s.size.y
    def get_center(s): return s.position + s.size * .5


class Color:
    def __init__(s, a="#ffffff", *b):
        if isinstance(a, str): h = a.lstrip("#"); s.v = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)]; s.v += [1.] * (4 - len(s.v))
        elif isinstance(a, Color): s.v = a.v[:3] + [b[0] if b else a.v[3]]
        else: s.v = [a, *b] + [1.] * (3 - len(b))
    def lerp(s, o, k): return Color(*[a + (b - a) * k for a, b in zip(s.v, o.v)])
    def rgba(s): return tuple(round(min(1, max(0, c)) * 255) for c in s.v)
Color.WHITE = Color("#ffffff")


class Signal:
    def __init__(s): s.on = []
    def connect(s, f): s.on.append(f)
    def emit(s, *a): [f(*a) for f in list(s.on)]


class Node:
    def __init__(s): s.children = []; s.visible = True
    def add_child(s, c): s.children.append(c)
    def show(s): s.visible = True
    def hide(s): s.visible = False
    def queue_redraw(s): pass
    @classmethod
    def new(c): return c()


class AudioStreamPlayer(Node):
    heard = {}
    def __init__(s): super().__init__(); s.playing = False; s.stream = None; s.volume_db = 0.; s.pitch_scale = 1.; s.bus = ""; s.finished = Signal()
    def play(s, at=0.): assert s.stream, "没有声音"; AudioStreamPlayer.heard[s.stream.name] = AudioStreamPlayer.heard.get(s.stream.name, 0) + 1
    def stop(s): pass


class InputEvent: position = None
class InputEventMouse(InputEvent):
    def __init__(s, at): s.position = Vector2(at[0], at[1])
class InputEventMouseMotion(InputEventMouse): pass
class InputEventMouseButton(InputEventMouse):
    def __init__(s, at, on): super().__init__(at); s.pressed = on; s.button_index = 1
class InputEventKey(InputEvent):
    def __init__(s, key, on): s.keycode = s.physical_keycode = key; s.pressed = on; s.echo = False


class Tween:
    TRANS_SINE = 1
    def tween_property(s, o, k, v, sec): assert hasattr(o, k); setattr(o, k, v); return s
    def set_trans(s, _): return s


class View:
    def set_input_as_handled(s): pass


class Control(Node):
    def __init__(s): super().__init__(); s.position = Vector2(); s.size = Vector2(); s.texture_filter = s.mouse_filter = 0; s.pic = None
    def create_tween(s): return Tween()
    def get_rect(s): return Rect2(s.position, s.size)
    def make_input_local(s, e): return e
    def get_viewport(s): return View()
    def _blit(s, im, x, y): x, y = round(x), round(y); s.pic.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y))) if x < W and y < H and x + im.width > 0 and y + im.height > 0 else None
    def draw_texture_rect_region(s, tex, to, src, tint=None):
        for v in (*to.position._l(), *to.size._l()): assert v == int(v), f"画在半格上 {to.position} {to.size}"
        a, b, w, h = *src.position._l(), *src.size._l(); assert (w, h) == tuple(to.size._l()), "拉伸了"; assert a + w <= tex.im.width and b + h <= tex.im.height, "取到图外头"; im = tex.im.crop((int(a), int(b), int(a + w), int(b + h)))
        if tint and tint.v != [1.] * 4: im = Image.merge("RGBA", [c.point(lambda q, v=v: round(q * v)) for c, v in zip(im.split(), tint.v)])
        s._blit(im, to.position.x, to.position.y)
    def draw_texture(s, tex, at): s._blit(tex.im, at.x, at.y)
    def draw_rect(s, r, c): s._blit(Image.new("RGBA", (max(1, round(r.size.x)), max(1, round(r.size.y))), c.rgba()), r.position.x, r.position.y)
    def draw_style_box(s, box, r): box(s, r)
    def draw_string(s, font, at, words, al, wide, px, c): m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); d.fontmode = "1"; d.text((round(at.x), round(at.y)), words, font=FONT, fill=255, anchor="ls"); s.pic.paste(c.rgba()[:3], mask=m)
Control.MOUSE_FILTER_STOP = Control.MOUSE_FILTER_IGNORE = 0


class CanvasItem: TEXTURE_FILTER_NEAREST = 1
class Texture:
    def __init__(s, p): assert p.exists(), f"没有这张图 {p}"; s.im = Image.open(p).convert("RGBA")
class Sound:
    def __init__(s, p): s.name = p.stem
class ResourceLoader:
    exists = staticmethod(lambda p: real(p).exists())
def load(p): return Texture(real(p)) if p.endswith(".png") else Sound(real(p)) if p.endswith(".wav") else AudioFade
preload = load
class AudioFade: release = staticmethod(lambda *a: None)
class FileAccess: get_file_as_string = staticmethod(lambda p: real(p).read_text("utf8"))
class JSON: parse_string = staticmethod(lambda s: wrap(json.loads(s)))
class DevWarp: visible = False
class I18n:
    lang = "zh"; pick = staticmethod(lambda d: GStr(d[I18n.lang]))
class _Font: get_string_size = staticmethod(lambda w, *a: Vector2(FONT.getlength(w), 14))
class UITheme: font = staticmethod(lambda: _Font); has_han = staticmethod(lambda w: any("\u4e00" <= c <= "\u9fff" for c in w))


class KeyTag(Control):
    """提示牌的样子照 scripts/key_tag.gd 画个大概。"""
    TALL = 19; NIGHT = GDict(ink=Color("#ffe6b8"))
    def __init__(s): super().__init__(); s.text = ""; s.visible = False
    def rest(s, y):
        x = 7; s.parts = []
        for w in re.split(r"(←|→|\bE\b)", s.text):
            if w.strip(): k = w in "←→E"; n = 13 if k else math.ceil(FONT.getlength(w.strip())); s.parts.append((k, w.strip(), x)); x += n + (3 if k else 5)
        s.size = Vector2(x + 2, 19); s.position = Vector2(round(240 - s.size.x / 2), y)
    def draw(s, pic):
        s.pic = pic; KeyTag.plate(0)(s, s.get_rect())
        for k, w, x in s.parts:
            at = s.position + Vector2(x, 3)
            if k: KeyTag.cap(s, at, w, 0)
            else: s.draw_string(None, at + Vector2(0, 11), w, 0, -1, 14, KeyTag.NIGHT.ink)
    @staticmethod
    def plate(_l):
        def f(on, r): x, y, w, h = r.position.x, r.position.y, r.size.x, r.size.y; on.draw_rect(Rect2(x + 1, y, w - 2, h), Color("#b07a42")); on.draw_rect(Rect2(x, y + 1, w, h - 2), Color("#b07a42")); on.draw_rect(Rect2(x + 1, y, w - 2, 1), Color("#e2b069")); on.draw_rect(Rect2(x + 1, y + 1, w - 2, h - 2), Color("#141c2c"))
        return f
    @staticmethod
    def cap(on, at, key, ink, down=False): on.draw_rect(Rect2(at.x, at.y, 12, 13), Color("#a06a3a")); on.draw_rect(Rect2(at.x, at.y, 12, 11), Color("#eec784")); m = 0 if key == "X" or key == "E" else -3; on.draw_string(None, at + Vector2(3 + m, 10), key, 0, -1, 14, Color("#2b1d24"))


def cp(v): return type(v)(*v._l()) if isinstance(v, Vec) else v          # Godot 的向量一赋值就是新的一份
def rnd(a): return math.floor(a + .5) if a >= 0 else -math.floor(-a + .5)
ENGINE = dict(cp=cp, Tween=Tween, snappedi=lambda a, b: int(rnd(a / b) * b), Vector2=Vector2, Vector3=Vector3, Vector4=Vector4, Rect2=Rect2, Color=Color, KeyTag=KeyTag, UITheme=UITheme, I18n=I18n, DevWarp=DevWarp, JSON=JSON, FileAccess=FileAccess, ResourceLoader=ResourceLoader, AudioStreamPlayer=AudioStreamPlayer, Control=Control, CanvasItem=CanvasItem,
    InputEventMouse=InputEventMouse, InputEventMouseMotion=InputEventMouseMotion, InputEventMouseButton=InputEventMouseButton, InputEventKey=InputEventKey, GStr=GStr, GArray=GArray, GDict=GDict, Dictionary=dict, Array=list, PackedStringArray=GArray, PackedFloat32Array=GArray, PackedInt32Array=GArray, String=str, load=load, preload=preload, wrap=wrap, isinstance=isinstance,
    ImageTexture=None, Image=None, ProjectSettings=None, NAN=math.nan, PI=math.pi, TAU=math.tau, INF=math.inf, sin=math.sin, cos=math.cos, sqrt=lambda a: math.sqrt(a), exp=math.exp, pow=pow, floorf=lambda a: float(math.floor(a)), ceilf=lambda a: float(math.ceil(a)), roundf=lambda a: float(rnd(a)), roundi=rnd, floori=math.floor, ceili=math.ceil,
    absf=abs, absi=abs, minf=min, maxf=max, mini=lambda a, b: int(min(a, b)), maxi=lambda a, b: int(max(a, b)), clampf=lambda a, b, c: min(max(a, b), c), clampi=lambda a, b, c: int(min(max(a, b), c)), signf=lambda a: float((a > 0) - (a < 0)), fmod=math.fmod, posmod=lambda a, b: a % b, wrapi=lambda a, b, c: b + (a - b) % (c - b),
    lerpf=lambda a, b, k: a + (b - a) * k, move_toward=lambda a, b, d: min(a + d, b) if a < b else max(a - d, b), smoothstep=lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(min(1., max(0., (x - a) / (b - a)))), deg_to_rad=math.radians, rad_to_deg=math.degrees, is_nan=math.isnan, randf=random.random, randf_range=random.uniform, randi_range=random.randint, randi=lambda: random.getrandbits(32), range=range, int=int, float=float, str=lambda *a: GStr("".join(map(str, a))), len=len, print=print, bool=bool,
    MOUSE_BUTTON_LEFT=1, NOTIFICATION_APPLICATION_FOCUS_OUT=2017, HORIZONTAL_ALIGNMENT_LEFT=0)
for i, k in enumerate("E F Z X A D ENTER KP_ENTER SPACE LEFT RIGHT ESCAPE".split()): ENGINE["KEY_" + k] = 100 + i


# ---------------------------------------------------------------- 翻译

TOK = re.compile(r'"(?:\\.|[^"\\])*"|\d+\.\d*|\.\d+|\d+|[A-Za-z_\u4e00-\u9fff][\w]*|:=|->|[-+*/%=<>!]=|[^\s]|\s+')
SAME = {"and", "or", "not", "in", "if", "else", "elif", "for", "while", "return", "pass", "continue", "break", "self"}
WORD = {"true": "True", "false": "False", "null": "None"}
RESERVED = {"from", "with", "try", "def", "del", "global", "lambda", "yield", "raise", "import", "assert", "except", "is", "as"}
HOST = set(dir(Control)) | {"position", "size", "visible", "children", "pic", "texture_filter", "mouse_filter"}


def bare(line):
    out, q = "", False
    for i, c in enumerate(line):
        if c == '"' and line[i - 1:i] != "\\": q = not q
        if c == "#" and not q: break
        out += c
    return out.rstrip()


def joined(text):
    """括号没合上的几行并成一行。"""
    buf = ""
    for n, raw in enumerate(text.splitlines(), 1):
        l = bare(raw)
        if not l.strip(): continue
        if not buf: first = n
        buf = buf + " " + l.strip() if buf else l; plain = re.sub(r'"(?:\\.|[^"\\])*"', "", buf)
        if sum(plain.count(c) for c in "([{") > sum(plain.count(c) for c in ")]}"): continue
        yield first, buf; buf = ""


def args_of(s):
    out, deep, cur = [], 0, ""
    for c in s:
        if c in "([{": deep += 1
        if c in ")]}": deep -= 1
        if c == "," and not deep: out.append(cur); cur = ""
        else: cur += c
    return [a.strip() for a in out + [cur] if a.strip()]


class Script:
    def __init__(s, path, base=None):
        s.path, s.base = path, base; s.members = set(base.members) if base else set(HOST); s.known = set(base.known) if base else set(ENGINE); s.unknown = []; s.fields = []; s.code = []; text = path.read_text("utf8")
        for n, l in joined(text):
            m = re.match(r"(?:static )?(?:var|const|func|signal) (\w+)", l); m and s.members.add(m[1]); m = re.match(r"class (\w+)", l); m and s.known.add(m[1])
        s.go(list(joined(text)))

    def expr(s, e, loc):
        e = re.sub(r"func\(([^)]*)\)(?: -> \w+)?: return ", lambda m: "lambda " + ", ".join(re.split(r"[:=]", a)[0].strip() for a in args_of(m[1])) + "\x01 ", e); lam = {a.strip() for m in re.finditer(r"lambda ([^\x01]*)\x01", e) for a in m[1].split(",")}
        e = re.sub(r"([\w.\[\]]+) is (\w+)", r"isinstance(\1, \2)", e); out, prev, stack = "", "", []
        for t in TOK.findall(e):
            if t.isspace(): out += " "; continue
            if t[0] == '"': u = f"GStr({t})"
            elif re.match(r"[^\W\d]", t):
                if prev == ".": u = t + "_" if t in RESERVED else t
                elif t == "lambda": u = t
                elif t in SAME: u = t
                elif t in WORD: u = WORD[t]
                elif t in loc or t in lam: u = t + "_" if t in RESERVED else t
                elif t in s.members: u = "self." + t
                elif t in s.known: u = t
                else: u = t; s.unknown.append((s.line, t))
            elif t == "[": lit = not (re.match(r"[\w\)\]\"]", prev[-1:] or " ") and prev not in SAME); stack.append(lit); u = "GArray([" if lit else "["
            elif t == "{": u = "GDict({"
            elif t == "}": u = "})"
            elif t == "]": u = "])" if stack.pop() else "]"
            elif t == "\x01": u = ":"
            else: u = t
            out += u; prev = t
        return out

    def zero(s, kind): return {"int": "0", "float": "0.0", "bool": "False", "String": 'GStr("")', "Dictionary": "GDict()", "Vector2": "Vector2()", "Rect2": "Rect2()"}.get(kind, "GArray()" if kind.startswith(("Array", "Packed")) else "None")

    def declare(s, l, loc):
        m = re.match(r"(?:static )?(?:var|const) (\w+)\s*(?::\s*([\w\[\], ]+?))?\s*(?::?=\s*(.*?))?:?$", l); assert m, l; return m[1], f"cp({s.expr(m[3], loc)})" if m[3] else s.zero(m[2] or "")

    def go(s, lines):
        loc, match, inner = set(), [], None; first = False
        for n, l in lines:
            s.line = n; ind = len(l) - len(l.lstrip("\t")); b = l.strip()
            if ind == 0: inner = None
            if re.match(r"extends|class_name", b): continue
            if re.match(r"signal (\w+)", b): s.fields.append((re.match(r"signal (\w+)", b)[1], "Signal()")); continue
            if b.startswith("class "): inner = re.match(r"class (\w+)", b)[1]; s.code.append((0, f"class {inner}(Thing):")); continue
            if inner: k, v = s.declare(b, set()); s.code.append((1, f"{k} = {v}")); continue
            if ind == 0 and re.match(r"(static )?(var|const)", b): s.fields.append(s.declare(b, set())); continue
            f = re.match(r"(?:static )?func (\w+)\((.*)\)(?: -> [\w\[\]]+)?:$", b)
            if f and ind == 0:
                loc, ps, match = set(), [], []
                for a in args_of(f[2]): k = re.match(r"\w+", a)[0]; d = re.search(r":?=\s*(.*)$", a); ps.append((k + "_" if k in RESERVED else k) + ("=" + s.expr(d[1], set()) if d else "")); loc.add(k)
                s.code.append((0, f"def {f[1]}({', '.join(['self'] + ps)}):")); continue
            while match and ind <= match[-1]: match.pop()
            if b.startswith("match "): s.code.append((ind, f"for _m in [{s.expr(b[6:-1], loc)}]:")); match.append(ind); continue
            if match and ind == match[-1] + 1: s.code.append((ind, f"if _m in ({s.expr(b[:-1], loc)},):" if b != "_:" else "if True:")); continue
            if b.startswith("var "): k = re.match(r"var (\w+)", b)[1]; k2, v = s.declare(b, loc); loc.add(k); s.code.append((ind, f"{k + '_' if k in RESERVED else k} = {v}")); continue
            m = re.match(r"for (\w+)(?:: [\w\[\]]+)? in (.*):$", b)
            if m: v = s.expr(m[2], loc); loc.add(m[1]); num = f"count({v})"; s.code.append((ind, f"for {m[1]} in {num}:")); continue
            m = re.match(r"([\w.\[\]() +-]+?) = (?!=)(.*)$", b); s.code.append((ind, f"{s.expr(m[1], loc)} = cp({s.expr(m[2], loc)})" if m else s.expr(b, loc)))

    def build(s):
        ns = s.base.build() if s.base else {**ENGINE, "Signal": Signal, "count": lambda v: range(int(v)) if isinstance(v, (int, float)) else list(v)}
        class Thing:
            def set_meta(o, k, v): o.__dict__.setdefault("_meta", {})[k] = v
            def has_meta(o, k): return k in o.__dict__.get("_meta", {})
            @classmethod
            def new(c): return c()
            def __setattr__(o, k, v): assert hasattr(o, k) or k == "_meta", f"没有这个成员 {k}"; object.__setattr__(o, k, v)
        ns["Thing"] = Thing; src = []
        for ind, l in s.code: src.append("\t" * ind + l)
        here = dict(ns); body = "\n".join(src); exec(compile(body, str(s.path), "exec"), here)
        parent = ns.get("Host", Control); funcs = {k: v for k, v in here.items() if callable(v) and getattr(v, "__code__", None) and v.__code__.co_filename == str(s.path)}
        fields = [(k, compile(v, f"{s.path.name}:{k}", "eval")) for k, v in s.fields]
        def __init__(self):
            parent.__init__(self)
            for k, v in fields: object.__setattr__(self, k, eval(v, here, {"self": self}))
            if "_init" in funcs: funcs["_init"](self)
        def lock(self, k, v): assert k in s.members or parent is Control and k in HOST, f"没有这个成员 {k}"; object.__setattr__(self, k, v)
        here["Host"] = type(s.path.stem, (parent,), {**funcs, "__init__": __init__, "__setattr__": lock}); return here


def boot(one):
    base = Script(JOBS / "job.gd"); job = Script(JOBS / f"{one}.gd", base); bad = [(p.path.name, *u) for p in (base, job) for u in p.unknown]
    assert not bad, f"不认识的名字：{bad}"
    return job.build()["Host"]


# ---------------------------------------------------------------- 开着玩

class Game:
    def __init__(s, one, seed=1):
        random.seed(seed); AudioStreamPlayer.heard = {}; s.job = boot(one).new(); s.job._ready(); s.got = []; s.job.done.connect(s.got.append); s.job.open(GDict()); s.held = 0; s.sec = 0.; s.beat = 0.

    def step(s, dt=1 / 60): s.job._process(dt); s.sec += dt; s.beat += dt
    def key(s, name, on): s.job._input(InputEventKey(ENGINE["KEY_" + name], on))
    def tap(s, name): s.key(name, True); s.key(name, False)
    def way(s, w):
        if w == s.held: return
        if s.held: s.key("LEFT" if s.held < 0 else "RIGHT", False)
        if w: s.key("LEFT" if w < 0 else "RIGHT", True)
        s.held = w
    def move(s, x, y): s.job._input(InputEventMouseMotion((x, y)))
    def click(s, p): s.job._input(InputEventMouseButton((p.x, p.y), True)); s.job._input(InputEventMouseButton((p.x, p.y), False))
    def every(s, sec):
        if s.beat < sec: return False
        s.beat = 0.; return True

    def shot(s):
        j = s.job; j.pic = Image.new("RGBA", (W, H), (0, 0, 0, 255)); j._draw()
        if j.hint.visible and j.hint.text: j.hint.draw(j.pic)
        y = int(j.position.y)
        if not y: return j.pic.convert("RGB")
        o = Image.new("RGB", (W, H), (20, 16, 26)); o.paste(j.pic.convert("RGB"), (0, y)); return o


def play_canteen(g, mouse, stop=1):
    """像人那样玩：来回抖，听见经理说话停一下，够了端出去。"""
    j = g.job
    if j.mode != "shake": g.way(0); g.rest = .5; g.last = -1; return
    n = j._left(); g.rest -= 1 / 60; want = (stop, 0, 1, 2)[j.no]
    if g.rest > 0: g.way(0); return
    if n <= want:
        g.way(0)
        if g.last != -9: g.last = -9; g.rest = 1.7
        elif g.every(.7): g.click(j.hint.get_rect().get_center() if n < 2 else Vector2(80, 180)) if mouse else g.tap("E")
    elif n in (5, 2) and g.last not in (n, -1): g.last = n; g.rest = 1.2; g.way(0)
    else:
        g.last = n
        if mouse: g.move(240 + 34 * math.sin(j.clock * 12), 150)
        else: g.way(1 if j.clock % .46 < .23 else -1)


def play_shoes(g, mouse, stop=0):
    """来回擦。鼠标的话一行一行往下找灰的。"""
    j = g.job
    if j.mode not in ("rub", "beg"): g.way(0); return
    soft = j.who == "goat" and j.winced
    if mouse:
        f = j.feet[j.cur]; b = j.info.foot[f.kind].box; u = j.t * (4.5 if soft else 7.5); n = [i for i, w in enumerate(f.wear) if w < 1] or [0]; q = j.info.foot[f.kind].bits[n[0]]
        g.move(f.at.x + (b[0] + b[2]) / 2 + (b[2] - b[0]) * .42 * math.sin(u), f.at.y + q[1])
    elif soft: g.way(0 if j.clock % .4 < .16 else 1 if j.clock % .8 < .4 else -1)
    else: g.way(1 if j.clock % .56 < .28 else -1)


def play_auction(g, mouse, stop=4):
    """看他的样子：到第几个样子就收手。鼠标那遍故意举过头。"""
    j = g.job
    if j.mode != "wait" or j.t < .55: g.beat = 0; return
    if j.mood < (9 if mouse and j.no in (1, 2) else 4 if j.no < 2 else 3) and g.beat > .1: g.beat = 0; g.click(Vector2(200, 150)) if mouse else g.tap("E")


def run(a):
    one, how, lang, seed = a; I18n.lang = lang; g = Game(one, seed); hand = globals()["play_" + one]; seen = []; shots = 0
    while not g.got and g.sec < 200:
        if how == "走" and g.sec > 14: g.tap("X"); how = "已走"
        elif how != "已走": hand(g, how == "鼠标")
        g.step(); (g.job.mode in seen) or seen.append(g.job.mode); shots += 1
        if shots % 7 == 0: g.shot()                                     # 每段都真画，缺帧、画半格会报
    g.step(); return f"{one} {how} {lang}：{g.sec:.0f} 秒 挣 {g.got} 走过 {seen} 声音 {sorted(AudioStreamPlayer.heard)}", len(g.got) == 1 and (g.got[0] > 0 or how == "已走") and g.sec < 125 and not g.job.visible


def safe(a):
    import traceback
    try: return run(a)
    except Exception: return f"{a} " + "".join(traceback.format_exc().splitlines(True)[-7:]), False


def check(*only):
    from multiprocessing import Pool
    todo = [(o, h, l, s) for o in ("canteen", "shoes", "auction") if (not only or o in only) and (JOBS / f"{o}.gd").exists() for h, l, s in (("键盘", "zh", 1), ("鼠标", "en", 2), ("走", "fr", 3), ("键盘", "fr", 4))]
    with Pool(8) as p: out = p.map(safe, todo, 1)
    for words, ok in out: print("好  " if ok else "不对", words)
    print("出错", sum(not ok for _, ok in out))


def film(one, until, seed=4, fps=30, mouse=False):
    """until(job) 真了再演一秒就停。"""
    I18n.lang = "zh"; g = Game(one, seed); hand = globals()["play_" + one]; out = []; more = None
    while not g.got and len(out) < 3000:
        for _ in range(60 // fps): hand(g, mouse); g.step()
        out.append(g.shot())
        if more is None and until(g.job): more = 1.
        if more is not None:
            more -= 1 / fps
            if more <= 0: break
    return out, g


def gif(one, seed="4"):
    out, g = film(one, lambda j: j.no >= (2 if one == "shoes" else 1), int(seed)); name = {"canteen": "食堂", "shoes": "擦鞋", "auction": "拍卖行"}[one]; pal = Image.new("RGB", (W, H * 8)); [pal.paste(out[int(i * (len(out) - 1) / 7)], (0, H * i)) for i in range(8)]; pal = pal.quantize(255, dither=0); q = [im.quantize(palette=pal, dither=0) for im in out]; to = ROOT / f"docs/奥斯卡商业城/打工/{name}_连玩{'前两' if one == 'shoes' else '一'}单.gif"
    q[0].save(to, save_all=True, append_images=q[1:], duration=[30] * (len(q) - 1) + [900], loop=0, optimize=False); print(to.name, len(q), "帧", round(len(q) / fps_, 1), "秒", to.stat().st_size // 1024, "KB")


fps_ = 30
if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
