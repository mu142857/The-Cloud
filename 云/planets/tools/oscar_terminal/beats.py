"""旅客的小动作。一拍 100 毫秒，pose(谁, 第几拍, 他自己的错拍, 在干什么) 返回画人用的参数。每个人都有一直在做的（喘气、烧火、看人）和偶尔做一下的。"""
def at(b, period, *spans):
    """这一拍落在哪一段里：spans 是 (起拍, 长)，返回 (第几段, 段里第几拍)"""
    b %= period
    for i, (s, n) in enumerate(spans):
        if s <= b < s + n: return i, b - s
    return None, 0
def cairn(b, st):
    """石头人：喘得很慢；眨眼；偶尔低头看看地板；轿厢一沉，胳膊缝里掉下一颗小石子"""
    o = dict(br=int(b % 24 in range(5, 15)))
    if b % 37 in (3, 4): o["blink"] = 1
    i, k = at(b, 74, (30, 12)); 
    if i == 0: o["look"] = 1
    g = st.get("jolt", 99)
    if g < 12: o["grit"] = min(18, 1 + g * g // 2)
    return o
def hermit_sit(b, st):
    """寄居蟹：两只眼睛东看西看；停站或过楼层时缩回去；钳子一上一下敲箱子"""
    i, k = at(b, 56, (8, 10), (26, 9), (42, 8)); o = {}
    if i == 0: o["look"] = 1
    if i == 1: o["look"] = -1
    if i == 2: o["clawr"] = (1, 2, 3, 2, 1, 2, 3, 1)[k]
    if b % 7 == 0: o["clawl"] = 1
    g = st.get("jolt", 99)
    if g < 14: o["shy"] = (1, 2, 3, 3, 3, 3, 3, 3, 3, 2, 2, 1, 1, 1)[g]; o.pop("clawr", 0)
    return o
def kettle(b, st):
    """铜壶：炉火一直在跳；每隔一会儿盖子顶两下，冒一口气"""
    o = dict(fire=(0, 1, 2, 1, 0, 2, 1)[b % 7]); i, k = at(b, 46, (12, 13), (34, 6))
    if st.get("huff", 99) < 13: i, k = 0, st["huff"]
    if i == 0: o["lid"] = (0, 2, 1, 2, 1, 0, 1, 0, 0, 0, 0, 0, 0)[k]; o["puff"] = min(4, 1 + k // 2) if k < 10 else 0
    if i == 1: o["look"] = -1
    if b % 29 in (2, 3): o["blink"] = 1
    return o
def snail(b, st):
    """蜗牛：两根眼柄轮着伸；烟囱冒烟；屋里的灯忽明忽暗；起步那下把眼睛缩一截"""
    o = dict(smoke=1 + b % 12, dim=(0, 0, .6, 0, 0, 1.2, 0, 0, 0)[b % 9]); i, k = at(b, 48, (6, 12), (28, 10))
    if i is not None: o["eye"] = (1, 2)[k > 1 and k < 9] * (1 if i == 0 else -1)
    if b % 16 in (4, 5, 6): o["reach"] = 1
    if st.get("jolt", 99) < 9: o["shy"] = (1, 2, 2, 2, 2, 2, 1, 1, 1)[st["jolt"]]
    return o
def bat(b, st):
    """蝙蝠：睡着，肚子一鼓一鼓，耳朵抖；过了站才睁眼，左右一看，又睡过去"""
    o = dict(br=int(b % 20 in range(4, 12)))
    if b % 33 in (7, 8, 10): o["ear"] = 1
    w = st.get("woke", 99)
    if w < 34: o["wake"] = 1 if w < 3 or w > 29 else 2; o["look"] = (-1 if 6 < w < 13 else 1 if 15 < w < 23 else 0); o["br"] = 0
    return o
ALL = dict(cairn=cairn, hermit_sit=hermit_sit, kettle=kettle, snail=snail, bat=bat)
def pose(who, t, seed=0, **st): f = ALL.get(who); return f(int(t * 10) + seed, {k: int(v * 10) for k, v in st.items() if v is not None and v >= 0}) if f else {}
def breath(who, t, seed=0): return 0 if who in ALL else int((int(t * 10) + seed) % 22 in range(6, 14))      # 别人：喘一口气，肩膀抬一格
if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont
    from . import folk2; from .kit import light, Light, ROOT; import sys
    o = Image.new("RGB", (12 * 84 * 2, 5 * 112 * 2), (96, 72, 46))
    for r, (w, s) in enumerate((("cairn", dict(jolt=0)), ("hermit_sit", dict(jolt=None)), ("kettle", {}), ("snail", {}), ("bat", dict(woke=0)))):
        for i in range(12):
            t = i * (.2 if w != "bat" else .3); q = {k: (t if v == 0 else None) for k, v in s.items()}; c, fy = folk2.person(w, hang=w == "bat", **pose(w, t + (3.6 if w == "hermit_sit" else 0), 0, **q)); light(c, [Light(90, -10, 1.3, 80, 34, "a")], .5, 1.3, .45); p = c.image().crop((18, 0, 102, 112)).resize((168, 224), 0); o.paste(p, (i * 168, r * 224), p)
    o.save(ROOT / "docs/奥斯卡折跃站/电梯/第三版/旅客_五位动作_2倍.png")
