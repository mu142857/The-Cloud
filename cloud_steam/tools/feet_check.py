"""走路哪几格两脚并着：量给人看，也给拼图的脚本用。python3 -B tools/feet_check.py [谁 …]，不写就查 patrol_look.gd 会用到的全部。
每格脚底往上 7 行，和他站着那格差多少像素；差得少的那格停下来最顺。patrol_look.gd 的 FEET 写的格要是比最好的差出一截，就标「要改」。
换过走路的图以后跑一遍。罐蟹、牛、穿长袍的本来就分不清哪格是并着的，看着顺就行。"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FEET = json.loads(re.search(r"const FEET := (\{.*?\})", (ROOT / "scripts/patrol_look.gd").read_text()).group(1))

def closed(who, anim, n): return FEET.get(f"{who} {anim}", FEET.get(who, [0, n // 2]))
def stride(who, anim, n, sec, room=9e9):
    """patrol_look.gd 的 stride() 照抄"""
    if sec <= 0: return 0.
    c = closed(who, anim, n); best, off, k = sec, 9e9, 1
    while True:
        t = (c[k % 2] - c[0] + n * (k // 2)) * .1
        if t > room + .001 or abs(t - sec) >= off: return best
        off, best, k = abs(t - sec), t, k + 1
def foot(who, anim, n, t): return (closed(who, anim, n)[0] + int(t / .1 + .001)) % n

if __name__ == "__main__":
    from PIL import Image
    who = sys.argv[1:] or sorted({s["who"] for s in json.loads((ROOT / "data/world.json").read_text())["planets"]["sand"]["residents"] if "from" in s} | {f"sand_crowd_{i:02d}" for i in range(1, 19)} | {k.split()[0] for k in FEET} | {"sand_gaigai", "sand_guanxie"})
    for w in who:
        b = json.loads((ROOT / f"art/patrol/{w}/{w}.json").read_text()); im = Image.open(ROOT / f"art/patrol/{w}/{w}.png").convert("RGBA").split()[3]; W, H = b["frame"]; ay = b["anchor"][1]
        low = lambda i: im.crop((i % b["cols"] * W, i // b["cols"] * H + ay - 6, i % b["cols"] * W + W, min(i // b["cols"] * H + ay + 2, i // b["cols"] * H + H))).point(lambda v: 255 * (v > 60)).tobytes()
        for a in ("walk", "walk_bare", "run"):
            if a not in b["anims"] or a == "run" and f"{w} run" not in FEET: continue
            still = b["anims"][next(k for k in (("idle_bare",) if a == "walk_bare" else ()) + ("stand", "idle") if k in b["anims"])]["frames"][0]; f = b["anims"][a]["frames"]; ref = low(still)
            d = [sum(p != q for p, q in zip(low(i), ref)) for i in f]; n = len(f); c = closed(w, a, n); pair = [d[i] + d[(i + n // 2) % n] for i in range(n)]; now = sum(d[i] for i in c)
            print(f"{w:18}{a:10}{c} {'要改' if now > min(pair) * 1.35 + 12 else '对'}  每格差 {d}")
